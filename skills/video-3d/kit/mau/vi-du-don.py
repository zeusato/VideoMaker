"""Đòn chém tới bằng hai tay, dữ liệu cho hai_tay.py (ví dụ thật của một người máy 49 m cầm đại đao dài 60 m). Mẫu khác thì chép tệp này rồi sửa số.
Số đo mét và độ, hệ rig: mặt nhìn −Y, phải là −X, gốc vật ở chỗ tay phải nắm, trục Y của vật đi về đầu vật, trục Z là phía lưỡi."""
import math
from mathutils import Vector as V
from tu_the import em
SO = 181                                                    # số khung của cả đòn, khung cuối trùng khung 1
TRAI = -9.3                                                 # tay trái nắm thấp hơn tay phải trên cán (m)
DAU = (V((0, -30.9, 0)), V((0, 29, 0)), V((0, 14, 5)))       # các điểm của vật phải nằm trên mặt đất: chuôi, mũi, bụng lưỡi
MUI = V((0, 25.0, 2.5))                                     # điểm trên lưỡi dùng đo tốc độ và hướng vung
GOC_VAI = V((0, 1.5, 40.0))                                 # tâm cung của chỗ tay, giữa hai vai
BO = ('Ribbon', 'SashB')                                    # cụm không xét va chạm (vải bay)
# Thế mốc. h: dời hông; H, S, C: góc hông, lưng, ngực (gập, xoay, nghiêng); R, L: bàn chân (x, y, nhấc, xoay, chúc, kiễng); P: chỗ tay phải; doc: hướng cán về đầu rồng;
# canh: hướng lưỡi; wP: mức giữ chỗ tay; kh, km: góc gập khuỷu phải, trái không quá, không dưới mức này.
MOC = {
    'G': dict(h=(0.2, -1.0, -2.8), H=(4, 16, 0), S=(3, 5, 0), C=(3, 7, 0), R=(-4.9, -5.6, 0, 12, 0, 0), L=(6.6, 6.0, 0, 24, 0, 0), P=(-4.8, -11.6, 34.0), doc=(-0.66, -0.34, 0.67), canh=(0.0, -0.90, -0.42), wP=.16, kh=(72, 62), tay=(-8, 0, 25)),
    'T': dict(h=(1.5, 2.2, -2.6), H=(-3, 2, 0), S=(-4, -7, 0), C=(-5, -11, 0), R=(-4.9, -5.6, 0, 12, 0, 7), L=(6.6, 6.0, 0, 24, 0, 0), P=(-4.6, -5.2, 44.2), doc=(-0.24, 0.42, 0.87), canh=(-0.268, -0.916, 0.298), wP=.16, km=(34, 34), tay=(-24, 0, 8)),
    'F': dict(h=(-0.4, -8.2, -3.8), H=(12, 38, 0), S=(9, 14, 0), C=(9, 16, 0), R=(-3.6, -15.9, 0, 18, 0, 0), L=(6.6, 6.0, 0, 24, 0, 30), P=(3.6, -19.5, 26.5), doc=(-0.12, -0.91, -0.40), canh=(0.2, 0.40, -0.90), wP=.22, kh=(50, 60), tay=(-14, 10, 68)),
}


# mốc giờ (giây) của từng kênh: hông đi trước, lưng, ngực rồi tới đao
GIO = {
    'h': (0.10, 1.56, 1.58, 2.50, 3.62, 5.25), 'H': (0.14, 1.62, 1.66, 2.54, 3.66, 5.25), 'S': (0.18, 1.68, 1.72, 2.62, 3.60, 5.20), 'C': (0.22, 1.72, 1.78, 2.70, 3.56, 5.20),
    'vat': (0.12, 1.74, 1.80, 2.80, 3.56, 5.35),
}
NHAC, LUI = (1.62, 2.40), (3.92, 4.74)                      # chân phải bước tới, bước về
bung = lambda t, a, b: math.sin(math.pi * min(1, max(0, (t - a) / (b - a)))) ** 2
tat = lambda t, T, w: math.exp(-t / T) * math.sin(w * t) if t > 0 else 0.0


def them(t):
    """Góc cộng quanh trục quét (độ): vươn thêm ở đỉnh, lún thêm sau khi lưỡi dừng."""
    return -5.0 * bung(t, 1.40, 2.05) + 3.2 * bung(t, 2.72, 3.27)


