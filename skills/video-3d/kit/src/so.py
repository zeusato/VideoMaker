"""Đặt ảnh mẫu, bản dựng và chồng viền cạnh nhau theo từng vùng cắt.
python so.py ra.jpg F,x0,y0,x1,y1,k:render.png [S,...:render2.png ...]
F@ten lấy ảnh mẫu từ mục anh_phu trong thong-so.json: x = [cột gốc trên ảnh phụ, cột tương ứng trên ảnh chính, tỉ lệ], y tương tự."""
import sys, json
import numpy as np
from pathlib import Path
from PIL import Image, ImageFilter, ImageDraw
ROOT = Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / 'thong-so.json').read_text(encoding='utf8'))
ref = Image.open(ROOT / CFG['anh_goc']).convert('RGB')
rows = []
for a in sys.argv[2:]:
    q, f = a.split(':', 1)
    v, x0, y0, x1, y1, k = q.split(',')
    x0, y0, x1, y1, k = int(x0), int(y0), int(x1), int(y1), float(k)
    w, h = int((x1 - x0) * k), int((y1 - y0) * k)
    if '@' in v:
        c = CFG['anh_phu'][v.split('@')[1]]
        (ax, bx, sx), (ay, by, sy) = c['x'], c['y']
        im = Image.open(ROOT / c['tep']).convert('RGB')
        r = im.transform((w, h), Image.AFFINE, (1 / (k * sx), 0, ax + (x0 - bx) / sx, 0, 1 / (k * sy), ay + (y0 - by) / sy), Image.BICUBIC)
    else:
        r = ref.crop((x0, y0, x1, y1)).resize((w, h), Image.LANCZOS)
    m = Image.open(ROOT / 'review' / f).convert('RGBA').resize((w, h), Image.LANCZOS)
    bg = Image.new('RGBA', m.size, (76, 74, 90, 255))
    bg.alpha_composite(m)
    m3 = bg.convert('RGB')
    e = np.asarray(m3.convert('L').filter(ImageFilter.FIND_EDGES)).astype(float)
    al = np.asarray(m)[:, :, 3] > 128
    ed = np.zeros_like(al)
    ed[1:, :] |= al[1:, :] != al[:-1, :]
    ed[:, 1:] |= al[:, 1:] != al[:, :-1]
    ov = np.asarray(r).astype(float)
    t = np.clip((e - 26) / 60, 0, 1)[..., None] * 0.75
    ov = ov * (1 - t) + np.array([40, 230, 255]) * t
    ov[ed] = (255, 40, 40)
    rows.append((r, m3, Image.fromarray(ov.astype('u1'))))
W = max(sum(i.size[0] for i in r) + 8 for r in rows)
H = sum(r[0].size[1] + 4 for r in rows)
out = Image.new('RGB', (W, H), (20, 20, 24))
y = 0
for r in rows:
    x = 0
    for i in r:
        out.paste(i, (x, y))
        x += i.size[0] + 4
    y += r[0].size[1] + 4
out.save(ROOT / 'review' / sys.argv[1], quality=90)
print(out.size)
