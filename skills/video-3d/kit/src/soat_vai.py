"""Soát vải sau khi ghi vào xương, đo trên lưới đã biến dạng: blender -b work/dien.blend --python-exit-code 1 -P soat_vai.py -- [chi=03,07] [buoc=3]
Báo mỗi hành động: chỗ đỉnh vải lún sâu nhất vào khối giáp, phần đỉnh lún quá 0,15 m (nhân theo cỡ mẫu), mép vải giãn nhiều nhất so với dáng nghỉ, độ lệch khung đầu và khung cuối, bước nhảy lớn nhất giữa hai khung."""
import bpy, sys, time
from pathlib import Path
import numpy as np
SRC = Path(__file__).resolve().parent
sys.path.insert(0, str(SRC))
import vai_bay
from cau_hinh import CO_
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
opt = lambda k, d: next((a.split('=', 1)[1] for a in args if a.startswith(k + '=')), d)
rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE' and 'vai' in o)
sc = bpy.context.scene
V = vai_bay.VaiRig(bpy, rig)
MA = {t.ten: next(o for o in bpy.data.objects if o.type == 'MESH' and (o.name == t.ten or o.name.endswith(t.ten))) for t in V.tam}
hien = {o.name for o in MA.values()}
for o in bpy.data.objects:                                  # chỉ tính những gì cần
    if o.type == 'MESH' and o.name not in hien:
        o.hide_viewport = True
C, E, L0 = {}, {}, {}
for k, o in MA.items():
    me = o.data
    a = np.empty(len(me.vertices) * 3, 'f4')
    me.vertices.foreach_get('co', a)
    e = np.empty(len(me.edges) * 2, 'i4')
    me.edges.foreach_get('vertices', e)
    C[k], E[k] = a.reshape(-1, 3).astype('f8'), e.reshape(-1, 2)
    L0[k] = np.linalg.norm(C[k][E[k][:, 0]] - C[k][E[k][:, 1]], axis=1)


def lay():
    dg = bpy.context.evaluated_depsgraph_get()
    rg = rig.evaluated_get(dg)
    P = {}
    for k, o in MA.items():
        me = o.evaluated_get(dg).data
        a = np.empty(len(me.vertices) * 3, 'f4')
        me.vertices.foreach_get('co', a)
        P[k] = a.reshape(-1, 3).astype('f8')
    return P, {n: np.array(rg.pose.bones[n].matrix) for n in V.tru}


chi, buoc = opt('chi', ''), int(opt('buoc', '3'))
for act in sorted(bpy.data.actions, key=lambda a: a.name):
    if not act.name[:2].isdigit() or (chi and act.name[:2] not in chi.split(',')):
        continue
    t0 = time.time()
    rig.animation_data.action = act
    a, b = map(int, act.frame_range)
    sau, gian, nhay, dau, truoc = {}, {}, (0, 0, ''), None, None
    nang = 0
    for f in sorted(set(range(a, b + 1, buoc)) | {b}):
        sc.frame_set(f)
        P, M = lay()
        root = np.array(rig.pose.bones['Root'].matrix.translation)
        if dau is None:
            dau = {k: v - root for k, v in P.items()}
        for k, p in P.items():
            s, ai = np.full(len(p), -9.0), np.full(len(p), '', object)
            for n, tr in V.tru.items():
                m = M[n]
                c = -tr.tra((p - m[:3, 3]) @ m[:3, :3])[0]
                q = c > s
                s[q], ai[q] = c[q], n
            i = int(s.argmax())
            if s[i] > sau.get(k, (-9,))[0]:
                sau[k] = (round(float(s[i]), 2), f, ai[i], round(float((s > .15 * CO_).mean() * 100), 1))
            g = np.linalg.norm(p[E[k][:, 0]] - p[E[k][:, 1]], axis=1) / np.maximum(L0[k], .05 * CO_)
            j = int(g.argmax())
            if g[j] > gian.get(k, (0,))[0]:
                gian[k] = (round(float(g[j]), 2), f, round(float(np.percentile(g, 99)), 2))
            if truoc and f - truoc[1] == 1:
                h = np.linalg.norm(p - truoc[0][k], axis=1).max()
                if h > nhay[0]:
                    nhay = (round(float(h), 2), f, k)
        truoc = (P, f)
    noi = {k: round(float(np.abs((P[k] - root) - dau[k]).max()), 3) for k in P}
    print(f'{act.name}: lún (m, khung, khối, % đỉnh quá 0,15) {sau}; giãn (lần, khung, p99) {gian}; đầu–cuối lệch m {noi}; nhảy {nhay}; {time.time() - t0:.0f}s', flush=True)
