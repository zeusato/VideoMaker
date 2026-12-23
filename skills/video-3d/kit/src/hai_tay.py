"""Thế cầm vật dài bằng hai tay và cả đường đánh, giải bằng bình phương tối thiểu trên rig thật. Dữ liệu của đòn (thế mốc, giờ từng kênh, khoảng hở) khai trong don.py.
blender -b work/rap.blend --python-exit-code 1 -P hai_tay.py -- the=G,T,F [n=20]     dò từng thế mốc -> work/don_<mốc>.json, xem bằng xem_the.py
blender -b work/rap.blend --python-exit-code 1 -P hai_tay.py -- duong [tho=5] [tiep]  giải cả đường -> src/don.json; soat: chỉ soát lại đường đã giải
Mốc: G thế thủ, T vung hết đà, M giữa đường (tự tính), F tới đích. Số đo mét và độ, hệ rig: mặt nhìn −Y, phải là −X. `doc` là hướng cán về đầu vật, `canh` là phía lưỡi.
Hàm cho hanh_dong.py: ng = Nguoi(rig, D0); ng.d = d; dat(ng, DON['G']) hoặc dat(ng, DON['khung'][f - 1]) với DON = json của src/don.json."""
import bpy, sys, json, math, time, os, subprocess, shutil
import numpy as np
from pathlib import Path
from mathutils import Matrix, Vector as V, Quaternion as Q
SRC = Path(__file__).resolve().parent
sys.path.insert(0, str(SRC))
from tu_the import Dang, em, moc
from cau_hinh import CO_ as U, opt, rig_, vat, theo, co_mot
import don
from don import MOC, GIO, TRAI, DAU, GOC_VAI, than_luc
RAD = math.radians
G_ = {'R': 1, 'L': -1}
R3 = lambda a, t: Matrix.Rotation(RAD(a), 3, t)

class Nguoi:
    """Đặt thân theo mốc rồi giải hai tay bám cán."""

    def __init__(s, rig, d=None):
        d = s.d = d or Dang(rig)
        cho = s.cho = vat(rig)[1]
        s.CO = {k: d.nghi[f'Foot.{k}'].translation.copy() for k in 'RL'}
        s.MUI = {k: d.nghi[f'Toe.{k}'].translation.copy() for k in 'RL'}
        s.NG = {}
        for k in 'RL':
            t = d.nghi[f'Toe.{k}'].to_3x3() @ V((1, 0, 0))
            s.NG[k] = t if t.x > 0 else -t
        g = Matrix.Scale(-1, 4, V((1, 0, 0)))
        s.CAM = {'R': d.nghi['Hand.R'].inverted() @ d.nghi[cho], 'L': d.nghi['Hand.L'].inverted() @ (g @ d.nghi[cho] @ g)}
        s.CAM = {k: m.inverted() for k, m in s.CAM.items()}

    def chan(s, k, b, nhin_goi=0.0):
        """b = (x, y cổ chân lúc bàn chân phẳng, nhấc, xoay ra trái, chúc mũi, kiễng gót quanh khớp mũi)."""
        x, y, z, a, c, kg = b
        R, t = R3(a, 'Z'), None
        t = R @ s.NG[k]
        co = V((x, y, s.CO[k].z))
        m = co + R @ (s.MUI[k] - s.CO[k])
        co = m + R3(kg, t) @ (co - m) + V((0, 0, z))
        s.d.chan(k, co, R3(c, t) @ R3(kg, t) @ R, R3(a * 0.85 + nhin_goi, 'Z') @ V((-0.30 * G_[k], -1, 0)))
        s.d.xoay(f'Toe.{k}', kg)

    def than(s, b):
        d = s.d
        d.doi('Hips', b['h'])
        for n, k in (('Hips', 'H'), ('Spine', 'S'), ('Chest', 'C')):
            d.xoay(n, *b[k])
        for k in 'RL':
            s.chan(k, b[k], b.get('goi' + k, 0.0))

    def nhin(s, xoay=0.0, cui=3.0, chia=0.45):
        """Đầu nhìn về hướng cho trước trong cảnh, cổ gánh một phần, kẹp trong giới hạn."""
        d = s.d
        Rt = R3(xoay, 'Z') @ R3(cui, 'X') @ d.nghi['Head'].to_3x3()
        d.xoay('Neck'), d.xoay('Head')
        q = (d.M('Head').to_3x3().transposed() @ Rt).to_quaternion()
        d.r['Neck'] = Q().slerp(q, chia)
        d._m = {}
        d.huong('Head', Rt)
        for n in ('Neck', 'Head'):
            g = d.goc(n)
            d.xoay(n, *(max(d.gh[n][k][0] + 1, min(d.gh[n][k][1] - 1, a)) for k, a in zip('xyz', g)))

    def khuyu(s, k, tay, lech):
        """Hướng khuỷu: xuống, ra ngoài, ra sau theo ngực, rồi xoay `lech` độ quanh trục vai–tay."""
        d = s.d
        K = (d.M('Chest') @ d.nghi['Chest'].inverted()).to_3x3()
        r = K @ V((-0.5 * G_[k], 0.55, -0.7))
        g = (V(tay) - (d.M(f'Clavicle.{k}') @ d.rel[f'UpperArm.{k}']).translation).normalized()
        return Matrix.Rotation(RAD(lech), 3, g) @ (r - g * r.dot(g)).normalized()

    def hai_tay(s, Gm, xoayL, kR, kL, trai=TRAI, chi='RL'):
        for k in chi:
            T = Gm if k == 'R' else Gm @ Matrix.Translation((0, trai, 0)) @ Matrix.Rotation(RAD(xoayL), 4, 'Y')
            H = T @ s.CAM[k]
            s.d.tay(k, H.translation, H.to_3x3(), s.khuyu(k, H.translation, kR if k == 'R' else kL))