def cap(c, vat, hai):
    """Khoảng hở phải giữ (mét): vật với thân, chân, tấm vai, đồ lơ lửng; cẳng và bàn tay với thân và với tay kia."""
    than = ['Hips', 'Spine', 'Chest', 'Neck', 'Head'] + hai('HipSleeve', 'SkirtUp', 'Skirt', 'Thigh', 'KneeCap')
    c.them_cap(vat, than + hai('Shin', 'Foot', 'AnkleGuard', 'Pauldron', 'UpperArm', 'Clavicle') + ['Halo', 'Wing.R', 'Wing.L', 'PhuKien'], 0.45)
    c.them_cap(vat, hai('Forearm', 'ForearmRoll'), 0.12)
    for k, m in ('RL', 'LR'):
        for n, le in ((f'ForearmRoll.{k}', 0.15), (f'Hand.{k}', 0.35)):
            c.them_khoi(n)
            c.them_cap(n, than + [f'{a}.{m}' for a in ('ForearmRoll', 'Hand', 'UpperArm', 'Forearm', 'Pauldron')] + (['Halo'] if n[0] == 'F' else []), le)
        c.them_khoi(f'UpperArm.{k}')
        c.them_cap(f'UpperArm.{k}', ['Spine', 'Chest', 'Hips', 'Neck', 'Head', 'Halo'], 0.1)


def doan(t, g):
    """(thế đầu, thế cuối, phần đường đi) tại giờ t cho một kênh có sáu mốc g."""
    if t <= g[1]:
        return 'G', 'T', em((t - g[0]) / (g[1] - g[0]))
    if t <= g[3]:
        return 'T', 'F', em((t - g[2]) / (g[3] - g[2]))
    return 'F', 'G', em((t - g[4]) / (g[5] - g[4]))


def than_luc(K, t):
    """Mốc thân và hai chân tại giờ t."""
    b = {}
    for k in 'hHSC':
        a, z, s = doan(t, GIO[k])
        b[k] = [p + (q - p) * s for p, q in zip(K[a][k], K[z][k])]
    b['h'][2] += -0.75 * bung(t, 0.05, 0.95) - 0.30 * tat(t - NHAC[1], 0.24, 11) - 0.55 * bung(t, 1.75, 2.75) - 0.45 * bung(t, 2.5, 3.8) - 0.35 * bung(t, 4.65, 5.5)
    b['S'][0] += 1.2 * tat(t - NHAC[1], 0.26, 10)
    b['C'][0] += 1.6 * tat(t - NHAC[1] - 0.05, 0.28, 10)
    A, B = K['G']['R'], K['F']['R']
    kg = 7 * em((t - 0.8) / 0.6) + 17 * em((t - 1.40) / 0.26)   # gót phải nhấc dần trước khi rời đất
    if t < NHAC[0]:
        b['R'] = [A[0], A[1], 0, A[3], 0, kg]
    elif t < LUI[0]:
        s = min(1, (t - NHAC[0]) / (NHAC[1] - NHAC[0]))
        e = em(s) * 0.55 + s * s * (3 - 2 * s) * 0.45
        b['R'] = [A[0] + (B[0] - A[0]) * e, A[1] + (B[1] - A[1]) * e, 2.7 * math.sin(math.pi * s) ** 1.3, A[3] + (B[3] - A[3]) * e, -9 * math.sin(math.pi * s ** 1.6) ** 2, 24 * (1 - em(s / 0.55))]
    else:
        s = min(1, (t - LUI[0]) / (LUI[1] - LUI[0]))
        e = em(s) * 0.6 + s * s * (3 - 2 * s) * 0.4
        b['R'] = [B[0] + (A[0] - B[0]) * e, B[1] + (A[1] - B[1]) * e, 2.3 * math.sin(math.pi * s) ** 1.3, B[3] + (A[3] - B[3]) * e, 7 * math.sin(math.pi * s) ** 2, 0]
    L = list(K['G']['L'])
    L[5] = K['F']['L'][5] * (em((t - 1.66) / 0.74) - em((t - 3.65) / 1.15))
    b['L'] = L
    return b
