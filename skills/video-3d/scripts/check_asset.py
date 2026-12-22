"""Inspect a static GLB or millimetre STL in an isolated Blender background process."""
import argparse
import json
import math
import sys
from pathlib import Path

import bpy
import bmesh


def inspect_mesh(obj, depsgraph):
    evaluated = obj.evaluated_get(depsgraph)
    mesh = evaluated.to_mesh()
    bm = bmesh.new()
    try:
        bm.from_mesh(mesh)
        bm.transform(evaluated.matrix_world)
        bm.normal_update()
        if any(not math.isfinite(c) for v in bm.verts for c in v.co):
            raise ValueError(f"Non-finite vertex on {obj.name}")
        lo = [min(v.co[k] for v in bm.verts) for k in range(3)] if bm.verts else None
        hi = [max(v.co[k] for v in bm.verts) for k in range(3)] if bm.verts else None
        return dict(name=obj.name, vertices=len(bm.verts), triangles=sum(len(f.verts)-2 for f in bm.faces),
                    material_slots=len(mesh.materials), min_m=lo, max_m=hi,
                    boundary_edges=sum(e.is_boundary for e in bm.edges),
                    nonmanifold_edges=sum(not e.is_manifold for e in bm.edges),
                    nonmanifold_vertices=sum(not v.is_manifold for v in bm.verts),
                    flipped_pairs=sum(e.is_manifold and not e.is_contiguous for e in bm.edges),
                    degenerate_faces=sum(f.calc_area() <= 1e-16 for f in bm.faces),
                    signed_volume_mm3=bm.calc_volume(signed=True)*1e9 if bm.faces else 0)
    finally:
        bm.free()
        evaluated.to_mesh_clear()


def check(args):
    if not bpy.app.background:
        raise RuntimeError("Run in a separate Blender --background --factory-startup process")
    src = args.asset.resolve(strict=True)
    ext = src.suffix.lower()
    if ext not in ('.glb', '.stl'):
        raise ValueError('Use a .glb or .stl file')
    if args.report and (args.report.resolve() == src or args.report.suffix.lower() != '.json'):
        raise ValueError('Report must be a separate .json file')
    if args.expected_mm and not all(math.isfinite(x) and x > 0 for x in args.expected_mm):
        raise ValueError('Expected XYZ sizes must be positive and finite')
    if not math.isfinite(args.tolerance_mm) or args.tolerance_mm < 0:
        raise ValueError('Tolerance must be nonnegative and finite')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if ext == '.glb':
        status = bpy.ops.import_scene.gltf(filepath=str(src))
    else:
        status = bpy.ops.wm.stl_import(filepath=str(src), global_scale=.001, use_scene_unit=False)
    if 'FINISHED' not in status:
        raise RuntimeError(f"Import did not finish: {status}")
    scene = bpy.context.scene
    scene.frame_set(scene.frame_start)
    deps = bpy.context.evaluated_depsgraph_get()
    rows = [inspect_mesh(o, deps) for o in scene.objects if o.type == 'MESH']
    valid = [m for m in rows if m['triangles']]
    errors = []
    if not valid:
        errors.append('No mesh faces')
    dims = None
    if valid:
        dims = [1000*(max(m['max_m'][k] for m in valid)-min(m['min_m'][k] for m in valid))
                for k in range(3)]
        if args.expected_mm and any(abs(a-b)>args.tolerance_mm for a,b in zip(dims,args.expected_mm)):
            errors.append('Unexpected world XYZ size')
    for m in rows:
        if not m['triangles'] or m['degenerate_faces']:
            errors.append(f"{m['name']}: empty or degenerate")
        if args.print_mesh and (m['nonmanifold_edges'] or m['nonmanifold_vertices']
                                or m['flipped_pairs'] or m['signed_volume_mm3'] <= 0):
            errors.append(f"{m['name']}: check solid, seams and winding")
    result = dict(file=src.name, blender=bpy.app.version_string, world_xyz_mm=dims, meshes=rows,
                  expected_mm=args.expected_mm, tolerance_mm=args.tolerance_mm, check_solid=args.print_mesh,
                  errors=errors, limits="Import result at initial pose. No slicing, intersections, wall or fit test.")
    payload = json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False)
    if args.report:
        args.report.write_text(payload+'\n', encoding='utf8')
    print(payload, flush=True)
    if errors:
        raise ValueError(' | '.join(errors))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('asset',type=Path)
    parser.add_argument('--expected-mm', nargs=3, type=float, metavar=('X','Y','Z'))
    parser.add_argument('--tolerance-mm', type=float, default=.1)
    parser.add_argument('--print-mesh', action='store_true')
    parser.add_argument('--report',type=Path)
    check(parser.parse_args(sys.argv[sys.argv.index('--')+1:]))