def khung_vat(P, doc, canh):
    y = V(doc).normalized()
    z = V(canh)
    z = (z - y * z.dot(y)).normalized()
    return Matrix.Translation(P) @ Matrix((y.cross(z), y, z)).transposed().to_4x4()


def nghieng(Gm, x):
    """Lệch nhỏ của vật trong hệ riêng: x = (dời 3, ngả 2, lăn 1), mét (nhân theo cỡ mẫu) và chục độ."""
    return Matrix.Translation(V(x[:3]) * U) @ Gm @ Matrix.Rotation(RAD(10 * x[3]), 4, 'X') @ Matrix.Rotation(RAD(10 * x[4]), 4, 'Z') @ Matrix.Rotation(RAD(10 * x[5]), 4, 'Y')


KHOP = [(n + k, n) for n in ('Clavicle', 'UpperArm', 'Forearm', 'ForearmRoll', 'Hand', 'Thigh', 'Shin', 'Foot') for k in ('.R', '.L')] + [(n, n) for n in ('Spine', 'Chest')]
KHAU = [(n + k, n) for n in ('UpperArm', 'ForearmRoll', 'Hand') for k in ('.R', '.L')]


def qua_gioi_han(d, le=3.0, ds=KHOP):
    ra = []
    for n, _ in ds:
        gh = d.gh.get(n, {})
        for a, k in zip(d.goc(n), 'xyz'):
            if k in gh:
                lo, hi = gh[k]
                m = min(le, (hi - lo) * 0.2)
                ra.append(max(0.0, a - (hi - m), (lo + m) - a))
    return ra


def co_the(rig, d):
    """Khối của vật và điểm mẫu của thân; don.cap(c, than, hai) khai những cặp phải giữ hở."""
    from do_the import CoThe
    v = vat(rig)[0]
    obs = [o for o in bpy.data.objects if o.type == 'MESH' and (o.parent_bone or o.get('bone')) and not o.name.startswith(('PT', 'Cap', 'Index', 'Middle', 'Ring', 'Little', 'Thumb', *getattr(don, 'BO', ())))]
    c = CoThe(rig, d, obs, theo(rig), v)
    hai = lambda *n: [f'{a}.{k}' for a in n for k in 'RL']
    c.them_khoi(v)
    don.cap(c, v, hai)
    d.moi()
    c.moc_nghi(d.nghi[v].copy())
    return c


# trọng số giữ gần ý đồ, theo mét hoặc chục độ: hông 3+3, lưng 3, ngực 3, tay phải 3, ngả vật 2, lăn vật 1, xoay tay trái, khuỷu 2, đòn vai 4
GIU = np.array([.30] * 3 + [.5] * 3 + [.5] * 6 + [.10] * 3 + [.45] * 2 + [.22] + [.09] + [.06] * 2 + [.20] * 4)
RAI = np.array([.3] * 3 + [.3] * 9 + [3.0] * 3 + [1.0] * 2 + [2.0] + [4.0] + [3.0] * 2 + [.6] * 4)


