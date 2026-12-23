"""Vải rủ theo trọng lực và động tác, ghi thành góc của lưới xương. Lõi mô phỏng ở vai.js, dùng chung với trình xem.

Cách làm: mỗi tấm là lưới hạt dày (hàng × cột), giải bằng phép chiếu khoảng cách với nhiều bước nhỏ mỗi khung, chịu trọng lực, sức cản không khí theo
mặt vải, gió, va chạm có ma sát với các khối thân. Nút xương lấy thưa hơn hạt; hướng từng xương suy từ hai nút của nó và phương ngang của vải.

    V = VaiRig(bpy, rig)                 # đọc rig['vai'], đo khối va chạm từ lưới thật
    P, so = V.mo_phong(KM, N, kho)       # KM: ma trận từng khung của các xương V.ten (xương cha và khối); lõi tính ở vai.js, cần Node
    Q, sai = V.goc(P, KM)                # quaternion cục bộ từng xương vải, từng khung

rig['vai'] là JSON: tam (các tấm, xem Tam), khoi ({xương: tham số Tru}), truoc_sau (cặp tấm không được đi xuyên nhau), cfg (ghi đè CFG).
Hành động lặp thì chạy vài chu kỳ cho hết dao động ban đầu, chu kỳ cuối hoà dần vào chu kỳ ngay trước nên khung cuối nối liền khung đầu."""
import json
import math
import os
import shutil
import subprocess
from pathlib import Path
import numpy as np
from cau_hinh import CAO, CO_

# g: trọng lực trong mô phỏng (m/s²), tăng theo chiều cao để nhịp vải hợp với nhịp động tác (người 9,81; máy 49 m là 26); day: khoảng cách giữ giữa mặt giữa vải và giáp (m);
# can: hệ số cản theo pháp tuyến (1/m) và cản chung (1/s); co: cỡ mẫu so với 49 m, nhân vào mọi khoảng cách trong vai.js
CFG = dict(g=round(9.81 * (CAO / 1.75) ** 0.2925, 1), day=0.50 * CO_, ma_sat=0.25, can=(0.30 / CO_, 0.22 / math.sqrt(CO_)), tren=(0, 0, 1), san=0.12 * CO_, co=CO_)


