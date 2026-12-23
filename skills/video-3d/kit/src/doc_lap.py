"""Đổi hành động có sót gì của hành động trước không: blender -b <tệp>.blend --python-exit-code 1 -P doc_lap.py
Trước mỗi hành động, mọi kênh không khoá cứng của xương và ô điều khiển bị đặt giá trị bậy; hành động nào thiếu khoá thì dáng sẽ khác lúc đặt từ trạng thái sạch."""
import bpy, sys, random
import numpy as np
from mathutils import Euler, Matrix
rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
sc, P = bpy.context.scene, rig.pose.bones
MAC = {b.name: {k: v for k, v in b.items() if isinstance(v, (int, float))} for b in P}
CHINH = [b.name for b in P if b.bone.use_deform]
random.seed(4)


def dat(bay):
    rig.animation_data.action = None
    for b in P:
        b.matrix_basis = Matrix()
        if bay:
            b.location = [0 if k else random.uniform(-3, 3) for k in b.lock_location]
            q = Euler([0 if k else random.uniform(-1, 1) for k in b.lock_rotation])
            b.rotation_quaternion, b.rotation_euler = q.to_quaternion(), q
        for k, v in MAC[b.name].items():
            b[k] = type(v)(random.choice((0, 1)) if bay else 0)


xau = []
for a in sorted(bpy.data.actions, key=lambda a: a.name):
    M = []
    for bay in (0, 1):
        dat(bay)
        rig.animation_data.action = a
        f0, f1 = a.frame_range
        r = []
        for f in (f0, (f0 + f1) // 2):
            sc.frame_set(int(f))
            r.append([np.array(P[n].matrix) for n in CHINH])
        M.append(np.array(r))
    e = np.abs(M[0] - M[1]).max((0, 2, 3))
    i = np.argsort(-e)[:6]
    if e.max() > 2e-3:
        xau.append(a.name)
    goc = M[0][0][CHINH.index('Root')][:3, 3] if 'Root' in CHINH else M[0][0][0][:3, 3]
    print(f'ĐỘC LẬP {a.name}: lệch lớn nhất {e.max():.5f}', [(CHINH[k], round(float(e[k]), 3)) for k in i if e[k] > 2e-3], 'xương đầu ở', np.round(goc, 2), flush=True)
if xau:
    raise SystemExit(1)