def dat(ng, b, x=None):
    """Đặt cả người theo mốc b cộng véc-tơ biến x (25 số), trả ma trận vật. Mốc đã gộp mang sẵn Q (hướng vật), tay (xoay tay trái, hai khuỷu), don (đòn vai)."""
    d = ng.d
    d.moi()
    x = np.zeros(25) if x is None else x
    q = dict(b, h=tuple(p + e * U for p, e in zip(b['h'], x[0:3])))
    for k, i in (('H', 3), ('S', 6), ('C', 9)):
        q[k] = tuple(p + 10 * e for p, e in zip(b[k], x[i:i + 3]))
    ng.than(q)
    ng.nhin()
    don, tay = b.get('don', (0, 0, 0, 0)), b.get('tay', (0, 0, 0))
    for k, i in (('R', 0), ('L', 2)):
        d.ben('Clavicle', k, don[i] + 10 * x[21 + i], 0, don[i + 1] + 10 * x[22 + i])
    G0 = Matrix.Translation(b['P']) @ Q(b['Q']).to_matrix().to_4x4() if 'Q' in b else khung_vat(b['P'], b['doc'], b['canh'])
    Gm = nghieng(G0, x[12:18])
    ng.hai_tay(Gm, *(a + 10 * e for a, e in zip(tay, x[18:21])))
    return Gm


def gop(ng, b, x):
    """Gộp nghiệm x vào mốc b thành mốc đầy đủ (dữ liệu thuần, ghi được ra json)."""
    Gm = dat(ng, b, x)
    q = {k: [float(a) for a in b[k]] for k in 'RL'}
    q['h'] = [float(p + e * U) for p, e in zip(b['h'], x[0:3])]
    for k, i in (('H', 3), ('S', 6), ('C', 9)):
        q[k] = [float(p + 10 * e) for p, e in zip(b[k], x[i:i + 3])]
    q['P'], q['Q'] = list(Gm.translation), list(Gm.to_quaternion())
    q['tay'] = [float(a + 10 * e) for a, e in zip(b.get('tay', (0, 0, 0)), x[18:21])]
    q['don'] = [float(a + 10 * e) for a, e in zip(b.get('don', (0, 0, 0, 0)), x[21:25])]
    return q


def ham_moc(ng, c, b, giu=GIU, x_moc=None):
    x_moc = np.zeros(25) if x_moc is None else x_moc
    giu = giu.copy()
    giu[12:15] = b.get('wP', giu[12])
    kh, km = b.get('kh', (180, 180)), b.get('km', (-9, -9))

    def f(x):
        Gm = dat(ng, b, x)
        d = ng.d
        hut = [4.0 * v / U for v in d.du.values()]
        dat_ = [1.5 * max(0.0, 0.6 - (Gm @ p).z / U) for p in DAU] + [0.03 * max(0.0, d.goc(f'Forearm.{k}')[0] - g, m - d.goc(f'Forearm.{k}')[0]) for k, g, m in zip('RL', kh, km)]
        if b.get('vt'):                                    # lưỡi cắt nhìn về hướng vung: lệch quá 8 độ thì phạt, theo tốc độ
            y, v = Gm.to_3x3().col[1], V(b['vt'])
            toc = v.length
            v = v - y * v.dot(y)
            dat_.append(0.028 * min(1.0, toc / (45 * U)) * max(0.0, math.degrees(v.angle(Gm.to_3x3().col[2], 0.0)) - 8))
        else:
            dat_.append(0.0)
        dat_ += [0.06 * max(0.0, 9 - d.goc(f'Shin.{k}')[0]) for k in 'RL']
        return np.concatenate([giu * (x - x_moc), np.array(qua_gioi_han(d)) * 0.22, hut, dat_, 2.5 * c.pham(Gm) / U])
    return f