# ================================================================== khối va chạm
class Tru:
    """Khối quanh trục Y của một xương: bán kính theo cao độ và góc, lấy từ điểm rải trên mặt lưới."""

    def __init__(s, P, buoc=None, goc=36, y0=None, y1=None, bo=0.0):
        buoc = buoc or 0.5 * CO_
        y0 = np.percentile(P[:, 1], 0.2) if y0 is None else y0
        y1 = np.percentile(P[:, 1], 99.8) if y1 is None else y1
        n = max(3, int(math.ceil((y1 - y0) / buoc)) + 1)
        s.y0, s.y1, s.n, s.k = y0, y1, n, goc
        i = np.clip(np.rint((P[:, 1] - y0) / (y1 - y0) * (n - 1)), 0, n - 1).astype(int)
        t = np.zeros((n, 2))
        co = np.zeros(n, bool)
        for a in range(n):
            q = P[i == a][:, [0, 2]]
            if len(q) > 4:
                t[a], co[a] = (np.percentile(q, 2, 0) + np.percentile(q, 98, 0)) / 2, True
        for c in (0, 1):
            t[:, c] = np.interp(np.arange(n), np.flatnonzero(co), t[co, c])
        for _ in range(3):                                  # trục giữa trơn theo chiều dài
            t[1:-1] = t[:-2] * 0.25 + t[1:-1] * 0.5 + t[2:] * 0.25
        s.t = t
        d = P[:, [0, 2]] - np.stack([np.interp(P[:, 1], np.linspace(y0, y1, n), t[:, c]) for c in (0, 1)], 1)
        g = ((np.arctan2(d[:, 0], d[:, 1]) / (2 * math.pi) * goc) % goc).astype(int)
        r = np.full((n, goc), np.nan)
        ro = np.hypot(d[:, 0], d[:, 1])
        for j in np.argsort(ro):
            r[i[j], g[j]] = ro[j]
        for a in range(n):                                  # ô trống: nội suy vòng quanh rồi theo chiều dài
            m = ~np.isnan(r[a])
            if m.sum() > 3:
                x = np.flatnonzero(m)
                r[a] = np.interp(np.arange(goc), np.concatenate([x - goc, x, x + goc]), np.tile(r[a, m], 3))
        m = ~np.isnan(r[:, 0])
        for b in range(goc):
            r[:, b] = np.interp(np.arange(n), np.flatnonzero(m), r[m, b])
        q = r.copy()
        for ax in (1, 0):
            u = np.roll(q, 1, ax) + np.roll(q, -1, ax)
            if ax == 0:
                u[0], u[-1] = q[0] + q[1], q[-1] + q[-2]
            q = q * 0.5 + u * 0.25
        s.r = np.maximum(r * 0.985, q) + bo

    def goi(s):
        return dict(y0=float(s.y0), y1=float(s.y1), n=s.n, k=s.k, t=np.round(s.t, 4).ravel().tolist(), r=np.round(s.r, 4).ravel().tolist())

    def tra(s, L):
        """L (..., 3) trong hệ xương -> (khoảng cách tới mặt khối theo phương bán kính, hướng đẩy ra trong hệ xương). Ngoài hai đầu thì coi như xa."""
        f = (L[..., 1] - s.y0) / (s.y1 - s.y0) * (s.n - 1)
        a = np.clip(f.astype(int), 0, s.n - 2)
        u = np.clip(f - a, 0, 1)
        T = s.t[a] * (1 - u)[..., None] + s.t[a + 1] * u[..., None]
        dx, dz = L[..., 0] - T[..., 0], L[..., 2] - T[..., 1]
        ro = np.sqrt(dx * dx + dz * dz) + 1e-9
        g = np.arctan2(dx, dz) * (s.k / (2 * math.pi)) - 0.5
        b = np.floor(g).astype(int)
        v = g - b
        b0, b1 = b % s.k, (b + 1) % s.k
        r = (s.r[a, b0] * (1 - v) + s.r[a, b1] * v) * (1 - u) + (s.r[a + 1, b0] * (1 - v) + s.r[a + 1, b1] * v) * u
        dau = np.minimum(f, s.n - 1 - f) * (s.y1 - s.y0) / (s.n - 1)          # thu nhỏ dần về hai đầu
        r = r * np.sqrt(np.clip(dau / (0.9 * CO_) + 0.15, 0, 1))
        c = np.where((f < -0.2) | (f > s.n - 0.8), 9.0, ro - r)
        H = np.zeros(L.shape)
        H[..., 0], H[..., 2] = dx / ro, dz / ro
        return c, H


def rai_diem(V, F, n, hat=1):
    """Rải n điểm đều theo diện tích trên các tam giác F của lưới đỉnh V."""
    g = np.random.default_rng(hat)
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    s = np.linalg.norm(np.cross(b - a, c - a), axis=1)
    k = g.choice(len(F), n, p=s / s.sum())
    u, v = g.random(n), g.random(n)
    m = u + v > 1
    u[m], v[m] = 1 - u[m], 1 - v[m]
    return a[k] + (b - a)[k] * u[:, None] + (c - a)[k] * v[:, None]


# ================================================================== tấm vải
class Tam:
    """q = dict(ten, cha, hat (hàng × cột × 3, mét, dáng nghỉ của rig), co (hàng × cột, 1 là có vải), ghim (số hàng đầu dính vào cha),
    hang (hàng hạt làm nút xương), xuong ({cột: [tên xương]}), goc (xương gốc của tấm), cung (độ cứng: doc, ngang, cheo, uon, uon_ngang), nang (gia tốc đẩy thêm trong hệ cha, m/s²))."""

    def __init__(s, q):
        s.q, s.ten, s.cha = q, q['ten'], q['cha']
        s.P0 = np.array(q['hat'], 'f8')
        s.R, s.C = s.P0.shape[:2]
        s.co = np.array(q.get('co') or np.ones((s.R, s.C)), bool)
        s.ghim = q['ghim']


