"""Ghép ảnh xem_the.py thành một tờ: python ghep_the.py ra.jpg cot goc=a,b the=G,T [sang=1.5] [ti=.8]"""
import sys
from PIL import Image, ImageDraw
ra, cot = sys.argv[1], int(sys.argv[2])
o = dict(a.split('=', 1) for a in sys.argv[3:])
v = [(f'{m} {g}', Image.open(f"../review/the-{m}-{g}.png").convert('RGB')) for m in o['the'].split(',') for g in o['goc'].split(',')]
w, h = v[0][1].size
to = Image.new('RGB', (w * cot, h * -(-len(v) // cot)))
b = ImageDraw.Draw(to)
s = float(o.get('sang', '1.5'))
for i, (t, a) in enumerate(v):
    x, y = i % cot * w, i // cot * h
    to.paste(a.point(lambda q: min(255, int(q * s))), (x, y))
    b.text((x + 6, y + 4), t, fill=(255, 255, 0))
k = float(o.get('ti', '1'))
to.resize((int(to.size[0] * k), int(to.size[1] * k)), 1).save('../review/' + ra, quality=88)
print(to.size)
