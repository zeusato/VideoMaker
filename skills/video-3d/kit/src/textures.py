"""Công thức vân PBR theo mét: python textures.py [vân ...] (mặc định mọi vân khai trong vat_lieu của thong-so.json, chạy song song) | python textures.py mau <công thức ...> (in màu gốc).
Mặc định là máy được bảo dưỡng tốt: vân mịn, mặt mờ, sắc đổi rất nhẹ và vài vết xước mảnh. Không đốm gỉ, vết tróc, vệt nước hay bẩn, trừ khi thiết kế hoặc người dùng yêu cầu.
thong-so.json: vat_lieu cột 2 là tên vân, cột 3 là cạnh ô (mét). Tên vân trùng tên công thức thì dùng luôn; muốn thêm màu khác từ cùng công thức thì khai
  "cong_thuc": {"xanh": "nga"}, "mau": {"xanh": [[70,96,140], [48,70,110], [120,150,190]]}        màu sRGB theo đúng thứ tự `python textures.py mau nga` in ra
  "nhiet": {"hophach": [[0, 40, 6, 120], ..., [1, 240, 236, 255]]}                                 dải phát sáng của tinh thể: [vị trí 0..1, R, G, B] từ viền tới lõi
Vân riêng của mẫu (hoạ tiết lấy từ ảnh thiết kế, thêu, cánh sáng) viết trong van_rieng.py với TAT = {tên: hàm(tên)}, dùng cùng lớp Van."""
import sys, json, re
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from van import Van, rgb, mem, tron
SRC = Path(__file__).resolve().parent
OUT = SRC.parent / 'textures'
CFG = json.loads((SRC.parent / 'thong-so.json').read_text(encoding='utf8'))
O = {v[1]: v[2] for v in CFG['vat_lieu'].values()}
CO = CFG['cao_m'] / 49                                       # mẫu nhỏ thì nét vân nhỏ theo, để nhìn cả mẫu vẫn ra cùng một chất
kep = lambda a: np.clip(a, 0, 1)
nhan = lambda c, k: c * (1 + k)[..., None]


def van(ten, n, seed):
    """Ô vân của ten: công thức viết theo mét của mẫu 49 m, cạnh ô thật đọc từ vat_lieu."""
    return Van(n, (O.get(ten) or 3.0 * CO) / CO, seed, OUT)


def ma(ten, i, *goc):
    """Màu thứ i của vân: mục mau trong thong-so.json, không khai thì dùng màu gốc của công thức."""
    q = CFG.get('mau', {}).get(ten, [])
    return rgb(*(q[i] if i < len(q) and q[i] else goc))


def nga(ten='nga'):
    """Gốm ngà mờ: sắc ấm lạnh đổi rất chậm, vệt cọ chéo mảnh, hạt men mịn, vài vết xước sáng."""
    v = van(ten, 2048, 11)
    may, vua, min_ = v.nhieu(8, 2.0, 1.6), v.nhieu(1.8, 0.30, 1.6), v.nhieu(0.24, 0.012, 1.0)
    co, co2 = v.phay(0.55, 0.012, 38), v.phay(0.35, 0.010, -47)
    co = co * mem(-0.6, 1.0, v.nhieu(3, 0.6)) + 0.6 * co2 * mem(-0.2, 1.4, v.nhieu(3, 0.6))
    X1, X2 = v.xuoc(90, 0.15, 0.8, 0.006), v.xuoc(10, 0.6, 1.6, 0.010, 30, 40)
    c = tron(ma(ten, 0, 220, 197, 178), ma(ten, 1, 192, 167, 148), kep(0.38 + 0.12 * may + 0.08 * vua))
    c = c * (1 + np.stack([0.008 * may, 0.001 * vua, -0.009 * may], -1))
    c = nhan(c, 0.024 * co + 0.012 * min_ + 0.010 * vua)
    c = tron(c, ma(ten, 2, 238, 227, 215), kep(X1 * 0.30 + X2 * 0.26))
    nham = 0.66 + 0.025 * vua + 0.03 * co + 0.015 * min_ - 0.03 * mem(0.3, 1.8, may)
    cao = -0.0010 * (X1 + X2) + 0.00036 * co + 0.0026 * v.nhieu(2.2, 0.6, 1.7) + 0.00020 * min_
    v.luu(ten, c, 1, nham, 0.0, cao)


