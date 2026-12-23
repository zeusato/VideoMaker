"""Chạy song song nhiều ảnh soát rồi ghép ngang.
python soat.py ra.jpg cao [n=2] -- "with=than,dau cy s=10 cam:a,..." "with=... F" ...
Mỗi chuỗi là tham số của xem.py, chỉ nên có một việc chụp. Ảnh trong suốt được lót nền xám."""
import subprocess, sys, shlex
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image
from cau_hinh import SRC, REVIEW as RV, BLENDER as B
i = sys.argv.index('--')
head, jobs = sys.argv[1:i], sys.argv[i + 1:]
out, cao = head[0], int(head[1])
n = next((int(a[2:]) for a in head if a.startswith('n=')), 2)
nen = next((a[4:] for a in head if a.startswith('nen=')), '70,72,80')
stem = Path(out).stem


def run(k):
    a = shlex.split(jobs[k])
    r = subprocess.run([B, '-b', '--factory-startup', '-P', str(SRC / 'xem.py'), '--', f'out=z{stem}{k}'] + a, capture_output=True, text=True, encoding='utf8', errors='replace', timeout=110)
    bad = [l for l in (r.stdout + r.stderr).splitlines() if 'Error' in l or ' line ' in l]
    if bad:
        print(k, bad[-3:])
    q = next(x for x in a if x in 'FSB' or x.startswith(('cam:', 'crop:')))
    name = q if q in 'FSB' else (q[4:].split(',')[0] if q.startswith('cam:') else q[5:].split(',')[6])
    return Image.open(RV / f'z{stem}{k}-{name}.png').convert('RGBA')


with ThreadPoolExecutor(n) as ex:
    ims = list(ex.map(run, range(len(jobs))))
ims = [m.resize((round(m.width * cao / m.height), cao), Image.LANCZOS) for m in ims]
o = Image.new('RGB', (sum(m.width for m in ims) + 8 * (len(ims) - 1), cao), tuple(map(int, nen.split(','))))
x = 0
for m in ims:
    o.paste(m, (x, 0), m)
    x += m.width + 8
o.save(RV / out, quality=92)
print(out, o.size)