def bao_cao(ng, c, ten, b, x, r):
    Gm = dat(ng, b, x)
    d = ng.d
    v = {k: (a, g) for k, (a, g) in d.vuot().items()}
    print(f'{ten}: giá {r @ r:.3f}; vượt giới hạn {v}; hụt {max(abs(q) for q in d.du.values()) * 1000:.0f} mm; chạm {c.bao(Gm)}', flush=True)
    print('   tay phải', [round(q, 1) for q in Gm.translation], 'dọc', [round(q, 2) for q in Gm.to_3x3().col[1]], 'lưỡi', [round(q, 2) for q in Gm.to_3x3().col[2]], 'biến', [round(float(q), 2) for q in x], flush=True)
    for n in ('Clavicle.R', 'UpperArm.R', 'Forearm.R', 'ForearmRoll.R', 'Hand.R', 'Clavicle.L', 'UpperArm.L', 'Forearm.L', 'ForearmRoll.L', 'Hand.L'):
        print('    ', n, [round(a) for a in d.goc(n)], end='')
    print(flush=True)


# ================================================================== cả đường đánh
FPS, SO = 30, don.SO                                        # khung 1 và khung cuối cùng một thế
_u = np.linspace(0, 1, 401)
_v = _u ** 1.9 * (1 - _u) ** 0.95
_s = np.concatenate([[0], np.cumsum((_v[1:] + _v[:-1]) / 2)])
VUT = lambda u: float(np.interp(u, _u, _s / _s[-1]))        # nhịp vung: tăng tốc dài, đỉnh tốc độ ở hai phần ba đường, hãm gấp
def doan(t, g, nhip=em):
    """Trả (thế đầu, thế cuối, phần đường đi) tại giờ t cho một kênh có sáu mốc g."""
    if t <= g[1]:
        return 'G', 'T', em((t - g[0]) / (g[1] - g[0]))
    if t <= g[3]:
        return 'T', 'F', nhip(min(1, max(0, (t - g[2]) / (g[3] - g[2]))))
    return 'F', 'G', em((t - g[4]) / (g[5] - g[4]))


def tay_luc(ng, K, b, t):
    """Vật và hai tay tại giờ t. Chỗ tay nội suy theo cung quanh vai trong hệ ngực, hướng vật theo cung lớn nhất nối hai mốc."""
    a, z, s = doan(t, GIO['vat'], VUT)
    ng.d.moi()
    ng.than(b)
    N = ng.d.M('Chest') @ ng.d.nghi['Chest'].inverted()
    A, B = K[a], K[z]
    if a == 'T' and 'M' in K:                               # qua mốc giữa: đường bậc hai theo phần góc đã quét
        L = ((1 - s) * (1 - 2 * s), 4 * s * (1 - s), s * (2 * s - 1))
        tron = lambda k: [sum(w * v for w, v in zip(L, q)) for q in zip(A[k], K['M'][k], B[k])]
        r = V(tron('Pc'))
    else:
        tron = lambda k: [p + (q - p) * s for p, q in zip(A[k], B[k])]
        u, v = V(A['Pc']) - GOC_VAI, V(B['Pc']) - GOC_VAI
        g = u.angle(v)
        w = u.normalized().slerp(v.normalized(), s, u.normalized()) if g > 1e-4 else u.normalized()
        r = GOC_VAI + w * (u.length + (v.length - u.length) * s)
    qa, qb = Q(A['Q']), Q(B['Q'])
    if qa.dot(qb) < 0:
        qb = -qb
    q = qa.slerp(qb, s)
    them = don.them(t)                                      # vươn thêm ở đỉnh, lún thêm sau khi vật dừng (độ, quanh trục quét)
    ax = K['truc']
    q = Q(V(ax), math.radians(them)) @ q
    return dict(b, P=list(N @ r), Q=list(q), tay=tron('tay'), don=tron('don'))


def nap(ng, K):
    """Thêm chỗ tay trong hệ ngực và trục quét của đòn."""
    for k, m in K.items():
        if k == 'truc':
            continue
        ng.d.moi()
        ng.than(m)
        m['Pc'] = list((ng.d.M('Chest') @ ng.d.nghi['Chest'].inverted()).inverted() @ V(m['P']))
    a, b = Q(K['T']['Q']), Q(K['F']['Q'])
    q = b @ a.inverted()
    if q.w < 0:
        q = -q
    K['truc'] = list(q.axis)
    return math.degrees(q.angle)


def dao_ham(h, x):
    """Phần dư và đạo hàm số của một nút."""
    r = h(x)
    J = np.empty((len(r), len(x)))
    for j in range(len(x)):
        y = x.copy()
        y[j] += 1e-3
        J[:, j] = (h(y) - r) / 1e-3
    return r, J


