"""Tìm tỉ lệ theo khớp và độ trượt cho một tấm che nằm giữa hai cụm, để ít cắm nhất ở mọi góc gập.
blender -b work/rap.blend -P tim_theo.py -- tam=AnkleGuard.R tren=Shin.R duoi=Foot.R [goc=-30,-15,10,20,30] [gocz=-15,15] [kep=22:-14] [ti=0.5,0.8] [tiz=0.5] [truoty=0,0.5] [truotz=0,0.5]
Tấm quay quanh gốc xương của nó: góc = k × góc khớp; trượt dọc trục Y, Z của xương tấm (mét ở 30 độ, tỉ lệ với góc). In các cấu hình tốt nhất kèm độ cắm từng phía."""
import sys, itertools, math, time
from pathlib import Path
SRC = Path(__file__).resolve().parent
ARG = sys.argv[sys.argv.index('--') + 1:]
sys.argv = sys.argv[:sys.argv.index('--') + 1] + ['chi=@', 'nguong=0.05', 'vat=@']
sys.path.insert(0, str(SRC))
import numpy as np
import bpy
from mathutils import Matrix, Quaternion as Q
from va_cham import PH, sau, ma, rig
opt = lambda k, d: next((a.split('=', 1)[1] for a in ARG if a.startswith(k + '=')), d)
so = lambda k, d: [float(x) for x in opt(k, d).split(',') if x]
TAM, TREN, DUOI = opt('tam', ''), opt('tren', '').split(','), opt('duoi', '').split(',')
M0 = ma()
bt, bd = rig.data.bones[PH[TAM]['xg']], rig.data.bones[PH[DUOI[0]]['xg']]
Bt, Bd = np.array(bt.matrix_local), np.array(bd.matrix_local)
qx = lambda a, i: np.array((Matrix.Rotation(math.radians(a), 4, 'XYZ'[i])))
quanh = lambda B, R: B @ R @ np.linalg.inv(B)
NEN = {(a, b): sau(a, b, M0) for a, b in [(TAM, q) for q in TREN + DUOI] + [(q, TAM) for q in TREN + DUOI]}
NEN = {k: v > 0.01 if v is not None else None for k, v in NEN.items()}
BAI = [(a, 0.0) for a in so('goc', '-30,-15,10,20,30')] + [(0.0, a) for a in so('gocz', '')] + [tuple(float(x) for x in q.split(':')) for q in opt('kep', '').split(',') if q]
t0 = time.time()


def cham(k, kz, ty, tz):
    te, tt = [], []
    for a, z in BAI:
        M = dict(M0)
        Rd = quanh(Bd, qx(a, 0) @ qx(z, 2))
        for q in DUOI:
            M[q] = Rd @ M0[q]
        e = abs(a) / 30
        T = np.eye(4)
        T[:3, 3] = (0, ty * e * (a > 0), tz * e * (a > 0))
        M[TAM] = quanh(Bt, T @ qx(k * a, 0) @ qx(kz * z, 2)) @ M0[TAM]
        f = lambda c: max([float(d.max(initial=0)) for q in c for a_, b_ in ((TAM, q), (q, TAM)) for d in [sau(a_, b_, M, NEN[a_, b_], 0.05)] if d is not None] + [0.0])
        te.append(f(TREN)), tt.append(f(DUOI))
    return te, tt


ra = []
for k in so('ti', '0.2,0.35,0.5,0.65,0.8'):
    for kz, ty, tz in itertools.product(so('tiz', str(k)), so('truoty', '0'), so('truotz', '0')):
        te, tt = cham(k, kz, ty, tz)
        ra.append((max(te + tt), sum(te + tt), k, kz, ty, tz, [round(x, 2) for x in te], [round(x, 2) for x in tt]))
ra.sort(key=lambda r: (round(r[0], 2), r[1]))
print('góc', BAI)
for r in ra[:8]:
    print(f'sâu nhất {r[0]:.2f} tổng {r[1]:.2f} | tỉ lệ X {r[2]} Z {r[3]} trượt Y {r[4]} Z {r[5]} | với phía trên {r[6]} phía dưới {r[7]}')
print(f'{len(ra)} cấu hình, {time.time() - t0:.0f}s')