def nga_mep(ten='nga_mep'):
    """Mép ngà vuốt sáng, sạch."""
    v = van(ten, 1024, 12)
    vua, min_ = v.nhieu(1.2, 0.2, 1.5), v.nhieu(0.2, 0.012, 1.0)
    X1 = v.xuoc(120, 0.05, 0.3, 0.006)
    c = nhan(tron(ma(ten, 0, 240, 227, 213), ma(ten, 1, 218, 200, 183), kep(0.40 + 0.16 * vua)), 0.014 * min_)
    c = tron(c, ma(ten, 2, 250, 242, 232), X1 * 0.25)
    v.luu(ten, c, 1, 0.58 + 0.03 * vua, 0.0, 0.0012 * vua - 0.0005 * X1 + 0.00015 * min_)


def dong(ten='dong'):
    """Đồng cổ rèn mờ: mặt búa gõ rất nông, sắc vàng nâu đổi chậm, xước mảnh mọi hướng. Không để vệt dài một chiều hay đốm nâu, nhìn sẽ ra vân gỗ."""
    v = van(ten, 2048, 21)
    may, vua, min_ = v.nhieu(5, 1.2, 1.7), v.nhieu(1.0, 0.18, 1.6), v.nhieu(0.10, 0.008, 0.9)
    bua = v.nhieu(0.42, 0.20, 1.0)                                              # mặt búa
    X1, X2 = v.xuoc(360, 0.04, 0.26, 0.005), v.xuoc(10, 0.3, 0.8, 0.008)
    c = tron(ma(ten, 0, 214, 160, 109), ma(ten, 1, 188, 136, 88), kep(0.45 + 0.15 * may + 0.08 * vua))
    c = nhan(c, 0.008 * bua + 0.016 * min_)
    c = tron(c, ma(ten, 2, 238, 200, 146), kep(X1 * 0.26 + X2 * 0.30))
    nham = 0.48 + 0.05 * may + 0.025 * vua + 0.02 * min_ - 0.04 * X1
    cao = 0.0009 * bua - 0.0005 * (X1 + X2) + 0.00014 * min_
    v.luu(ten, c, 1, nham, 0.80 - 0.05 * mem(0, 2, may), cao)


def dong_mep(ten='dong_mep'):
    """Mép đồng chà sáng đều."""
    v = van(ten, 1024, 22)
    vua, min_ = v.nhieu(0.9, 0.14, 1.5), v.nhieu(0.10, 0.008, 0.9)
    X1 = v.xuoc(260, 0.04, 0.22, 0.005)
    c = nhan(tron(ma(ten, 0, 246, 208, 154), ma(ten, 1, 226, 180, 124), kep(0.42 + 0.16 * vua)), 0.016 * min_)
    c = tron(c, ma(ten, 2, 252, 232, 192), X1 * 0.28)
    v.luu(ten, c, 1, 0.42 + 0.025 * vua, 0.92, -0.0006 * X1 + 0.0010 * vua)


def gang(ten='gang'):
    """Thép sẫm mờ ám nâu: hạt đúc mịn, vệt mài chìm, xước mảnh."""
    v = van(ten, 2048, 31)
    may, vua, min_ = v.nhieu(5, 1.0, 1.6), v.nhieu(0.9, 0.14, 1.5), v.nhieu(0.10, 0.008, 0.9)
    duc = v.nhieu(0.055, 0.018, 0.6)
    co = v.phay(0.5, 0.008, 28) * mem(-0.4, 1.2, v.nhieu(2, 0.4))
    X1, X2 = v.xuoc(220, 0.05, 0.35, 0.005), v.xuoc(10, 0.4, 1.1, 0.007)
    c = tron(ma(ten, 0, 73, 62, 57), ma(ten, 1, 50, 43, 40), kep(0.46 + 0.15 * may + 0.09 * vua))
    c = nhan(c, 0.055 * co + 0.035 * min_ + 0.035 * duc)
    c = tron(c, ma(ten, 2, 122, 104, 90), kep(X1 * 0.16 + X2 * 0.22))
    nham = 0.70 + 0.025 * vua + 0.03 * co + 0.02 * min_
    cao = -0.0006 * (X1 + X2) + 0.00065 * duc + 0.0022 * v.nhieu(1.2, 0.3, 1.5) + 0.0003 * co
    v.luu(ten, c, 1, nham, 0.15, cao)