def tho_viec(k, m, kho, hs, B):
    """Tiến trình phụ: chờ x<v>.npz, tính đạo hàm các nút k, k+m, k+2m..., ghi j<v>_<k>.npz; gặp tệp 'het' thì thôi."""
    v, cuoi = 0, time.time()
    while not (kho / 'het').exists() and time.time() - cuoi < 300:
        f = kho / f'x{v}.npz'
        if not f.exists():
            time.sleep(0.01)
            continue
        z = np.load(f)
        X, vt, co = z['X'], z['vt'], z['co']
        for b, a, q in zip(B, vt, co):
            b['vt'] = tuple(a) if q else None
        ds = list(range(k, len(B), m))
        kq = [dao_ham(hs[i], X[i]) for i in ds]
        np.savez(kho / f'_j{v}_{k}.npz', ds=ds, R=[a for a, _ in kq], J=[a for _, a in kq])
        os.replace(kho / f'_j{v}_{k}.npz', kho / f'j{v}_{k}.npz')
        v, cuoi = v + 1, time.time()


def ca_duong(ng, c, B, X, tn, co_dinh=(0, -1), lam_t=1.6, vong=10, ghi_=print, luu=None, tho=0, kho=None):
    """Giải mọi nút cùng lúc: phần dư từng nút cộng phạt gia tốc giữa các nút (Gauss–Newton có hãm trên cả đường)."""
    n, m = X.shape
    hs = [ham_moc(ng, c, b) for b in B]
    khoa = {i % n for i in co_dinh}
    D = np.zeros((n - 2, n))
    for i in range(n - 2):                                  # gia tốc trên lưới nút không đều, quy về bước 0,1 giây
        a, b = tn[i + 1] - tn[i], tn[i + 2] - tn[i + 1]
        D[i, i:i + 3] = np.array([1 / a, -1 / a - 1 / b, 1 / b]) * 0.02 / (a + b)
    S = lam_t ** 2 * D.T @ D
    R = [h(x) for h, x in zip(hs, X)]
    gia = lambda R, X: sum(float(r @ r) for r in R) + float((X * (S @ X)).sum())
    mu = 1e-2
    tu_do = np.array([i not in khoa for i in range(n)])
    for v in range(vong):
        # hướng vung của mũi vật trên đường hiện tại, cập nhật mỗi vòng
        mui = [nghieng(Matrix.Translation(b['P']) @ Q(b['Q']).to_matrix().to_4x4(), x[12:18]) @ don.MUI for b, x in zip(B, X)]
        for i in range(1, n - 1):
            B[i]['vt'] = tuple((mui[i + 1] - mui[i - 1]) / (tn[i + 1] - tn[i - 1])) if GIO['vat'][2] < tn[i] < GIO['vat'][3] else None
        R = [h(x) if t else r for h, x, t, r in zip(hs, X, tu_do, R)]
        c0 = gia(R, X)
        A, g = np.kron(S, np.eye(m)), (S @ X).ravel()
        if tho:                                             # chia việc cho các tiến trình phụ, mỗi vòng đổi qua tệp
            np.savez(kho / f'_x{v}.npz', X=X, vt=[b.get('vt') or (0, 0, 0) for b in B], co=[bool(b.get('vt')) for b in B])
            os.replace(kho / f'_x{v}.npz', kho / f'x{v}.npz')
            JJ = {}
            for k in range(tho):
                f, t1 = kho / f'j{v}_{k}.npz', time.time()
                while not f.exists():
                    time.sleep(0.01)
                    if time.time() - t1 > 200:
                        raise TimeoutError(f'tiến trình phụ {k} không trả kết quả')
                z = np.load(f)
                JJ.update(zip(z['ds'].tolist(), z['J']))
        else:
            JJ = {i: dao_ham(hs[i], X[i])[1] for i in range(n) if tu_do[i]}
        for i in range(n):
            if not tu_do[i]:
                continue
            J = JJ[i]
            k = slice(i * m, i * m + m)
            A[k, k] += J.T @ J
            g[k] += J.T @ R[i]
        f = np.repeat(tu_do, m)
        A, g = A[np.ix_(f, f)], g[f]
        ok = False
        for _ in range(6):
            dx = np.zeros(n * m)
            dx[f] = np.linalg.solve(A + mu * np.diag(np.diag(A) + 1e-6), -g)
            dx = np.clip(dx, -1.2, 1.2).reshape(n, m)
            Y = X + dx
            RY = [h(x) if t else r for h, x, t, r in zip(hs, Y, tu_do, R)]
            c1 = gia(RY, Y)
            if c1 < c0:
                giam, X, R, c0, mu, ok = c0 - c1, Y, RY, c1, max(mu * 0.3, 1e-7), True
                break
            mu *= 6
        ghi_(f'  vòng {v}: giá {c0:.3f}, hãm {mu:.1e}', flush=True)
        if luu:
            np.save(luu, X)
        if not ok or giam < 1e-3 * c0:
            break
    return X, R


