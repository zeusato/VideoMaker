"""Hành động của mẫu. Mỗi hàm ham(d, f) đặt tư thế cho Dang d ở khung f, trả dict thuộc tính Root nếu có (cam_giao = 1: giáo nằm trong tay phải)."""
from dang_mau import *
from cau_hinh import M_PX as PX

NAM_O, XOAY, KHUYU = (-2.48, -1.80), -10, (0, 1, -0.3)       # chỗ cầm do mot_tay.py tìm: tay với tới, mọi khớp còn dư
DUNG = Matrix.Translation(V((NAM_O[0] - NGHI_VAT.translation.x, NAM_O[1] - NGHI_VAT.translation.y, 0))) @ NGHI_VAT                # giáo dựng cạnh chân phải
CHONG = {k: CO[k] + V((-14 * PX * G[k], 0, 0)) for k in 'RL'}


def tay_giao(d, Gm):
    cam(d, 'R', Gm, KHUYU, 0, XOAY)
    ngon(d, 'R', NAM.get('cam', NAM_DAM))


def tay_tha(d, k, w):
    d.ben('Clavicle', k, 0.8 * sin(w - 0.8))
    d.ben('UpperArm', k, 3 + sin(w - 1.0), 4, -6 - 0.6 * sin(w - 0.8))
    d.ben('Forearm', k, 16 + 1.5 * sin(w - 1.4))
    d.ben('ForearmRoll', k, 0, 12)
    d.ben('Hand', k, 4 + 1.2 * sin(w - 1.9))
    ngon(d, k, THA, 1.5 * sin(w - 2.2))


def nghi(d, f, N=120):
    w = 2 * pi * (f - 1) / N
    tho(d, w)
    hai_chan(d, CHONG, 6)
    tay_giao(d, DUNG)
    tay_tha(d, 'L', w)
    lua(d, w, 1.2)
    return dict(cam_giao=1.0)


KHUNG = 2 * round(15 * 1.1 * math.sqrt(12 / 1.75))          # khung một chu kỳ hai bước, chậm theo căn bậc hai của chiều cao
B = Buoc()


def buoc(d, f):
    t = (f - 1) / KHUNG
    w = 2 * pi * t
    nay = B.than(d, t, KHUNG)
    B.dat(d, t)
    B.tay_danh(d, t, 'L', nay)
    cho = d.diem('Chest', (-2.40, -1.74, 7.46 + 0.05 * sin(2 * w)))
    tay_giao(d, khung_vat(cho, (0.0, 0.08 + 0.03 * sin(w), 1), (0, -1, 0)))
    lua(d, w, 1.0)
    return dict(cam_giao=1.0)


N_KIEM, kiem = bai_kiem()
DS = [('00 Nghỉ', range(1, 122), nghi), ('01 Kiểm khớp', range(1, N_KIEM + 1), kiem), ('02 Bước', range(1, KHUNG + 2), buoc)]
