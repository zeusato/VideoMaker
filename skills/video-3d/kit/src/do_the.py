"""Dò thế cầm vật dài bằng hai tay: cho trước dáng thân và hướng vật mong muốn, tìm vị trí tay, hướng khuỷu, đòn vai, góc nghiêng thân
sao cho mọi khớp nằm trong giới hạn, tay với tới, vật và cánh tay không chạm người. Bình phương tối thiểu Levenberg–Marquardt, thuần toán, không cần depsgraph.

    c = CoThe(rig, d, obs, theo, vat='Xương vật')  # khối của vật, cẳng tay, bàn tay và điểm mẫu của thân
    x, r = lm(ham, x0)                            # ham trả véc-tơ phần dư
    x, r = nhieu_dau(ham, x0, rai, n=24)          # thử nhiều điểm đầu rồi tinh chỉnh

Khối là chồng hộp theo từng lát dọc xương (đo từ lưới thật), nên khoảng cách điểm tới khối tính rất nhanh."""
import math
import numpy as np
from cau_hinh import CO_
from mathutils import Matrix, Vector as V, Quaternion as Q

np4 = lambda m: np.fromiter((v for r in m for v in r), 'f8', 16).reshape(4, 4)


class Khoi:
    """Chồng hộp theo trục Y của một hệ: mỗi lát giữ khoảng x, z của lưới."""

    def __init__(s, P, buoc=None, y0=None, y1=None):
        buoc = buoc or 0.5 * CO_
        y0 = P[:, 1].min() if y0 is None else y0
        y1 = P[:, 1].max() if y1 is None else y1
        n = max(1, int(math.ceil((y1 - y0) / buoc)))
        i = np.floor((P[:, 1] - y0) / (y1 - y0) * n).astype(int)
        s.y0, s.y1, s.n = y0, y1, n
        s.lo, s.hi = np.full((n, 2), np.nan), np.full((n, 2), np.nan)
        for k in range(n):
            q = P[np.abs(i - k) <= (0 if (i == k).any() else 1)][:, [0, 2]]
            if len(q):
                s.lo[k], s.hi[k] = q.min(0), q.max(0)
        for a in (s.lo, s.hi):                              # lát không có đỉnh: lấy lát gần nhất
            for c in (0, 1):
                m = np.isnan(a[:, c])
                a[m, c] = np.interp(np.flatnonzero(m), np.flatnonzero(~m), a[~m, c])

    def cach(s, P):
        """Khoảng cách (m) từ các điểm tới khối; bên trong thì âm theo độ sâu ngang."""
        k = np.clip(((P[..., 1] - s.y0) / (s.y1 - s.y0) * s.n).astype(int), 0, s.n - 1)
        q = P[..., [0, 2]]
        a, b = s.lo[k] - q, q - s.hi[k]
        g = np.maximum(a, b)
        dy = np.maximum(0, np.maximum(s.y0 - P[..., 1], P[..., 1] - s.y1))
        ng = np.sqrt((np.maximum(0, g) ** 2).sum(-1) + dy ** 2)
        return np.where(ng > 0, ng, g.max(-1))