def gang_mep(ten='gang_mep'):
    """Đường viền đồng mảnh của tấm thép sẫm: liền nét, sạch."""
    v = van(ten, 1024, 32)
    vua, min_ = v.nhieu(0.8, 0.14, 1.4), v.nhieu(0.1, 0.008, 0.9)
    X1 = v.xuoc(180, 0.04, 0.22, 0.005)
    c = nhan(tron(ma(ten, 0, 184, 139, 97), ma(ten, 1, 150, 112, 78), kep(0.45 + 0.16 * vua)), 0.02 * min_)
    c = tron(c, ma(ten, 2, 212, 174, 128), X1 * 0.25)
    v.luu(ten, c, 1, 0.50 + 0.025 * vua, 0.75, -0.0006 * X1 + 0.0008 * vua)


def khung(ten='khung'):
    """Khung máy trong khe giáp: hộp máy, khe tản nhiệt, vòng bích, bó ống, đinh tán."""
    v = van(ten, 2048, 41)
    r = v.rng()
    net, o = v.o_tam(9, 0.20, 0.45, 0.0)
    b, d, khe, H = v.ve(), v.ve(), v.ve(), v.ve(1)
    for q in net:
        b.net(q, 0.016)
    for x0, y0, x1, y1 in o:
        H.mieng([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], r.uniform(0, 0.85))
        w, h, k = x1 - x0, y1 - y0, r.random()
        if k < 0.30 and w > 0.16:
            for i in range(int(w / 0.045) - 1):
                khe.net([(x0 + 0.04 + i * 0.045, y0 + 0.035), (x0 + 0.04 + i * 0.045, y1 - 0.035)], 0.018)
        elif k < 0.55:
            for x, y in ((x0 + 0.035, y0 + 0.035), (x1 - 0.035, y0 + 0.035), (x0 + 0.035, y1 - 0.035), (x1 - 0.035, y1 - 0.035)):
                d.cham(x, y, 0.013)
        elif k < 0.76 and min(w, h) > 0.17:
            R, x, y = min(w, h) * 0.33, (x0 + x1) / 2, (y0 + y1) / 2
            for q, a in ((R, 1), (R * 0.72, 0), (R * 0.4, 1)):
                khe.cham(x, y, q, a)
            for i in range(8):
                d.cham(x + R * 0.86 * np.cos(i * np.pi / 4), y + R * 0.86 * np.sin(i * np.pi / 4), 0.009)
    for i in range(10):
        x, y, L, j = r.uniform(0, v.m), r.uniform(0, v.m), r.uniform(1.0, 3.0) * min(1, v.m / 5), r.uniform(-0.4, 0.4)
        for s in range(r.integers(1, 4)):
            q = [(x, y + s * 0.075), (x + L * 0.4, y + s * 0.075), (x + L * 0.5, y + j + s * 0.075), (x + L, y + j + s * 0.075)]
            H.net(q, 0.062, 1.0)
            b.net([(a, c - 0.036) for a, c in q], 0.010)
    L, D, K, Hh = b.mang(), d.mang(), khe.mang(), v.mo(H.mang(), 0.004)
    vua, min_ = v.nhieu(1.2, 0.1, 1.4), v.nhieu(0.08, 0.008, 0.9)
    ho = kep(v.mo(L, 0.018) * 1.5 + v.mo(K, 0.012) * 1.1)
    vien = kep(np.abs(Hh - v.mo(Hh, 0.008)) * 6)
    X1 = v.xuoc(260, 0.04, 0.3, 0.006)
    c = nhan(tron(ma(ten, 0, 70, 60, 56), ma(ten, 1, 45, 38, 36), kep(0.5 + 0.2 * vua)), 0.05 * min_ + 0.4 * (Hh - 0.45))
    c = tron(c, ma(ten, 2, 112, 92, 70), kep(vien * 0.26 + X1 * 0.12))
    c = tron(c, ma(ten, 3, 18, 15, 14), kep(L * 0.6 + K * 0.6 + ho * 0.30))
    v.luu(ten, c, 1 - ho * 0.7, 0.66 + 0.05 * vua + 0.12 * ho - 0.10 * vien, 0.30 + 0.35 * vien, Hh * 0.030 - L * 0.026 - K * 0.020 + D * 0.010 + 0.0004 * min_ - 0.0008 * X1)