def noi(tn, X, t):
    """Nội suy bậc ba tự nhiên từng cột của X (nút tn) tại các giờ t."""
    n, h = len(tn), np.diff(tn)
    A, r = np.eye(n), np.zeros_like(X)
    for i in range(1, n - 1):
        A[i, i - 1:i + 2] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]
        r[i] = 6 * ((X[i + 1] - X[i]) / h[i] - (X[i] - X[i - 1]) / h[i - 1])
    M = np.linalg.solve(A, r)
    k = np.clip(np.searchsorted(tn, t, 'right') - 1, 0, n - 2)
    a, b, w = (tn[k + 1] - t)[:, None], (t - tn[k])[:, None], h[k][:, None]
    return M[k] * a ** 3 / (6 * w) + M[k + 1] * b ** 3 / (6 * w) + (X[k] / w - M[k] * w / 6) * a + (X[k + 1] / w - M[k + 1] * w / 6) * b


def soat(ng, c, ra):
    """Soát từng khung của đường đã giải: vượt giới hạn, hụt tay, chạm người, khớp nhảy, cạnh trước có dẫn hướng vung không."""
    vuot, hut, cham, nhay, truoc, mui, goi = {}, 0, {}, {}, None, [], []
    for i, q in enumerate(ra):
        Gm = dat(ng, q)
        d = ng.d
        for a, (g, gh) in d.vuot().items():
            v = max(gh[0] - g, g - gh[1])
            if v > vuot.get(a, (0,))[0]:
                vuot[a] = (round(v, 1), i + 1)
        hut = max(hut, max(abs(v) for v in d.du.values()))
        mui.append((Gm @ don.MUI, Gm.to_3x3().col[2].copy(), Gm.to_3x3().col[1].copy()))
        goi.append([round(d.goc(f'Shin.{k}')[0]) for k in 'RL'])
        for v, a, b_ in c.bao(Gm, 30):
            if v < cham.get((a, b_), (9,))[0]:
                cham[a, b_] = (v, i + 1)
        r = {n: v.copy() for n, v in d.r.items()}
        if truoc:
            for n, v in r.items():
                if n in truoc:
                    g = math.degrees(2 * math.acos(min(1, abs(v.dot(truoc[n])))))
                    if g > nhay.get(n, (0,))[0]:
                        nhay[n] = (round(g, 1), i + 1)
        truoc = r
    print('vượt giới hạn', vuot, f'hụt {hut * 1000:.0f} mm')
    print('sát nhất', sorted((v, k, x) for (k, x), v in cham.items())[:12])
    a, z = int(GIO['vat'][2] * FPS), int(GIO['vat'][3] * FPS) + 8
    print(f'gối phải, trái theo khung {a}..{z}:', goi[a:z:3])
    lech = []
    for i in range(1, len(ra) - 1):
        v = (mui[i + 1][0] - mui[i - 1][0]) * FPS / 2
        y = mui[i][2]
        v -= y * v.dot(y)
        lech.append((i + 1, round(v.length), round(math.degrees(v.angle(mui[i][1])) if v.length > 1 else 0)))
    print('mũi vật (khung, tốc độ m/s, lệch hướng cạnh trước so với hướng vung):', lech[a:z:3])
    print('xoay nhanh nhất mỗi khung', sorted(((v, n) for n, v in nhay.items()), reverse=True)[:10])