class CoThe:
    """Điểm mẫu của từng cụm và các khối cần giữ khoảng hở."""

    def __init__(s, rig, d, obs, theo, vat, mau=150, hat=3):
        """obs: đối tượng lưới gắn xương; theo: bảng cụm chạy theo khớp {gốc tên: (xương dẫn, tỉ lệ, ...)}; vat: xương của vật cầm."""
        s.d, s.vat, s.theo = d, vat, theo
        r = np.random.default_rng(hat)
        s.P, day = {}, {}
        W = rig.matrix_world.inverted()
        for o in obs:
            x = o.parent_bone or o.get('bone')
            if x not in d.nghi:
                continue
            c = np.empty(len(o.data.vertices) * 3, 'f4')
            o.data.vertices.foreach_get('co', c)
            A = np4(d.nghi[x].inverted() @ W @ o.matrix_world)
            c = c.reshape(-1, 3) @ A[:3, :3].T + A[:3, 3]
            day.setdefault(x, []).append(c)
        s.day = {x: np.concatenate(v) for x, v in day.items()}
        for x, c in s.day.items():
            u = np.unique(np.round(c / (0.35 * CO_)), axis=0) * 0.35 * CO_
            s.P[x] = u[r.choice(len(u), min(mau, len(u)), replace=False)]
        s.khoi, s.cap = {}, []

    def them_khoi(s, x, buoc=None, tu=None, den=None):
        c = s.day[x]
        s.khoi[x] = Khoi(c, buoc, tu, den)

    def them_cap(s, k, ds, le=0.35):
        """Giữ khối k cách các cụm ds ít nhất `le` mét (số viết cho mẫu 49 m, tự nhân theo cỡ)."""
        le = le * CO_
        ds = [x for x in ds if x in s.P and x != k]
        if not ds:
            return
        n = max(len(s.P[x]) for x in ds)
        G = np.stack([s.P[x][np.arange(n) % len(s.P[x])] for x in ds])
        s.cap.append((k, ds, G, np.full(len(ds), le)))

    def ma(s, n, Gm=None):
        """Ma trận cụm n; các cụm che khớp tính theo bảng `theo`, vật cầm lấy Gm."""
        if n == s.vat:
            return Gm
        return s.d.that(n, s.theo) if n.split('.')[0] in s.theo else s.d.M(n)

    def moc_nghi(s, Gm):
        """Cặp vốn đã sát nhau lúc nghỉ thì lấy khoảng hở lúc nghỉ làm mức cho phép."""
        kq = s.do(Gm)
        for (k, ds, G, le), c in zip(s.cap, kq):
            le[:] = np.minimum(le, c - 0.05 * CO_)

    def do(s, Gm):
        M, ra = {}, []
        lay = lambda n: M.setdefault(n, np4(s.ma(n, Gm))) if n not in M else M[n]
        for k, ds, G, le in s.cap:
            I = np.linalg.inv(lay(k))
            T = np.stack([I @ lay(x) for x in ds])
            q = np.einsum('nij,nkj->nki', T[:, :3, :3], G) + T[:, None, :3, 3]
            ra.append(s.khoi[k].cach(q).min(1))
        return ra

    def pham(s, Gm):
        """Phần thiếu của khoảng hở ở từng cặp (m, 0 là đạt)."""
        return np.concatenate([np.maximum(0, le - c) for (k, ds, G, le), c in zip(s.cap, s.do(Gm))])

    def bao(s, Gm, n=6):
        v = [(round(float(c[i]), 2), k, x) for (k, ds, G, le), c in zip(s.cap, s.do(Gm)) for i, x in enumerate(ds) if c[i] < le[i]]
        return sorted(v)[:n]


def lm(ham, x0, vong=30, eps=1e-3, dung=1e-5):
    """Levenberg–Marquardt với đạo hàm số. Biến nên cùng cỡ (mét, chục độ)."""
    x = np.array(x0, 'f8')
    r = ham(x)
    c, lam = r @ r, 1e-2
    for _ in range(vong):
        J = np.empty((len(r), len(x)))
        for i in range(len(x)):
            y = x.copy()
            y[i] += eps
            J[:, i] = (ham(y) - r) / eps
        A, b = J.T @ J, -J.T @ r
        ok = False
        for _ in range(7):
            dx = np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-6), b)
            m = np.abs(dx).max()
            y = x + (dx if m < 1.5 else dx * 1.5 / m)
            ry = ham(y)
            if ry @ ry < c:
                giam = c - ry @ ry
                x, r, c, lam, ok = y, ry, ry @ ry, max(lam * 0.3, 1e-7), True
                break
            lam *= 5
        if not ok or giam < dung:
            break
    return x, r


def nhieu_dau(ham, x0, rai, n=24, tho=8, tinh=40, giu=3, hat=5):
    """Thử n điểm đầu (x0 + nhiễu đều trong ±rai), chạy thô, giữ vài nghiệm tốt nhất rồi chạy tinh."""
    g = np.random.default_rng(hat)
    x0, rai = np.array(x0, 'f8'), np.array(rai, 'f8')
    ds = []
    for i in range(n):
        x, r = lm(ham, x0 + (g.uniform(-1, 1, len(x0)) * rai if i else 0), tho)
        ds.append((float(r @ r), tuple(x)))
    ds.sort()
    kq = [lm(ham, x, tinh) for _, x in ds[:giu]]
    return min(kq, key=lambda a: a[1] @ a[1])
