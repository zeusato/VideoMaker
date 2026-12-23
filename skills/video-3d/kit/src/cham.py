"""Chạm điểm: bắn tia theo hướng nhìn của ảnh mẫu, in ra bề mặt đang lộ ở từng điểm để biết phải đặt tấm mới sâu bao nhiêu.
blender -b ../work/rap.blend -P cham.py -- [an=cụm,cụm] F:col,hàng;col,hàng B:... S:...
F và B in ra S (cột trên hình bên) của bề mặt; S in ra F (cột trên hình trước). Kèm tên cụm và vật liệu."""
import bpy, sys, json
from pathlib import Path
from mathutils import Vector as V
sys.path.insert(0, str(Path(__file__).resolve().parent))
from cau_hinh import M_PX as M, CV, CAO
args = sys.argv[sys.argv.index('--') + 1:]
an = next((a[3:].split(',') for a in args if a.startswith('an=')), [])
for o in bpy.context.scene.objects:
    if o.type != 'MESH' or any(k and k in o.name for k in an):
        o.hide_viewport = True
rig = next((o for o in bpy.context.scene.objects if o.type == 'ARMATURE'), None)
dg = bpy.context.evaluated_depsgraph_get()
dg.update()
NANG = json.loads(rig['co_cau'])['nang'] if rig and 'co_cau' in rig else 0.0      # bước ráp nhấc cả thân lên để đế chạm sàn
XA = CAO * 1.5
for a in args:
    if a[:2] not in ('F:', 'B:', 'S:'):
        continue
    for q in a[2:].split(';'):
        c, r = map(float, q.split(','))
        z = (CV['san'] - r) * M + NANG
        if a[0] == 'F':
            p, d = V(((c - CV['F']) * M, -XA, z)), V((0, 1, 0))
        elif a[0] == 'B':
            p, d = V((-(c - CV['B']) * M, XA, z)), V((0, -1, 0))
        else:
            p, d = V((-XA, (c - CV['S']) * M, z)), V((1, 0, 0))
        ok, h, n, i, ob, _ = bpy.context.scene.ray_cast(dg, p, d)
        if ok:
            me = ob.evaluated_get(dg).data
            mt = me.materials[me.polygons[i].material_index].name if len(me.materials) else ''
            print(f"{a[0]} {c:g},{r:g} -> {'S' if a[0] != 'S' else 'F'} {h.y / M + CV['S'] if a[0] != 'S' else h.x / M + CV['F']:.1f}  {ob.name} [{mt}] pháp tuyến ({n.x:.2f},{n.y:.2f},{n.z:.2f})")
        else:
            print(f'{a[0]} {c:g},{r:g} -> không chạm')
