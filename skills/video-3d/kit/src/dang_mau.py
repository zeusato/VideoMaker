"""Dáng và chuyển động dùng lại cho mọi rig dáng người. hanh_dong.py của mẫu bắt đầu bằng `from dang_mau import *` rồi viết các hàm ham(d, f).
Quãng dài mặc định nhân theo tầm chân CHAN_DAI (hông tới cổ chân), nên cùng một hàm chạy được cho người máy 2 m lẫn 50 m."""
import bpy, json, math
from mathutils import Matrix, Vector as V, Quaternion as Q
from tu_the import Dang, ghi, khoa_du, moc, em, truc
from cau_hinh import CO_, WORK, rig_, vat, co as co_cau, NGON_TEN as NG
sin, cos, pi = math.sin, math.cos, math.pi
Rx, Ry, Rz = (lambda a, t=t: Matrix.Rotation(math.radians(a), 3, t) for t in 'XYZ')
rig = rig_(bpy)
rig.animation_data_create().action = None
D0 = Dang(rig)
CAU = co_cau(rig)
G = {'R': 1, 'L': -1}                                       # dấu theo bên: mọi số viết cho bên phải, bên trái nhân G
co_xuong = lambda n: n in D0.nghi
CO = {k: D0.nghi[f'Foot.{k}'].translation.copy() for k in 'RL'}                 # cổ chân lúc nghỉ
MUI = {k: D0.nghi[f'Toe.{k}'].translation.copy() for k in 'RL'} if co_xuong('Toe.R') else CO      # khớp mũi chân lúc nghỉ
CHAN_DAI = (D0.nghi['Thigh.R'].translation - CO['R']).length
_f = WORK / 'nam.json'
NAM = json.loads(_f.read_text(encoding='utf8')) if _f.exists() else {}          # góc ngón ôm cán do nam.py dò


# ------------------------------------------------------------ ngón tay
def ngon(d, k, bo, them=0.0):
    """bo: {ngón: [[x, y, z], x2, x3]} viết theo tay phải; them cộng vào góc gập mọi đốt."""
    for n, g in bo.items():
        for i, a in enumerate(g):
            if co_xuong(f'{n}{i + 1}.{k}'):
                a = a if isinstance(a, (list, tuple)) else (a, 0, 0)
                d.ben(f'{n}{i + 1}', k, a[0] + them, a[1], a[2])


THA = {'Index': [[10, 0, 2], 18, 10], 'Middle': [[14, 0, 0], 24, 14], 'Ring': [[18, 0, -1], 28, 17], 'Little': [[22, 0, -3], 30, 20], 'Thumb': [[4, 0, 4], 14, 12]}
NAM_DAM = {'Index': [[80, 0, 0], 96, 58], 'Middle': [[80, 0, 0], 97, 58], 'Ring': [[80, 0, 0], 97, 58], 'Little': [[78, 0, 0], 95, 56], 'Thumb': [[14, -34, -14], 38, 42]}
XOE = {'Index': [[-4, 0, 8], 4, 4], 'Middle': [[-6, 0, 2], 4, 4], 'Ring': [[-4, 0, -5], 6, 4], 'Little': [[0, 0, -11], 8, 6], 'Thumb': [[-14, 0, 18], 4, 4]}


def pha(a, b, t):
    """Trộn hai bộ góc ngón."""
    f = lambda p, q: [f(u, v) for u, v in zip(p, q)] if isinstance(p, (list, tuple)) else p + (q - p) * t
    return {n: [f(u, v) for u, v in zip(a[n], b[n])] for n in a}


# ------------------------------------------------------------ thân, vải, chân
def tho(d, w, k=1.0):
    """Thở và dồn trọng tâm nhẹ khi đứng: hông, lưng, ngực, cổ, đầu trễ pha dần. w chạy đủ 2π trong một vòng lặp."""
    d.doi('Hips', (0.007 * CHAN_DAI * sin(w) * k, 0.0015 * CHAN_DAI * cos(w) * k, (-0.010 + 0.003 * sin(2 * w + 0.6)) * CHAN_DAI))
    for n, x, y, z, tre in (('Hips', 0.4, 0.8, 0.35, -0.5), ('Spine', 0.7, -0.6, -0.3, 0.4), ('Chest', 1.1, -0.9, 0, 0.7), ('Neck', -0.6, 1.5, 0, 0.9), ('Head', -0.9, 3.2, 0.5, 1.1)):
        if co_xuong(n):
            d.xoay(n, x * sin(w - tre) * k, y * sin(w - tre * 0.5) * k, z * sin(w) * k)


