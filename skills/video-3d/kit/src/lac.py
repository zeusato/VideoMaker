"""Tìm vỏ lạc: mảnh lưới nằm quá xa cụm của nó, thường do đưa nhầm hệ toạ độ. blender -b work/rap.blend --python-exit-code 1 -P lac.py -- [xa=8]
In LAC <cụm> <vỏ> khi có, thoát mã 1; sạch thì in LAC 0."""
import bpy, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from cau_hinh import CO_
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
XA = float(next((a[3:] for a in args if a.startswith('xa=')), 8.0 * CO_))
dem = 0
for o in bpy.data.objects:
    if o.type != 'MESH' or not len(o.data.vertices):
        continue
    me, n = o.data, len(o.data.vertices)
    co, e = np.empty(n * 3), np.empty(len(me.edges) * 2, int)
    me.vertices.foreach_get('co', co), me.edges.foreach_get('vertices', e)
    co, e, p = co.reshape(-1, 3), e.reshape(-1, 2), np.arange(n)
    while True:                                            # gom đỉnh theo mảnh liền
        q = p.copy()
        np.minimum.at(q, e[:, 0], p[e[:, 1]]), np.minimum.at(q, e[:, 1], p[e[:, 0]])
        q = q[q]
        if (q == p).all():
            break
        p = q
    u, inv = np.unique(p, return_inverse=True)
    cnt = np.bincount(inv)
    c = np.stack([np.bincount(inv, co[:, k]) / cnt for k in range(3)], 1)
    cw = (np.c_[c, np.ones(len(c))] @ np.array(o.matrix_world).T)[:, :3]
    d = np.linalg.norm(cw - np.median(cw, 0), axis=1)
    for i in np.where(d > max(XA, np.percentile(d, 90) * 2.2))[0]:
        dem += 1
        print('LAC', o.name, 'vỏ', i, cnt[i], 'đỉnh, tâm', cw[i].round(1), 'cách', round(d[i], 1))
print('LAC', dem) if not dem else sys.exit(1)
