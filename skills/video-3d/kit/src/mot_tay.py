"""Tìm chỗ cầm vật bằng một tay: quét điểm nắm, góc bàn tay quanh cán và hướng khuỷu, giữ những chỗ tay với tới mà không khớp nào vượt giới hạn.
blender -b work/rap.blend -P mot_tay.py -- vung=x0,x1,y0,y1,z0,z1 [doc=0,0,1] [canh=0,-1,0] [tay=R] [n=6]
vung: khoảng dò của điểm nắm (mét, hệ rig: X trái nhân vật +, Y ra sau +, Z lên), chọn vùng mà cán không cắm vào thân; doc, canh: hướng dọc cán và hướng lưỡi.
In: điểm nắm, xoay (độ quanh cán), khuyu, góc các khớp tay, độ dư nhỏ nhất của các khớp (phần của tầm khớp; càng lớn dáng càng tự nhiên). Chép số vào cam(...) trong hanh_dong.py."""
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from dang_mau import *
from cau_hinh import opt
import itertools
import numpy as np
t0 = time.time()
so = lambda t: [float(a) for a in t.split(',')]
if not VAT:
    raise SystemExit('mẫu không khai vật cầm tay (CAM trong xuong.py)')
k, d, v = opt('tay', VAT[1][-1]), Dang(rig), so(opt('vung') or '0,0,0,0,0,0')
if not opt('vung'):                                         # mặc định: khoảng trước và ngoài vai
    q, L = D0.nghi[f'UpperArm.{k}'].translation, (D0.nghi[f'Hand.{k}'].translation - D0.nghi[f'UpperArm.{k}'].translation).length
    v = sorted((q.x - G[k] * 0.15 * L, q.x - G[k] * 0.75 * L)) + [q.y - 0.8 * L, q.y] + [q.z - 1.05 * L, q.z - 0.25 * L]
KH = [f'{n}.{k}' for n in ('UpperArm', 'Forearm', 'ForearmRoll', 'Hand')]


def thu(P, xoay, khuyu):
    d.moi()
    cam(d, k, khung_vat(P, so(opt('doc', '0,0,1')), so(opt('canh', '0,-1,0'))), khuyu, 0, xoay)
    if max(d.du.values()) > 1e-4:
        return -9.0 - max(d.du.values())
    du = 1.0
    for n in KH:
        for t, a in zip('xyz', d.goc(n)):
            g = d.gh.get(n, {}).get(t)
            if g and g[1] - g[0] > 1:
                du = min(du, (a - g[0]) / (g[1] - g[0]), (g[1] - a) / (g[1] - g[0]))
    return du


KQ = []
for x, y, z in itertools.product(*(np.linspace(a, b, 7) for a, b in (v[:2], v[2:4], v[4:]))):
    for xoay in range(-60, 61, 20):
        for ku in ((0, 1, -0.3), (-0.5, 1, -0.5), (-1, 0.5, -0.4), (-0.6, 0.2, -1)):
            ku = (ku[0] * G[k], *ku[1:])
            KQ.append((thu(V((x, y, z)), xoay, ku), (round(x, 2), round(y, 2), round(z, 2)), xoay, ku))
KQ.sort(key=lambda a: -a[0])
print(f'{len(KQ)} chỗ đã thử, {sum(a[0] >= 0 for a in KQ)} chỗ cầm được; {time.time() - t0:.0f}s')
for du, P, xoay, ku in KQ[:int(opt('n', '6'))]:
    thu(V(P), xoay, ku)
    print(f'CẦM nắm ở {P} xoay {xoay} khuỷu {ku} dư {du:.2f} |', '; '.join(f"{n[:-2]} {tuple(round(a) for a in d.goc(n))}" for n in KH))
