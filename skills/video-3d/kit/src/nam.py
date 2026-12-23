"""Tìm góc ngón để bàn tay ôm sát cán của vật cầm (khai ở CAM trong xuong.py): khép lần lượt từng đốt tới khi chạm, ngón cái dò nhiều hướng rồi khép.
blender -b work/rap.blend -P nam.py            -> work/nam.json: góc từng đốt (độ) cho 'cam' (ôm cán) và 'doi' (ngón cái chạm từng đầu ngón)"""
import bpy, sys, json, math, time
import numpy as np
from pathlib import Path
from mathutils import Matrix, Vector as V, Quaternion as Q
from mathutils.bvhtree import BVHTree
SRC = Path(__file__).resolve().parent
sys.path.insert(0, str(SRC))
from tu_the import Dang
from cau_hinh import vat, CO_
t0 = time.time()
rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
d = Dang(rig)
S = 'R'
NG = ['Index', 'Middle', 'Ring', 'Little', 'Thumb']
np4 = lambda m: np.array(m, 'f8')


def diem(ob, xuong):
    """Đỉnh cụm trong hệ xương."""
    me = ob.data
    c = np.empty(len(me.vertices) * 3, 'f4')
    me.vertices.foreach_get('co', c)
    A = np4(d.nghi[xuong].inverted() @ rig.matrix_world.inverted() @ ob.matrix_world)
    return c.reshape(-1, 3) @ A[:3, :3].T + A[:3, 3]


bpy.context.view_layer.update()
DOT = {f'{n}{i}': diem(next(o for o in bpy.data.objects if o.get('bone') == f'{n}{i}.{S}' and o.type == 'MESH'), f'{n}{i}.{S}') for n in NG for i in (1, 2, 3)}
VAT, CHO, _ = vat(rig)                                     # vật cầm và xương chỗ nắm
gl = next(o for o in bpy.data.objects if o.type == 'MESH' and o.get('bone') == VAT)
gv = diem(gl, VAT)
cay = BVHTree.FromPolygons([tuple(p) for p in gv], [tuple(p.vertices) for p in gl.data.polygons])
D_TAY = 3.2 * CO_                                         # nửa đoạn cán xét quanh chỗ nắm (mét)
ys, NA = np.linspace(-D_TAY, D_TAY, 129), 48
R = np.zeros((len(ys), NA))
for i, y in enumerate(ys):
    for j in range(NA):
        a = 2 * math.pi * j / NA
        u = V((math.cos(a), 0, math.sin(a)))
        h = cay.ray_cast(u * 4 * CO_ + V((0, y, 0)), -u, 4 * CO_)
        R[i, j] = 4 * CO_ - h[3] if h[0] is not None else 0
print('bán kính cán quanh tay nắm', round(R.min(), 3), round(R.max(), 3), 'm')
C = np4(d.nghi[f'{CHO[:-2]}.{S}'].inverted() @ d.nghi[f'Hand.{S}'])           # hệ bàn tay sang hệ cán


def ho(P):
    """Khoảng hở nhỏ nhất của các điểm (hệ bàn tay) tới mặt cán."""
    q = P @ C[:3, :3].T + C[:3, 3]
    r = np.hypot(q[:, 0], q[:, 2])
    i = np.clip(np.round((q[:, 1] + D_TAY) / (ys[1] - ys[0])).astype(int), 0, len(ys) - 1)
    j = np.round(np.arctan2(q[:, 2], q[:, 0]) / (2 * math.pi) * NA).astype(int) % NA
    return (r - R[i, j]), q


def xich(n, g):
    """Ma trận ba đốt trong hệ bàn tay với góc g = [(x, y, z), x2, x3]."""
    M, ra = Matrix(), []
    for i in (1, 2, 3):
        x, y, z = g[0] if i == 1 else (g[i - 1], 0, 0)
        q = Q((1, 0, 0), math.radians(x)) @ Q((0, 0, 1), math.radians(z)) @ Q((0, 1, 0), math.radians(y))
        M = M @ d.rel[f'{n}{i}.{S}'] @ q.to_matrix().to_4x4()
        ra.append(np4(M))
    return ra


def dat(n, i, M):
    return DOT[f'{n}{i}'] @ M[:3, :3].T + M[:3, 3]


HO = 0.02 * CO_