def thep(ten='thep'):
    """Thép ổ khớp mờ: vệt tiện vòng quanh, một lớp dầu mỏng làm sắc đổi nhẹ."""
    v = van(ten, 1024, 51)
    vua, min_ = v.nhieu(1.5, 0.2, 1.6), v.nhieu(0.1, 0.008, 0.9)
    ti, ti2 = v.phay(1.2, 0.004, 0, 0.4), v.phay(0.5, 0.012, 0, 0.6)
    X1 = v.xuoc(120, 0.05, 0.4, 0.005, 0, 18)
    c = nhan(tron(ma(ten, 0, 140, 133, 126), ma(ten, 1, 112, 105, 99), kep(0.5 + 0.16 * vua)), 0.05 * ti + 0.035 * ti2 + 0.018 * min_)
    c = tron(c, ma(ten, 2, 196, 188, 177), X1 * 0.28)
    v.luu(ten, c, 1, 0.47 + 0.05 * ti2 + 0.03 * vua, 0.90, 0.00030 * ti + 0.0005 * ti2 - 0.0005 * X1 + 0.0010 * vua)


def ty(ten='ty'):
    """Ty pít-tông mạ mờ: xước mảnh dọc theo hành trình."""
    v = van(ten, 1024, 52)
    doc, doc2, vua = v.phay(1.0, 0.004, 90, 0.4), v.phay(0.5, 0.02, 90, 0.8), v.nhieu(0.8, 0.1, 1.4)
    X1 = v.xuoc(120, 0.15, 0.8, 0.005, 90, 4)
    c = nhan(tron(ma(ten, 0, 180, 174, 165), ma(ten, 1, 154, 147, 139), kep(0.5 + 0.15 * vua)), 0.04 * doc + 0.025 * doc2)
    c = tron(c, ma(ten, 2, 220, 214, 205), X1 * 0.28)
    v.luu(ten, c, 1, 0.40 + 0.03 * doc2 + 0.02 * vua, 0.92, 0.00022 * doc + 0.0003 * doc2 - 0.0004 * X1)


def ong(ten='ong'):
    """Ống thuỷ lực bọc lưới thép tết chéo."""
    v = van(ten, 1024, 61)
    x, y = v.toa()
    k = 2 * np.pi / v.m * 2 * max(1, round(v.m / 1.5 * 6))
    a, b = np.sin((x + y) * k), np.sin((x - y) * k)
    nut_ = np.sign(np.sin((x + y) * k / 2) * np.sin((x - y) * k / 2))
    sa, sb = np.abs(np.cos((x + y) * k / 2)), np.abs(np.cos((x - y) * k / 2))
    cao = np.where(nut_ > 0, np.maximum(sa, sb * 0.62), np.maximum(sb, sa * 0.62)) ** 0.7
    soi = np.where(np.where(nut_ > 0, sa >= sb * 0.62, sb < sa * 0.62), np.sin((x - y) * k * 4), np.sin((x + y) * k * 4))
    vua = v.nhieu(1.0, 0.1, 1.4)
    c = nhan(tron(ma(ten, 0, 30, 27, 26), ma(ten, 1, 104, 95, 86), mem(0.35, 1.0, cao)), 0.12 * soi * cao + 0.06 * vua)
    v.luu(ten, c, 0.45 + 0.55 * cao, 0.60 + 0.05 * vua - 0.08 * cao, 0.45 * mem(0.4, 0.9, cao), cao * 0.012 + soi * cao * 0.0012)


