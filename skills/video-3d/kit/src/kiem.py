"""Kiểm GLB đã xuất: blender -b --factory-startup --python-exit-code 1 -P kiem.py -- <tệp>-web [luoi=0]
1. Hành động: tính động học thuận từ JSON của GLB rồi so từng xương với mẫu lấy trên rig thật (work/mau-khop.json).
2. Lưới: mở lại bằng Blender, so diện tích và pháp tuyến từng cặp lưới và vật liệu với lúc trước khi nén (work/do-<tên>.json)."""
import bpy, json, re, sys
from pathlib import Path
import numpy as np
S = Path(__file__).resolve().parent
sys.path.insert(0, str(S))
from do_luoi import measure
from glb import Glb
from cau_hinh import TEP, CO_
R, a = S.parent, sys.argv[sys.argv.index('--') + 1:]
ten = a[0]
g = Glb(R / f'{ten}.glb')
nut, N = g.nut(), g.j['nodes']
cha = {c: i for i, n in enumerate(N) for c in n.get('children', [])}
loi = []


def tq(t, q):
    x, y, z, w = q
    m = np.eye(4)
    m[:3, :3] = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
    m[:3, 3] = t
    return m


def lay(t, v, x, goc):
    i = int(np.clip(np.searchsorted(t, x) - 1, 0, len(t) - 2)) if len(t) > 1 else 0
    if len(t) == 1:
        return v[0]
    u = np.clip((x - t[i]) / (t[i + 1] - t[i]), 0, 1)
    p, q = v[i].astype('f8'), v[i + 1].astype('f8')
    if not goc:
        return p + (q - p) * u
    c = p @ q
    if c < 0:
        q, c = -q, -c
    w = np.arccos(min(1.0, c))
    r = p + (q - p) * u if w < 1e-6 else (np.sin((1 - u) * w) * p + np.sin(u * w) * q) / np.sin(w)
    return r / np.linalg.norm(r)


mau = json.loads((R / 'work' / 'mau-khop.json').read_text(encoding='utf8'))
XU, HD = mau['xuong'], {h['name']: h for h in g.j['animations']}
D = {}
for h in HD.values():
    D[h['name']] = {(c['target']['node'], c['target']['path']): (g.doc(h['samplers'][c['sampler']]['input'])[:, 0], g.doc(h['samplers'][c['sampler']]['output'])) for c in h['channels']}
C = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1]], 'f8')
xau = (0, '', 0, 0)
for m in mau['mau']:
    f0 = 1
    x, K, W = (m['f'] - f0) / 30, D[m['act']], {}
    for n in XU:
        i = nut[n]
        t = lay(*K[i, 'translation'], x, False) if (i, 'translation') in K else np.array(N[i].get('translation', (0, 0, 0)))
        q = lay(*K[i, 'rotation'], x, True) if (i, 'rotation') in K else np.array(N[i].get('rotation', (0, 0, 0, 1)))
        L, c = tq(t, q), cha.get(i)
        W[i] = W[c] @ L if c in W else L
    for n, e in zip(XU, m['M']):
        d = np.linalg.norm((C.T @ W[nut[n]])[:3, 3] - np.array(e)[:, 3])
        if d > xau[0]:
            xau = (d, n, m['act'], m['f'])
print(f"KIEM {ten}: {len(HD)} hành động, {len(mau['mau'])} tư thế mẫu, xương lệch xa nhất {xau[0] * 1000:.1f} mm ({xau[1]}, {xau[2]} khung {xau[3]})")
if xau[0] > 0.05 * CO_:
    loi.append('hành động lệch')
if 'luoi=0' not in a:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(R / f'{ten}.glb'))
    src, got = json.loads((R / 'work' / f'do-{ten}.json').read_text(encoding='utf8')), {}
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.data.materials and o.name.startswith(TEP):
            measure(o, got)
    got = {re.sub(r'\.\d{3} \|', ' |', k): v for k, v in got.items()}      # xương cùng tên thì Blender thêm đuôi .001 cho lưới
    bad = []
    for k in sorted(set(src) | set(got)):
        (p, q), (r, s) = src.get(k, (0, 0)), got.get(k, (0, 0))
        if abs(p - r) > max(0.05 * CO_ ** 2, 0.004 * p) or (p > 0.5 * CO_ ** 2 and abs(q - s) > 1.0):
            bad.append((k, f'diện tích {p:.2f} -> {r:.2f} m2, pháp tuyến lệch mặt {q:.1f} -> {s:.1f} độ'))
    print(f'KIEM {ten}: {len(src)} cặp lưới và vật liệu, tổng {sum(v[0] for v in src.values()):.0f} -> {sum(v[0] for v in got.values()):.0f} m2, sai {len(bad)}; Blender nhận {len(bpy.data.actions)} hành động, ảnh {len(bpy.data.images)}')
    for b in bad[:12]:
        print('KIEM   sai', *b)
    if bad:
        loi.append('lưới lệch')
if loi:
    raise SystemExit(1)
