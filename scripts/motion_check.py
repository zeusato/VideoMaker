"""Read-only Blender motion sampling. See references/giai-phau-va-chuyen-dong.md."""
import argparse
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector


def sample(scene, spec, frames):
    """World space, metres. Also sample rigid support transforms before leaving each frame."""
    unit = float(spec.get("metres_per_unit", scene.unit_settings.scale_length))
    if not math.isfinite(unit) or unit <= 0:
        raise ValueError("metres_per_unit must be positive")
    points = spec["points"]
    if not points:
        raise ValueError("No landmarks")
    objects = {p.get("object", spec.get("rig")) for p in points.values()}
    supports = {p["support"] for p in spec.get("contacts", []) if "support" in p}
    for name in objects | supports:
        if not name or name not in bpy.context.view_layer.objects:
            raise ValueError(f"Missing object in view layer: {name}")
    dep = bpy.context.evaluated_depsgraph_get()
    tracks = {key: [] for key in points}
    poses = {key: [] for key in supports}
    original = scene.frame_current, scene.frame_subframe
    try:
        for f in frames:
            scene.frame_set(f)
            obs = {n: scene.objects[n].evaluated_get(dep) for n in objects | supports}
            for key, cfg in points.items():
                ob = obs[cfg.get("object", spec.get("rig"))]
                m = ob.matrix_world
                v = Vector(cfg.get("offset", [0, 0, 0]))
                if len(v) != 3:
                    raise ValueError(f"{key}: offset needs 3 coordinates")
                if "bone" in cfg:
                    bone = ob.pose.bones.get(cfg["bone"]) if ob.pose else None
                    if bone is None:
                        raise ValueError(f"{key}: missing pose bone {cfg['bone']}")
                    if cfg.get("tail"):
                        v.y += bone.bone.length
                    m = m @ bone.matrix
                elif cfg.get("tail"):
                    raise ValueError(f"{key}: tail requires bone")
                xyz = m @ v
                tracks[key].append(tuple(xyz * unit))
            for name in supports:
                m = obs[name].matrix_world
                # Reject scale changes / shear rather than reporting distances in distorted space.
                a = np.array(m.to_3x3(), dtype=float)
                if (not np.allclose(a.T @ a, np.eye(3), atol=1e-5) or
                        np.linalg.det(a) < 0):
                    raise ValueError(f"{name}: use an unscaled rigid helper for support")
                poses[name].append((a, np.array(m.translation) * unit))
    finally:
        scene.frame_set(original[0], subframe=original[1])
    tracks = {k: np.array(t) for k, t in tracks.items()}
    if any(not np.isfinite(t).all() for t in tracks.values()):
        raise ValueError("Non-finite landmark")
    return unit, tracks, poses


