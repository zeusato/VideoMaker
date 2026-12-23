"""Đo va chạm giáp khi gập từng khớp tới sát giới hạn: blender -b work/rap.blend -P khop.py -- Shin.R:x Thigh.R:xz Head:xy [nguong=1.5] [cum=cụm,cụm] [phan=.35,.7,.95]
Chỉ tính tấm giáp ngoài (vật liệu I, G) của cụm này cắm vào giáp hoặc vảy (I, G, D) của cụm khác xương; trừ phần đã chạm ở dáng gốc.
In số mặt cắt nhau và độ sâu ước lượng (px dựng) theo từng cặp cụm. Không ghi trục thì thử mọi trục có giới hạn."""
import bpy, sys, time
import numpy as np
from math import radians
from mathutils import Quaternion as Q, Vector as V
from mathutils.bvhtree import BVHTree
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from cau_hinh import ARGS, M_PX as M, opt, rig_, co
rig = rig_(bpy)
GH, B = co(rig)['gioi_han'], rig.data.bones
PHAN = [float(a) for a in opt('phan', '.35,.7,.95').split(',')]
bai, names = [], set()
for a in [a for a in ARGS if '=' not in a]:
    n, k_ = (a.split(':') + [''])[:2]
    for k in k_ or [k for k in 'xyz' if GH[n].get(k)]:
        for d in GH[n][k]:
            for p in PHAN if abs(d) > 1 else ():
                g = [0.0, 0.0, 0.0]
                g['xyz'.index(k)] = round(d * p, 1)
                bai.append((f'{n} {k} {d * p:.0f}', {n: tuple(g)}))
    gan = {n, B[n].parent.name} | {c.name for c in B[n].children_recursive[:12]} | {c.name for c in B[n].parent.children}      # khớp, cha, anh em và vài đời con
    names |= {o.name for o in bpy.data.objects if o.type == 'MESH' and o.parent_bone in gan}
names = opt('cum', '').split(',') if opt('cum', '') else sorted(names)
names = [n for n in names if n in bpy.data.objects]
t0 = time.time()
geo = {}
for n in names:
    me = bpy.data.objects[n].data
    key = [m.get('key', '') for m in me.materials]
    co = np.empty(len(me.vertices) * 3, 'f4')
    me.vertices.foreach_get('co', co)
    co = co.reshape(-1, 3)
    mi = np.empty(len(me.polygons), 'i')
    me.polygons.foreach_get('material_index', mi)
    lop = {}
    for ten, ks in (('giap', ('I', 'Ie', 'G', 'Ge')), ('ca', ('I', 'Ie', 'G', 'Ge', 'D', 'De'))):
        ok = np.isin(mi, [i for i, k in enumerate(key) if k in ks])
        lop[ten] = [tuple(p.vertices) for p, q in zip(me.polygons, ok) if q]
    geo[n] = (co, lop)


def dat(d):
    for p in rig.pose.bones:
        p.rotation_quaternion, p.rotation_euler = (1, 0, 0, 0), (0, 0, 0)
    for n, (x, y, z) in d.items():
        p = rig.pose.bones[n]
        if p.rotation_mode == 'QUATERNION':
            p.rotation_quaternion = Q((1, 0, 0), radians(x)) @ Q((0, 0, 1), radians(z)) @ Q((0, 1, 0), radians(y))
        else:
            p.rotation_euler = [radians(a) for a in (x, y, z)]
    rig.update_tag()
    bpy.context.view_layer.update()
    return {n: np.array(bpy.data.objects[n].matrix_world) for n in names}


def cay(n, m, lop):
    co, F = geo[n]
    w = (co @ m[:3, :3].T + m[:3, 3]) / M
    return BVHTree.FromPolygons(w.tolist(), F[lop]), w


xg = {n: bpy.data.objects[n].parent_bone for n in names}
nen = {}


def do(m, goc=None):
    T = {n: (cay(n, m[n], 'giap'), cay(n, m[n], 'ca')) for n in names}
    out = {}
    for a in names:
        for b in names:
            if a == b or xg[a] == xg[b] or not geo[a][1]['giap']:
                continue
            if goc is not None and np.allclose(np.linalg.inv(m[a]) @ m[b], np.linalg.inv(goc[a]) @ goc[b], atol=1e-5):
                continue
            (ta, wa), (tb, wb) = T[a][0], T[b][1]
            h = {i for i, _ in ta.overlap(tb)}
            h -= nen.get((a, b), set())
            if goc is None:
                nen[a, b] = h
                continue
            if h:                                          # sâu: đỉnh của tấm nằm trong khối kia, đo tới mặt gần nhất
                F = geo[a][1]['giap']
                vs = {v for i in h for v in F[i]}
                d = 0.0
                for v in vs:
                    p = V(wa[v])
                    q, n_, _, r = tb.find_nearest(p)
                    if q is not None and (p - q).dot(n_) < 0:
                        d = max(d, r)
                out[a, b] = (len(h), d)
    return out


g0 = dat({})
do(g0)
ng = float(opt('nguong', '1.5'))
for ten, d in bai:
    r = do(dat(d), g0)
    s = sorted(((k, v) for k, v in r.items() if v[1] >= ng), key=lambda q: -q[1][1])
    print(f'{ten:16s}', '; '.join(f'{a}→{b} {n} mặt sâu {x:.1f}' for (a, b), (n, x) in s[:6]) or 'sạch', flush=True)
print(f'{time.time() - t0:.1f}s')
