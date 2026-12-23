"""Bộ công cụ sinh vân PBR lặp liền mạch bằng NumPy và Pillow. Mọi độ dài tính bằng MÉT ngoài đời của mẫu, nên vân luôn đúng tỉ lệ:
nứt 0,5 m trên giáp robot 49 m vẫn là nứt 0,5 m dù đổi cỡ ảnh hay cạnh ô.

    v = Van(2048, 8.0, seed=3)                 # ô 8 m, 2048 px
    may = v.nhieu(lon=8, nho=1.5)              # nhiễu mây có bước sóng 1,5..8 m, trung bình 0, lệch chuẩn 1
    v.luu('nga', mau, ao, nham, kim_loai, cao) # ra nga_C, nga_ORM, nga_N; cao tính bằng mét

Hàm vẽ trả mảng 0..1 đã khử răng cưa và tự cuốn mép."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont


def rgb(*c):
    return np.array(c, 'f4') / 255


def mem(a, b, x):
    """Bậc mượt từ a tới b."""
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def tron(a, b, t):
    """Trộn hai màu hoặc hai lớp theo mặt nạ t."""
    a, b = np.asarray(a, 'f4'), np.asarray(b, 'f4')
    t = np.asarray(t, 'f4')
    if t.ndim == 2 and (a.ndim == 3 or b.ndim == 3 or a.shape == (3,) or b.shape == (3,)):
        t = t[..., None]
    return a * (1 - t) + b * t


class Van:
    def __init__(self, n, m, seed=1, out=None, h=None, mh=None):
        """n: số px ngang, m: cạnh ngang (mét); h, mh: chiều dọc nếu ô không vuông."""
        self.w, self.h = n, h or n
        self.m, self.mh = m, mh or m
        self.px = m / n
        self.seed, self.k = seed, 0
        self.out = Path(out) if out else None
        self.fx = (np.fft.fftfreq(self.w) / (self.m / self.w))[None, :].astype('f4')         # chu kỳ mỗi mét
        self.fy = (np.fft.fftfreq(self.h) / (self.mh / self.h))[:, None].astype('f4')

    def rng(self):
        self.k += 1
        return np.random.default_rng((self.seed, self.k))

    # ------------------------------------------------ nhiễu
    def pho(self, amp):
        r = np.fft.fft2(self.rng().standard_normal((self.h, self.w)).astype('f4'))
        q = np.real(np.fft.ifft2(r * amp)).astype('f4')
        q -= q.mean()
        return q / (q.std() + 1e-9)

    def nhieu(self, lon, nho, beta=1.6, ax=1.0, ay=1.0):
        """Nhiễu phân hình chứa bước sóng từ nho tới lon (mét). ax, ay > 1 thì hạt ngắn lại theo trục ấy."""
        f = np.sqrt((self.fx / ax) ** 2 + (self.fy / ay) ** 2)
        return self.pho(np.where((f >= 0.98 / lon) & (f <= 1 / nho), 1 / np.maximum(f, 1e-6) ** beta, 0))

    def phay(self, dai, manh, goc=0.0, thua=None):
        """Vệt cọ, vệt mài: dài `dai`, mảnh `manh` (mét), nghiêng `goc` độ. thua: bỏ dao động rộng hơn bấy nhiêu mét."""
        a = np.radians(goc)
        u, v = self.fx * np.cos(a) - self.fy * np.sin(a), self.fx * np.sin(a) + self.fy * np.cos(a)
        amp = np.exp(-2 * (u * dai) ** 2) * np.exp(-2 * (v * manh) ** 2)
        return self.pho(amp * (np.abs(v) > 1 / (thua or manh * 60)))

    def mo(self, a, s, sy=None):
        sy = s if sy is None else sy
        k = np.exp(-2 * np.pi ** 2 * ((self.fx * s) ** 2 + (self.fy * sy) ** 2))
        return np.real(np.fft.ifft2(np.fft.fft2(a) * k)).astype('f4')

    def chay(self, a, dai):
        """Vệt chảy xuống (hàng tăng dần), tắt dần theo hàm mũ."""
        k = np.exp(-np.arange(self.h) * self.mh / self.h / dai)
        k /= k.sum()
        return np.real(np.fft.ifft(np.fft.fft(a, axis=0) * np.fft.fft(k)[:, None], axis=0)).astype('f4')

    # ------------------------------------------------ nét vẽ
    def ve(self, ss=2):
        return But(self, ss)

    def xuoc(self, so, ngan, dai, rong, goc=None, lech=25, cong=0.15, ss=2):
        """Vết xước rời: độ đậm ngẫu nhiên, hơi cong."""
        r, b = self.rng(), self.ve(ss)
        for _ in range(so):
            x, y = r.uniform(0, self.m), r.uniform(0, self.mh)
            a = r.uniform(0, np.pi) if goc is None else np.radians(goc + r.normal(0, lech))
            L, k = r.uniform(ngan, dai), r.normal(0, cong)
            b.net([(x + L * t * np.cos(a + k * t), y + L * t * np.sin(a + k * t)) for t in np.linspace(0, 1, 7)], rong * r.uniform(0.5, 1.4), r.uniform(0.25, 1))
        return b.mang()

    def nut(self, so, ngan, dai, rong, nhanh=0.35, ss=2):
        """Vết nứt gãy khúc, có nhánh, thuôn dần."""
        r, b = self.rng(), self.ve(ss)

        def di(x, y, a, L, w, cap):
            n = max(4, int(L / 0.06))
            P = [(x, y)]
            for i in range(n):
                a += r.normal(0, 0.34) if r.random() < 0.6 else r.choice([-1, 1]) * r.uniform(0.3, 0.8)
                x, y = x + L / n * np.cos(a), y + L / n * np.sin(a)
                P.append((x, y))
                if cap and r.random() < nhanh * 3 / n:
                    di(x, y, a + r.choice([-1, 1]) * r.uniform(0.5, 1.1), L * r.uniform(0.2, 0.5), w * 0.7, cap - 1)
            for i in range(len(P) - 1):
                t = i / (len(P) - 1)
                b.net(P[i:i + 2], w * (1 - 0.75 * t), 1 - 0.55 * t)
        for _ in range(so):
            di(r.uniform(0, self.m), r.uniform(0, self.mh), r.uniform(0, 2 * np.pi), r.uniform(ngan, dai), rong * r.uniform(0.6, 1.2), 2)
        return b.mang()

    def dom(self, so, r0, r1, ss=2):
        """Đốm tròn rời: rỗ, hạt bám."""
        r, b = self.rng(), self.ve(ss)
        for _ in range(so):
            b.cham(r.uniform(0, self.m), r.uniform(0, self.mh), r0 * (r1 / r0) ** r.random(), r.uniform(0.4, 1))
        return b.mang()

    def vo(self, so, r0, r1, quanh=None, chum=4, ss=2):
        """Mảng tróc góc cạnh mọc thành chùm. quanh: danh sách điểm (mét) để chùm bám theo mép tấm; None thì rải đều.
        Trả (lõi, viền): lõi nhỏ hơn viền chừng một phần tư để lộ hai lớp sơn."""
        r, a, b = self.rng(), self.ve(ss), self.ve(ss)
        for _ in range(so):
            if quanh is not None and len(quanh) and r.random() < 0.75:
                x, y = quanh[r.integers(len(quanh))][:2]
                x, y = x + r.normal(0, r1 * 0.5), y + r.normal(0, r1 * 0.5)
            else:
                x, y = r.uniform(0, self.m), r.uniform(0, self.mh)
            for _ in range(r.integers(1, chum + 1)):
                R = r0 * (r1 / r0) ** (r.random() ** 1.7)
                n, e, ro = r.integers(5, 10), r.uniform(0.45, 1), r.uniform(0, np.pi)
                an = np.sort(r.uniform(0, 2 * np.pi, n))
                q = [(R * k * np.cos(t), R * k * e * np.sin(t)) for t, k in zip(an, r.uniform(0.55, 1.15, n))]
                q = [(u * np.cos(ro) - w * np.sin(ro), u * np.sin(ro) + w * np.cos(ro)) for u, w in q]
                b.mieng([(x + u, y + w) for u, w in q])
                a.mieng([(x + u * 0.74, y + w * 0.74) for u, w in q])
                x, y = x + r.normal(0, R * 2.2), y + r.normal(0, R * 2.2)
        return a.mang(), b.mang()

    def o_tam(self, sau, nho, gay=0.45, dung=0.1):
        """Chia ô kiểu vỏ máy, đường ghép có chỗ gãy xiên. Trả (nét, ô) theo mét; ô = (x0, y0, x1, y1)."""
        r, o, net = self.rng(), [], []

        def chia(x0, y0, x1, y1, d):
            w, h = x1 - x0, y1 - y0
            if d == 0 or (w < nho * 2 and h < nho * 2) or (d < sau - 1 and r.random() < dung):
                o.append((x0, y0, x1, y1))
                return
            t, doc = r.uniform(0.34, 0.66), (w > h) == (r.random() < 0.88)
            j = r.choice([-1, 1]) * r.uniform(0.1, 0.2) * min(w, h) if r.random() < gay and min(w, h) > nho else 0
            if doc:
                x, k = x0 + w * t, y0 + h * r.uniform(0.25, 0.7)
                net.append([(x, y0), (x, k), (x + j, k + abs(j)), (x + j, y1)] if j else [(x, y0), (x, y1)])
                chia(x0, y0, x, y1, d - 1)
                chia(x, y0, x1, y1, d - 1)
            else:
                y, k = y0 + h * t, x0 + w * r.uniform(0.25, 0.7)
                net.append([(x0, y), (k, y), (k + abs(j), y + j), (x1, y + j)] if j else [(x0, y), (x1, y)])
                chia(x0, y0, x1, y, d - 1)
                chia(x0, y, x1, y1, d - 1)
        chia(0, 0, self.m, self.mh, sau)
        return net + [[(0, 0), (self.m, 0)], [(0, 0), (0, self.mh)]], o

    @staticmethod
    def doc(pts, cach):
        """Điểm cách đều dọc nét: (x, y)."""
        ra = []
        for a, b in zip(pts, pts[1:]):
            L = float(np.hypot(b[0] - a[0], b[1] - a[1]))
            n = int(L // cach)
            ra += [(a[0] + (b[0] - a[0]) * (i + 0.5) / n, a[1] + (b[1] - a[1]) * (i + 0.5) / n) for i in range(n)]
        return ra

    def toa(self):
        """Lưới toạ độ (x, y) theo mét."""
        return np.meshgrid((np.arange(self.w) + 0.5) * self.m / self.w, (np.arange(self.h) + 0.5) * self.mh / self.h)

    # ------------------------------------------------ xuất
    def phap(self, cao, k=1.0):
        """Normal map OpenGL từ độ cao tính bằng mét."""
        dx = (np.roll(cao, -1, 1) - np.roll(cao, 1, 1)) / (2 * self.px) * k
        dy = (np.roll(cao, -1, 0) - np.roll(cao, 1, 0)) / (2 * self.mh / self.h) * k
        n = np.stack([-dx, dy, np.ones_like(cao)], -1)
        return n / np.linalg.norm(n, axis=-1, keepdims=True) * 0.5 + 0.5

    def ghi(self, a, ten, q=94):
        a = np.clip(a * 255 + self.rng().uniform(0, 1, a.shape[:2] + (1,) * (a.ndim - 2)), 0, 255).astype('u1')       # rải nhiễu làm tròn, khỏi sọc màu
        Image.fromarray(a).save(self.out / (ten + ('.png' if a.ndim == 3 and a.shape[2] == 4 else '.jpg')), quality=q, subsampling=0)

    def luu(self, ten, mau, ao, nham, kim, cao, k=1.0, sang=None):
        f = lambda x: np.broadcast_to(np.asarray(x, 'f4'), (self.h, self.w))
        self.ghi(np.clip(mau, 0, 1), ten + '_C')
        self.ghi(np.stack([f(ao), np.clip(f(nham), 0.04, 1), np.clip(f(kim), 0, 1)], -1), ten + '_ORM')
        self.ghi(self.phap(cao, k), ten + '_N', 95)
        if sang is not None:
            self.ghi(np.clip(sang, 0, 1), ten + '_E')
        nh = np.clip(f(nham), 0.04, 1)
        print(f'{ten:9s} {self.w}x{self.h} ô {self.m} m, sáng {float(np.mean(mau)):.2f}, nhám {float(nh.mean()):.2f} ({float(np.percentile(nh, 3)):.2f}..{float(np.percentile(nh, 97)):.2f})', flush=True)


class But:
    """Bút vẽ theo mét, tự cuốn mép."""

    def __init__(self, v, ss=2):
        self.v, self.ss = v, ss
        self.im = Image.new('L', (v.w * ss, v.h * ss), 0)
        self.d = ImageDraw.Draw(self.im)

    def _q(self, pts, le=0.0):
        v, s = self.v, self.ss
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        kx, ky = v.w / v.m * s, v.h / v.mh * s
        for ox in (-v.m, 0, v.m):
            for oy in (-v.mh, 0, v.mh):
                if max(xs) + ox < -le or min(xs) + ox > v.m + le or max(ys) + oy < -le or min(ys) + oy > v.mh + le:
                    continue
                yield [((x + ox) * kx, (y + oy) * ky) for x, y in pts]

    def net(self, pts, rong, dam=1.0):
        w = rong / self.v.px * self.ss
        for q in self._q(pts, rong):
            self.d.line(q, fill=int(255 * dam * min(1, w)), width=max(1, round(w)), joint='curve')

    def mieng(self, pts, dam=1.0):
        for q in self._q(pts):
            self.d.polygon(q, fill=int(255 * dam))

    def cham(self, x, y, r, dam=1.0):
        for q in self._q([(x - r, y - r), (x + r, y + r)], r):
            self.d.ellipse([*q[0], *q[1]], fill=int(255 * dam))

    def chu(self, x, y, s, cao, dam=1.0, font='C:/Windows/Fonts/bahnschrift.ttf'):
        k = self.v.w / self.v.m * self.ss
        self.d.text((x * k, y * k), s, font=ImageFont.truetype(font, max(6, int(cao * k))), fill=int(255 * dam))

    def mang(self):
        return np.asarray(self.im.resize((self.v.w, self.v.h), Image.BOX)).astype('f4') / 255
