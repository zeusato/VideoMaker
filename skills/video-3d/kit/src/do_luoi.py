"""Số đo lưới theo cụm và vật liệu: diện tích, và độ lệch trung bình giữa pháp tuyến góc với pháp tuyến mặt (độ)."""
import numpy as np


def measure(o, out, cn=None):
    me = o.data
    L, P = len(me.loops), len(me.polygons)
    if not P:
        return
    g = lambda c, k, n, t='f4': (lambda a: (c.foreach_get(k, a), a)[1])(np.empty(n, t))
    cn = (g(me.corner_normals, 'vector', L * 3) if cn is None else cn).reshape(-1, 3)
    fn = g(me.polygons, 'normal', P * 3).reshape(-1, 3)
    ar, tot, mi = g(me.polygons, 'area', P).astype('f8'), g(me.polygons, 'loop_total', P, 'i4'), g(me.polygons, 'material_index', P, 'i4')
    st = g(me.polygons, 'loop_start', P, 'i4')
    f = np.empty(L, 'i4')
    f[np.concatenate([np.arange(a, a + b) for a, b in zip(st, tot)])] = np.repeat(np.arange(P), tot)
    ang = np.degrees(np.arccos(np.clip((cn * fn[f]).sum(1), -1, 1)))
    ang = np.bincount(f, ang, P) / tot
    for i in np.unique(mi):
        k, w = f'{o.name} | {me.materials[i].name}', mi == i
        out[k] = [float(ar[w].sum()), float((ar[w] * ang[w]).sum() / max(1e-12, ar[w].sum()))]