def khep(n, y=0.0, z=0.0, x1=None, buoc=2.0):
    """Khép từng đốt tới khi cách cán HO mét."""
    gh = [d.gh[f'{n}{i}.{S}']['x'] for i in (1, 2, 3)]
    g = [[gh[0][0] if x1 is None else x1, y, z], 0.0, 0.0]
    for i in ((0, 1, 2) if x1 is None else (1, 2)):
        lo, hi = max(gh[i][0], -18 if i == 0 else 0), gh[i][1]
        a = lo
        while a < hi:
            b = min(hi, a + buoc)
            if i == 0:
                g[0][0] = b
            else:
                g[i] = b
            M = xich(n, g)
            if min(ho(dat(n, k + 1, M[k]))[0].min() for k in range(i, 3 if i == 0 else i + 1)) < HO:
                if i == 0 and min(ho(dat(n, 1, M[0]))[0].min(), 9) >= HO:       # đốt ngoài chạm trước: gập nó lại dần sẽ mở chỗ cho đốt trong
                    a = b
                    continue
                break
            a = b
        if i == 0:
            g[0][0] = a
        else:
            g[i] = a
    M = xich(n, g)
    kq = [ho(dat(n, k + 1, M[k])) for k in range(3)]
    return g, [float(k[0].min()) for k in kq], M, kq


KQ = {'cam': {}, 'doi': {}}
_ban = diem(next(o for o in bpy.data.objects if o.get('bone') == f'Hand.{S}' and o.type == 'MESH' and o.name.startswith('Hand')), f'Hand.{S}')
_h, _q = ho(_ban)
print('lòng bàn tay cách mặt cán', round(float(_h[np.abs(_q[:, 1]) < 1.1 * CO_].min()), 3), 'm (âm là lún, cần dời CAN trong xuong.py)')
for n in NG[:4]:
    g, h, M, _ = khep(n, buoc=1.0)
    KQ['cam'][n] = [[round(a, 1) for a in g[0]], round(g[1], 1), round(g[2], 1)]
    print(n, KQ['cam'][n], 'hở từng đốt', [round(a, 3) for a in h])
# ngón cái: đi vòng phía đối diện, chạm cán, không đụng ngón khác
VF = {k: [tuple(p.vertices) for p in next(o for o in bpy.data.objects if o.get('bone') == f'{k}.{S}' and o.type == 'MESH').data.polygons] for k in DOT}
cay_ngon = [BVHTree.FromPolygons([tuple(p) for p in dat(n, i, xich(n, KQ['cam'][n])[i - 1])], VF[f'{n}{i}']) for n in NG[:4] for i in (1, 2, 3)]
hb = next(o for o in bpy.data.objects if o.get('bone') == f'Hand.{S}' and o.type == 'MESH' and o.name.startswith('Hand'))
g0 = d.gh[f'Thumb1.{S}']
PHIA = float(np.sign(np.mean([ho(dat(n, 2, xich(n, KQ['cam'][n])[1]))[1][:, 2].mean() for n in NG[:4]])))
# tìm cả năm góc cùng lúc: hai đốt ngoài sát cán, không đốt nào lún, ngón vòng phía đối diện bốn ngón (dấu Z trong hệ cán)
lo5 = np.array([g0['x'][0], g0['y'][0], g0['z'][0], 0, 0], 'f8')
hi5 = np.array([g0['x'][1], g0['y'][1], g0['z'][1], d.gh[f'Thumb2.{S}']['x'][1], d.gh[f'Thumb3.{S}']['x'][1]], 'f8')
rng = np.random.default_rng(7)
THUA = {k: v[::3] for k, v in DOT.items()}


def diem_cai(p, day=False):
    M = xich('Thumb', [p[:3], p[3], p[4]])
    kq = [ho((DOT if day else THUA)[f'Thumb{i}'] @ M[i - 1][:3, :3].T + M[i - 1][:3, 3]) for i in (1, 2, 3)]
    kq_, kq = kq, [(a / CO_, b / CO_) for a, b in kq]                       # điểm số tính như thể mẫu cao 49 m
    h = [float(k[0].min()) for k in kq]
    z2, z3 = (float(kq[i][1][:, 2].mean()) * PHIA for i in (1, 2))
    x3 = float(kq[2][1][:, 0].mean())
    lun = sum(max(0, HO / CO_ - a) for a in h)
    # đốt cuối càng vòng sang mặt xa lòng bàn tay (X lớn) càng ôm chắc
    return 20 * lun + max(0, h[1] - 0.05) + 1.5 * max(0, h[2] - 0.03) + 0.8 * max(0, z2 + 0.45) + 0.5 * max(0, z3 + 0.10) - 0.15 * min(0.6, x3) + 0.35 * max(0, float(kq[2][1][:, 1].mean()) - 0.75) + 0.02 * float(np.abs((p - (lo5 + hi5) / 2) / (hi5 - lo5)).sum()), M, [a * CO_ for a in h], kq_


