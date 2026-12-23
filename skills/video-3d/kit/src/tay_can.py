"""Tay còn bám cán vật cầm không, đo trên bộ xương đã tính ràng buộc: blender -b work/dien.blend --python-exit-code 1 -P tay_can.py -- [chi=06,07] [tay=L] [buoc=2]
Lấy các đốt ngón và lòng bàn tay, đo khoảng cách từ trục cán tới từng đốt theo khung; so với khung đầu thì ra độ trượt ngang, dọc và độ xoay quanh cán."""
import bpy, sys, math
import numpy as np
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
opt = lambda k, d: next((a.split('=', 1)[1] for a in args if a.startswith(k + '=')), d)
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from cau_hinh import rig_, vat, hanh_dong
rig = rig_(bpy)
VAT = vat(rig)[0]
sc = bpy.context.scene
P = rig.pose.bones
for act in hanh_dong(bpy, opt('chi', '')):
    rig.animation_data.action = act
    a, b = map(int, act.frame_range)
    for s in opt('tay', 'R,L').split(','):
        X = [n for n in P.keys() if n.endswith('.' + s) and n.startswith(('Index', 'Middle', 'Ring', 'Little', 'Thumb'))] + [f'Hand.{s}']
        ra = []
        for f in range(a, b + 1, int(opt('buoc', '2'))):
            sc.frame_set(f)
            G = np.array(P[VAT].matrix)
            L = np.array([(np.array((P[n].head + P[n].tail) / 2) - G[:3, 3]) @ G[:3, :3] for n in X])   # hệ của đao: trục Y chạy dọc cán
            ra.append(L)
        ra = np.array(ra)
        r = np.hypot(ra[..., 0], ra[..., 2])
        nhan = [i for i, n in enumerate(X) if not n.startswith('Hand')]
        lech = np.linalg.norm(ra - ra[0], axis=-1)
        goc = np.degrees(np.arctan2(ra[..., 0], ra[..., 2]))
        dg = (goc - goc[0] + 180) % 360 - 180
        print(f'{act.name} tay {s}: tay nắm ở {ra[0][:, 1].mean():.2f} m dọc cán; đốt ngón cách trục {r[0][nhan].min():.2f}–{r[0][nhan].max():.2f} m; lệch so với khung đầu lớn nhất {lech.max() * 1000:.0f} mm (khung {a + int(lech.max(1).argmax()) * int(opt("buoc", "2"))}), '
              f'dọc cán {np.abs(ra[..., 1] - ra[0][:, 1]).max() * 1000:.0f} mm, xa trục thêm {(r - r[0]).max() * 1000:.0f} mm, xoay quanh cán {np.abs(dg[:, -1]).max():.1f}°', flush=True)