def inspect(spec, save_tracks=False):
    scene = bpy.context.scene
    start, end = spec.get("frames", [scene.frame_start, scene.frame_end])
    if start >= end:
        raise ValueError("Use a continuous range of at least two frames")
    frames = range(start, end + 1)
    fps = scene.render.fps / scene.render.fps_base
    unit, tracks, supports = sample(scene, spec, frames)
    out = dict(frames=[start, end], fps=fps, metres_per_unit=unit, landmarks={},
               contacts=[], bends=[], lengths=[], checked_limits=0, violations=[])
    norm = lambda x: np.linalg.norm(x, axis=-1)

    def peak(series, offset=0):
        i = int(np.argmax(series))
        return {"value": float(series[i]), "frame": start + offset + i}

    def check(name, cfg, data, limits):
        unknown = {k for k in cfg if k.startswith("max_") and k not in limits}
        if unknown:
            raise ValueError(f"Unsupported limit(s): {sorted(unknown)}")
        for key, metric in limits.items():
            if key not in cfg:
                continue
            out["checked_limits"] += 1
            limit = float(cfg[key])
            if not math.isfinite(limit) or limit < 0:
                raise ValueError(f"{name}: invalid {key}")
            if data[metric]["value"] > limit:
                out["violations"].append(dict(test=name, metric=metric, limit=limit,
                                              **data[metric]))

    for key, xyz in tracks.items():
        d = np.diff(xyz, axis=0)
        row = dict(z_min_m=float(xyz[:, 2].min()), z_max_m=float(xyz[:, 2].max()),
                   peak_speed_m_s=peak(norm(d) * fps, 1))
        if len(d) > 1:
            row["peak_velocity_change_m_s"] = peak(norm(np.diff(d, axis=0))*fps, 1)
        out["landmarks"][key] = row
    for cfg in spec.get("contacts", []):
        key = cfg["point"]
        xyz = tracks[key]
        if "support" in cfg:
            xyz = np.array([a.T @ (p - origin) for p, (a, origin) in
                            zip(xyz, supports[cfg["support"]])])
        f, g = cfg["frames"]
        if not start <= f < g <= end:
            raise ValueError(f"{key}: invalid contact interval {f}..{g}")
        if "height_m" not in cfg and any(k in cfg for k in ("max_gap_m", "max_sink_m")):
            raise ValueError(f"{key}: height_m required")
        x = xyz[f-start:g-start+1]
        row = dict(point=key, frames=[f, g], support=cfg.get("support"),
                   drift_xy_m=peak(norm(x[:, :2]-x[0, :2]), f-start),
                   drift_3d_m=peak(norm(x-x[0]), f-start),
                   path_xy_m=float(norm(np.diff(x[:, :2], axis=0)).sum()))
        if "height_m" in cfg:
            h = x[:, 2] - float(cfg["height_m"])
            row.update(gap_m=peak(np.maximum(0, h), f-start),
                       sink_m=peak(np.maximum(0, -h), f-start))
        check(key, cfg, row, {"max_drift_m": "drift_xy_m", "max_3d_m": "drift_3d_m",
                              "max_gap_m": "gap_m", "max_sink_m": "sink_m"})
        out["contacts"].append(row)
    for cfg in spec.get("lengths", []):
        a, b = (tracks[k] for k in cfg["points"])
        distance = norm(b-a)
        reference = float(cfg.get("length_m", distance[0]))
        if not math.isfinite(reference) or reference <= 0:
            raise ValueError("Invalid reference length")
        row = dict(points=cfg["points"], reference_m=reference,
                   error_m=peak(abs(distance-reference)))
        check("/".join(cfg["points"]), cfg, row, {"max_error_m": "error_m"})
        out["lengths"].append(row)
    for cfg in spec.get("bends", []):
        a, b, c = (tracks[k] for k in cfg["points"])
        u, v = b-a, c-b
        if np.any(norm(u)*norm(v) < 1e-12):
            raise ValueError(f"Coincident landmarks in {cfg['points']}")
        angle = np.degrees(np.arctan2(norm(np.cross(u, v)), (u*v).sum(axis=1)))
        row = dict(points=cfg["points"], min_deg=float(angle.min()), max_deg=float(angle.max()),
                   delta_deg=peak(abs(np.diff(angle)), 1))
        check("/".join(cfg["points"]), cfg, row, {"max_step_deg": "delta_deg"})
        out["bends"].append(row)
    if save_tracks:
        out["tracks_m"] = {k: v.tolist() for k, v in tracks.items()}
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path)
    parser.add_argument("report", type=Path)
    parser.add_argument("--tracks", action="store_true")
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    if args.report.resolve() in (args.spec.resolve(), Path(bpy.data.filepath).resolve()):
        raise ValueError("Report cannot replace the input")
    spec = json.loads(args.spec.read_text(encoding="utf-8-sig"))
    result = inspect(spec, args.tracks)
    if args.strict and not result["checked_limits"]:
        raise ValueError("--strict requires a limit")
    args.report.write_text(json.dumps(result, ensure_ascii=False, allow_nan=False, indent=2),
                           encoding="utf8")
    print(args.report, "violations:", len(result["violations"]))
    if args.strict and result["violations"]:
        raise RuntimeError("Motion limits exceeded. See report.")


if __name__ == "__main__":
    main()