if __name__ == '__main__':
    from do_the import nhieu_dau, lm
    W = SRC.parent / 'work'
    t0 = time.time()
    rig = rig_(bpy)
    ng = Nguoi(rig)
    c = co_the(rig, ng.d)
    x0 = np.zeros(25)
    for m in [a for a in opt('the', '').split(',') if a]:
        f = ham_moc(ng, c, MOC[m], x_moc=x0)
        x, r = nhieu_dau(f, x0, RAI, n=int(opt('n', '20')), tho=7, tinh=30, giu=2)
        bao_cao(ng, c, m, MOC[m], x, r)
        (W / f"don_{m}{opt('duoi', '')}.json").write_text(json.dumps(gop(ng, MOC[m], x)), encoding='utf8')
        print(f'{time.time() - t0:.0f}s', flush=True)
    if co_mot('duong'):
        K = {m: json.loads((W / f"don_{m}{opt('duoi', '')}.json").read_text(encoding='utf8')) for m in 'GTF'}
        print('góc quét', round(nap(ng, K), 1), 'trục', [round(a, 2) for a in K['truc']], flush=True)
        ts = np.linspace(GIO['vat'][2], GIO['vat'][3], 200)
        tM = float(ts[np.argmin([abs(VUT((t - ts[0]) / (ts[-1] - ts[0])) - 0.5) for t in ts])])
        if opt('M', '') != 'cu':
            b = tay_luc(ng, K, than_luc(K, tM), tM)
            b.update(wP=.12)
            z0 = np.zeros(25)
            f = ham_moc(ng, c, b, x_moc=z0)
            x, r = nhieu_dau(f, z0, RAI * 0.8, n=int(opt('n', '20')), tho=7, tinh=30, giu=2)
            bao_cao(ng, c, f'M lúc {tM:.2f}s', b, x, r)
            (W / 'don_M.json').write_text(json.dumps(gop(ng, b, x)), encoding='utf8')
        K['M'] = json.loads((W / 'don_M.json').read_text(encoding='utf8'))
        K['F']['L'][5], K['F']['R'][1] = MOC['F']['L'][5], MOC['F']['R'][1]
        nap(ng, K)
        nut = np.array([*range(0, 58, 3), *range(59, 95, 2), *range(96, SO, 3)])
        B = [tay_luc(ng, K, than_luc(K, i / FPS), i / FPS) for i in nut]
        fX = W / 'don_X.npy'
        X = np.load(fX) if co_mot('tiep') else np.zeros((len(nut), 25))
        tho, kho = int(opt('tho', '5')), W / '_don'
        if opt('viec', ''):                                 # đây là tiến trình phụ
            a, m = map(int, opt('viec', '').split('/'))
            tho_viec(a, m, kho, [ham_moc(ng, c, b) for b in B], B)
            os._exit(0)
        if tho:
            shutil.rmtree(kho, ignore_errors=True)
            kho.mkdir()
            phu = [subprocess.Popen([bpy.app.binary_path, '-b', bpy.data.filepath, '-t', '1', '--python-exit-code', '1', '-P', __file__, '--', 'duong', 'M=cu', f'viec={i}/{tho}'], stdout=subprocess.DEVNULL) for i in range(tho)]
        try:
            X, R = ca_duong(ng, c, B, X, nut / FPS, vong=int(opt('vong', '9')), luu=fX, tho=tho, kho=kho)
        finally:
            if tho:
                (kho / 'het').write_text('')
                for p in phu:
                    p.wait(60)
                shutil.rmtree(kho, ignore_errors=True)
        xau = sorted(((float(r @ r), int(i) + 1) for r, i in zip(R, nut)), reverse=True)[:6]
        print('nút nặng nhất (giá, khung):', [(round(a, 2), i) for a, i in xau], f'{time.time() - t0:.0f}s', flush=True)
        khung = np.arange(SO)
        Xf = noi(nut / FPS, X, khung / FPS)
        ra = [gop(ng, tay_luc(ng, K, than_luc(K, i / FPS), i / FPS), Xf[i]) for i in khung]
        (SRC / 'don.json').write_text(json.dumps(dict(fps=FPS, G=K['G'], khung=[{k: [round(float(a), 5) for a in v] for k, v in q.items()} for q in ra]), ensure_ascii=False), encoding='utf8')
        soat(ng, c, ra)
        print(f'{time.time() - t0:.0f}s', flush=True)
    if co_mot('soat'):
        soat(ng, c, json.loads((SRC / 'don.json').read_text(encoding='utf8'))['khung'])