def caosu(ten='caosu'):
    """Cao su khớp: gân ngang, hạt mịn."""
    v = van(ten, 1024, 62)
    x, y = v.toa()
    gan = 0.5 + 0.5 * np.cos(y * 2 * np.pi / v.m * max(1, round(v.m * 13)))
    vua, min_ = v.nhieu(1.0, 0.1, 1.4), v.nhieu(0.08, 0.008, 0.8)
    c = nhan(tron(ma(ten, 0, 62, 59, 58), ma(ten, 1, 38, 36, 37), kep(0.5 + 0.2 * vua)), 0.05 * min_ + 0.10 * (gan - 0.5))
    v.luu(ten, c, 0.72 + 0.28 * gan, 0.84 + 0.04 * vua, 0.0, gan ** 2 * 0.010 + 0.0004 * min_)


def det(v, chu, seed_=0):
    """Vải dệt vân đoạn: sợi dọc sợi ngang chu kỳ chu (mét). Trả (độ cao 0..1, sắc sợi)."""
    x, y = v.toa()
    i, j = np.floor(x / chu), np.floor(y / chu)
    n5 = np.mod(i * 2 + j, 5) == 0                           # vân đoạn 5: một nổi bốn chìm
    u, w = np.mod(x / chu, 1) - 0.5, np.mod(y / chu, 1) - 0.5
    doc_, ngang = np.cos(u * np.pi) ** 0.6, np.cos(w * np.pi) ** 0.6
    cao = np.where(n5, ngang, doc_ * 0.86)
    return cao, np.where(n5, 1.0, 0.0)


def lua(ten='lua'):
    """Lụa đỏ sẫm: vân đoạn, hoa vân mây chìm cùng màu."""
    v = van(ten, 1024, 71)
    cao, nga_ = det(v, v.m / max(5, 5 * round(v.m / 3.0 * 25.6)))
    n = v.nhieu(1.5, 0.45, 2.6)
    may = np.abs(np.mod(n * 1.1, 1) - 0.5) * 2
    hoa = mem(0.52, 0.64, may)
    vua, min_ = v.nhieu(1.5, 0.12, 1.4), v.nhieu(0.12, 0.01, 1.0)
    c = tron(ma(ten, 0, 134, 34, 34), ma(ten, 1, 94, 21, 24), kep(0.45 + 0.2 * vua))
    c = nhan(c, 0.10 * (hoa - 0.5) + 0.13 * (cao - 0.6) + 0.07 * nga_ + 0.03 * min_)
    v.luu(ten, c, 0.75 + 0.25 * cao, 0.66 - 0.10 * hoa + 0.03 * vua, 0.0, cao * 0.0055 + hoa * 0.0015)


def hophach(ten='hophach'):
    """Tinh thể hổ phách. Màu nền nâu cam sâu có gân, mặt cắt bóng như đá quý. Ảnh phát sáng là dải nhiệt đọc theo UV "Nong": dọc từ viền cam đậm (0) tới lõi vàng trắng (1), ngang là gân lượn."""
    v = van(ten, 1024, 81)
    song = v.nhieu(1.2, 0.12, 1.7)
    mach = 1 - mem(0.0, 0.16, np.abs(v.nhieu(1.0, 0.25, 2.2)))                 # gân chảy mảnh
    soi = v.phay(1.4, 0.022, 90, 1.2)                                           # thớ dọc như nhựa đông
    t = kep(0.40 + 0.10 * song + 0.07 * soi + 0.36 * mach)
    n = 1024                                                                    # hàng 0 của ảnh là v = 1
    h = 1 - (np.arange(n) + 0.5)[:, None] / n
    h = kep((h - 0.03) / 0.94)
    giua = 4 * h * (1 - h)                                                      # gân chỉ lượn ở khoảng giữa để hai đầu dải giữ đúng màu
    q = kep(h + giua * 0.022 * song)
    dai = np.array(CFG.get('nhiet', {}).get(ten) or [(0, 104, 38, 2), (0.12, 178, 74, 3), (0.28, 228, 118, 6), (0.46, 248, 164, 18), (0.62, 255, 204, 60), (0.76, 255, 231, 130), (0.88, 255, 247, 206), (1, 255, 252, 234)], 'f4')
    moc, mau = dai[:, 0], dai[:, 1:]
    s = np.stack([np.interp(q, moc, (mau[:, k] / 255) ** 2.2) ** (1 / 2.2) for k in range(3)], -1)
    nen = tron(ma(ten, 0, 66, 25, 5), ma(ten, 1, 112, 50, 12), t)
    v.luu(ten, nen, 1, 0.13 + 0.03 * song + 0.03 * mach, 0.0, 0.0006 * mach + 0.0003 * song, sang=s)