def lua(d, w, bien=1.0, toa=0.0):
    """Gió nhẹ thổi qua vải: bien là cỡ gió (m/s ở mẫu 49 m, tự nhân theo cỡ), toa là luồng thổi toả ngang từ thân ra. Dáng vải do mô phỏng tính, không đặt tay."""
    bien, toa = bien * math.sqrt(CO_), toa * math.sqrt(CO_)
    d.gio = (bien * (1.5 * sin(w) + 0.8 * sin(2 * w + 1.3)), bien * (1.2 * cos(w + 0.4) + 0.7 * sin(2 * w + 2.6)), bien * 0.4 * sin(2 * w), toa)


def hai_chan(d, dich=CO, xoe=0.0, goi=(-0.30, -1.0, 0.0), ban=None):
    """Khoá hai bàn chân: dich {bên: vị trí cổ chân}; xoe: mũi chân quay ra thêm (độ); goi: hướng gối nhô, viết cho bên phải."""
    for k in 'RL':
        d.chan(k, dich[k], ban[k] if ban else Rz(-xoe * G[k]), (goi[0] * G[k], goi[1], goi[2]))


# ------------------------------------------------------------ vật cầm tay
VAT = vat(rig)                                              # (xương vật, xương chỗ nắm, thuộc tính) hoặc None
if VAT:
    _m = Matrix.Scale(-1, 4, V((1, 0, 0)))
    _k = VAT[1][-1]                                         # tay cầm chính
    CAM = {_k: D0.nghi[f'Hand.{_k}'].inverted() @ D0.nghi[VAT[1]]}               # cán trong hệ bàn tay chính
    _p = 'L' if _k == 'R' else 'R'
    CAM[_p] = D0.nghi[f'Hand.{_p}'].inverted() @ (_m @ D0.nghi[VAT[1]] @ _m)     # soi gương: cùng trục Y về phía ngón cái
    NGHI_VAT = D0.nghi[VAT[0]].copy()


def cam(d, k, Gm, khuyu, truot=0.0, xoay=0.0):
    """Tay k nắm cán của vật có ma trận Gm (gốc ở chỗ nắm chuẩn, trục Y dọc cán). truot: nắm cao hơn (m); xoay: góc bàn tay quanh cán; khuyu: hướng khuỷu nhô."""
    T = Gm @ Matrix.Translation((0, truot, 0)) @ Matrix.Rotation(math.radians(xoay), 4, 'Y')
    H = T @ CAM[k].inverted()
    d.tay(k, H.translation, H.to_3x3(), khuyu)


def khung_vat(P, doc, canh):
    """Ma trận vật từ chỗ nắm P, hướng dọc cán `doc` và hướng cạnh trước (lưỡi) `canh`."""
    y = V(doc).normalized()
    z = V(canh)
    z = (z - y * z.dot(y)).normalized()
    return Matrix.Translation(P) @ Matrix((y.cross(z), y, z)).transposed().to_4x4()


# ------------------------------------------------------------ chu kỳ bước, bàn chân trụ khoá đất, gót chạm trước, mũi rời sau
def her(a, va, b, vb, s):
    s2, s3 = s * s, s * s * s
    return a * (2 * s3 - 3 * s2 + 1) + va * (s3 - 2 * s2 + s) + b * (3 * s2 - 2 * s3) + vb * (s3 - s2)


