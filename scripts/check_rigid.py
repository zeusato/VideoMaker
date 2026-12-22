"""Check a rigid Blender action without saving the scene. Use in a disposable background process."""
import argparse
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np


def check(args):
    if not bpy.app.background:
        raise RuntimeError("Use a separate background process")
    if args.substeps < 1 or not math.isfinite(args.tolerance) or args.tolerance <= 0:
        raise ValueError("Use positive substeps and tolerance")
    scene = bpy.context.scene
    rig = bpy.context.view_layer.objects[args.rig]
    action = bpy.data.actions[args.action]
    if rig.type != "ARMATURE" or not rig.animation_data or not action.fcurves:
        raise ValueError("Expected an animated armature and a keyed action")
    if rig.animation_data.use_nla and any(not t.mute and t.strips for t in rig.animation_data.nla_tracks):
        raise ValueError("Isolate the action from active NLA strips first")
    bones = list(rig.pose.bones)
    parts = sorted((o for o in rig.children if o.parent_type == "BONE" and o.type == "MESH"),
                   key=lambda o: o.name)
    if not parts or any(o.modifiers or o.data.shape_keys or o.name not in bpy.context.view_layer.objects
                        or o.parent_bone not in rig.pose.bones for o in parts):
        raise ValueError("Expected visible, unmodified rigid meshes parented directly to bones")
    if args.expect and args.expect != [len(bones), len(parts)]:
        raise ValueError(f"Found {len(bones)} bones and {len(parts)} parts")
    paths = {p.path_from_id(key) for p in bones for key in
             ("location", "scale", "rotation_euler", "rotation_quaternion", "rotation_axis_angle")}
    if not any(c.data_path in paths for c in action.fcurves):
        raise ValueError("Action has no tracks for this rig")
    start, end = action.frame_range
    if start != int(start) or end != int(end) or (args.loop and end <= start):
        raise ValueError("Expected integer frame bounds and a nonempty loop")
    count = int(end - start) * args.substeps + 1
    holds = []
    for parent, child, a, b in args.hold:
        a, b = int(a), int(b)
        if parent == child or not start <= a < b <= end:
            raise ValueError("Invalid bone pair or hold interval")
        holds.append((rig.pose.bones[parent], rig.pose.bones[child], a, b))
    rig.animation_data.action = action
    labels = ["bone/" + p.name for p in bones] + ["mesh/" + o.name for o in parts]
    peaks = {}

    def record(test, error, label):
        if not math.isfinite(error):
            raise ValueError(f"Non-finite {label} at {frame}")
        if test not in peaks or error > peaks[test]["error"]:
            peaks[test] = dict(error=float(error), item=label, frame=frame)

    anchors = {}
    for i in range(count):
        frame = start + i / args.substeps
        scene.frame_set(math.floor(frame), subframe=frame % 1)
        world = np.array([np.array(rig.matrix_world @ p.matrix) for p in bones]
                         + [np.array(o.matrix_world) for o in parts])
        if not np.isfinite(world).all():
            raise ValueError(f"Invalid transform at {frame}")
        if i == 0:
            first = world.copy()
            inverse = np.linalg.inv(first[:, :3, :3])
        # Remove fixed bind transforms, including constant nonuniform mesh dimensions.
        linear = world[:, :3, :3] @ inverse
        errors = np.max(np.abs(np.linalg.svd(linear, compute_uv=False) - 1), axis=1)
        errors[np.linalg.det(linear) <= 0] = np.inf
        worst = int(errors.argmax())
        record("scale_or_shear", errors[worst], labels[worst])
        for parent, child, a, b in holds:
            if a <= frame <= b:
                relative = np.array(parent.matrix.inverted() @ child.matrix)
                name = f"{parent.name}/{child.name} [{a},{b}]"
                delta = relative - anchors.setdefault(name, relative)
                record("hold_translation", np.linalg.norm(delta[:3, 3]), name)
                record("hold_basis", np.max(np.abs(delta[:3, :3])), name)
    if args.loop:
        delta = np.abs(world - first).max(axis=(1, 2))
        record("loop_matrix", delta.max(), labels[int(delta.argmax())])
    return dict(file=Path(bpy.data.filepath).name, rig=rig.name, action=action.name,
                bones=len(bones), meshes=len(parts), frames=[start, end], samples=count,
                hz=scene.render.fps / scene.render.fps_base * args.substeps,
                tolerance=args.tolerance, peaks=peaks,
                violations=[k for k, v in peaks.items() if v["error"] > args.tolerance])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rig")
    parser.add_argument("action")
    parser.add_argument("--substeps", type=int, default=2)
    parser.add_argument("--tolerance", type=float, default=1e-4)
    parser.add_argument("--loop", action="store_true")
    parser.add_argument("--expect", nargs=2, type=int, metavar=("BONES", "MESHES"))
    parser.add_argument("--hold", action="append", nargs=4, default=[],
                        metavar=("PARENT", "CHILD", "START", "END"))
    parser.add_argument("--report", type=Path)
    options = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    report = check(options)
    payload = json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False)
    print(payload, flush=True)
    if options.report:
        if options.report.suffix.lower() != ".json":
            parser.error("Expected a new .json path")
        with options.report.open("x", encoding="utf-8") as f:
            f.write(payload + "\n")
    if report["violations"]:
        raise ValueError(report["violations"])