def luoi(ten='luoi'):
    """Thép lưỡi đao mờ: vệt mài gần như một chiều, vân rèn chìm, rất ít xước."""
    v = van(ten, 2048, 91)
    may, vua, min_ = v.nhieu(6, 1.2, 1.6), v.nhieu(1.0, 0.18, 1.5), v.nhieu(0.1, 0.008, 0.9)
    a, b = v.phay(0.9, 0.006, 52), v.phay(0.7, 0.007, -34)
    a = a * 0.8 + 0.25 * b * mem(0.0, 1.2, v.nhieu(2, 0.4))
    ren = np.abs(np.mod(v.nhieu(2.6, 0.5, 2.4, 1, 0.45) * 2.4, 1) - 0.5) * 2
    X1, X2 = v.xuoc(260, 0.08, 0.8, 0.005), v.xuoc(18, 0.7, 2.4, 0.009, 50, 30)
    c = tron(ma(ten, 0, 184, 178, 172), ma(ten, 1, 138, 131, 125), kep(0.46 + 0.14 * may + 0.09 * vua))
    c = nhan(c, 0.036 * a + 0.03 * (ren - 0.5) + 0.018 * min_)
    c = tron(c, ma(ten, 2, 214, 209, 202), kep(X1 * 0.10 + X2 * 0.12))
    v.luu(ten, c, 1, 0.47 + 0.04 * vua + 0.03 * a + 0.04 * (ren - 0.5), 0.88, 0.00030 * a - 0.0003 * (X1 + X2) + 0.0004 * ren + 0.0022 * v.nhieu(1.4, 0.4))


def luoi_mep(ten='luoi_mep'):
    """Mép mài: vệt đá mài ngang lưỡi."""
    v = van(ten, 1024, 92)
    a, b, vua = v.phay(0.35, 0.005, 24), v.phay(0.25, 0.006, -20), v.nhieu(0.9, 0.12, 1.4)
    X1 = v.xuoc(160, 0.05, 0.35, 0.005, 24, 14)
    c = nhan(tron(ma(ten, 0, 222, 218, 212), ma(ten, 1, 186, 180, 174), kep(0.4 + 0.18 * vua)), 0.05 * a + 0.035 * b)
    c = tron(c, ma(ten, 2, 246, 244, 240), X1 * 0.35)
    v.luu(ten, c, 1, 0.38 + 0.04 * a + 0.03 * vua, 0.93, 0.0004 * a + 0.0003 * b - 0.0005 * X1)


def rong(ten='rong'):
    """Đồng đúc đầu rồng: hạt khuôn cát mịn, sắc nâu vàng đổi nhẹ, sống chà sáng, xước mảnh."""
    v = van(ten, 2048, 23)
    may, vua, min_ = v.nhieu(3, 0.7, 1.6), v.nhieu(0.6, 0.09, 1.5), v.nhieu(0.06, 0.005, 0.9)
    cat = v.nhieu(0.03, 0.009, 0.5)
    ph = v.phay(0.30, 0.0045, 35) * mem(-0.5, 1.0, v.nhieu(1.2, 0.2))
    X1, X2 = v.xuoc(320, 0.03, 0.28, 0.0045), v.xuoc(12, 0.3, 0.8, 0.006)
    c = nhan(tron(ma(ten, 0, 170, 120, 76), ma(ten, 1, 126, 86, 53), kep(0.45 + 0.13 * may + 0.10 * vua)), 0.03 * ph + 0.02 * min_ + 0.025 * cat)
    c = tron(c, ma(ten, 2, 214, 170, 112), kep(X1 * 0.22 + X2 * 0.26))
    v.luu(ten, c, 1, 0.46 + 0.04 * may + 0.02 * ph, 0.86, 0.0010 * cat * 0.6 + 0.0002 * ph - 0.0005 * X1 + 0.0020 * v.nhieu(0.5, 0.15))


