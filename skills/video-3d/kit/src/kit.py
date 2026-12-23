# Bộ công cụ dựng cơ khí theo ảnh ba góc. Số đo riêng của từng mẫu đọc từ thong-so.json.
# Đơn vị dựng là px của ảnh ba góc: X trái nhân vật +, Y ra sau +, Z lên. Bake nhân M_PX để ra mét.
import bpy, bmesh, math, json, sys, random, zlib
import numpy as np
from math import sin, cos, pi, radians, degrees, sqrt, atan2, hypot
from mathutils import Vector as V, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / 'thong-so.json').read_text(encoding='utf8'))      # số đo riêng của từng mẫu nằm ở đây
TEX = ROOT / 'textures'
M_PX = CFG['met_moi_px']
X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))
OPTS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
DRAFT = 'draft' in OPTS
RND = random.Random(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
SC = bpy.context.scene
SC.unit_settings.system = 'METRIC'

# ---------------------------------------------------------------- vật liệu
# khoá: (tên, tệp vân, cạnh ô vân tính bằng mét, khoá vật liệu mép mòn, màu xem nháp, độ kim loại nháp)
MATS = {k: tuple(v) for k, v in CFG['vat_lieu'].items()}
MAT, TILE, EDGE = {}, {}, {}
for k_, (n_, t_, s_, e_, c_, mt_) in MATS.items():
    m_ = bpy.data.materials.new(n_)
    m_.use_nodes = True
    b_ = m_.node_tree.nodes['Principled BSDF']
    b_.inputs['Base Color'].default_value = (*c_, 1)
    b_.inputs['Roughness'].default_value = 0.62
    b_.inputs['Metallic'].default_value = mt_
    if k_ in ('A', 'E'):
        b_.inputs['Emission Color'].default_value = (*c_, 1)
        b_.inputs['Emission Strength'].default_value = 3
    m_.diffuse_color = (*c_, 1)
    m_['key'], m_['tex'], m_['tile'] = k_, t_, s_ or 0.0
    MAT[k_], TILE[k_] = m_, (s_ / M_PX if s_ else None)
    if e_:
        EDGE[k_] = e_

# ---------------------------------------------------------------- cụm và vỏ
PARTS = {}
CUR = [None]


class Part:
    def __init__(self, name, bone, pivot, coll):
        self.name, self.bone, self.pivot, self.coll = name, bone, V(pivot), coll
        self.shells = []
        self.extra = {}                                       # cơ cấu: 'ngam' (pít-tông), 'chuoi' (trọng số mềm dọc đường), dùng khi ráp xương


def part(name, bone, pivot, coll):
    p = PARTS[name] = Part(name, bone, pivot, coll)
    CUR[0] = p
    RND.seed(zlib.crc32(name.encode()))
    return p


def use(name):
    CUR[0] = PARTS[name]


BOTH = [False]


class both:
    """with both(): mọi vỏ thêm vào cụm hiện hành có thêm bản đối xứng qua X = 0."""

    def __enter__(self):
        BOTH[0] = True

    def __exit__(self, *a):
        BOTH[0] = False


def flip(s):
    d = dict(s)
    d['v'] = [V((-a.x, a.y, a.z)) for a in s['v']]
    d['f'] = [tuple(reversed(f)) for f in s['f']]
    if s['uv']:
        kf = s['mats'] or [s['m']] * len(s['f'])           # vật liệu có ô vân thì lật u, ảnh vẽ riêng (ô vân null) giữ nguyên
        d['uv'] = [[(-u if TILE.get(k) else u, v) for u, v in reversed(q)] for q, k in zip(s['uv'], kf)]
    d['fr'] = tuple(V((-a.x, a.y, a.z)) for a in s['fr']) if s['fr'] else None
    for k in ('wear', 'nong'):
        d[k] = [list(reversed(q)) for q in s[k]] if s[k] else None
    if s.get('morph'):
        d['morph'] = {k: [V((-a.x, a.y, a.z)) for a in q] for k, q in s['morph'].items()}
    return d


def shell(verts, faces, m, uv=None, solid=0.0, bevel=0.0, seg=1, sharp=32, mats=None, fr=None, blim=30, tone=None, wear=None, morph=None, tag=None, lop=None, nong=None):
    """uv là danh sách (u,v) px theo góc của từng mặt; không có thì chiếu hộp theo hệ fr.
    morph = {tên: toạ độ đỉnh thứ hai} thành shape key; vỏ có morph thì để bevel = 0.
    lop: nhãn từng mặt (1 viền và thành, 2 mặt trên, 3 đáy); sống nằm giữa hai mặt trên không bị tô như mép mòn.
    nong: nhiệt 0..1 theo góc của từng mặt cho vỏ tinh thể (xem ngoc)."""
    s = dict(v=[V(a) for a in verts], f=[tuple(f) for f in faces], m=m, uv=uv, solid=solid, bevel=bevel,
             seg=seg, sharp=sharp, mats=mats, fr=fr, blim=blim, tone=tone, wear=wear, morph=morph, tag=tag, lop=lop, nong=nong)
    if any(not math.isfinite(c) for a in s['v'] for c in a):
        raise ValueError(f'toạ độ hỏng trong {CUR[0].name}')
    CUR[0].shells.append(s)
    if BOTH[0]:
        CUR[0].shells.append(flip(s))
    return s


def doi_ben(e):
    """Bản đối xứng của dữ liệu cơ cấu: tên .R thành .L, điểm 3 số đổi dấu x."""
    if isinstance(e, str):
        return e[:-2] + '.L' if e.endswith('.R') else e
    if isinstance(e, dict):
        return {doi_ben(k): doi_ben(v) for k, v in e.items()}
    if isinstance(e, (list, tuple)):
        if len(e) == 3 and all(isinstance(x, (int, float)) for x in e):
            return [-e[0], e[1], e[2]]
        return [doi_ben(x) for x in e]
    return e


def mirror(src, name, bone):
    p = PARTS[src]
    q = part(name, bone, (-p.pivot.x, p.pivot.y, p.pivot.z), p.coll)
    q.shells = [flip(s) for s in p.shells]
    q.extra = doi_ben(p.extra)
    return q


def mirror_all(names):
    """Soi gương mọi cụm có đuôi .R sang .L."""
    for n in names:
        p = PARTS[n]
        mirror(n, n[:-2] + '.L', p.bone[:-2] + '.L' if p.bone.endswith('.R') else p.bone)


# ---------------------------------------------------------------- tiện ích
def lin(a, b, n):
    return [a + (b - a) * i / (n - 1) for i in range(n)]


def smooth(a, b, x):
    t = min(1, max(0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def frame(axis, ref=X):
    """(u, v, w) thuận tay phải, w theo axis, u gần ref nhất."""
    w = V(axis).normalized()
    u = V(ref) - w * w.dot(V(ref))
    if u.length < 1e-4:
        u = w.orthogonal()
    u.normalize()
    return u, w.cross(u).normalized(), w


def spow(c, e):
    return math.copysign(abs(c) ** e, c)


def catmull(tab, x):
    """Nội suy Hermite đơn điệu theo bảng [(x, ...)], không vọt lố."""
    if x <= tab[0][0]:
        return tab[0][1:]
    if x >= tab[-1][0]:
        return tab[-1][1:]
    lo, hi = 0, len(tab) - 1
    while hi - lo > 1:
        k = (lo + hi) // 2
        if tab[k][0] <= x:
            lo = k
        else:
            hi = k
    a, b = tab[lo], tab[hi]
    p, q = tab[max(lo - 1, 0)], tab[min(hi + 1, len(tab) - 1)]
    h = b[0] - a[0]
    t = (x - a[0]) / h
    out = []
    for i in range(1, len(a)):
        d = (b[i] - a[i]) / h
        d0 = (a[i] - p[i]) / (a[0] - p[0]) if a[0] != p[0] else d
        d1 = (q[i] - b[i]) / (q[0] - b[0]) if q[0] != b[0] else d
        m0 = 0 if d0 * d <= 0 else 2 * d0 * d / (d0 + d)
        m1 = 0 if d1 * d <= 0 else 2 * d1 * d / (d1 + d)
        t2, t3 = t * t, t * t * t
        out.append((2 * t3 - 3 * t2 + 1) * a[i] + (t3 - 2 * t2 + t) * h * m0 + (3 * t2 - 2 * t3) * b[i] + (t3 - t2) * h * m1)
    return tuple(out)


def spline(pts, n):
    """Catmull–Rom qua các điểm, trả n điểm cách đều tham số."""
    P = [V(p) for p in pts]
    P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    k = len(P) - 3
    out = []
    for i in range(n):
        t = i / (n - 1) * k
        j = min(int(t), k - 1)
        t -= j
        a, b, c, d = P[j:j + 4]
        out.append(((b * 2) + (c - a) * t + (a * 2 - b * 5 + c * 4 - d) * t * t + (b * 3 - a - c * 3 + d) * t ** 3) * 0.5)
    return out


def area2(q):
    n = len(q)
    return 0.5 * sum(q[i][0] * q[(i + 1) % n][1] - q[(i + 1) % n][0] * q[i][1] for i in range(n))


def inside(p, q):
    c, j = False, len(q) - 1
    for i in range(len(q)):
        if (q[i][1] > p[1]) != (q[j][1] > p[1]) and p[0] < (q[j][0] - q[i][0]) * (p[1] - q[i][1]) / (q[j][1] - q[i][1]) + q[i][0]:
            c = not c
        j = i
    return c


def edge_inset(q, d, lim=2.6):
    """Co đa giác ngược chiều kim đồng hồ, mỗi cạnh i (q[i] tới q[i+1]) co d[i]. Góc nhọn chặn ở lim lần."""
    n = len(q)
    out = []
    for i in range(n):
        a, e0, e1 = q[i], (q[i] - q[i - 1]).normalized(), (q[(i + 1) % n] - q[i]).normalized()
        n0, n1 = V((-e0.y, e0.x)), V((-e1.y, e1.x))
        d0, d1 = d[i - 1], d[i]
        det = e0.x * e1.y - e0.y * e1.x
        if abs(det) < 0.05:
            p = (n0 * d0 + n1 * d1) * 0.5
        else:
            r = n1 * d1 - n0 * d0                         # giao hai đường đã dời
            t = (r.x * e1.y - r.y * e1.x) / det
            p = n0 * d0 + e0 * t
        m = lim * max(d0, d1, 1e-6)
        if p.length > m:
            p = p * (m / p.length)
        out.append(a + p)
    return out


def fit_inset(q, d):
    """Co an toàn: giảm dần đến khi không cạnh nào lật chiều."""
    n, k = len(q), 1.0
    A0 = area2(q)
    for _ in range(14):
        r = edge_inset(q, [x * k for x in d])
        ok = all((r[(i + 1) % n] - r[i]).dot(q[(i + 1) % n] - q[i]) > 0 for i in range(n)) and area2(r) > A0 * 0.12
        if ok:
            return r, k
        k *= 0.78
    return edge_inset(q, [x * k for x in d]), k


# ---------------------------------------------------------------- khối cơ bản
def ring(c, u, v, ax, bx, ay, by, p=2.0, n=32):
    e = 2.0 / p
    out = []
    for i in range(n):
        t = 2 * pi * i / n
        a, b = cos(t), sin(t)
        out.append(V(c) + u * (spow(a, e) * (ax if a >= 0 else bx)) + v * (spow(b, e) * (ay if b >= 0 else by)))
    return out


def loft(rows, m, cap0=True, cap1=True, mats=None, **kw):
    """Vỏ kín nối các vòng cùng số điểm. mats là vật liệu theo từng đoạn hàng."""
    n, k = len(rows[0]), len(rows)
    verts = [p for r in rows for p in r]
    per = max(sum((r[i] - r[i - 1]).length for i in range(n)) for r in rows)
    vv = [0]
    for j in range(1, k):
        ix = range(0, n, max(1, n // 8))
        vv.append(vv[-1] + max(0.01, sum((rows[j][i] - rows[j - 1][i]).length for i in ix) / len(ix)))
    faces, uv, fm = [], [], []
    for j in range(k - 1):
        for i in range(n):
            a, b = j * n + i, j * n + (i + 1) % n
            faces.append((a, b, b + n, a + n))
            u0, u1 = per * i / n, per * (i + 1) / n
            uv.append([(u0, vv[j]), (u1, vv[j]), (u1, vv[j + 1]), (u0, vv[j + 1])])
            fm.append(mats[j] if mats else m)
    for cap, j, rev in ((cap0, 0, True), (cap1, k - 1, False)):
        if cap:
            f = tuple(j * n + i for i in (reversed(range(n)) if rev else range(n)))
            faces.append(f)
            o = rows[j][0]
            e = (rows[j][n // 4] - o)
            q = rows[j][n // 2] - o
            e2 = e - q.normalized() * e.dot(q.normalized()) if q.length > 1e-6 else e
            qn, en = (q.normalized() if q.length > 1e-6 else X), (e2.normalized() if e2.length > 1e-6 else Y)
            uv.append([((verts[i] - o).dot(qn), (verts[i] - o).dot(en)) for i in f])
            fm.append((mats[0] if j == 0 else mats[-1]) if mats else m)
    return shell(verts, faces, m, uv=uv, mats=fm if mats else None, **kw)


def lathe(c, axis, prof, m, n=32, mats=None, ref=X, cap0=True, cap1=True, **kw):
    """Tiện tròn: prof là [(bán kính, độ cao)] từ dưới lên; mats theo đoạn."""
    u, v, w = frame(axis, ref)
    c = V(c)
    rows = [[c + w * h + u * (max(r, 0.01) * cos(2 * pi * i / n)) + v * (max(r, 0.01) * sin(2 * pi * i / n)) for i in range(n)] for r, h in prof]
    return loft(rows, m, cap0, cap1, mats=mats, **kw)


def cyl(a, b, r, m, n=16, r2=None, ch=0.12, **kw):
    """Trụ có vát hai đầu."""
    a, b = V(a), V(b)
    L = (b - a).length
    r2 = r2 or r
    c = min(ch * min(r, r2), L * 0.25)
    return lathe(a, b - a, [(r - c, 0), (r, c), (r2, L - c), (r2 - c, L)], m, n, **kw)


def ball(c, r, m, n=28, k=14, squash=1.0, axis=Z, **kw):
    return lathe(c, axis, [(r * cos(a), r * squash * sin(a)) for a in lin(-pi / 2 + 0.02, pi / 2 - 0.02, k)], m, n, **kw)


def prism(pts, fr, d0, d1, m, bevel=0.5, **kw):
    """Đùn đa giác phẳng trong hệ fr = (gốc, u, v, w) từ d0 tới d1."""
    o, u, v, w = fr
    n = len(pts)
    if area2(pts) < 0:
        pts = list(reversed(pts))
    verts = [o + u * p[0] + v * p[1] + w * d for d in (d0, d1) for p in pts]
    faces = [tuple(reversed(range(n))), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    L = [0]
    for i in range(n):
        L.append(L[-1] + hypot(pts[(i + 1) % n][0] - pts[i][0], pts[(i + 1) % n][1] - pts[i][1]))
    uv = [[(-pts[i][0], pts[i][1]) for i in reversed(range(n))], [(p[0], p[1]) for p in pts]]
    uv += [[(L[i], d0), (L[i + 1], d0), (L[i + 1], d1), (L[i], d1)] for i in range(n)]
    return shell(verts, faces, m, uv=uv, bevel=bevel, fr=(u, v, w), **kw)


def box(c, u, v, w, a, b, d, m, bevel=0.5, **kw):
    """Hộp tâm c, cạnh a b d dọc u v w."""
    return prism([(-a / 2, -b / 2), (a / 2, -b / 2), (a / 2, b / 2), (-a / 2, b / 2)], (V(c), V(u), V(v), V(w)), -d / 2, d / 2, m, bevel=bevel, **kw)


def tube(pts, r, m, n=10, res=None, ends=True, **kw):
    """Ống theo đường cong; r là số hoặc hàm theo t."""
    P = spline(pts, res or max(8, len(pts) * 6)) if len(pts) > 2 else [V(p) for p in pts]
    u = None
    rows = []
    for i, p in enumerate(P):
        t = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]
        u, v, w = frame(t, (X if abs(t.normalized().x) < 0.9 else Y) if u is None else u)
        q = r(i / (len(P) - 1)) if callable(r) else r
        rows.append([p + (u * cos(2 * pi * k / n) + v * sin(2 * pi * k / n)) * q for k in range(n)])
    return loft(rows, m, ends, ends, **kw)


def cable(pts, r, m='B', clamp='K', n=10, every=None, lien=None):
    """Ống dẫn bọc lưới có đầu nối và đai kẹp kim loại.
    lien=(tên, [(xương, t), ...]): cáp bắc qua khớp, thành cụm riêng và uốn mềm giữa các xương theo tham số t dọc cáp."""
    P = spline(pts, max(12, len(pts) * 6))
    if lien:
        cu = CUR[0]
        part(lien[0], lien[1][0][0], P[0], cu.coll).extra = dict(chuoi=dict(pts=[list(p) for p in P], tron=[list(q) for q in lien[1]]))
        try:
            cable(pts, r, m, clamp, n, every)
        finally:
            CUR[0] = cu
        return
    tube(pts, r, m, n)
    for i, k in ((0, 1), (len(P) - 1, -1)):
        d = (P[i + k * 2] - P[i]).normalized()
        cyl(P[i] - d * r * 0.4, P[i] + d * r * 2.2, r * 1.45, clamp, 10)
        cyl(P[i] + d * r * 2.2, P[i] + d * r * 2.9, r * 1.25, 'G', 10)
    if every:
        for i in range(every, len(P) - every, every):
            d = (P[i + 1] - P[i - 1]).normalized()
            cyl(P[i] - d * r * 0.6, P[i] + d * r * 0.6, r * 1.3, clamp, 10)


def bolt(p, n, r=0.9, m='K'):
    """Ốc lục giác chìm trong chén."""
    p, n = V(p), V(n).normalized()
    lathe(p - n * 0.25, n, [(r * 1.55, 0), (r * 1.55, 0.28), (r * 1.35, 0.42), (r * 1.10, 0.42), (r * 1.06, 0.12)], m, 10, cap0=False)
    lathe(p - n * 0.2, n, [(r * 0.98, 0), (r * 0.98, 0.5), (r * 0.80, 0.70)], 'Ge', 6, cap0=False)


def piston(a, b, r, rod='S', body='K', clevis=True, lien=None, dai=0.66, tang=1):
    """Xi lanh thuỷ lực: thân, cổ phớt, ty, tai chốt hai đầu.
    lien=(tên, xương A, xương B): bắc qua khớp. Thân thành cụm riêng treo ở a trên xương A, ty treo ở b trên xương B; khi ráp hai cụm luôn ngắm nhau
    nên ty trượt trong thân. dai: chiều dài thân và ty so với khoảng cách gốc, hành trình cho phép từ dai tới 2*dai - 0.08.
    tang=2: lồng ba đoạn (thêm ống giữa) cho khớp gập sâu, hành trình từ dai tới 3*dai - 0.2. Đo hành trình thật bằng tim_theo.py."""
    a, b = V(a), V(b)
    d = b - a
    L = d.length
    d.normalize()
    u, v, w = frame(d, X if abs(d.x) < 0.8 else Y)

    def chot(c):
        if clevis:
            cyl(c - u * r * 1.25, c + u * r * 1.25, r * 0.85, 'K', 12)
            cyl(c - u * r * 1.4, c + u * r * 1.4, r * 0.4, 'S', 8)
    if not lien:
        lathe(a, d, [(r * 0.7, 0), (r, L * 0.03), (r, L * 0.16), (r * 1.16, L * 0.17), (r * 1.16, L * 0.21), (r * 0.94, L * 0.22), (r * 0.94, L * 0.46), (r * 1.18, L * 0.47), (r * 1.18, L * 0.54), (r * 0.8, L * 0.56), (r * 0.58, L * 0.57), (r * 0.58, L * 0.95), (r * 0.5, L)],
              body, 14, mats=[body, body, body, 'G', body, body, body, 'G', body, body, rod, rod])
        chot(a)
        chot(b)
        return
    cu, (ten, xa, xb) = CUR[0], lien
    duoi = ten[-2:] if ten[-2:] in ('.R', '.L') else ''
    ten = ten[:len(ten) - len(duoi)]
    A, B, C = ten + 'A' + duoi, ten + 'B' + duoi, ten + 'C' + duoi
    l = L * dai
    part(A, A, a, cu.coll).extra = dict(ngam=dict(cha=xa, dich=B, tu=list(a), toi=list(b)))
    lathe(a, d, [(r * 0.7, 0), (r, l * 0.05), (r, l * 0.26), (r * 1.16, l * 0.28), (r * 1.16, l * 0.35), (r * 0.94, l * 0.37), (r * 0.94, l * 0.80), (r * 1.18, l * 0.82), (r * 1.18, l * 0.95), (r * 0.8, l)], body, 14, mats=[body, body, body, 'G', body, body, body, 'G', body])
    chot(a)
    part(B, B, b, cu.coll).extra = dict(ngam=dict(cha=xb, dich=A, tu=list(b), toi=list(a)))
    q = 0.58 if tang == 1 else 0.46
    lathe(b, -d, [(r * q * 0.86, 0), (r * q, l * 0.05), (r * q, l * 0.96), (r * q * 0.86, l)], rod, 14)
    chot(b)
    if tang == 2:
        c = a + d * (L - l) / 2
        part(C, C, c, cu.coll).extra = dict(giua=dict(cha=A, dau=A, cuoi=B, tu=list(c), toi=list(b), dai=L))
        lathe(c, d, [(r * 0.62, 0), (r * 0.76, l * 0.03), (r * 0.76, l * 0.84), (r * 0.92, l * 0.86), (r * 0.92, l * 0.96), (r * 0.60, l)], rod, 14, mats=[rod, rod, 'G', 'G', rod])
    CUR[0] = cu


def disc(c, axis, r, h, core='D', trim='De', n=40, bolts=8, ref=X):
    """Đĩa trục khớp: vành sẫm, rãnh, mặt trong lõm có viền đồng mảnh."""
    u, v, w = frame(axis, ref)
    c = V(c)
    prof = [(0.94, 0), (1.0, 0.08), (1.0, 0.55), (0.95, 0.70), (0.80, 0.74), (0.78, 0.60), (0.735, 0.60), (0.72, 0.92), (0.66, 1.0), (0.605, 1.0), (0.595, 0.94), (0.565, 0.94), (0.555, 0.86), (0.30, 0.80), (0.28, 0.86), (0.10, 0.88), (0.01, 0.88)]
    ms = [core, core, trim, core, 'M', 'M', 'M', core, trim, 'G', 'G', 'G', core, core, core, core]
    lathe(c, w, [(r * a, h * b) for a, b in prof], core, n, mats=ms)
    for i in range(bolts):
        a = 2 * pi * (i + 0.5) / bolts
        bolt(c + (u * cos(a) + v * sin(a)) * r * 0.875 + w * h * 0.72, w, max(0.4, r * 0.045))


# ---------------------------------------------------------------- góc nhìn của ảnh 02
CF, CS, CB, ZE = (float(CFG['khung_nhin'][k]) for k in ('F', 'S', 'B', 'san'))
VIEW = {
    # tên: (hàm (cột, hàng) ra gốc tia, hướng tia). Mọi thứ dựng cho bên phải nhân vật (X âm)
    'F': (lambda x, y: V((x - CF, -900, ZE - y)), V((0, 1, 0))),
    'S': (lambda x, y: V((-900, x - CS, ZE - y)), V((1, 0, 0))),       # sườn ngoài
    'N': (lambda x, y: V((900, x - CS, ZE - y)), V((-1, 0, 0))),       # sườn trong
    'B': (lambda x, y: V((x - CB, 900, ZE - y)), V((0, -1, 0))),       # sau, nửa ảnh bên trái, đã soi gương
}
# toạ độ trong mặt ảnh của một điểm 3D
UVW = {'F': lambda p: (p.x + CF, ZE - p.z), 'S': lambda p: (p.y + CS, ZE - p.z), 'N': lambda p: (p.y + CS, ZE - p.z), 'B': lambda p: (p.x + CB, ZE - p.z)}


def P3(xf, y, xs):
    """Điểm 3D từ cột chính diện, hàng, cột mặt nghiêng của ảnh ba góc."""
    return V((xf - CF, xs - CS, ZE - y))


def plane(view, a, b, c):
    """Mặt phẳng qua ba mốc (cột, hàng, độ sâu), độ sâu là cột của góc nhìn còn lại. Trả hàm (cột, hàng) ra điểm 3D."""
    A = Matrix(((a[0], a[1], 1), (b[0], b[1], 1), (c[0], c[1], 1)))
    k = A.inverted() @ V((a[2], b[2], c[2]))
    if view == 'F':
        return lambda x, y: P3(x, y, k.x * x + k.y * y + k.z)
    if view == 'B':
        return lambda x, y: P3(x - CB + CF, y, k.x * x + k.y * y + k.z)
    return lambda x, y: P3(k.x * x + k.y * y + k.z, y, x)


# ---------------------------------------------------------------- tấm giáp đục cạnh
STY = {
    # kiểu: (mặt trên, vát, thành, vát hẹp ở cạnh trên, vát rộng ở cạnh dưới, bo mép)
    'I': ('I', 'G', 'G', 1.2, 3.6, 0.42),
    'G': ('G', 'G', 'G', 1.1, 2.4, 0.40),
    'D': ('D', 'D', 'D', 0.7, 1.5, 0.30),
    'K': ('K', 'K', 'K', 0.8, 1.4, 0.35),
    'T': ('T', 'T', 'T', 0.9, 2.0, 0.35),
    'W': ('W', 'W', 'W', 0.8, 1.6, 0.30),
    'M': ('M', 'M', 'M', 0.7, 1.3, 0.30),
}
STY.update({k: tuple(v) for k, v in CFG.get('kieu_tam', {}).items()})
for k_ in MATS:                                             # chất liệu không khai kieu_tam: cả tấm một chất
    STY.setdefault(k_, (k_, k_, k_, 0.9, 2.2, 0.35))


def newell(P):
    n = V((0, 0, 0))
    for i in range(len(P)):
        n += P[i].cross(P[(i + 1) % len(P)])
    return n.normalized() if n.length > 1e-9 else Z.copy()


def split_poly(Q, a, b):
    """Cắt đa giác [(điểm, cờ cạnh)] bằng đường thẳng ab. Trả hai mảnh, cạnh cắt mang cờ 1."""
    d = (b - a)
    side = lambda p: d.x * (p.y - a.y) - d.y * (p.x - a.x)
    out = []
    for sg in (1, -1):
        r = []
        n = len(Q)
        for i in range(n):
            (p, e), (q, _) = Q[i], Q[(i + 1) % n]
            sp, sq = side(p) * sg, side(q) * sg
            if sp >= 0:
                r.append((p, e))
            if (sp > 0 and sq < 0) or (sp < 0 and sq > 0):
                t = sp / (sp - sq)
                r.append((p.lerp(q, t), 1 if sp > 0 else e))
        if len(r) > 2 and abs(area2([p for p, _ in r])) > 2:
            out.append(r)
    return out


def hull(vs, fs, sty='I', th=5.0, c=None, glow=None, back=True, taper=0.0, bevel=None, mats=None, cutedge=(), down=None, facemat=None, ref=None, thin=None, rong=None, loi=True):
    """Tấm giáp từ một mặt nhiều diện hở: vs là đỉnh mép trên, fs là các diện hướng ra ngoài.
    Viền ngoài tự có vát (hẹp ở cạnh trên, rộng ở cạnh dưới), thành và đáy. Các diện giữ nguyên cạnh gãy.
    glow = (bề rộng viền, độ sâu, vật liệu) khoét ổ đèn ở giữa. facemat: vật liệu riêng theo diện.
    thin = {chỉ số đỉnh: hệ số} làm mỏng tấm tại đỉnh đó, dùng cho mũi nhọn. rong = {(a, b): bề rộng vát} cho từng cạnh viền.
    Mặt hổ phách (A) tự có viền cam đậm quanh lõi sáng (Al); loi=False thì để một màu."""
    vs = [V(p) for p in vs]
    fs = [tuple(f) for f in fs]
    mt, mc, mw, c0, c1, bw = STY[sty]
    if mats:
        mt, mc, mw = mats
    if c is not None:
        c0, c1 = (c, c) if not isinstance(c, (tuple, list)) else c
    bw = bw if bevel is None else bevel
    dn = V(down).normalized() if down is not None else -Z
    fn = [newell([vs[i] for i in f]) for f in fs]
    he = {}
    for k, f in enumerate(fs):
        for a, b in zip(f, f[1:] + f[:1]):
            he[(a, b)] = k
    nxt = {a: (b, k) for (a, b), k in he.items() if (b, a) not in he}
    prv = {b: (a, k) for a, (b, k) in nxt.items()}
    rong = {k: v for (a, b), v in (rong or {}).items() for k in ((a, b), (b, a))}
    ring_ = []                                             # các vòng biên
    left = set(nxt)
    while left:
        a = left.pop()
        loop = [a]
        b = nxt[a][0]
        while b != a:
            if b not in nxt or len(loop) > len(nxt):      # viền tự chạm ở một đỉnh: báo rõ thay vì lặp mãi
                raise ValueError(f'viền tấm trong {CUR[0].name} tự chạm hoặc hở tại {tuple(round(q, 1) for q in vs[b])}; kiểm lại danh sách diện')
            loop.append(b)
            left.discard(b)
            b = nxt[b][0]
        ring_.append(loop)
    info = {}
    for loop in ring_:
        for b in loop:
            a, k0 = prv[b]
            d, k1 = nxt[b]
            e0, e1 = (vs[b] - vs[a]).normalized(), (vs[d] - vs[b]).normalized()
            n0, n1 = fn[k0], fn[k1]
            i0, i1 = n0.cross(e0).normalized(), n1.cross(e1).normalized()
            N = (n0 + n1)
            N = N.normalized() if N.length > 1e-6 else n0
            w = []
            for i_, key in ((i0, (a, b)), (i1, (b, d))):
                cut = key in cutedge or (key[1], key[0]) in cutedge
                w.append(rong[key] if key in rong else 0.7 if cut else lerp(c0, c1, smooth(-0.55, 0.75, -i_.dot(dn))))
            def solve(w0, w1):
                M_ = Matrix((i0, i1, N))
                if abs(M_.determinant()) < 0.12:
                    q = (i0 * w0 + i1 * w1) * 0.5
                    q -= N * q.dot(N)
                else:
                    q = M_.inverted() @ V((w0, w1, 0))
                lim = 2.4 * max(w0, w1)
                return q * (lim / q.length) if q.length > lim else q
            info[b] = (solve(*w), solve(1, 1), N, sum(w) / 2)
    # co viền lại nếu có diện bị lật
    k = 1.0
    gw = glow[0] if glow else 0.0
    hp = loi and 'A' in ((glow[2] if glow else mt), )
    if hp:                                                # viền cam đậm quanh lõi, theo cỡ tấm
        dt_ = sum(area3([vs[i] for i in f]) for f in fs)
        cv_ = sum((vs[a] - vs[b]).length for l in ring_ for a, b in zip(l, l[1:] + l[:1]))
        hw = min(3.2, max(0.45, 0.34 * (2 * dt_ / max(cv_, 1e-6) - gw - (c0 + c1) / 2)))
    mon_ = hw if hp and not glow else 0.0
    for _ in range(16):
        ok = True
        for f, n in zip(fs, fn):
            q = [vs[i] + (info[i][0] * k + info[i][1] * (gw + (hw if hp and glow else 0) + mon_) * k if i in info else V((0, 0, 0))) for i in f]
            m_ = V((0, 0, 0))
            for i in range(len(q)):
                m_ += q[i].cross(q[(i + 1) % len(q)])
            m0 = V((0, 0, 0))
            for i in range(len(f)):
                m0 += vs[f[i]].cross(vs[f[(i + 1) % len(f)]])
            if m_.dot(n) < 0.04 * m0.length:
                ok = False
                break
        if ok:
            break
        k *= 0.78
    V2, F2, M2, U2, W2, L2 = [], [], [], [], [], []

    def add(p):
        V2.append(p)
        return len(V2) - 1
    # các vòng viền: (hệ số vát, co thêm, hạ sâu, mòn)
    dz = 0.72
    mid = c1 * k > 2.1
    lay = [('A', None), ('B', None)] + ([('m', None)] if mid else []) + [('C', None)]
    if glow:
        lay += [('g', None), ('h', None)] + ([('i', None)] if hp else [])
    elif hp:
        lay += [('w', None)]
    R = {}
    for loop in ring_:
        for b in loop:
            d, u, N, wa = info[b]
            v = vs[b]
            tk = max(th * thin[b], dz * wa * k + 0.12) if thin and b in thin else max(th, dz * wa * k + 0.5)
            r = {'A': v - N * tk + u * taper, 'B': v - N * (dz * wa * k)}
            if mid:
                r['m'] = v + d * (0.5 * k) - N * (dz * wa * k * 0.5)
            r['C'] = v + d * k
            if glow:
                r['g'] = v + d * k + u * (gw * k)
                r['h'] = r['g'] - N * glow[1]
                if hp:
                    r['i'] = r['h'] + u * (hw * k) + N * (0.34 * hw * k)
            elif hp:
                r['w'] = v + d * k + u * (mon_ * k) + N * (0.34 * hw * k)
            R[b] = {a: add(p) for a, p in r.items()}
    wv = {'A': 0.0, 'B': 1.0, 'm': 0.0, 'C': 1.0, 'g': 0.6, 'h': 0.0, 'w': 0.0, 'i': 0.0}
    seg = {'AB': mw, 'Bm': mc, 'mC': mc, 'BC': mc, 'Cw': mt, 'Cg': mt, 'gh': mt, 'hi': glow[2] if glow else mt}
    for loop in ring_:
        L = 0.0
        for i, a in enumerate(loop):
            b = loop[(i + 1) % len(loop)]
            l1 = L + (vs[b] - vs[a]).length
            h = 0.0
            fk = nxt[a][1]
            for (x, _), (y, _) in zip(lay, lay[1:]):
                p = (R[a][x], R[b][x], R[b][y], R[a][y])
                dh = max(0.05, (V2[p[3]] - V2[p[0]]).length)
                F2.append(p)
                U2.append([(L, h), (l1, h), (l1, h + dh), (L, h + dh)])
                h += dh
                mm = seg[x + y]
                L2.append(2 if x + y in ('Cw', 'hi') else 1)
                if facemat and mm == mt and facemat[fk]:
                    mm = facemat[fk]
                M2.append(mm)
                wx, wy = wv[x], wv[y]
                if x == 'g':
                    wx = 0.3
                W2.append([wx, wx, wy, wy])
            L = l1
    last, ng = lay[-1][0], len(F2)
    inner = {}
    o = sum(vs, V((0, 0, 0))) / len(vs)
    n = V((0, 0, 0))
    for f, q in zip(fs, fn):
        n += q * abs(area3([vs[i] for i in f]))
    n = n.normalized() if n.length > 1e-9 else Z.copy()
    up = -dn if ref is None else V(ref)
    vv = up - n * up.dot(n)
    if vv.length < 0.2:
        vv = Y - n * n.y
    vv.normalize()
    uu = vv.cross(n).normalized()
    pl = lambda p: ((p - o).dot(uu), (p - o).dot(vv))
    for k_, f in enumerate(fs):
        g = []
        for i in f:
            if i in R:
                g.append(R[i][last])
            else:
                if i not in inner:
                    sink = V((0, 0, 0))
                    if glow:
                        sink = -n * glow[1]
                    inner[i] = add(vs[i] + sink + n * (0.34 * hw * k if hp else 0))
                g.append(inner[i])
        F2.append(tuple(g))
        # UV của diện dốc chiếu theo chính diện đó để vân không giãn
        m_ = fn[k_]
        v3 = vv - m_ * vv.dot(m_)
        v3 = v3.normalized() if v3.length > 0.2 else vv
        u3 = v3.cross(m_).normalized()
        U2.append([((V2[i] - o).dot(u3), (V2[i] - o).dot(v3)) for i in g])
        M2.append('Al' if hp else glow[2] if glow else (facemat[k_] if facemat and facemat[k_] else mt))
        W2.append([0.0] * len(g))
    nt_ = len(F2)
    if back:
        low = {}
        for k_, f in enumerate(fs):
            g = []
            for i in reversed(f):
                if i in R:
                    g.append(R[i]['A'])
                else:
                    if i not in low:
                        low[i] = add(vs[i] - n * (th * thin.get(i, 1) if thin else th))
                    g.append(low[i])
            F2.append(tuple(g))
            U2.append([(-a, b) for a, b in (pl(V2[i]) for i in g)])
            M2.append(back if isinstance(back, str) else mw)
            W2.append([0.0] * len(g))
    return shell(V2, F2, mt, uv=U2, mats=M2, bevel=bw, seg=1, sharp=180, blim=7, wear=W2, fr=(uu, V(n) * -1, vv), tag='giap', lop=L2 + [2] * (nt_ - ng) + [3] * (len(F2) - nt_))


def area3(P):
    n = V((0, 0, 0))
    for i in range(1, len(P) - 1):
        n += (P[i] - P[0]).cross(P[i + 1] - P[0])
    return n.length / 2


def merge_flat(vs, fs, eps=0.035):
    """Gộp các tam giác đồng phẳng kề nhau thành diện để bớt lưới."""
    n = [newell([vs[i] for i in f]) for f in fs]
    par = list(range(len(fs)))

    def find(a):
        while par[a] != a:
            a = par[a]
        return a
    he = {}
    for k, f in enumerate(fs):
        for a, b in zip(f, f[1:] + f[:1]):
            he[(a, b)] = k
    for (a, b), k in list(he.items()):
        j = he.get((b, a))
        if j is not None and (n[k] - n[j]).length < eps:
            p, q = find(k), find(j)
            if p != q:
                par[q] = p
    grp = {}
    for k in range(len(fs)):
        grp.setdefault(find(k), []).append(k)
    out = []
    for g in grp.values():
        if len(g) == 1:
            out.append(tuple(fs[g[0]]))
            continue
        s = set(g)
        nx, bad = {}, False
        for k in g:
            f = fs[k]
            for a, b in zip(f, f[1:] + f[:1]):
                if he.get((b, a)) not in s:
                    bad |= a in nx
                    nx[a] = b
        st = next(iter(nx)) if nx else None
        lp, b = [st], nx.get(st)
        while b is not None and b != st and len(lp) <= len(nx):
            lp.append(b)
            b = nx.get(b)
        if bad or b != st or len(lp) != len(nx):              # có lỗ hoặc chạm đỉnh: giữ tam giác
            out += [tuple(fs[k]) for k in g]
        else:
            out.append(tuple(lp))
    return out


def chisel(out, hint, ridge=None, sty='I', th=5.0, rise=2.2, cuts=(), gap=0.0, lift=0.0, **kw):
    """Tấm đục: out là đường viền 3D ở mép trên, hint là hướng mặt ngoài.
    ridge: None để tự tìm sống giữa, [] hoặc 'flat' là phẳng, hoặc danh sách các nét [(điểm 3D), ...].
    cuts: các cặp điểm 3D chia tấm thành mảnh có khe. lift: đẩy cả tấm ra ngoài bấy nhiêu px."""
    if lift:
        d_ = V(hint).normalized() * lift
        mv_ = lambda l: [V(p) + d_ for p in l]
        out, cuts = mv_(out), [tuple(mv_(q)) for q in cuts]
        ridge = ridge if ridge in (None, 'flat') or not ridge else [mv_(l) for l in ridge]
    P = [V(p) for p in out]
    q_ = [P[0]]
    for p in P[1:]:
        if (p - q_[-1]).length > 0.35:
            q_.append(p)
    if (q_[0] - q_[-1]).length < 0.35:
        q_.pop()
    P = q_
    n = newell(P)
    if n.dot(V(hint)) < 0:
        P.reverse()
        n = -n
    if ridge == 'flat':
        ridge = []
    vv = Z - n * n.z
    if vv.length < 0.15:
        vv = Y * (1 if n.z < 0 else -1)
        vv = vv - n * vv.dot(n)
    vv.normalize()
    uu = vv.cross(n).normalized()
    o = sum(P, V((0, 0, 0))) / len(P)
    to2 = lambda p: V(((p - o).dot(uu), (p - o).dot(vv)))
    hh = lambda p: (p - o).dot(n)
    to3 = lambda p, h_: o + uu * p.x + vv * p.y + n * h_
    Q, H = [to2(p) for p in P], [hh(p) for p in P]
    R = [[V(p) for p in line] for line in (ridge or [])]

    def surf(poly, hs, lines):
        """Tam giác hoá viền và các nét sống: (đỉnh 2D, cao độ, tam giác, chỉ số viền)."""
        pts, hz, ed = list(poly), list(hs), []
        for l in lines:
            i0, pv = len(pts), None
            for j, (p, h_) in enumerate(l):
                if not inside(p, poly):
                    pv = None
                    continue
                pts.append(p)
                hz.append(h_)
                if pv is not None:
                    ed.append((len(pts) - 2, len(pts) - 1))
                pv = j
        c_ = delaunay_2d_cdt([V((p.x, p.y)) for p in pts], ed, [list(range(len(poly)))], 1, 1e-4, True)
        hv = []
        for i, ids in enumerate(c_[3]):
            if ids:
                hv.append(hz[ids[0]])
            else:                                             # giao điểm phát sinh: lấy theo cạnh gần nhất
                w_ = [(1 / ((c_[0][i] - V((p.x, p.y))).length + 1e-6) ** 2, h_) for p, h_ in zip(pts, hz)]
                w_.sort(reverse=True)
                hv.append(sum(a * b for a, b in w_[:3]) / sum(a for a, _ in w_[:3]))
        return c_[0], hv, [tuple(f) for f in c_[2]]

    def height(S, p):
        best = None
        for f in S[2]:
            a, b_, c_ = (S[0][i] for i in f)
            d = (b_.y - c_.y) * (a.x - c_.x) + (c_.x - b_.x) * (a.y - c_.y)
            if abs(d) < 1e-9:
                continue
            l0 = ((b_.y - c_.y) * (p.x - c_.x) + (c_.x - b_.x) * (p.y - c_.y)) / d
            l1 = ((c_.y - a.y) * (p.x - c_.x) + (a.x - c_.x) * (p.y - c_.y)) / d
            l2 = 1 - l0 - l1
            e = -min(l0, l1, l2, 0)
            if best is None or e < best[0]:
                best = (e, l0 * S[1][f[0]] + l1 * S[1][f[1]] + l2 * S[1][f[2]])
            if e == 0:
                break
        return best[1] if best else 0.0

    lines = [[(to2(p), hh(p)) for p in l] for l in R]
    base = surf(Q, H, lines) if cuts else None
    pieces = [[(p, 0) for p in Q]]
    for a, b in cuts:
        a, b = to2(V(a)), to2(V(b))
        nx = []
        for pc in pieces:
            s = split_poly(pc, a, b)
            nx += s if len(s) == 2 else [pc]
        pieces = nx
    res = []
    for pc in pieces:
        q, fl = [p for p, _ in pc], [e for _, e in pc]
        keep = [i for i in range(len(q)) if (q[i] - q[i - 1]).length > 0.3]
        q, fl = [q[i] for i in keep], [fl[i] for i in keep]
        k = len(q)
        if k < 3:
            continue
        hq = [height(base, p) for p in q] if base else [H[i] for i in keep]
        if gap or any(fl):
            q2, _ = fit_inset(q, [0.42 if fl[i] else gap for i in range(k)])
            if base:
                hq = [height(base, p) for p in q2]
            q = q2
        ls = lines
        if ridge is None:                                     # tự tìm sống theo trục dài
            cc = sum(q, V((0, 0))) / k
            per = sum((q[(i + 1) % k] - q[i]).length for i in range(k))
            rin = 2 * area2(q) / max(per, 1e-6)
            ev, ec = np.linalg.eigh(np.cov(np.array([tuple(p) for p in q]).T))
            ax = V((ec[0, 1], ec[1, 1]))
            ends = []
            for sg in (1, -1):
                best = None
                for i in range(k):
                    a, b_ = q[i] - cc, q[(i + 1) % k] - cc
                    e = b_ - a
                    d = ax.x * sg * e.y - ax.y * sg * e.x
                    if abs(d) < 1e-9:
                        continue
                    t = (a.x * e.y - a.y * e.x) / d
                    s_ = (a.x * ax.y * sg - a.y * ax.x * sg) / d
                    if t > 0 and -1e-6 <= s_ <= 1 + 1e-6 and (best is None or t < best):
                        best = t
                ends.append(cc + ax * sg * (best or 0))
            ls = []
            if (ends[0] - ends[1]).length > 2 and inside(cc, q) and all(inside(cc.lerp(e, 0.6), q) for e in ends):
                asp = max(0.0, 1 - sqrt(max(ev[0], 0) / max(ev[1], 1e-9)))
                kf = 0.22 + 0.45 * asp
                r0, r1 = cc.lerp(ends[0], kf), cc.lerp(ends[1], kf)
                hm = sum(hq) / k
                S0 = surf(q, hq, [])
                rz = min(rise, rin * 0.42)
                ls = [[(r0, height(S0, r0) + rz), (r1, height(S0, r1) + rz)] if (r0 - r1).length > 1.2 else [(cc, height(S0, cc) + rz)]]
        S = surf(q, hq, ls)
        vs = [to3(p, h_) for p, h_ in zip(S[0], S[1])]
        fs = merge_flat(vs, S[2])
        used = sorted({i for f in fs for i in f})
        mp = {a: i for i, a in enumerate(used)}
        ce = set()
        if any(fl):                                          # cạnh sinh ra do cắt khe thì vát hẹp
            cp = [(to3(q[i], hq[i]), to3(q[(i + 1) % k], hq[(i + 1) % k])) for i in range(k) if fl[i]]
            loc = lambda p: min(range(len(used)), key=lambda j: (vs[used[j]] - p).length)
            ce = {(loc(a), loc(b)) for a, b in cp}
        res.append(hull([vs[a] for a in used], [tuple(mp[i] for i in f) for f in fs], sty, th, cutedge=ce, **kw))
    return res


def mask(pts, faces, sym=None, weld=0.06, out=None, **kw):
    """Mặt nhiều diện đặt tên đỉnh: pts = {tên: điểm 3D}, faces = ['a b c d', ...]; chiều quấn tự chỉnh theo out (véc tơ hoặc hàm).
    sym là hàm soi gương điểm (ví dụ qua mặt phẳng giữa chi); đỉnh nằm trên mặt phẳng tự hàn."""
    names = list(pts)
    vs = [V(pts[n]) for n in names]
    ix = {n: i for i, n in enumerate(names)}
    fs = [tuple(ix[a] for a in f.split()) for f in faces]
    if sym:
        mp = []
        for p in list(vs):
            q = V(sym(p))
            if (q - p).length < weld * 2:
                mp.append(len(mp))
            else:
                vs.append(q)
                mp.append(len(vs) - 1)
        fs += [tuple(mp[i] for i in reversed(f)) for f in fs]
    tn = kw.pop('thin', None)
    if tn:
        kw['thin'] = {ix[a]: f for a, f in tn.items()}
        if sym:
            kw['thin'].update({mp[ix[a]]: f for a, f in tn.items()})
    rg = kw.pop('rong', None)
    if rg:                                                # {'a b': bề rộng} theo tên đỉnh
        e_ = {tuple(ix[a] for a in k.split()): v for k, v in rg.items()}
        if sym:
            e_.update({tuple(mp[i] for i in k): v for k, v in list(e_.items())})
        kw['rong'] = e_
    fm = kw.pop('fm', None)
    if fm:
        fm = [fm.get(f) for f in faces]
        fm = fm + fm if sym else fm
        kw['facemat'] = fm[:len(fs)]
    if out is not None:
        fs = wind(vs, fs, out if callable(out) else (lambda c: out))
    return hull(vs, fs, **kw)


def ngoc(P, faces, canh=None, trong=0.55, out=None, lift=0.0, cao=1.5, vat=1.0, w=1.3, vien=0.16, m='A', bevel=0.2):
    """Tinh thể cắt cạnh sáng từ trong. P = {tên: điểm trên mặt}, faces là các mặt cắt; ánh sáng dồn ra gờ cắt rồi tan dần vào mặt.
    canh = {'a b': nhiệt hoặc (nhiệt a, nhiệt b)}: gờ hắt sáng; gờ trong không ghi thì không có vệt, gờ viền không ghi lấy vien.
    trong: nhiệt giữa mặt, một số hay {mặt: số hoặc danh sách theo đỉnh}. w: bề rộng vệt tan. vat, cao: vát ngoài và chiều dày viên.
    lift: đẩy cả viên ra theo hướng out bấy nhiêu px."""
    ten = list(P)
    vs = [V(P[k]) for k in ten]
    f0 = [tuple(ten.index(a) for a in f.split()) for f in faces]
    ra = out if callable(out) else (lambda c: V(out))
    fs = wind(vs, f0, ra)
    if lift:
        vs = [p + ra(p).normalized() * lift for p in vs]
    H = {}
    for e, h in (canh or {}).items():
        a, b = (ten.index(q) for q in e.split())
        h = h if isinstance(h, (tuple, list)) else (h, h)
        H[(a, b)], H[(b, a)] = h, h[::-1]
    co = {(a, b) for f in fs for a, b in zip(f, f[1:] + f[:1])}
    V2, F2, N2, L2 = list(vs), [], [], []
    nf = [newell([vs[i] for i in f]) for f in fs]
    for f, g, n, ten_f in zip(fs, f0, nf, faces):
        t = trong.get(ten_f, 0.55) if isinstance(trong, dict) else trong
        t = {i: (t[k] if isinstance(t, (tuple, list)) else t) for k, i in enumerate(g)}
        q = [vs[i] for i in f]
        cv = sum((p - r).length for p, r in zip(q, q[1:] + q[:1]))
        ww = min(w, 0.62 * 2 * abs(area3(q)) / max(cv, 1e-6))
        tr = []
        for k, p in enumerate(q):
            i0, i1 = n.cross((p - q[k - 1]).normalized()), n.cross((q[(k + 1) % len(q)] - p).normalized())
            u = (i0 + i1) / max(0.25, 1 + i0.dot(i1)) * ww
            tr.append(len(V2))
            V2.append(p + u)
        for k, a in enumerate(f):
            j = (k + 1) % len(f)
            b = f[j]
            h = H.get((a, b)) or ((t[a], t[b]) if (b, a) in co else (vien, vien))
            F2.append((a, b, tr[j], tr[k]))
            N2.append([h[0], h[1], t[b], t[a]])
            L2.append(2)
        F2.append(tuple(tr))
        N2.append([t[i] for i in f])
        L2.append(2)
    # vát ngoài và đáy
    bien = {a: b for a, b in co if (b, a) not in co}
    truoc = {b: a for a, b in bien.items()}
    mat = {e: k for k, f in enumerate(fs) for e in zip(f, f[1:] + f[:1])}
    day = {}
    for i, p in enumerate(vs):
        ks = [k for k, f in enumerate(fs) if i in f]
        N = sum((nf[k] for k in ks), V((0, 0, 0))).normalized()
        u = V((0, 0, 0))
        if i in bien:
            e0, e1 = (truoc[i], i), (i, bien[i])
            o0, o1 = ((vs[b] - vs[a]).normalized().cross(nf[mat[(a, b)]]) for a, b in (e0, e1))
            u = (o0 + o1) / max(0.35, 1 + o0.dot(o1)) * vat
        day[i] = len(V2)
        V2.append(p + u - N * cao)
    for a, b in bien.items():
        h = H.get((a, b), (vien, vien))
        F2.append((b, a, day[a], day[b]))
        N2.append([h[1], h[0], 0.05, 0.05])
        L2.append(1)
    for f in fs:
        F2.append(tuple(day[i] for i in reversed(f)))
        N2.append([0.0] * len(f))
        L2.append(3)
    return shell(V2, F2, m, bevel=bevel, sharp=180, blim=7, tag='ngoc', lop=L2, nong=N2)


def da(vien_, dinh, out, canh=(0.72, 1.0), mat=(0.34, 0.66), **kw):
    """Viên đá hình chóp: vien_ là các điểm quanh viền, dinh là đỉnh nhô ra; ánh sáng chạy theo gờ và chụm về đỉnh."""
    n = len(vien_)
    F = [f'a{i} a{(i + 1) % n} m' for i in range(n)]
    return ngoc({**{f'a{i}': p for i, p in enumerate(vien_)}, 'm': dinh}, F, {f'a{i} m': canh for i in range(n)}, {f: (mat[0], mat[0], mat[1]) for f in F}, out, **kw)


def manh(P, nhom, R, khe=0.42, **kw):
    """Nhóm tấm ghép sát dùng chung đỉnh: mỗi phần tử của nhom là (hướng ra, [diện], {diện: vật liệu} hoặc None[, {đỉnh: hệ số độ dày}]) và thành một vỏ riêng.
    Cạnh chung giữa hai tấm tự vát hẹp bằng khe, nên nhìn ra nét ghép mảnh chứ không hở; cạnh ngoài vát theo R = {'a b': bề rộng}."""
    ca = [{frozenset(e) for f in fs for l in (f.split(),) for e in zip(l, l[1:] + l[:1])} for _, fs, *_ in nhom]
    for i, (o, fs, fm, *mong) in enumerate(nhom):
        dung_ = {k for f in fs for k in f.split()}
        rg = {k: v for k, v in R.items() if set(k.split()) <= dung_}
        for e in ca[i]:
            if any(e in ca[j] for j in range(len(nhom)) if j != i):
                rg[' '.join(sorted(e))] = khe
                rg.pop(' '.join(sorted(e, reverse=True)), None)
        mask({k: P[k] for k in P if k in dung_}, fs, out=V(o), rong=rg, fm=fm, **{**kw, **({'thin': {a: t for a, t in mong[0].items() if a in dung_}} if mong else {})})


def wind(vs, fs, out):
    """Đồng nhất chiều quấn các diện kề nhau, rồi lật cả mặt nếu tổng pháp tuyến ngược hướng ngoài out(tâm diện)."""
    fs = [tuple(f) for f in fs]
    ed = {}
    for k, f in enumerate(fs):
        for a, b in zip(f, f[1:] + f[:1]):
            ed.setdefault((a, b) if a < b else (b, a), []).append(k)
    seen = [False] * len(fs)
    for st in range(len(fs)):
        if seen[st]:
            continue
        seen[st], q, isl = True, [st], [st]
        while q:
            k = q.pop()
            f = fs[k]
            for a, b in zip(f, f[1:] + f[:1]):
                for j in ed[(a, b) if a < b else (b, a)]:
                    if not seen[j]:
                        g = fs[j]
                        if (a, b) in zip(g, g[1:] + g[:1]):
                            fs[j] = tuple(reversed(g))
                        seen[j] = True
                        q.append(j)
                        isl.append(j)
        t = 0.0
        for k in isl:
            P = [vs[i] for i in fs[k]]
            c = sum(P, V((0, 0, 0))) / len(P)
            t += newell(P).dot(V(out(c))) * area3(P)
        if t < 0:
            for k in isl:
                fs[k] = tuple(reversed(fs[k]))
    return fs


def band(rows, out, cuts=(), gap=0.45, facemat=None, tips=(1, 1), **kw):
    """Dải giáp uốn: rows là các đường điểm 3D cùng số điểm (đường đầu và đường cuối là hai mép, đường giữa là sống).
    cuts: chỉ số điểm chia dải thành khúc có khe. Hai mép chụm nhau ở đầu thì tự hàn thành mũi nhọn.
    facemat(j, i): vật liệu riêng cho ô ở đường j, đoạn i. tips: hệ số độ dày ở hai đầu dải (mũi nhọn lấy khoảng 0.05). Trả danh sách vỏ."""
    rows = [[V(p) for p in r] for r in rows]
    n = len(rows[0])
    st = [0] + [i for i in sorted(cuts) if 0 < i < n - 1] + [n - 1]
    res = []
    for a, b in zip(st, st[1:]):
        vs, ix, key = [], {}, {}
        for j, r in enumerate(rows):
            for i in range(a, b + 1):
                p = r[i].copy()
                for e, nb in ((a, a + 1), (b, b - 1)):
                    if i == e and e not in (0, n - 1) and (r[nb] - p).length > 1e-6:
                        p += (r[nb] - p).normalized() * min(gap, (r[nb] - p).length * 0.3)
                hit = next((k for k, q in enumerate(vs) if (q - p).length < 0.08), None)
                if hit is None:
                    vs.append(p)
                    hit = len(vs) - 1
                ix[(j, i)] = hit
        fs, fm = [], []
        for j in range(len(rows) - 1):
            for i in range(a, b):
                f = []
                for k in (ix[(j, i)], ix[(j, i + 1)], ix[(j + 1, i + 1)], ix[(j + 1, i)]):
                    if k not in f:
                        f.append(k)
                if len(f) > 2:
                    fs.append(tuple(f))
                    fm.append(facemat(j, i) if facemat else None)
        ce = set()
        for e in (a, b):
            if e not in (0, n - 1):
                ce |= {(ix[(j, e)], ix[(j + 1, e)]) for j in range(len(rows) - 1)}
        fs = wind(vs, fs, out if callable(out) else (lambda c: out))
        tn = {ix[(j, e)]: f for e, f in ((0, tips[0]), (n - 1, tips[1])) if f != 1 and a <= e <= b for j in range(len(rows))}
        res.append(hull(vs, fs, cutedge=ce, facemat=fm if facemat else None, thin=tn or None, **kw))
    return res


class Limb:
    """Chi bên phải nhân vật với hai nửa đối xứng: trục đi qua hai khớp a, b = (cột F, hàng, cột S), mặt trước xoay ra ngoài yaw độ.
    Toạ độ riêng (o, f, hàng): o ra phía ngoài thân, f ra trước. Hai góc nhìn của ảnh giải ra o và f."""

    def __init__(self, a, b, yaw):
        self.a, self.b = P3(*a), P3(*b)
        self.s, self.c = sin(radians(yaw)), cos(radians(yaw))

    def ax(self, row):
        z = ZE - row
        t = (z - self.a.z) / (self.b.z - self.a.z)
        return self.a.x + (self.b.x - self.a.x) * t, self.a.y + (self.b.y - self.a.y) * t

    def w(self, o, f, row):
        cx, cy = self.ax(row)
        return V((cx - self.c * o - self.s * f, cy + self.s * o - self.c * f, ZE - row))

    def loc(self, p):
        """Ngược của w: (o, f, hàng)."""
        cx, cy = self.ax(ZE - p.z)
        x, y = p.x - cx, p.y - cy
        return (-self.c * x + self.s * y, -self.s * x - self.c * y, ZE - p.z)

    def i(self, xf, row, xs):
        """Chi tiết có đôi: xf là cột chính diện của bản phía trong, xs là cột mặt nghiêng của bản phía ngoài."""
        cx, cy = self.ax(row)
        A, B = xf - CF - cx, xs - CS - cy
        f = (self.s * A - self.c * B) / (self.c ** 2 - self.s ** 2)
        return ((A + self.s * f) / self.c, f, row)

    def e(self, xf, row, xs):
        """Cùng một điểm phía ngoài thấy ở cả hai góc."""
        cx, cy = self.ax(row)
        x, y = xf - CF - cx, xs - CS - cy
        return (-self.c * x + self.s * y, -self.s * x - self.c * y, row)

    def r(self, xb, row, xs):
        """Điểm thấy ở mặt sau (cột B) và mặt nghiêng."""
        return self.e(xb - CB + CF, row, xs)

    def m(self, o, row, xs):
        """Chi tiết giữa: nửa bề rộng o và cột mặt nghiêng của góc phía ngoài."""
        cx, cy = self.ax(row)
        return (o, (cy + self.s * o - (xs - CS)) / self.c, row)

    def out(self, p, d=0.0):
        """Hướng ra ngoài trục tại điểm riêng p."""
        o, f, row = p
        q = V((-self.c * o - self.s * f, self.s * o - self.c * f, 0))
        return q.normalized() if q.length > 1e-6 else V((-self.s, -self.c, 0))

    def mir(self, p):
        o, f, row = self.loc(V(p))
        return self.w(-o, f, row)

    def plate(self, pts, ridge=None, hint=None, sides='ei', lift=0.0, cuts=(), de=0.0, **kw):
        """Tấm đục từ các điểm riêng; sides: e ngoài, i trong. de dời bản ngoài ra xa trục bấy nhiêu px (âm là vào)."""
        res = []
        P0, R0, C0 = pts, ridge, cuts
        for sd in sides:
            g = 1 if sd == 'e' else -1
            sh = (lambda p: (p[0] + de, *p[1:])) if sd == 'e' and de else (lambda p: p)
            pts, cuts = [sh(p) for p in P0], [(sh(a), sh(b)) for a, b in C0]
            ridge = R0 if R0 is None or R0 == 'flat' or not R0 else [[sh(p) for p in l] for l in (R0 if isinstance(R0[0], list) else [R0])]
            c = [sum(p[k] for p in pts) / len(pts) for k in range(3)]
            h = self.out((c[0] * g, c[1], c[2])) if hint is None else self.dir(hint[0] * g, hint[1], hint[2])
            f = lambda p: self.w(p[0] * g, p[1], p[2]) + h * lift
            rl = None if ridge is None else [] if ridge == 'flat' or not ridge else ridge if isinstance(ridge[0], list) else [ridge]
            res += chisel([f(p) for p in pts], h, rl if rl is None else [[f(p) for p in l] for l in rl], cuts=[(f(a), f(b)) for a, b in cuts], **kw)
        return res

    def dir(self, o, f, z=0.0):
        """Véc tơ hướng: o ra ngoài, f ra trước, z lên."""
        return V((-self.c * o - self.s * f, self.s * o - self.c * f, z)).normalized()

    def ngoc(self, pts, faces, canh=None, trong=0.55, out=(1, 0, 0), sides='ei', de=0.0, **kw):
        """Tinh thể theo toạ độ riêng, có cả bản ngoài (e) và bản trong (i). de dời bản ngoài ra xa trục như plate."""
        for sd in sides:
            g = 1 if sd == 'e' else -1
            ngoc({k: self.w((p[0] + (de if sd == 'e' else 0)) * g, p[1], p[2]) for k, p in pts.items()}, faces, canh, trong, self.dir(out[0] * g, *out[1:]), **kw)

    def mid(self, half, ridge=None, hint=(0, 1, 0), lift=0.0, **kw):
        """Tấm giữa: half chạy từ đỉnh xuống đáy ở nửa ngoài (o >= 0), nửa kia tự soi."""
        pts = [p for p in half] + [(-p[0], p[1], p[2]) for p in reversed(half) if abs(p[0]) > 0.05]
        h = self.dir(*hint)
        f = lambda p: self.w(*p) + h * lift
        rl = None if ridge is None else [] if ridge == 'flat' or not ridge else ridge if isinstance(ridge[0], list) else [ridge]
        return chisel([f(p) for p in pts], h, rl if rl is None else [[f(p) for p in l] for l in rl], **kw)

    def body(self, rows, n=72, step=4.0, vat=()):
        """Thân siêu elip theo toạ độ riêng: rows = [(hàng, nửa rộng ngoài, nửa rộng trong, trước, sau, độ vuông, dời tâm f, dời tâm o)].
        Trước và sau đo từ trục chi; dời tâm chỉ đổi chỗ phình rộng nhất. vat: [((o, f), [(hàng, khoảng cách)])] gọt phẳng theo hướng (o, f)."""
        u, v = V((-self.c, self.s, 0)), V((self.s, self.c, 0))
        t = []
        for r in rows:
            row, eo, ei, fr, bk = r[:5]
            cx, cy = self.ax(row)
            q = V((cx, cy, 0))
            df, do = r[6] if len(r) > 6 else 0.0, r[7] if len(r) > 7 else 0.0
            t.append((ZE - row, q.dot(u) + do, q.dot(v) - df, eo - do, ei + do, bk + df, fr - df, r[5] if len(r) > 5 else 2.4))
        return Body((0, 0, 0), u, v, Z, t, n=n, step=step, vat=[(degrees(atan2(-f, o)), [(ZE - r, d) for r, d in tb]) for (o, f), tb in vat])

    def mask(self, pts, faces, sides=None, **kw):
        """Mặt nhiều diện theo toạ độ riêng. sides None: hàn hai nửa qua mặt giữa; 'ei', 'e', 'i': bản rời từng bên."""
        P = {n: self.w(*p) for n, p in pts.items()}
        if 'out' not in kw:
            def far(c):
                cx, cy = self.ax(ZE - c.z)
                return V((c.x - cx, c.y - cy, 0))
            kw['out'] = far
        elif isinstance(kw['out'], tuple):
            kw['out'] = self.dir(*kw['out'])
        if sides is None:
            return mask(P, faces, sym=self.mir, **kw)
        out = []
        for sd in sides:
            if sd == 'e':
                out.append(mask(P, faces, **kw))
            else:
                k2 = dict(kw)
                if not callable(kw['out']):
                    q_ = V(kw['out'])
                    k2['out'] = self.mir(self.w(0, 0, 600) + q_) - self.w(0, 0, 600)
                out.append(mask({n: self.mir(p) for n, p in P.items()}, faces, **k2))
        return out


# ---------------------------------------------------------------- mặt nền để ghép giáp
class Body:
    """Mặt siêu elip quét dọc w. Bảng (h, cu, cv, ax, bx, ay, by, p); s vòng quanh, s = 0 về +u, 0.25 về +v.
    vat: các mặt phẳng gọt bớt thân để giáp ngồi khít, mỗi mặt là (góc pháp tuyến tính từ +u sang +v theo độ, [(h, khoảng cách từ tâm)])."""

    def __init__(self, o, u, v, w, table, n=72, step=4.0, vat=()):
        self.vat = [(cos(radians(a)), sin(radians(a)), sorted(t)) for a, t in vat]
        self.o, self.u, self.v, self.w = V(o), V(u), V(v), V(w)
        self.t = sorted(table, key=lambda r: r[0])
        self.h0, self.h1 = self.t[0][0], self.t[-1][0]
        self.hand = 1 if self.u.cross(self.v).dot(self.w) > 0 else -1
        self.cache = {}
        k = max(4, int((self.h1 - self.h0) / step))
        self.H = lin(self.h0, self.h1, k + 1)
        self.n = n
        g = [self.pt(i / n, h) for h in self.H for i in range(n)]
        tr, self.par = [], []
        for j in range(k):
            for i in range(n):
                a, b = j * n + i, j * n + (i + 1) % n
                s0, s1, a0, a1 = i / n, (i + 1) / n, self.H[j], self.H[j + 1]
                tr += [(a, b, b + n), (a, b + n, a + n)]
                self.par += [((s0, a0), (s1, a0), (s1, a1)), ((s0, a0), (s1, a1), (s0, a1))]
        self.g, self.tr = g, tr
        self.gn = np.array([tuple(p) for p in g])
        self.bvh = BVHTree.FromPolygons(g, tr, all_triangles=True)
        m = [self.pt(i / 48, (self.h0 + self.h1) / 2) for i in range(48)]
        self.C = sum((m[i] - m[i - 1]).length for i in range(48))

    def prm(self, h):
        if h not in self.cache:
            self.cache[h] = catmull(self.t, h)
        return self.cache[h]

    def axis(self, h):
        cu, cv = self.prm(h)[:2]
        return self.o + self.w * h + self.u * cu + self.v * cv

    def pt(self, s, h, off=0.0):
        cu, cv, ax, bx, ay, by, p = self.prm(h)
        e, a = 2.0 / p, 2 * pi * s
        ca, sa = cos(a), sin(a)
        x, y = spow(ca, e) * (ax if ca >= 0 else bx), spow(sa, e) * (ay if sa >= 0 else by)
        for nx, ny, tb in self.vat:
            t, d = x * nx + y * ny, catmull(tb, h)[0]
            if t > d:
                x, y = x * d / t, y * d / t
        q = self.o + self.w * h + self.u * (cu + x) + self.v * (cv + y)
        return q + self.nrm(s, h) * off if off else q

    def nrm(self, s, h):
        d = 0.006
        a = self.pt(s + d, h) - self.pt(s - d, h)
        h0, h1 = max(self.h0, h - 0.8), min(self.h1, h + 0.8)
        b = self.pt(s, h1) - self.pt(s, h0)
        n = a.cross(b) * self.hand
        if n.length < 1e-9:
            n = self.pt(s, h) - self.axis(h)
        return n.normalized()

    def at(self, view, x, y):
        """Toạ độ (s, h) của điểm ảnh (x, y) nhìn theo view. Trượt ra ngoài thì lấy điểm gần nhất."""
        f, d = VIEW[view]
        o = f(x, y)
        loc, nr, idx, dist = self.bvh.ray_cast(o, d)
        if loc is None:
            r = self.gn - np.array(tuple(o))
            t = r @ np.array(tuple(d))
            e = np.linalg.norm(r - t[:, None] * np.array(tuple(d)), axis=1) + t * 1e-4
            loc, nr, idx, dist = self.bvh.find_nearest(self.g[int(e.argmin())])
        a, b, c = (self.g[i] for i in self.tr[idx])
        v0, v1, v2 = b - a, c - a, loc - a
        d00, d01, d11, d20, d21 = v0.dot(v0), v0.dot(v1), v1.dot(v1), v2.dot(v0), v2.dot(v1)
        q = d00 * d11 - d01 * d01
        if abs(q) < 1e-12:
            return self.par[idx][0]
        j, k = (d11 * d20 - d01 * d21) / q, (d00 * d21 - d01 * d20) / q
        A, B, C_ = self.par[idx]
        return (A[0] * (1 - j - k) + B[0] * j + C_[0] * k, A[1] * (1 - j - k) + B[1] * j + C_[1] * k)

    def seq(self, pts):
        """Danh sách (view, x, y[, thêm]) hoặc (s, h[, thêm]) thành (s, h, thêm) liên tục."""
        out = []
        for p in pts:
            if isinstance(p[0], str):
                s, h = self.at(p[0], p[1], p[2])
                ex = p[3] if len(p) > 3 else 0.0
            else:
                s, h = p[0], p[1]
                ex = p[2] if len(p) > 2 else 0.0
            if out:
                while s - out[-1][0] > 0.5:
                    s -= 1
                while s - out[-1][0] < -0.5:
                    s += 1
            out.append((s, h, ex))
        return out

    def mesh(self, m, h0=None, h1=None, off=0.0, n=40, step=6.0, cap0=True, cap1=True, **kw):
        h0, h1 = self.h0 if h0 is None else h0, self.h1 if h1 is None else h1
        hs = lin(h0, h1, max(3, int((h1 - h0) / step) + 1))
        rng_ = range(n) if self.hand > 0 else range(n, 0, -1)
        return loft([[self.pt(i / n, h, off) for i in rng_] for h in hs], m, cap0, cap1, **kw)

    def plate(self, view, pts, ridge=None, off=2.0, th=5.0, wrap=1.6, tilt=0.0, cuts=(), **kw):
        """Tấm đục ôm thân. pts là điểm ảnh (x, y[, nhô thêm]) theo view, hoặc bộ (s, h) khi view là None.
        tilt: đầu dưới vểnh ra thêm bấy nhiêu px so với đầu trên.
        ridge='om': tự sinh các sống dọc bám mặt thân, cách nhau chừng 40 độ. Dùng cho tấm quấn rộng quanh chi, nếu không thân sẽ đâm qua giữa tấm phẳng."""
        pre = lambda q: [(view, *p) for p in q] if view else list(q)
        S = self.seq(pre(pts))
        hs = [p[1] for p in S]
        ht, hb = max(hs), min(hs)
        lift = lambda s, h, e: off + th + e + (tilt * (ht - h) / max(1, ht - hb) if tilt else 0)
        lo, hi = self.h0 + 1e-3, self.h1 - 1e-3
        pos = lambda s, h, e: self.pt(s, min(hi, max(lo, h)), lift(s, h, e))
        out = []
        n = len(S)
        for i in range(n):
            a, b = S[i], S[(i + 1) % n]
            bs = b[0]
            while bs - a[0] > 0.5:
                bs -= 1
            while bs - a[0] < -0.5:
                bs += 1
            out.append(pos(*a))
            m_ = ((a[0] + bs) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2)
            sag = (pos(*m_) - (pos(*a) + pos(bs, b[1], b[2])) / 2).length
            k = 0 if sag < wrap else 1 if sag < wrap * 4 else 2
            for j in range(1, k + 1):                      # cạnh quấn nhiều quanh thân thì bẻ gãy thêm
                t = j / (k + 1)
                out.append(pos(lerp(a[0], bs, t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)))
        sc_, hc_ = sum(p[0] for p in S) / n, sum(hs) / n
        nrm = self.nrm(sc_, min(hi, max(lo, hc_)))
        rl = None if ridge is None else [] if ridge in ('flat', 'om') or not ridge else ridge
        if ridge == 'om':
            vien, s0, s1 = [p[:2] for p in S], min(p[0] for p in S), max(p[0] for p in S)
            k_ = max(1, round((s1 - s0) / 0.12))
            for i in range(k_):
                s_ = lerp(s0, s1, (i + 0.5) / k_)
                tr_ = [h for h in lin(hb, ht, 41) if inside((s_, h), vien)]
                if len(tr_) > 6:
                    m_ = (tr_[-1] - tr_[0]) * 0.14
                    rl.append([pos(s_, h, kw.get('rise', 2.2)) for h in lin(tr_[0] + m_, tr_[-1] - m_, 3)])
        elif rl:
            rl = rl if isinstance(rl[0], list) else [rl]
            rl = [[pos(*q) for q in self.seq([(S[0][0], S[0][1])] + pre(l))[1:]] for l in rl]
        ct = []
        for a, b in cuts:
            q = self.seq([(S[0][0], S[0][1])] + pre([a, b]))[1:]
            ct.append((pos(*q[0]), pos(*q[1])))
        return chisel(out, nrm, rl, th=th, cuts=ct, **kw)

    def scales(self, s0, s1, h0, h1, w, h, off=0.0, th=3.0, seed=1, skew=0.0, jit=0.24, tilt=1.6, sty='D', gap=0.55, rise=1.5, skip=None, drop=0.16, **kw):
        """Lớp vảy sẫm: ô Voronoi so le kéo dài dọc thân. s0..s1 là vòng quanh, skip(s, h) bỏ ô bị giáp che kín."""
        r = random.Random(seed)
        full = abs(s1 - s0) > 0.999
        W = (s1 - s0) * self.C
        nx = max(2 if not full else 5, round(W / w))
        dx = W / nx
        ny = max(1, round((h1 - h0) / (h * 0.74)))
        dy = (h1 - h0) / ny
        pts = []
        for j in range(-1, ny + 1):
            for i in range(-1 if not full else 0, nx + (1 if not full else 0)):
                x = (i + 0.5 + (0.5 if j % 2 else 0) + r.uniform(-jit, jit)) * dx + skew * (j + 0.5) * dy
                y = (j + 0.5 + r.uniform(-jit, jit) * 0.8) * dy
                pts.append((x, y, j, i))
        if full:
            pts = [(x % W, y, j, i) for x, y, j, i in pts]
        pts = [p for p in pts if r.random() > drop or p[2] in (-1, 0, ny - 1, ny)]      # bỏ bớt mầm để ô to nhỏ xen nhau
        ay = dx / dy * (h / w) * 0.62                      # ô thon dài: nén trục dọc khi tính khoảng cách
        n_ = 0
        for x, y, j, i in pts:
            if j < 0 or j >= ny:
                continue
            poly = [V((x - 2.2 * dx, y - 2.2 * dy)), V((x + 2.2 * dx, y - 2.2 * dy)), V((x + 2.2 * dx, y + 2.2 * dy)), V((x - 2.2 * dx, y + 2.2 * dy))]
            for x2, y2, _, _ in pts:
                for k in ((-W, 0, W) if full else (0,)):
                    ddx, ddy = x2 + k - x, y2 - y
                    if (abs(ddx) < 1e-9 and abs(ddy) < 1e-9) or abs(ddx) > 3.4 * dx or abs(ddy) > 3.4 * dy:
                        continue
                    # nửa mặt phẳng gần hơn theo thước đã nén
                    nx_, ny_ = ddx, ddy * ay * ay
                    m = nx_ * (x + ddx / 2) + ny_ * (y + ddy / 2)
                    q = []
                    for a in range(len(poly)):
                        p, t = poly[a], poly[(a + 1) % len(poly)]
                        sp, st = nx_ * p.x + ny_ * p.y - m, nx_ * t.x + ny_ * t.y - m
                        if sp <= 0:
                            q.append(p)
                        if (sp < 0 < st) or (st < 0 < sp):
                            q.append(p.lerp(t, sp / (sp - st)))
                    poly = q
                    if len(poly) < 3:
                        break
                if len(poly) < 3:
                    break
            if len(poly) < 3:
                continue
            if not full:                                    # xén theo biên vùng
                for nx_, m in ((-1, 0.0), (1, W)):
                    q = []
                    for a in range(len(poly)):
                        p, t = poly[a], poly[(a + 1) % len(poly)]
                        sp, st = nx_ * p.x - (m if nx_ > 0 else 0), nx_ * t.x - (m if nx_ > 0 else 0)
                        if sp <= 0:
                            q.append(p)
                        if (sp < 0 < st) or (st < 0 < sp):
                            q.append(p.lerp(t, sp / (sp - st)))
                    poly = q
                    if len(poly) < 3:
                        break
            for ny_, m in ((-1, 0.0), (1, h1 - h0)):
                if len(poly) < 3:
                    break
                q = []
                for a in range(len(poly)):
                    p, t = poly[a], poly[(a + 1) % len(poly)]
                    sp, st = ny_ * p.y - (m if ny_ > 0 else 0), ny_ * t.y - (m if ny_ > 0 else 0)
                    if sp <= 0:
                        q.append(p)
                    if (sp < 0 < st) or (st < 0 < sp):
                        q.append(p.lerp(t, sp / (sp - st)))
                poly = q
            q = []
            for p in poly:
                if not q or (p - q[-1]).length > min(dx, dy) * 0.16:
                    q.append(p)
            if len(q) > 2 and (q[0] - q[-1]).length < min(dx, dy) * 0.16:
                q.pop()
            if len(q) < 3 or abs(area2(q)) < dx * dy * 0.12:
                continue
            c = sum(q, V((0, 0))) / len(q)
            sc_, hc_ = s0 + c.x / self.C, h0 + c.y
            if skip and skip(sc_, hc_):
                continue
            k = r.uniform(0.75, 1.25)
            i0 = len(CUR[0].shells)
            self.plate(None, [(s0 + p.x / self.C, h0 + p.y) for p in q], None, off=off + r.uniform(-0.5, 0.5), th=th, tilt=tilt * r.uniform(0.5, 1.4), sty=sty, gap=gap, rise=rise * k, wrap=2.6, **kw)
            for s_ in CUR[0].shells[i0:]:
                s_['vay'] = 'o'                               # ô nền: không tính là giáp khi lùi vảy
            n_ += 1
        return n_

    def vay(self, s0, s1, h0, h1, w, l, off=0.0, th=2.6, seed=1, tilt=3.6, lean=0.0, jit=0.10, sty='D', rise=1.3, skip=None, over=1.42, pitch=0.56, tip=0.0, up=False, c=(0.55, 1.5), **kw):
        """Vảy lá gối nhau như vảy rồng: hàng so le, mũi nhọn chúc về h0, hàng trên đè hàng dưới (up=True thì mũi hướng h1).
        w, l là bề ngang và dài một lá; lean nghiêng lá theo dòng chảy (px ngang trên mỗi px dọc); tip lệch mũi."""
        r = random.Random(seed)
        full, sg = abs(s1 - s0) > 0.999, -1 if up else 1
        ny = max(1, round((h1 - h0) / (l * pitch)))
        dy, n_ = (h1 - h0) / ny, 0
        lo, hi = self.h0 + 0.5, self.h1 - 0.5
        for j in range(ny + 1):
            hc = h0 + j * dy
            hm = min(hi, max(lo, hc))
            m = [self.pt(s0 + (s1 - s0) * i / 24, hm) for i in range(25)]
            C = sum((m[i + 1] - m[i]).length for i in range(24)) / abs(s1 - s0)      # chu vi tại chỗ
            nx = max(4 if full else 1, round(C * abs(s1 - s0) / w))
            for i in range(nx - (0 if full else j % 2)):      # nửa thân: hàng lẻ không đặt lá ngay đường giữa để khỏi chồng bản soi gương
                sc = s0 + (s1 - s0) * (i + 0.5 + 0.5 * (j % 2) + r.uniform(-jit, jit)) / nx
                hh = hc + r.uniform(-jit, jit) * dy
                if skip and skip(sc, hh):
                    continue
                a, b = C * abs(s1 - s0) / nx * over * r.uniform(0.92, 1.08), l * r.uniform(0.9, 1.1)
                k = r.uniform(-0.10, 0.10) + tip
                q = [(-0.20, 0.50), (0.20, 0.50), (0.46, 0.22 + 0.06 * k), (0.42, -0.14 - 0.5 * k), (k, -0.50), (-0.42, -0.14 + 0.5 * k), (-0.46, 0.22)]
                f = lambda u, v, e=0.0: ((sc + (u * a + lean * v * b) / C) if abs(s1 - s0) > 0 else sc, min(hi, max(lo, hh + sg * v * b)), e + tilt * (0.5 - v))
                P = [f(*p) for p in q]
                if max(p[1] for p in P) - min(p[1] for p in P) < l * 0.34:
                    continue
                z = rise * r.uniform(0.8, 1.2)
                i0 = len(CUR[0].shells)
                self.plate(None, P, [f(0.02, 0.26, z), f(k * 0.55, -0.20, z)], off=off + r.uniform(-0.3, 0.3), th=th, sty=sty, wrap=2.2, c=c, back=False, **kw)
                for s_ in CUR[0].shells[i0:]:
                    s_['vay'] = True
                n_ += 1
        return n_

    def cover(self, *polys, view='F', grow=-4.0):
        """Hàm skip: ô có tâm nằm gọn trong một đa giác giáp thì bỏ. Điểm ảnh theo view, hoặc bộ (s, h) khi view là None.
        Ghép nhiều hướng nhìn: skip=lambda s, h: a(s, h) or b(s, h)."""
        S = [[(s, h) for s, h, _ in self.seq([(view, *p[:2]) if view else p[:2] for p in q])] for q in polys]

        def f(s, h):
            for q in S:
                for k in (-1, 0, 1):
                    if inside((s + k, h), q):
                        return True
            return False
        return f

    def fr(self, p, off=0.0, up=Z):
        """Hệ (gốc, u phải, v lên, w pháp tuyến) tại điểm trên mặt."""
        s, h = self.at(*p) if isinstance(p[0], str) else p[:2]
        w = self.nrm(s, h)
        v = (V(up) - w * w.dot(V(up))).normalized()
        return self.pt(s, h, off), v.cross(w), v, w

    def bolts(self, pts, r=0.8, off=0.0, m='K'):
        for p in pts:
            s, h = self.at(*p) if isinstance(p[0], str) else p
            bolt(self.pt(s, h, off), self.nrm(s, h), r, m)


def cau_giap(c, axis, R, vi, n=12, th=2.4, sty='D', rise=0.7, ho=0.05, cz=(0.5, 0.9), m='K'):
    """Khớp cầu ốp ô giáp: lõi thép trơn bên trong, các ô xếp so le theo vĩ tuyến vi (độ, dương về phía axis). Tag 'trong' nên không tính là giáp ngoài."""
    c, w = V(c), V(axis).normalized()
    u, v, w = frame(w, X if abs(w.x) < 0.8 else Y)
    lathe(c, w, [((R - th * 0.55) * cos(a), (R - th * 0.55) * sin(a)) for a in lin(-pi / 2 + 0.05, pi / 2 - 0.05, 24)], m, 48)
    d = lambda la, lo: w * sin(la) + (u * cos(lo) + v * sin(lo)) * cos(la)
    k0 = len(CUR[0].shells)
    for i, (a, b) in enumerate(zip(vi, vi[1:])):
        a, b = radians(a) + ho * 0.5, radians(b) - ho * 0.5
        k = max(6, round(n * cos((a + b) / 2)))
        for j in range(k):
            l0, l1 = (j + 0.5 * (i % 2)) * 2 * pi / k, (j + 1 + 0.5 * (i % 2)) * 2 * pi / k
            g = ho / max(0.3, cos((a + b) / 2)) * 0.5
            l0, l1, lm, am = l0 + g, l1 - g, (l0 + l1) / 2, (a + b) / 2
            q = [d(b, l0), d(b, lm), d(b, l1), d(am, l1), d(a, l1), d(a, lm), d(a, l0), d(am, l0)]
            chisel([c + p * R for p in q], d(am, lm), None, sty=sty, th=th, c=cz, rise=rise + R * (1 - cos((b - a) / 2)))
    for s in CUR[0].shells[k0:]:
        s['tag'] = 'trong'


def trong(tu):
    """Đánh dấu các vỏ dựng từ chỉ số `tu` của cụm hiện tại là chi tiết trong: vảy được phép phủ lên, lui() không né chúng."""
    for s in CUR[0].shells[tu:]:
        s['tag'] = 'trong'


def lui(names, armor=None, ho=0.7, toi=7.0):
    """Lùi các lá vảy (vỏ do Body.vay tạo) đang trồi lên trên mặt tấm giáp, để mép giáp luôn sạch. Gọi sau khi dựng đủ giáp, trước khi soi gương.
    armor: các cụm có giáp cần giữ mặt ngoài (mặc định chính là names). Lá bị giáp cùng xương che gần hết thì bỏ; nếu giáp thuộc xương khác
    thì chỉ lùi, vì khi khớp gập lá ấy sẽ lộ ra."""
    vs, fs, chu = [], [], []
    for n in armor or names:
        for s in PARTS[n].shells:
            if s.get('vay') or s.get('tag') != 'giap':
                continue
            k = len(vs)
            vs += s['v']
            fs += [tuple(k + i for i in f) for f in s['f']]
            chu += [PARTS[n].bone] * len(s['f'])
    bvh = BVHTree.FromPolygons(vs, fs)
    lui_, bo = 0, 0
    for n in names:
        keep = []
        for s in PARTS[n].shells:
            if s.get('vay') is not True:
                keep.append(s)
                continue
            v, nn, pts = s['v'], V((0, 0, 0)), []
            for f in s['f']:
                q = [v[i] for i in f]
                nn += newell(q) * area3(q)
                c = sum(q, V((0, 0, 0))) / len(q)
                pts.append(c)
                for i in range(len(q)):
                    a, b = q[i], q[(i + 1) % len(q)]
                    m = max(1, int((b - a).length / 3.0))
                    pts += [a.lerp(b, j / m) for j in range(m)] + ([(a + c) / 2, ((a + b) / 2).lerp(c, 0.5)] if area3(q) > 9 else [])
            nn.normalize()
            up, cung, dep = 0, 0, 0.0
            for p in pts:
                h = bvh.ray_cast(p + nn * 0.02, -nn, toi + 4)
                if h[0] is not None and h[1].dot(nn) > 0.2:
                    up += 1
                    cung += chu[h[2]] == PARTS[n].bone
                    dep = max(dep, h[3])
            if up and (cung > 0.92 * len(pts) or dep > toi + 2.5):
                bo += 1
                continue
            if up:
                lui_ += 1
                s['v'] = [p - nn * min(toi, dep + ho) for p in v]
            keep.append(s)
        PARTS[n].shells = keep
    print(f'lùi vảy: {lui_} lá lùi, {bo} lá bỏ', flush=True)


def flat(view, pts, pl, ridge=None, lift=0.0, cuts=(), hint=None, **kw):
    """Tấm đục trên mặt phẳng pl (lấy từ plane). pts là điểm ảnh (x, y[, nhô]); ridge là các nét cùng dạng."""
    a, b, c = pl(0, 0), pl(50, 0), pl(0, 50)
    n = (b - a).cross(c - a).normalized()
    d = VIEW[view][1] if hint is None else -V(hint)
    if n.dot(d) > 0:
        n = -n
    pos = lambda p: pl(p[0], p[1]) + n * (lift + (p[2] if len(p) > 2 else 0))
    rl = None if ridge is None else [] if ridge == 'flat' or not ridge else ridge
    if rl:
        rl = rl if isinstance(rl[0], list) else [rl]
        rl = [[pos(p) for p in l] for l in rl]
    return chisel([pos(p) for p in pts], n if hint is None else V(hint), rl, cuts=[(pos(a), pos(b)) for a, b in cuts], **kw)


def solid3(pts, ridge=None, hint=None, lift=0.0, **kw):
    """Tấm đục từ các bộ ba (cột chính diện, hàng, cột mặt nghiêng) cho từng đỉnh."""
    d = V(hint).normalized() * lift
    P = [P3(*p) + d for p in pts]
    rl = None if ridge is None else [] if ridge == 'flat' or not ridge else ridge
    if rl:
        rl = rl if isinstance(rl[0], list) else [rl]
        rl = [[P3(*p) + d for p in l] for l in rl]
    return chisel(P, V(hint), rl, **kw)


def horn(path, r, m='I', n=8, flat_=0.62, ref=None, tip=0.06, twist=0.0, keel=1.0, res=14, mats=None, bevel=0.3):
    """Sừng, gai, lọn bờm: tiết diện thoi có sống, thuôn về mũi. path là điểm 3D từ gốc tới mũi, r bán kính gốc hoặc hàm t."""
    P = spline(path, res)
    rows = []
    u = None
    for i, p in enumerate(P):
        t = i / (res - 1)
        d = P[min(i + 1, res - 1)] - P[max(i - 1, 0)]
        u, v, w = frame(d, (V(ref) if ref is not None else X if abs(d.normalized().x) < 0.9 else Y) if u is None else u)
        q = r(t) if callable(r) else r * max(tip, (1 - t) ** 0.8)
        a0 = twist * t
        row = []
        for k in range(n):
            a = 2 * pi * k / n
            e = 1.0 if k % 2 == 0 else 0.80
            row.append(p + (u * cos(a + a0) * keel + v * sin(a + a0) * flat_) * q * e)
        rows.append(row)
    return loft(rows, m, bevel=bevel, blim=20, sharp=26, mats=mats)


def blade3(A, B, th, m='I', hint=V((0, -1, 0)), n=14, ridge=0.45, mats=None, back=1.0, bevel=0.35, sag=0.0):
    """Khối lưỡi giữa hai mép 3D A và B (cùng chạy từ gốc tới mũi), sống nổi ở ridge, dày th (số hoặc hàm t).
    mats = (dải phía A, dải phía B, mặt sau)."""
    A, B = spline(A, n) if len(A) > 2 else [V(A[0]).lerp(V(A[1]), i / (n - 1)) for i in range(n)], spline(B, n) if len(B) > 2 else [V(B[0]).lerp(V(B[1]), i / (n - 1)) for i in range(n)]
    hint = V(hint)
    rows = []
    for i in range(n):
        a, b = A[i], B[i]
        t = i / (n - 1)
        tg = ((A[min(n - 1, i + 1)] + B[min(n - 1, i + 1)]) - (A[max(0, i - 1)] + B[max(0, i - 1)])).normalized()
        w = b - a
        if w.length < 0.12:
            w0 = (B[max(0, i - 1)] - A[max(0, i - 1)]) if i > n / 2 else (B[min(n - 1, i + 1)] - A[min(n - 1, i + 1)])
            w = w0.normalized() * 0.12
            a, b = (a + b) / 2 - w / 2, (a + b) / 2 + w / 2
        nn = tg.cross(w).normalized()
        if nn.dot(hint) < 0:
            nn = -nn
        q = min(th(t) if callable(th) else th, w.length * 0.8 + 0.1)
        r = ridge(t) if callable(ridge) else ridge
        mid = lambda s_: a + w * s_ + nn * (sag * w.length * 4 * s_ * (1 - s_))
        rows.append([mid(0) + nn * q * 0.12, mid(r * 0.45) + nn * q * 0.62, mid(r) + nn * q, mid(r + (1 - r) * 0.55) + nn * q * 0.55, mid(1) + nn * q * 0.12,
                     mid(1) - nn * q * 0.12 * back, mid(r) - nn * q * back, mid(0) - nn * q * 0.12 * back])
    c0 = sum(rows[n // 2], V((0, 0, 0))) / 8
    r0, r1 = rows[n // 2], rows[n // 2 + 1]
    rev = (r0[1] - r0[0]).cross(r1[0] - r0[0]).dot(r0[0] - c0) < 0
    s = None
    k = 8
    ma, mb, mk = mats or (m, m, m)
    seg = [ma, ma, mb, mb, mk, mk, mk, mk]
    if rev:
        rows = [list(reversed(r)) for r in rows]
        seg = [seg[(6 - i) % 8] for i in range(8)]
    s = loft(rows, m, bevel=bevel, blim=16, sharp=24)
    s['mats'] = [seg[i] for _ in range(n - 1) for i in range(k)] + [mk, mk]
    return s


def thoi(A, R, B, K=None, mats=('I', 'I', 'G', 'G'), res=None, bevel=0.25, back=0.7, blim=12, vien=0.55, **kw):
    """Lưỡi bốn cạnh có sống: A, B là hai mép, R là sống trước, K là sống sau (bỏ trống thì tự lấy đối của R, dày back lần).
    Bốn đường cùng số điểm, chạy từ mũi về gốc hoặc ngược lại. mats theo thứ tự mặt A-R, R-B, B-K, K-A. res: số hàng sau khi làm mượt.
    vien: độ mòn ở sống so với hai mép (thuộc tính Mon, kênh đỏ)."""
    L = [[V(p) for p in q] for q in (A, R, B)]
    L.append([V(p) for p in K] if K else [(a + b) / 2 - (r - (a + b) / 2) * back for a, r, b in zip(*L)])
    if res:
        L = [spline(q, res) for q in L]
    n = len(L[0])
    rows = [[q[i] for q in L] for i in range(n)]
    for i, j in ((0, 1), (n - 1, n - 2)):                  # đầu chụm thành mũi: giữ tiết diện rất nhỏ cho vỏ kín
        c, d = sum(rows[i], V((0, 0, 0))) / 4, sum(rows[j], V((0, 0, 0))) / 4
        if max((p - c).length for p in rows[i]) < 0.06:
            rows[i] = [c + (p - d) * 0.03 for p in rows[j]]
    s = loft(rows, mats[0], bevel=bevel, blim=blim, sharp=18, **kw)
    s['mats'] = [mats[i] for _ in range(n - 1) for i in range(4)] + [mats[3], mats[3]]
    q = (1.0, vien, 1.0, vien)                             # mòn đậm ở hai mép, nhẹ ở sống
    s['wear'] = [[q[i], q[(i + 1) % 4], q[(i + 1) % 4], q[i]] for _ in range(n - 1) for i in range(4)] + [[0.5] * 4, [0.5] * 4]
    if BOTH[0]:
        for s_ in CUR[0].shells[-2:]:
            s_['mats'] = list(s['mats'])
            s_['wear'] = [list(w) for w in s['wear']]
    return s


def ladder(rows, m='D', gap=0.8, th=3.0, **kw):
    """Cột đốt xếp chồng (eo, khoeo, gót): rows là [(tâm, nửa rộng trên, nửa rộng dưới, cao, hướng mặt, hướng lên)]."""
    for c, wt, wb, h, n, up in rows:
        c, n, up = V(c), V(n).normalized(), V(up).normalized()
        up = (up - n * up.dot(n)).normalized()
        r = up.cross(n)
        q = [c + r * -wt + up * h / 2, c + r * wt + up * h / 2, c + r * wb - up * (h / 2 - gap), c + r * -wb - up * (h / 2 - gap)]
        chisel(q, n, 'flat', sty=m, th=th, c=(0.7, 1.8), back=False, **kw)


# ---------------------------------------------------------------- tấm mỏng đổi viền giữa hai trạng thái
def arc_resample(pts, n):
    """n điểm cách đều theo độ dài trên đường Catmull–Rom qua các điểm 2D."""
    P = [V((p[0], p[1], 0)) for p in pts]
    D = spline(P, max(24, len(P) * 14)) if len(P) > 2 else [P[0].lerp(P[1], t / 23) for t in range(24)]
    L = [0.0]
    for a, b in zip(D, D[1:]):
        L.append(L[-1] + (b - a).length)
    out, j = [], 0
    for i in range(n):
        x = L[-1] * i / (n - 1)
        while j < len(L) - 2 and L[j + 1] < x:
            j += 1
        t = (x - L[j]) / max(1e-9, L[j + 1] - L[j])
        q = D[j].lerp(D[j + 1], min(1, max(0, t)))
        out.append((q.x, q.y))
    return out


def two_state(legs, step=9.0, bevel=7.0, grid=15.0):
    """Lưới phẳng dùng chung cho hai trạng thái viền. legs = [(điểm trạng thái A, điểm trạng thái B)], mỗi đoạn chạy từ góc nhọn này
    tới góc nhọn kế, đầu cuối nối nhau thành vòng kín. Trả (A, B, tam giác, khoảng cách tới viền, số đỉnh viền).
    Đỉnh trong của B lấy bằng trọng số giá trị trung bình trên lưới A nên hai lưới cùng cấu trúc."""
    A, B = [], []
    for a, b in legs:
        L = sum(hypot(q[0] - p[0], q[1] - p[1]) for p, q in zip(a, a[1:]))
        n = max(2, round(L / step) + 1)
        A += arc_resample(a, n)[:-1]
        B += arc_resample(b, n)[:-1]
    A, B = np.array(A), np.array(B)
    k = len(A)
    nx = np.roll(A, -1, 0)

    def dist(P):
        P = np.atleast_2d(P)
        d = nx - A
        t = np.clip(((P[:, None] - A) * d).sum(2) / np.maximum((d * d).sum(1), 1e-9), 0, 1)
        return np.sqrt((((A + d * t[..., None]) - P[:, None]) ** 2).sum(2)).min(1)
    poly = [V(p) for p in A]
    sg = 1 if area2(poly) > 0 else -1
    pts = []
    for i in range(k):                                     # vòng vát trong
        e = A[(i + 1) % k] - A[i - 1]
        n_ = np.array((-e[1], e[0])) * sg / max(1e-9, np.hypot(*e))
        q = A[i] + n_ * bevel
        if inside(q, poly) and dist(q)[0] > bevel * 0.93 and all(np.hypot(*(q - r)) > step * 0.45 for r in pts):
            pts.append(q)
    lo, hi = A.min(0), A.max(0)
    for j, y in enumerate(np.arange(lo[1], hi[1], grid * 0.866)):
        for x in np.arange(lo[0] + (grid / 2 if j % 2 else 0), hi[0], grid):
            q = np.array((x, y))
            if inside(q, poly) and dist(q)[0] > bevel * 1.55:
                pts.append(q)
    al = np.vstack([A, np.array(pts).reshape(-1, 2)])
    c_ = delaunay_2d_cdt([V(p) for p in al], [], [list(range(k)) if sg > 0 else list(reversed(range(k)))], 1, 1e-6, False)
    P = np.array([tuple(p) for p in c_[0]])
    assert len(P) == len(al) and np.abs(P - al).max() < 1e-3, 'viền tự cắt'
    T = [tuple(f) for f in c_[2]]
    n = len(P)
    W = np.zeros((n, n))
    for f in T:
        for a, b, c in ((f[0], f[1], f[2]), (f[1], f[2], f[0]), (f[2], f[0], f[1])):
            u, v = P[b] - P[a], P[c] - P[a]
            lu, lv = np.hypot(*u), np.hypot(*v)
            t = np.tan(0.5 * np.arccos(np.clip(u @ v / (lu * lv), -1, 1)))
            W[a, b] += t / lu
            W[a, c] += t / lv
    W[:k] = 0
    W[k:] /= W[k:].sum(1, keepdims=True)
    M_ = np.eye(n) - W
    R = np.zeros((n, 2))
    R[:k] = B
    Q = np.linalg.solve(M_, R)
    return P, Q, T, dist(P), k


def sheet2(st, posA, posB, m, h, uv, bevel=7.0, rim=0.25, morph='Mo', base='B'):
    """Tấm mỏng hai mặt từ two_state. posA, posB: hàm (điểm 2D, độ nhô có dấu) ra điểm 3D cho từng trạng thái; h là nửa bề dày ở giữa.
    base: trạng thái làm lưới gốc, trạng thái kia thành shape key tên morph. uv: hàm (điểm 2D của A)."""
    P, Q, T, d, k = st
    hh = [rim if i < k else rim + (h - rim) * min(1.0, d[i] / bevel) ** 0.8 for i in range(len(P))]
    n = len(P)
    va = [posA(P[i], s * hh[i]) for s in (1, -1) for i in range(n)]
    vb = [posB(Q[i], s * hh[i]) for s in (1, -1) for i in range(n)]
    f = [tuple(t) for t in T] + [tuple(n + i for i in reversed(t)) for t in T]
    ed = {(a, b) for t in T for a, b in zip(t, t[1:] + t[:1])}
    f += [(b, a, n + a, n + b) for a, b in ed if (b, a) not in ed]
    uvs = [[uv(P[i % n]) for i in q] for q in f]
    v0, v1 = (vb, va) if base == 'B' else (va, vb)
    if (v0[f[0][1]] - v0[f[0][0]]).cross(v0[f[0][2]] - v0[f[0][0]]).dot(v0[f[0][0]] - v0[n + f[0][0]]) < 0:
        f = [tuple(reversed(q)) for q in f]
        uvs = [list(reversed(q)) for q in uvs]
    return shell(v0, f, m, uv=uvs, bevel=0, sharp=60, morph={morph: v1})
