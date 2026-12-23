"""So bóng khối bản dựng với ảnh ba góc: python bong.py [file=work/rap.blend] [hide=...] [k=2] [ra=bongkhoi.jpg]
Xanh lục: trùng. Xanh dương: chỉ ảnh mẫu có. Đỏ: chỉ bản dựng có. In IoU và độ lệch viền theo từng hướng nhìn (px ảnh mẫu)."""
import subprocess
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
from cau_hinh import CFG, SRC, GOC as ROOT, BLENDER as B, opt
FULL = {k: tuple(v) for k, v in CFG['khung_anh'].items()}
SAN = CFG['khung_nhin']['san']
AN = opt('hide', ','.join(CFG.get('ngoai_bong', [])))      # cụm rời, vải: không tính vào bóng khối thân
DANG = opt('dang', '')


def nen_noi(m, lo=40):
    """Vùng nền = phần rỗng nối tới mép ảnh, cộng các khoảng rỗng kín đủ lớn (giữa hai chân, nách); lỗ nhỏ coi là thân."""
    H, W = m.shape
    nh, k = np.zeros(m.shape, 'i4'), 0
    giu = np.zeros(m.shape, bool)
    for i0, j0 in zip(*np.nonzero(~m)):
        if nh[i0, j0]:
            continue
        k += 1
        nh[i0, j0], dq, ds, bien = k, deque([(i0, j0)]), [(i0, j0)], False
        while dq:
            i, j = dq.popleft()
            for p, q in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if 0 <= p < H and 0 <= q < W:
                    if not m[p, q] and not nh[p, q]:
                        nh[p, q] = k
                        dq.append((p, q)), ds.append((p, q))
                else:
                    bien = True
        if bien or len(ds) > lo * lo:
            ii, jj = zip(*ds)
            giu[list(ii), list(jj)] = True
    return giu


def mot(v):
    x0, y0, x1, y1 = FULL[v]
    a = [B, '-b', '--factory-startup', '-P', str(SRC / 'xem.py'), '--', 'file=' + opt('file', 'work/rap.blend'), f'out=bk{v}', 'hide=' + AN, v, 'k=1'] + (['dang=' + DANG] if DANG else [])
    subprocess.run(a, capture_output=True, timeout=110)
    r = np.asarray(Image.open(ROOT / CFG['anh_goc']).convert('RGB')).astype(float)[y0:y1, x0:x1]
    t = np.linspace(0, 1, r.shape[1])[None, :, None]
    d = np.abs(r - (r[:, :6].mean(1)[:, None] * (1 - t) + r[:, -6:].mean(1)[:, None] * t)).max(2)
    m = np.asarray(Image.fromarray(((d > 16) * 255).astype('u1')).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3))) > 128
    m[SAN - 6 - y0:] = False                                # bỏ bóng đổ trên sàn
    g = np.asarray(Image.open(ROOT / 'review' / f'bk{v}-{v}.png').convert('RGBA'))[:, :, 3] > 128
    g = g.copy()
    g[SAN - 6 - y0:] = False
    a, b = ~nen_noi(m), ~nen_noi(g)
    iou = (a & b).sum() / (a | b).sum()
    # lệch viền trái, phải theo hàng
    lech = []
    for y in range(0, a.shape[0]):
        p, q = np.nonzero(a[y])[0], np.nonzero(b[y])[0]
        if len(p) > 4 and len(q) > 4:
            lech.append((y + y0, q[0] - p[0], q[-1] - p[-1]))
    lech = np.array(lech)
    o = r * 0.55
    o[a & b] = o[a & b] * 0.5 + np.array([70, 150, 70]) * 0.5 + 20
    o[a & ~b], o[b & ~a] = (60, 120, 255), (255, 70, 60)
    return v, iou, lech, Image.fromarray(np.clip(o, 0, 255).astype('u1'))


with ThreadPoolExecutor(3) as ex:
    kq = list(ex.map(mot, FULL))
for v, iou, l, _ in kq:
    tb = [f'{y}: {l[(l[:, 0] >= y) & (l[:, 0] < y + 100), 1].mean():+.0f}/{l[(l[:, 0] >= y) & (l[:, 0] < y + 100), 2].mean():+.0f}' for y in range(0, SAN, 100) if ((l[:, 0] >= y) & (l[:, 0] < y + 100)).any()]
    print(f'{v} IoU {iou:.3f}; lệch viền trái/phải theo hàng (px): ' + ', '.join(tb))
W = sum(k[3].width for k in kq) + 16
o, x = Image.new('RGB', (W, max(k[3].height for k in kq))), 0
for k in kq:
    o.paste(k[3], (x, 0))
    x += k[3].width + 8
o.save(ROOT / 'review' / opt('ra', 'bongkhoi.jpg'), quality=90)