class Buoc:
    """Chân đi bộ: b = Buoc(); trong ham(d, f): d.doi('Root', (0, b.y(t), 0)); đặt hông; b.dat(d, t). t chạy 0..1 cho một chu kỳ hai bước.
    sai: quãng một chu kỳ (m); tru: phần thời gian chân chạm đất; quay: mũi chân xoay vào so với lúc nghỉ (độ); hep: dời chân vào trong (m); nhac: nhấc cao khi vung.
    Máy khổng lồ thì đi chậm: chu kỳ tăng theo căn bậc hai của chiều cao (người 1,75 m khoảng 1,1 giây, 49 m khoảng 4,8 giây)."""

    def __init__(s, sai=None, tru=0.62, quay=9.0, hep=None, nhac=None, vung=None, dat_truoc=None, chuc=33.0, got=10.0):
        L = CHAN_DAI
        s.sai, s.tru, s.nhac, s.vung = sai or 1.12 * L, tru, nhac or 0.073 * L, 0.024 * L if vung is None else vung
        s.dat_truoc, s.chuc, s.got = dat_truoc or 0.36 * L, chuc, got
        s.K = {}
        P = {k: [] for k in 'RL'}
        for o in bpy.data.objects:                          # gót: các đỉnh đế sau cùng của bàn chân
            if o.type == 'MESH' and o.get('bone', o.parent_bone) in ('Foot.R', 'Foot.L'):
                m = o.matrix_world
                P[o.get('bone', o.parent_bone)[-1]] += [m @ v.co for v in o.data.vertices if (m @ v.co).z < 0.012 * L]
        for k in 'RL':
            R, dx = Rz(quay * G[k]), V(((0.032 * L if hep is None else hep) * G[k], 0, 0))
            q = lambda p: CO[k] + R @ (V(p) - CO[k]) + dx
            y = sorted(P[k], key=lambda p: -p.y)[:max(1, len(P[k]) // 12)]
            g = sum(y, V()) / len(y) if y else CO[k] * 1.0
            g.z = 0.002 * L
            h = R @ ((D0.nghi[f'Toe.{k}'] if co_xuong(f'Toe.{k}') else D0.nghi[f'Foot.{k}']).to_3x3() @ V((1, 0, 0)))
            s.K[k] = dict(R=R, co=q(CO[k]), mui=q(MUI[k]), got=q(g), truc=h if h.x > 0 else -h)

    def y(s, t):
        return -s.sai * t

    def pha(s, k, ph):
        """Bàn chân k ở pha ph (0 = gót chạm đất): (cổ chân so với điểm đặt, góc chúc của bàn, góc mũi)."""
        q, T, S = s.K[k], s.tru, s.sai

        def tru(p):
            if p < 0.08:
                a = -s.got * (1 - p / 0.08) ** 1.7
                return q['got'] + Matrix.Rotation(math.radians(a), 3, q['truc']) @ (q['co'] - q['got']), a, 0.0
            a = s.chuc * max(0.0, (p - 0.36) / (T - 0.36)) ** 1.8
            return q['mui'] + Matrix.Rotation(math.radians(a), 3, q['truc']) @ (q['co'] - q['mui']), a, a
        if ph <= T:
            return tru(ph)
        u, L, e = (ph - T) / (1 - T), 1 - T, 0.004
        (p0, a0, _), (p1, a1, _), (r0, b0, _), (r1, b1, _) = tru(T), tru(T - e), tru(0), tru(e)
        r0, r1 = r0 + V((0, -S, 0)), r1 + V((0, -S, 0))
        va, vb = (p0 - p1) / e * L, (r1 - r0) / e * L
        P = V([her(p0[i], va[i], r0[i], vb[i], u) for i in range(3)])
        P.z += s.nhac * sin(pi * u) ** 1.5
        P.x += s.vung * G[k] * sin(pi * u)                  # vung nhẹ vào trong, qua sát chân trụ
        return P, her(a0, (a0 - a1) / e * L * 0.55, b0, (b1 - b0) / e * L * 0.2, u), a0 * (1 - em((u - 0.12) / 0.5))

    def dat(s, d, t, goi=0.12):
        for k in 'RL':
            le = 0.0 if k == 'R' else 0.5
            n = math.floor(t + le + 1e-9) - le
            p, a, m = s.pha(k, (t + le) % 1.0)
            q = s.K[k]
            d.chan(k, p + V((0, -s.sai * n - s.dat_truoc, 0)), Matrix.Rotation(math.radians(a), 3, q['truc']) @ q['R'], (-goi * G[k], -1, 0))
            if co_xuong(f'Toe.{k}'):
                d.xoay(f'Toe.{k}', m)

    def than(s, d, t, khung, nang=1.0):
        """Hông dồn sang chân trụ, nhấp nhô hai lần mỗi chu kỳ, dư chấn sau mỗi lần chạm đất; vai xoay ngược hông."""
        L, w = CHAN_DAI, 2 * pi * t
        nay = sum(rung((t * khung) % (khung / 2) + j * khung / 2) for j in range(3)) * nang
        d.doi('Root', (0, s.y(t), 0))
        d.doi('Hips', (-0.067 * L * sin(w - 0.38), 0.008 * L * sin(2 * w), (-0.028 - 0.017 * cos(2 * w - 0.70) - 0.004 * nay) * L))
        d.xoay('Hips', 2.0 + 0.8 * cos(2 * w), 7.5 * cos(w), -2.4 * sin(w - 0.38))
        for n, x, y, z in (('Spine', 1.5 + 0.5 * nay, -6.0 * cos(w - 0.10), 1.7 * sin(w - 0.45)), ('Chest', -1.0 + 0.9 * cos(2 * w - 1.0) + 0.4 * nay, -7.5 * cos(w - 0.18), 1.5 * sin(w - 0.55)),
                           ('Neck', 0, 2.8 * cos(w - 0.15), -0.5 * sin(w - 0.5)), ('Head', 0.5 - 0.8 * cos(2 * w - 1.2) - 0.6 * nay, 2.8 * cos(w - 0.2), -0.4 * sin(w - 0.5))):
            if co_xuong(n):
                d.xoay(n, x, y, z)
        return nay

    def tay_danh(s, d, t, k='L', nay=0.0):
        """Tay không cầm gì đánh ngược chân cùng bên."""
        c = cos(2 * pi * t - 0.25) * (1 if k == 'L' else -1)
        c2 = cos(2 * pi * t - 0.65) * (1 if k == 'L' else -1)
        d.ben('Clavicle', k, 1.0 + 0.5 * nay, 0, 3.0 * c)
        d.ben('UpperArm', k, 4 + 19 * c, 4, -7)
        d.ben('Forearm', k, 26 + 13 * c2)
        if co_xuong(f'ForearmRoll.{k}'):
            d.ben('ForearmRoll', k, 0, 14)
        d.ben('Hand', k, 4 + 3 * c2, 0, 2)
        ngon(d, k, pha(THA, NAM_DAM, 0.5))


def rung(tau, T=10.0):
    """Dư chấn tắt dần sau cú chạm (khung)."""
    return math.exp(-tau / T) * sin(tau * 0.85) if tau >= 0 else 0.0


# ------------------------------------------------------------ bài kiểm khớp tự sinh từ giới hạn góc
def bai_kiem(giay=0.9, phan=0.85):
    """Trả (số khung, ham): lần lượt từng khớp chính chạy từ 0 tới `phan` hai đầu giới hạn rồi về 0, hai bên cùng lúc. Bàn chân không khoá đất, dùng để soi khớp."""
    ds = []
    for n in ('Spine', 'Chest', 'Neck', 'Head', 'Clavicle', 'UpperArm', 'Forearm', 'ForearmRoll', 'Hand', 'Thigh', 'Shin', 'Foot', 'Toe'):
        b = n + '.R' if co_xuong(n + '.R') else n
        gh = CAU['gioi_han'].get(b)
        if gh and co_xuong(b):
            ds += [(n, b != n, k, tuple(gh[k])) for k in 'xyz' if gh.get(k) and gh[k][1] - gh[k][0] > 1]
    N = int(giay * 30)

    def ham(d, f):
        i, t = divmod(f - 1, N)
        t /= N
        if i < len(ds):
            n, doi, k, (lo, hi) = ds[i]
            a = moc([(0, 0), (0.3, hi * phan), (0.7, lo * phan), (1, 0)])(t)
            d.doi('Hips', (0, 0, 0))
            (d.hai if doi else d.xoay)(n, **{k: a})
        if ds and i >= len(ds):                            # cuối bài: nắm và xoè tay
            u = moc([(0, 0), (0.35, 1), (0.6, 0), (0.8, -1), (1, 0)])(t)
            for s in 'RL':
                ngon(d, s, pha(THA, NAM_DAM, u) if u >= 0 else pha(THA, XOE, -u))
    return N * (len(ds) + 1) + 1, ham
