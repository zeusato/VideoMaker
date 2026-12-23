"""Ghi các hành động của mẫu vào rig, 30 khung/giây: blender -b work/rap.blend --python-exit-code 1 -P dien.py -- [chi=01,03] [out=dien] [viec=vai]
Động tác khai trong hanh_dong.py: DS = [('00 Nghỉ', range(1, 152), ham), ...]; tên bắt đầu bằng hai chữ số; ham(d, f) đặt tư thế cho Dang d ở khung f, trả dict thuộc tính Root nếu có.
Mọi hành động khoá đủ mọi kênh người dùng chỉnh được, để đổi hành động không sót dáng cũ. Tấm theo khớp, pít-tông, cáp tự chạy theo bộ xương.
Vải (nếu có) mô phỏng bằng vai_bay.py theo đúng động tác rồi ghi vào lưới xương của vải; kết quả giữ ở work/vai/<số>.npz, đổi động tác thì tự tính lại.
viec=vai: chỉ tính vải của các hành động trong chi, để chạy vài tiến trình song song trước."""
import bpy, sys, json, math, time, hashlib
import numpy as np
from pathlib import Path
SRC = Path(__file__).resolve().parent
sys.path.insert(0, str(SRC))
from cau_hinh import WORK, CO_, opt, rig_, vat, theo
from tu_the import Dang, ghi, khoa_du
import vai_bay
t0 = time.time()
rig = rig_(bpy)
import hanh_dong
THEO, VAT = theo(rig), vat(rig)
# kênh phải có khoá ở mọi hành động: mọi góc và chỗ dời mà người dùng chỉnh tay được, trừ đích IK (ik_* đã khoá về 0)
TAY_DUOC = [b for b in rig.pose.bones if not b.name.startswith(('DK_Chan', 'DK_Tay', 'DK_Goi', 'DK_Khuyu'))]
HET = [b.name for b in TAY_DUOC if not all(b.lock_rotation)]
DOI = [b.name for b in TAY_DUOC if not all(b.lock_location)]
VAI = vai_bay.VaiRig(bpy, rig) if 'vai' in rig else None
VAI_MA = hashlib.md5(json.dumps(VAI.goi()).encode() + (SRC / 'vai_bay.py').read_bytes() + (SRC / 'vai.js').read_bytes()).hexdigest() if VAI else ''
THAN = {'KM': [], 'gio': []}


def thu(d, f, p):
    """Gọi sau mỗi khung: giữ ma trận thật của các xương mà vải bám vào hoặc va phải."""
    if f == 1:
        THAN['KM'], THAN['gio'] = [], []
    M = {n: d.that(n, THEO) for n in VAI.ten}
    if VAT and VAT[0] in M and p.get(VAT[2]):
        M[VAT[0]] = d.M(VAT[1])
    THAN['KM'].append([np.array(M[n]) for n in VAI.ten])
    THAN['gio'].append(d.gio)


def vai(ten, khung):
    """Mô phỏng (hoặc lấy lại kết quả đã giữ) cho hành động vừa thu. Trả {xương vải: quaternion từng khung}."""
    KM, gio = np.array(THAN['KM']), np.array(THAN['gio'])
    ma = hashlib.md5(np.round(KM, 5).tobytes() + np.round(gio, 4).tobytes() + VAI_MA.encode()).hexdigest()
    kho = WORK / 'vai' / f'{ten[:2]}.npz'
    if kho.exists():
        z = np.load(kho)
        if str(z['ma']) == ma:
            return {n: z['Q'][:, i] for i, n in enumerate(z['ten'])}
    t1 = time.time()
    K = {n: KM[:, i] for i, n in enumerate(VAI.ten)}
    N = len(khung) - 1
    goc = 'Hips' if 'Hips' in K else VAI.ten[0]
    tien = K[goc][-1][:3, 3] - K[goc][0][:3, 3]
    kho.parent.mkdir(exist_ok=True)
    P, so = VAI.mo_phong(K, N, kho.parent, chu_ky=max(2, math.ceil(270 / N) + 1), tien=tien if np.linalg.norm(tien) > 0.05 * CO_ else None, gio=(gio[:-1] + gio[1:]) / 2)
    Q, lech = VAI.goc(P, K)
    np.savez_compressed(kho, ma=ma, ten=list(Q), Q=np.stack([Q[n] for n in Q], 1).astype('f4'), **{'P_' + k: v.astype('f4') for k, v in P.items()})
    print(f"VẢI {ten}: {time.time() - t1:.1f}s; đuôi xương lệch hạt { {k: round(v, 2) for k, v in lech.items()} } m; {so}", flush=True)
    return Q


chi = [c for c in opt('chi', '').split(',') if c]
for ten, khung, ham in hanh_dong.DS:
    if chi and ten[:2] not in chi:
        continue
    if opt('viec', '') == 'vai':
        q = Dang(rig)
        for f in khung:
            q.moi()
            p = ham(q, f) or {}
            thu(q, f, p)
        vai(ten, list(khung))
        continue
    act, vuot, hut = ghi(rig, ten, khung, ham, giu=HET, giu_doi=DOI, **(dict(moi_khung=thu, sau=vai) if VAI else {}))
    print(f'{ten}: {len(act.fcurves)} đường, hụt IK {hut * 1000:.1f} mm, vượt giới hạn {len(vuot)}', dict(list(vuot.items())[:9]), flush=True)
if opt('viec', '') == 'vai':
    raise SystemExit(0)
print('khoá thêm cho đủ kênh', khoa_du(rig, [a for a in bpy.data.actions if a.name[:2].isdigit()]))
bpy.context.scene.render.fps = 30
rig.animation_data.action = bpy.data.actions.get(hanh_dong.DS[0][0]) or bpy.data.actions[0]
bpy.context.scene.frame_set(1)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(WORK / f"{opt('out', 'dien')}.blend"), compress=False)
print(f'xong {time.time() - t0:.1f}s', flush=True)
