"""Đo giáp cắm vào nhau trong mọi hành động: blender -b work/dien.blend -P va_cham.py -- [chi=02,05] [buoc=10] [nguong=0.12] [lop=giap|vay] [vat=tên cụm]
Lấy đỉnh của lớp giáp ngoài, đưa vào hệ của cụm kia rồi hỏi mặt gần nhất; đỉnh nằm trong khối thì ghi độ sâu.
Đỉnh đã nằm trong khối ở dáng nghỉ được bỏ qua, vì đó là chỗ lắp lồng nhau có chủ ý. Cụm cùng xương không tính.
In mỗi hành động các cặp sâu nhất: cụm→cụm, độ sâu (m), khung."""
import bpy, sys, time
import numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from cau_hinh import M_PX, CO_
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
opt = lambda k, d: next((a.split('=', 1)[1] for a in args if a.startswith(k + '=')), d)
LOP = {'giap': ('I', 'Ie', 'G', 'Ge', 'W', 'We', 'T'), 'vay': ('D', 'De')}
KHOI = ('I', 'Ie', 'G', 'Ge', 'D', 'De', 'W', 'We', 'T', 'L')
BO = tuple(opt('bo', 'PT,Cap,w_').split(','))
NG, BUOC, VAT = float(opt('nguong', 0.12 * CO_)), int(opt('buoc', 10)), [v for v in opt('vat', '').split(',') if v]
rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
sc = bpy.context.scene
t0 = time.time()
PH = {}
for o in bpy.data.objects:
    if o.type != 'MESH' or o.parent_type != 'BONE' or o.name.startswith(BO):
        continue
    me = o.data
    co = np.empty(len(me.vertices) * 3, 'f4')
    me.vertices.foreach_get('co', co)
    co = co.reshape(-1, 3)
    key = np.array([m.get('key', '') for m in me.materials])
    F = [tuple(p.vertices) for p in me.polygons]
    mi = np.empty(len(F), 'i')
    me.polygons.foreach_get('material_index', mi)
    k = key[mi]
    khoi = [f for f, q in zip(F, np.isin(k, KHOI)) if q]
    v = sorted({i for f, q in zip(F, np.isin(k, LOP[opt('lop', 'giap')])) if q for i in f})
    P = np.unique(np.round(co[v], 2), axis=0) if v else np.zeros((0, 3))
    if len(P) > 2600:
        P = P[np.random.default_rng(1).choice(len(P), 2600, replace=False)]
    if khoi:
        i = sorted({q for f in khoi for q in f})
        PH[o.name] = dict(o=o, P=P, cay=BVHTree.FromPolygons(co.tolist(), khoi), lo=co[i].min(0), hi=co[i].max(0), xg=o.parent_bone, tam=(co[i].min(0) + co[i].max(0)) / 2, r=float(np.linalg.norm(co[i].max(0) - co[i].min(0)) / 2))
TEN = list(PH)


def ma():
    return {n: np.array(PH[n]['o'].matrix_world) for n in TEN}


HUONG = [V((0.36, 0.48, 0.80)), V((-0.80, 0.36, -0.48)), V((0.48, -0.80, -0.36))]


def trong(cay, p):
    """Nằm trong khối kín hay không: bắn tia, đếm lần ra trừ lần vào; cần ít nhất hai trong ba hướng đồng ý.
    Chỉ nhìn pháp tuyến của mặt gần nhất sẽ sai ở mép và góc của tấm mỏng."""
    phieu = 0
    for h in HUONG:
        q, w = p.copy(), 0
        for _ in range(64):
            r = cay.ray_cast(q, h)
            if r[0] is None:
                break
            w += 1 if r[1].dot(h) > 0 else -1
            q = r[0] + h * 1e-4
        phieu += w > 0
    return phieu >= 2


def sau(a, b, M, bo=None, ng=0.0):
    """Độ sâu của từng đỉnh cụm a trong khối b (0 nếu ở ngoài)."""
    A, B = PH[a], PH[b]
    ca, cb = M[a][:3, :3] @ A['tam'] + M[a][:3, 3], M[b][:3, :3] @ B['tam'] + M[b][:3, 3]
    if np.linalg.norm(ca - cb) > A['r'] + B['r']:
        return None
    T = np.linalg.inv(M[b]) @ M[a]
    Q = A['P'] @ T[:3, :3].T + T[:3, 3]
    ok = np.all((Q > B['lo'] + ng) & (Q < B['hi'] - ng), 1)
    if bo is not None:
        ok &= ~bo
    d = np.zeros(len(Q), 'f4')
    for i in np.flatnonzero(ok):
        p = V(Q[i])
        q, n, _, r = B['cay'].find_nearest(p, 2.5)
        if q is not None and r >= ng and (p - q).dot(n) < 0 and trong(B['cay'], p):
            d[i] = r
    return d


rig.animation_data_create().action = None
for p in rig.pose.bones:
    p.matrix_basis.identity()
    for k, v in p.items():
        if isinstance(v, (int, float)):
            p[k] = type(v)(0)
rig.update_tag()
bpy.context.view_layer.update()
M0 = ma()
NEN, CAP = {}, [(a, b) for a in TEN for b in TEN if a != b and PH[a]['xg'] != PH[b]['xg'] and len(PH[a]['P']) and (not VAT or a.startswith(tuple(VAT)) or b.startswith(tuple(VAT)))]
for a, b in CAP:
    d = sau(a, b, M0)
    if d is not None and (d > 0.01).any():
        NEN[a, b] = d > 0.01
print(f'{len(TEN)} cụm, {len(CAP)} cặp, {time.time() - t0:.1f}s', flush=True)
chi = [c for c in opt('chi', '').split(',') if c]
VT, TILE = {}, float(opt('tile', M_PX))
for act in sorted(bpy.data.actions, key=lambda a: a.name):
    if (chi and act.name[:2] not in chi) or not act.get('khung'):
        continue
    rig.animation_data.action = act
    f0, f1 = map(int, act['khung'])
    kq = {}
    for f in range(f0, f1 + 1, BUOC):
        sc.frame_set(f)
        M = ma()
        for a, b in CAP:
            if np.allclose(np.linalg.inv(M[b]) @ M[a], np.linalg.inv(M0[b]) @ M0[a], atol=1e-4):
                continue
            d = sau(a, b, M, NEN.get((a, b)), NG)
            if d is not None and d.max(initial=0) >= NG:
                x = float(d.max())
                if (a, b) not in kq or x > kq[a, b][0]:
                    kq[a, b] = (x, f, int((d >= NG).sum()))
                    if 'vitri' in args:                     # tâm các đỉnh cắm sâu, theo toạ độ dáng nghỉ của cụm a
                        q = (M0[a][:3, :3] @ PH[a]['P'][d >= x * 0.6].T).T + M0[a][:3, 3]
                        VT[a, b] = tuple((q.mean(0) / TILE).round().astype(int).tolist())
    s = sorted(kq.items(), key=lambda q: -q[1][0])
    print(f'{act.name} [{time.time() - t0:.0f}s]:', '; '.join(f'{a}→{b} {x:.2f} m k{f} ({n} đỉnh{", tại " + str(VT[a, b]) if (a, b) in VT else ""})' for (a, b), (x, f, n) in s[:int(opt('in', 26))]) or 'sạch', flush=True)
