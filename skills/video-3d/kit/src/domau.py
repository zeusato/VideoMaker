"""Đo màu theo nhóm chất liệu trên ảnh mẫu và ảnh dựng, để chỉnh vân theo số thay vì theo mắt.
python domau.py anh1.png[:x0,y0,x1,y1] anh2.jpg[:...] ...   in trung vị sRGB của từng nhóm và tỉ lệ sáng so với nhóm đầu.
Nhóm khai ở nhom_mau trong thong-so.json: {"ngà": [sắc từ, sắc tới, độ no từ, tới, độ sáng từ, tới]} với sắc 0..360 (từ > tới thì vòng qua đỏ), độ no 0..1, sáng 0..255."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image


def nhom(a):
    a = a.reshape(-1, 3).astype(float)
    mx, mn = a.max(1), a.min(1)
    l, s = a @ [.2126, .7152, .0722], (mx - mn) / np.maximum(mx, 1)
    d = np.maximum(mx - mn, 1e-6)
    h = np.where(mx == a[:, 0], (a[:, 1] - a[:, 2]) / d % 6, np.where(mx == a[:, 1], (a[:, 2] - a[:, 0]) / d + 2, (a[:, 0] - a[:, 1]) / d + 4)) * 60
    trong = lambda x, p, q: (x >= p) & (x <= q) if p <= q else (x >= p) | (x <= q)
    return {k: trong(h, *q[:2]) & trong(s, *q[2:4]) & trong(l, *q[4:6]) for k, q in NHOM.items()}, a, l


MAC = {'ngà': [12, 52, 0, .34, 135, 255], 'đồng': [20, 45, .42, 1, 70, 190], 'gang': [0, 360, 0, .5, 8, 62], 'lụa': [348, 12, .55, 1, 15, 130], 'hổ phách': [18, 50, .5, 1, 150, 255]}
f = Path(__file__).resolve().parent.parent / 'thong-so.json'
NHOM = (json.loads(f.read_text(encoding='utf8')).get('nhom_mau') if f.exists() else None) or MAC
DAU = next(iter(NHOM))
for t in sys.argv[1:]:
    f, _, c = t.partition(':') if not t[1:3] == ':/' else (lambda q: (t[:2] + q[0], '', q[1] if len(q) > 1 else ''))(t[2:].split(':'))
    im = Image.open(f).convert('RGB')
    if c:
        im = im.crop(tuple(map(int, c.split(','))))
    N, a, l = nhom(np.asarray(im))
    li = np.median(l[N[DAU]]) if N[DAU].any() else 1
    print(f.split('/')[-1], '|', '; '.join(f"{k} {tuple(int(q) for q in np.median(a[m], 0))} [{np.percentile(l[m], 20):.0f}..{np.percentile(l[m], 80):.0f}] {np.median(l[m]) / li:.2f} n{m.sum()}" for k, m in N.items() if m.sum() > 60))