def _quat(R):
    """(…, 3, 3) -> wxyz."""
    m = R
    q = np.empty(R.shape[:-2] + (4,))
    t = np.stack([1 + m[..., 0, 0] + m[..., 1, 1] + m[..., 2, 2], 1 + m[..., 0, 0] - m[..., 1, 1] - m[..., 2, 2], 1 - m[..., 0, 0] + m[..., 1, 1] - m[..., 2, 2], 1 - m[..., 0, 0] - m[..., 1, 1] + m[..., 2, 2]], -1)
    k = t.argmax(-1)
    a, b, c = m[..., 2, 1] - m[..., 1, 2], m[..., 0, 2] - m[..., 2, 0], m[..., 1, 0] - m[..., 0, 1]
    d, e, f = m[..., 1, 0] + m[..., 0, 1], m[..., 0, 2] + m[..., 2, 0], m[..., 2, 1] + m[..., 1, 2]
    s = np.sqrt(np.maximum(1e-12, np.take_along_axis(t, k[..., None], -1)[..., 0])) * 2
    for i, v in enumerate(((s * s / 4, a, b, c), (a, s * s / 4, d, e), (b, d, s * s / 4, f), (c, e, f, s * s / 4))):
        w = k == i
        for j in range(4):
            q[..., j] = np.where(w, v[j] / s, q[..., j]) if i else np.where(w, v[j] / s, 0.0)
    return q / np.linalg.norm(q, axis=-1, keepdims=True)


def _mat(q):
    w, x, y, z = (q[..., i] for i in range(4))
    return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1), np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1), np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], -2)


# ================================================================== hạt -> xương
def _chuan(v):
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


def _nut(t, c, k):
    """Hàng đầu, hàng cuối của xương thứ k ở cột c, và hai hạt hai bên cho phương ngang."""
    a, b = t.q['hang'][k], t.q['hang'][k + 1]
    while not t.co[b, c]:
        b -= 1
    m = (a + b) // 2
    return a, b, (m, c - 1 if c > 0 and t.co[m, c - 1] else c), (m, c + 1 if c < t.C - 1 and t.co[m, c + 1] else c)


def _khung(y, x):
    y = _chuan(y)
    x = _chuan(x - y * (x * y).sum(-1, keepdims=True))
    return np.stack([x, y, np.cross(x, y)], -1)


def goc_xuong(t, P, KM, NGHI, CHA):
    """P (F, hàng, cột, 3) -> ({tên: quaternion cục bộ (F, 4) wxyz}, độ lệch lớn nhất giữa đuôi xương và hạt).
    Mỗi xương nhắm từ đầu thật của nó tới hạt đích, nên sai số không cộng dồn xuống gấu dù chiều dài xương giữ nguyên."""
    ra, sai = {}, 0.0
    for c, ds in t.q['xuong'].items():
        c, W = int(c), None
        for k, ten in enumerate(ds):
            a, b, e, h = _nut(t, c, k)
            cha = CHA[ten]
            Mp = np.asarray(KM[cha]) if W is None else W
            rel = np.linalg.inv(NGHI[cha]) @ NGHI[ten]
            dau = Mp[:, :3, :3] @ rel[:3, 3] + Mp[:, :3, 3]
            F0 = _khung(t.P0[b, c] - t.P0[a, c], t.P0[h] - t.P0[e])
            F1 = _khung(P[:, b, c] - dau, P[:, h[0], h[1]] - P[:, e[0], e[1]])
            R = F1 @ F0.T @ NGHI[ten][:3, :3]
            q = _quat(np.swapaxes(Mp[:, :3, :3] @ rel[:3, :3], -1, -2) @ R)
            for i in range(1, len(q)):
                if q[i] @ q[i - 1] < 0:
                    q[i] *= -1
            W = np.tile(np.eye(4), (len(P), 1, 1))
            W[:, :3, :3], W[:, :3, 3] = R, dau
            ra[ten] = q
            L = np.linalg.norm(t.P0[b, c] - t.P0[a, c])
            sai = max(sai, float(np.linalg.norm(dau + _chuan(P[:, b, c] - dau) * L - P[:, b, c], axis=1).max()))
    return ra, sai