def can(ten='can'):
    """Cán sơn mài đen ánh nâu đỏ: vân gỗ chìm dưới lớp sơn, vài sợi nhũ vàng mảnh."""
    v = van(ten, 1024, 63)
    go, vua, min_ = v.nhieu(1.4, 0.03, 1.4, 1.0, 0.10), v.nhieu(1.2, 0.2, 1.6), v.nhieu(0.08, 0.008, 0.9)
    r, b = v.rng(), v.ve()
    for _ in range(16):
        x, y, L = r.uniform(0, v.m), r.uniform(0, v.m), r.uniform(0.15, 0.6)
        b.net([(x + 0.02 * np.sin(5 * t + x), y + L * t) for t in np.linspace(0, 1, 8)], 0.008, r.uniform(0.4, 0.9))
    R_, X1 = b.mang(), v.xuoc(120, 0.05, 0.5, 0.005, 80, 30)
    c = nhan(tron(ma(ten, 0, 74, 50, 45), ma(ten, 1, 44, 34, 33), kep(0.55 + 0.18 * vua)), 0.09 * go + 0.025 * min_)
    c = tron(c, ma(ten, 2, 176, 134, 84), kep(R_ * 0.55 + X1 * 0.14))
    v.luu(ten, c, 1, 0.52 + 0.03 * go + 0.03 * vua, kep(R_ * 0.5), -0.0005 * X1 + 0.0010 * go + 0.0012 * vua)


def de(ten='de'):
    """Đế chống trượt: khía quả trám trên cao su thép."""
    v = van(ten, 1024, 64)
    x, y = v.toa()
    k = 2 * np.pi / v.m * 2 * max(1, round(v.m / 3 * 11))
    tram = np.maximum(np.abs(np.sin((x + y) * k / 2)), np.abs(np.sin((x - y) * k / 2)))
    vua, min_ = v.nhieu(1.6, 0.16, 1.6), v.nhieu(0.10, 0.008, 0.9)
    X1 = v.xuoc(140, 0.06, 0.5, 0.008)
    khia = mem(0.80, 0.98, tram)
    c = nhan(tron(ma(ten, 0, 74, 68, 64), ma(ten, 1, 52, 48, 46), kep(0.5 + 0.18 * vua)), 0.05 * min_)
    c = tron(c, ma(ten, 2, 32, 28, 26), khia * 0.5)
    c = tron(c, ma(ten, 3, 128, 116, 104), X1 * 0.20)
    v.luu(ten, c, 1 - khia * 0.4, 0.84 + 0.03 * vua, 0.0, -0.010 * khia + 0.0012 * min_ - 0.0012 * X1)


TAT = {k: v for k, v in list(globals().items()) if callable(v) and getattr(v, '__module__', '') == __name__ and k not in ('van', 'ma', 'det', 'kep', 'nhan', 'chay')}
try:
    from van_rieng import TAT as _rieng
    TAT.update(_rieng)
except ModuleNotFoundError as e:
    if e.name != 'van_rieng':
        raise


def chay(k):
    TAT[CFG.get('cong_thuc', {}).get(k, k)](k)


if __name__ == '__main__':
    if sys.argv[1:2] == ['mau']:
        nguon = Path(__file__).read_text(encoding='utf8')
        for k in sys.argv[2:] or TAT:
            m = re.search(rf"^def {k}\(.*?(?=^def |\Z)", nguon, re.S | re.M)
            print(k, [[int(a) for a in q] for q in re.findall(r'ma\(ten, \d+, (\d+), (\d+), (\d+)\)', m.group(0))] if m else 'ở van_rieng.py')
        raise SystemExit
    OUT.mkdir(exist_ok=True)
    ds = sys.argv[1:] or list(dict.fromkeys(v[1] for v in CFG['vat_lieu'].values() if v[1]))
    if len(ds) == 1:
        chay(ds[0])
    else:
        with ProcessPoolExecutor(5) as ex:
            list(ex.map(chay, ds))