ung = []
for _ in range(22):
    P = lo5 + (hi5 - lo5) * rng.random((160, 5))
    F = [diem_cai(p)[0] for p in P]
    p, v, st = P[int(np.argmin(F))].copy(), min(F), 0.22
    for _ in range(420):
        q = np.clip(p + (hi5 - lo5) * st * rng.standard_normal(5), lo5, hi5)
        w = diem_cai(q)[0]
        if w < v:
            p, v = q, w
        else:
            st = max(0.004, st * 0.985)
    ung.append((v, p))
ung.sort(key=lambda a: a[0])
cay_ban = BVHTree.FromPolygons([tuple(q) for q in _ban], [tuple(q.vertices) for q in hb.data.polygons])
tot = None
for v, p in ung:
    v, M, h, kq = diem_cai(p, True)
    cham = [sum(len(BVHTree.FromPolygons([tuple(q) for q in dat('Thumb', i, M[i - 1])], VF[f'Thumb{i}']).overlap(c)) for c in cay_ngon) for i in (2, 3)]
    ban = len(BVHTree.FromPolygons([tuple(q) for q in dat('Thumb', 3, M[2])], VF['Thumb3']).overlap(cay_ban))
    if tot is None or (sum(cham) + ban, v) < tot[0]:
        tot = ((sum(cham) + ban, v), p, h, kq)
print('ngón cái', [round(float(a), 1) for a in tot[1]], 'hở', [round(a, 3) for a in tot[2]], 'mặt đụng ngón khác và gan tay', tot[0][0], 'phía', [round(float(k[1][:, 2].mean()) * PHIA, 3) for k in tot[3]], 'xa', [round(float(k[1][:, 0].mean()), 2) for k in tot[3]])
KQ['cam']['Thumb'] = [[round(float(a), 1) for a in tot[1][:3]], round(float(tot[1][3]), 1), round(float(tot[1][4]), 1)]
# đối ngón: đầu ngón cái chạm đầu từng ngón
dau_ = {n: DOT[f'{n}3'][np.argmax(DOT[f'{n}3'][:, 1])] for n in NG}
rng = np.random.default_rng(3)


def dau_ngon(n, g):
    M = xich(n, g)[2]
    return M[:3, :3] @ dau_[n] + M[:3, 3]


for n in NG[:4]:
    lo = np.array([d.gh[f'Thumb1.{S}'][k][0] for k in 'xyz'] + [0, 0] + [d.gh[f'{n}1.{S}']['x'][0], d.gh[f'{n}1.{S}']['z'][0], 0, 0])
    hi = np.array([d.gh[f'Thumb1.{S}'][k][1] for k in 'xyz'] + [d.gh[f'Thumb{i}.{S}']['x'][1] for i in (2, 3)] + [d.gh[f'{n}1.{S}']['x'][1], d.gh[f'{n}1.{S}']['z'][1]] + [d.gh[f'{n}{i}.{S}']['x'][1] for i in (2, 3)])
    f = lambda p: np.linalg.norm(dau_ngon('Thumb', [p[:3], p[3], p[4]]) - dau_ngon(n, [[p[5], 0, p[6]], p[7], p[8]])) / CO_ + 0.02 * np.abs((p - (lo + hi) / 2) / (hi - lo)).sum()
    P = lo + (hi - lo) * rng.random((400, 9))
    F = np.array([f(p) for p in P])
    p, v, st = P[F.argmin()].copy(), F.min(), 0.25
    for _ in range(1600):
        q = np.clip(p + (hi - lo) * st * rng.standard_normal(9), lo, hi)
        w = f(q)
        if w < v:
            p, v = q, w
        else:
            st = max(0.004, st * 0.995)
    kc = np.linalg.norm(dau_ngon('Thumb', [p[:3], p[3], p[4]]) - dau_ngon(n, [[p[5], 0, p[6]], p[7], p[8]]))
    KQ['doi'][n] = dict(cai=[[round(float(a), 1) for a in p[:3]], round(float(p[3]), 1), round(float(p[4]), 1)], ngon=[[round(float(p[5]), 1), 0, round(float(p[6]), 1)], round(float(p[7]), 1), round(float(p[8]), 1)], cach=round(float(kc), 3))
    print('đối ngón', n, 'hai đầu ngón cách', round(float(kc), 3), 'm')
(SRC.parent / 'work' / 'nam.json').write_text(json.dumps(KQ, ensure_ascii=False, indent=1), encoding='utf8')
print(f'xong {time.time() - t0:.1f}s')
