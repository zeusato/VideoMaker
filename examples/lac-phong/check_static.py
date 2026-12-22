"""Read-only check of lac-phong@v005 in Blender. See README.md."""
import hashlib
import json
from pathlib import Path
from struct import unpack_from

import bpy
from mathutils import Matrix, Quaternion, Vector


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def check():
    root = Path(bpy.data.filepath).parent
    read = lambda name: json.loads((root / name).read_text(encoding="utf8"))
    sums = read("checksums.json")
    for name in ("Lac-Phong-P02.blend", "Lac-Phong-P02.glb", "model.json"):
        require(hashlib.sha256((root / name).read_bytes()).hexdigest() == sums[name], name)
    require(Path(bpy.data.filepath).name == "Lac-Phong-P02.blend", "Wrong scene")
    spec = read("model.json")
    raw = (root / "Lac-Phong-P02.glb").read_bytes()
    doc = json.loads(raw[20:20 + unpack_from("<I", raw, 12)[0]])
    nodes = {n["name"]: n for n in doc["nodes"]}
    rig, = [o for o in bpy.context.scene.objects if o.type == "ARMATURE"]
    require(set(rig.data.bones.keys()) == set(spec["bones"]) and len(rig.data.bones) == 23, "Bones")
    require(set(nodes) == set(spec["parts"]) == {o.name for o in rig.children}
            and len(doc["nodes"]) == 44, "Parts")
    require(not doc.get("animations") and not bpy.data.actions, "Expected static source")
    for name, bone in spec["parts"].items():
        obj = bpy.data.objects[name]
        require(obj.parent_type == "BONE" and obj.parent_bone == bone, name)
    for name in ("Shin.R", "Shin.L", "Forearm.R", "Forearm.L"):
        require(any(c.type == "LIMIT_ROTATION" and not c.mute and c.influence == 1
                    and c.owner_space == "LOCAL" and c.use_limit_x and c.use_limit_y
                    and c.use_limit_z for c in rig.pose.bones[name].constraints), name)
    # Blender Z-up to this flat glTF scene, Y-up.
    g = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))
    saved = rig.data.pose_position
    try:
        for state in ("REST", "POSE"):
            rig.data.pose_position = state
            bpy.context.view_layer.update()
            for name, n in nodes.items():
                m = g @ bpy.data.objects[name].matrix_world @ g.transposed()
                t = n["translation"] if state == "POSE" else n["extras"]["bindT"]
                x, y, z, w = n["rotation"] if state == "POSE" else (0, 0, 0, 1)
                r = Quaternion((w, x, y, z)).to_matrix()
                require((m.translation - Vector(t)).length < 0.0002, (state, name, "position"))
                require(max(row.length for row in m.to_3x3() - r) < 0.00002, (state, name, "rotation/scale"))
            for side in ("R", "L"):
                foot = [o for o in rig.children if o.parent_bone == "Foot." + side]
                z = min((o.matrix_world @ v.co).z for o in foot for v in o.data.vertices)
                require(abs(z) < 0.0002, (state, side, "sole", z))
            print(f"{state} OK | 44 parts | 2 soles")
    finally:
        rig.data.pose_position = saved
        bpy.context.view_layer.update()
    print("Static checks only. No mocap or motion tested.")


if __name__ == "__main__":
    check()