# ================================================================== nối với rig
def diem_mat(bpy, rig, xuong, n=14000):
    """{xương: điểm rải trên mặt mọi lưới gắn cứng vào xương ấy, hệ xương nghỉ}."""
    ra = {}
    bpy.context.view_layer.update()
    W = np.array(rig.matrix_world.inverted())
    for o in bpy.data.objects:
        x = (o.parent_bone or o.get('bone') or '') if o.type == 'MESH' else ''
        if x not in xuong:
            continue
        me = o.data
        me.calc_loop_triangles()
        V, F = np.empty(len(me.vertices) * 3, 'f4'), np.empty(len(me.loop_triangles) * 3, 'i4')
        me.vertices.foreach_get('co', V)
        me.loop_triangles.foreach_get('vertices', F)
        goc = rig.pose.bones[x].matrix if o.parent_bone else rig.data.bones[x].matrix_local      # lưới gắn xương đã chạy theo dáng đang đặt
        A = np.linalg.inv(np.array(goc)) @ W @ np.array(o.matrix_world)
        P = rai_diem(V.reshape(-1, 3).astype('f8'), F.reshape(-1, 3), n)
        ra.setdefault(x, []).append(P @ A[:3, :3].T + A[:3, 3])
    return {x: np.concatenate(v) for x, v in ra.items()}


