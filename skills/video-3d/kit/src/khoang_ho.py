"""Khoảng hở nhỏ nhất giữa nhóm lơ lửng ("lo_lung" trong thong-so.json) và thân, đo ở nhiều tư thế: blender -b work/rap.blend -P khoang_ho.py [-- act [chi=02,05]]
act: đo trên các hành động, mỗi 6 khung. Không có act thì thử từng khớp thân, tay ở 80 phần trăm giới hạn, kèm mọi dạng đóng mở."""
import bpy, sys, time
import numpy as np
from math import radians
from mathutils import Quaternion as Q, Vector as V
from mathutils.bvhtree import BVHTree
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from cau_hinh import CFG, ARGS as args, rig_, co, hanh_dong, opt
rig = rig_(bpy)
CAU, NOI = co(rig), CFG['lo_lung']
P_ = rig.pose.bones
t0 = time.time()
THAN = [o for o in bpy.data.objects if o.type == 'MESH' and o.parent_type == 'BONE' and o.name not in NOI and not o.name.startswith(('Shin', 'Foot', 'Toe', 'Thigh', 'Index', 'Middle', 'Ring', 'Little', 'Thumb', *CFG.get('ngoai_bong', [])))]
geo = {}
for o in THAN:
    co = np.empty(len(o.data.vertices) * 3, 'f4')
    o.data.vertices.foreach_get('co', co)
    geo[o.name] = (co.reshape(-1, 3), [tuple(p.vertices) for p in o.data.polygons])


def dat(d, prop=()):
    for p in P_:
        p.matrix_basis.identity()
        p.rotation_quaternion, p.rotation_euler, p.location = (1, 0, 0, 0), (0, 0, 0), (0, 0, 0)
    for k in set(CAU.get('mo', {}).values()):
        P_['Root'][k] = dict(prop).get(k, 0.0)
    for n, (x, y, z) in d.items():
        p = P_[n]
        if p.rotation_mode == 'QUATERNION':
            p.rotation_quaternion = Q((1, 0, 0), radians(x)) @ Q((0, 0, 1), radians(z)) @ Q((0, 1, 0), radians(y))
        else:
            p.rotation_euler = [radians(a) for a in (x, y, z)]
    rig.update_tag()
    bpy.context.view_layer.update()


def do():
    dg = bpy.context.evaluated_depsgraph_get()
    T = {}
    for o in THAN:
        co, F = geo[o.name]
        m = np.array(o.evaluated_get(dg).matrix_world)
        w = co @ m[:3, :3].T + m[:3, 3]
        T[o.name] = (BVHTree.FromPolygons(w.tolist(), F), w.min(0), w.max(0))
    out = {}
    for n in NOI:
        e = bpy.data.objects[n].evaluated_get(dg)
        me = e.to_mesh()
        co = np.empty(len(me.vertices) * 3, 'f4')
        me.vertices.foreach_get('co', co)
        m = np.array(e.matrix_world)
        co = co.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
        e.to_mesh_clear()
        co = co[::3]
        best = (9e9, '')
        for k, (t, lo, hi) in T.items():
            d = np.sqrt((np.maximum(0, np.maximum(lo - co, co - hi)) ** 2).sum(1))
            for i in np.argsort(d):
                if d[i] >= best[0]:
                    break
                r = t.find_nearest(V(co[i]), best[0])
                if r[0] is not None and r[3] < best[0]:
                    best = (r[3], k)
        out[n] = best
    return out


def in_(ten, r):
    print(f'{ten:34s}', '  '.join(f'{n} {d:.2f} m ({k})' for n, (d, k) in r.items()), flush=True)


if 'act' in args:
    for a in hanh_dong(bpy, opt('chi', '')):
        rig.animation_data_create().action = a
        b = {}
        for f in range(int(a.frame_range[0]), int(a.frame_range[1]) + 1, 6):
            bpy.context.scene.frame_set(f)
            for n, (d, k) in do().items():
                if n not in b or d < b[n][0]:
                    b[n] = (d, f'{k} khung {f}')
        in_(a.name, b)
else:
    for p in [{}] + [{k: 1.0} for k in sorted(set(CAU.get('mo', {}).values()))]:
        in_(f'đứng {p}', (dat({}, p), do())[1])
        for n in ('Spine', 'Chest', 'Neck', 'Head', 'Clavicle', 'UpperArm'):
            hai = n + '.R' in P_
            for i, k in enumerate('xyz'):
                for a in CAU['gioi_han'].get(n + '.R' if hai else n, {}).get(k) or ():
                    if abs(a) > 1:
                        g = [0.0, 0.0, 0.0]
                        g[i] = a * 0.8
                        d = {n + '.R': g, n + '.L': [g[0], -g[1], -g[2]]} if hai else {n: g}
                        dat(d, p)
                        in_(f'{n} {k} {a * 0.8:.0f} {p or ""}', do())
print(f'{time.time() - t0:.1f}s')
