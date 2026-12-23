"""Phóng một vùng ảnh mẫu và kẻ lưới toạ độ để đo đỉnh.
python luoi_anh.py ra.jpg F[@ten]|S|B,x0,y0,x1,y1,k[,buoc] ...    x, y theo px ảnh ba góc; nhiều vùng thì ghép ngang."""
import sys, json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / 'thong-so.json').read_text(encoding='utf8'))
ref = Image.open(ROOT / CFG['anh_goc']).convert('RGB')
F = ImageFont.truetype('arial.ttf', 15)
ra = []
for q in sys.argv[2:]:
    p = q.split(',')
    v, (x0, y0, x1, y1, k), b = p[0], map(float, p[1:6]), int(p[6]) if len(p) > 6 else 10
    w, h = int((x1 - x0) * k), int((y1 - y0) * k)
    if '@' in v:
        c = CFG['anh_phu'][v.split('@')[1]]
        (ax, bx, sx), (ay, by, sy) = c['x'], c['y']
        im = Image.open(ROOT / c['tep']).convert('RGB').transform((w, h), Image.AFFINE, (1 / (k * sx), 0, ax + (x0 - bx) / sx, 0, 1 / (k * sy), ay + (y0 - by) / sy), Image.BICUBIC)
    else:
        im = ref.transform((w, h), Image.AFFINE, (1 / k, 0, x0, 0, 1 / k, y0), Image.BICUBIC)
    d = ImageDraw.Draw(im, 'RGBA')
    for i in range(int(x0 // b) * b, int(x1) + 1, b):
        X = (i - x0) * k
        if 0 <= X < w:
            d.line([(X, 0), (X, h)], fill=(90, 230, 255, 110 if i % (b * 5) else 210), width=1)
            d.text((X + 2, 1), str(i), font=F, fill=(255, 255, 120, 255), stroke_width=2, stroke_fill=(0, 0, 0, 255))
    for i in range(int(y0 // b) * b, int(y1) + 1, b):
        Yy = (i - y0) * k
        if 0 <= Yy < h:
            d.line([(0, Yy), (w, Yy)], fill=(90, 230, 255, 110 if i % (b * 5) else 210), width=1)
            d.text((1, Yy + 1), str(i), font=F, fill=(255, 255, 120, 255), stroke_width=2, stroke_fill=(0, 0, 0, 255))
    ra.append(im)
o = Image.new('RGB', (sum(m.width for m in ra) + 8 * (len(ra) - 1), max(m.height for m in ra)))
x = 0
for m in ra:
    o.paste(m, (x, 0))
    x += m.width + 8
o.save(ROOT / 'review' / sys.argv[1], quality=93)
print(o.size)