class VaiRig:
    """Các tấm vải và khối thân khai trong rig['vai']. ten: những xương cần ma trận từng khung; xuong: mọi xương vải."""

    def __init__(s, bpy, rig):
        s.d = json.loads(rig['vai'])
        s.NGHI = {b.name: np.array(b.matrix_local) for b in rig.data.bones}
        s.CHA = {b.name: b.parent.name if b.parent else None for b in rig.data.bones}
        s.tam = [Tam(q) for q in s.d['tam']]
        P = diem_mat(bpy, rig, set(s.d['khoi']))
        s.tru = {n: Tru(P[n], **q) for n, q in s.d['khoi'].items() if n in P}
        s.ten = sorted({t.cha for t in s.tam} | set(s.tru))
        s.xuong = [n for t in s.tam for ds in t.q['xuong'].values() for n in ds]
        s.sua_nghi(dict(CFG, **s.d.get('cfg', {}))['day'])

    def goi(s):
        """Mô tả đủ để vai.js chạy, cả khi ghi sẵn lẫn khi chạy sống trong trình xem."""
        so = [t.ten for t in s.tam]
        g = lambda m: np.round(m[:3], 5).ravel().tolist()
        return dict(xuong=s.ten, cfg=dict(CFG, **s.d.get('cfg', {})), truoc=np.round(s.NGHI[s.tam[0].cha][:3, :3].T @ np.array([0, -1.0, 0]), 5).tolist(),      # hướng trước trong hệ xương cha
                    truoc_sau=[[so.index(a), so.index(b)] for a, b in s.d.get('truoc_sau', [])], tru={n: k.goi() for n, k in s.tru.items()},
                    nghi={n: g(s.NGHI[n]) for n in sorted({t.cha for t in s.tam} | {t.q['goc'] for t in s.tam} | set(s.xuong))},
                    tam=[dict({k: t.q[k] for k in ('cung', 'nang', 'hang', 'xuong', 'goc') if k in t.q}, ten=t.ten, cha=t.cha, hat=np.round(t.P0, 4).tolist(), co=t.co.astype(int).tolist(), ghim=t.ghim) for t in s.tam])

    def mo_phong(s, KM, N, kho, fps=30, chu_ky=3, gio=None, tien=None, hoa=None, mot_lan=False):
        """Trả ({tên tấm: (N+1, hàng, cột, 3)} vị trí hạt trong hệ rig, số liệu soát). Khung N nối liền khung 0, trừ khi mot_lan.
        KM: {tên xương: (N+1, 4, 4)} cho mọi tên trong s.ten; tien: quãng tiến của gốc mỗi chu kỳ; gio: (N, 4) gió x, y, z và luồng toả ngang từ thân ra (m/s);
        kho: thư mục để tệp trung gian."""
        kho = Path(kho)
        kho.mkdir(parents=True, exist_ok=True)
        f = [kho / f'_{os.getpid()}.{x}' for x in ('json', 'vao', 'ra')]
        f[0].write_text(json.dumps(dict(s.goi(), N=N, fps=fps, chu_ky=chu_ky, hoa=hoa, mot_lan=mot_lan, tien=[float(a) for a in (tien if tien is not None else (0, 0, 0))],
                                        gio=None if gio is None else np.round(gio, 4).tolist())), encoding='utf8')
        np.stack([np.asarray(KM[n])[:, :3] for n in s.ten], 1).astype('f8').tofile(f[1])
        try:
            r = subprocess.run([shutil.which('node') or 'node', str(Path(__file__).with_name('vai.js')), *map(str, f)], capture_output=True, text=True, encoding='utf8', creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
            if r.returncode:
                raise RuntimeError(r.stderr[-1500:])
            X = np.fromfile(f[2], 'f4').reshape(N + 1, -1, 3).astype('f8')
        except FileNotFoundError as e:
            raise RuntimeError('mô phỏng vải cần Node.js: cài Node rồi mở lại Blender') from e
        finally:
            for x in f:
                x.unlink(missing_ok=True)
        P, n = {}, 0
        for t in s.tam:
            P[t.ten] = X[:, n:n + t.R * t.C].reshape(N + 1, t.R, t.C, 3)
            n += t.R * t.C
        return P, json.loads(r.stdout)

    def goc(s, P, KM):
        """({xương vải: quaternion cục bộ (F, 4) wxyz}, {tấm: độ lệch lớn nhất giữa đuôi xương và hạt})."""
        K, Q, sai = dict(KM), {}, {}
        for t in s.tam:
            K[t.q['goc']] = np.asarray(KM[t.cha]) @ np.linalg.inv(s.NGHI[t.cha]) @ s.NGHI[t.q['goc']]
            q, sai[t.ten] = goc_xuong(t, P[t.ten], K, s.NGHI, s.CHA)
            Q.update(q)
        return Q, sai

    def sua_nghi(s, day):
        """Chỗ vải vốn áp sát giáp lúc nghỉ thì lõm khối xuống vừa đủ, để dáng nghỉ không tự bị đẩy ra."""
        for t in s.tam:
            P = t.P0[t.ghim:][t.co[t.ghim:]]
            for n, k in s.tru.items():
                M = s.NGHI[n]
                L = (P - M[:3, 3]) @ M[:3, :3]
                c, H = k.tra(L)
                thieu = np.clip(day - c, 0, 1.2 * CO_)
                m = thieu > 0
                if not m.any():
                    continue
                f = np.clip((L[m][:, 1] - k.y0) / (k.y1 - k.y0) * (k.n - 1), 0, k.n - 1)
                g = np.arctan2(H[m][:, 0], H[m][:, 2]) * (k.k / (2 * math.pi)) - 0.5
                for a, b, x in zip(f, g, thieu[m]):
                    for i in (int(a), min(k.n - 1, int(a) + 1)):
                        for j in (int(math.floor(b)) - 1, int(math.floor(b)), int(math.floor(b)) + 1, int(math.floor(b)) + 2):
                            r = k.r[i, j % k.k]
                            k.r0 = getattr(k, 'r0', k.r.copy())
                            k.r[i, j % k.k] = min(r, k.r0[i, j % k.k] - x)
