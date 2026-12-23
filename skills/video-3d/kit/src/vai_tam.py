# Tấm vải rủ kèm lưới xương, chạy sau kit.py. Hoạ tiết hay đường viền phức tạp thì tự dựng lưới rồi gắn .extra = dict(luoi=...) theo đúng khuôn ở cuối hàm.
def tam_vai(ten, cha, hang, ra=(0, -1, 0), mui=0.0, mat='C', lot=None, coll='08 Vải', nep=2.4, so=2.5, day=1.1, hat=(37, 9), ghim=4, buoc=3, treo=None, uv=None):
    """Dựng một tấm vải làm cụm hiện hành. ten: tên cụm (thêm .R nếu có đôi rồi mirror_all); cha: xương mà mép treo dính vào.
    hang: [(điểm giữa (x, y, z), nửa bề rộng), ...] từ mép treo xuống gấu; ra: hướng mặt ngoài; mui: gấu ở giữa chúc xuống thêm bấy nhiêu px so với hai mép.
    nep, so: độ sâu và số nếp ngang tấm, nếp toả dần từ mép treo xuống; day: bề dày; mat, lot: vật liệu mặt ngoài và mặt trong.
    hat: số hàng, số cột hạt mô phỏng; ghim: số hàng đầu dính cứng (nấp sau giáp); buoc: xương lấy cách mấy hàng hạt; treo: xương mà mép treo ngắm theo khi khác cha.
    uv: hàm (s 0..1 ngang, t 0..1 từ trên xuống) -> (u, v) 0..1 khi mặt ngoài dùng ảnh hoạ tiết không lặp.
    Dáng nghỉ phải rủ thẳng như đã chịu trọng lực: vải bám dáng này lúc đứng yên."""
    ra = V(ra).normalized()
    duoi = ten[-2:] if ten[-2:] in ('.R', '.L') else ''
    goc = ten[:len(ten) - len(duoi)]
    ngang = V((0, 0, 1)).cross(ra).normalized()                # phải của người nhìn vào mặt ngoài
    L = [0.0]
    for (a, _), (b, _) in zip(hang, hang[1:]):
        L.append(L[-1] + (V(b) - V(a)).length)
    tab = [(l, *p, w) for l, (p, w) in zip(L, hang)]
    dai = L[-1] + mui

    def tam_(l):                                               # điểm giữa và nửa rộng ở độ dài l tính từ mép treo; quá gấu thì đi tiếp thẳng xuống
        x, y, z, w = catmull(tab, min(l, L[-1]))
        return V((x, y, z - max(0.0, l - L[-1]))), w
    gau = lambda s: L[-1] + mui * (1 - abs(s)) ** 0.85          # độ dài tới gấu ở vị trí ngang s trong -1..1

    def diem(s, l, lop=0.0):
        c, w = tam_(l)
        t = min(1.0, l / dai)
        g = nep * smooth(0.02, 0.45, t) * (0.7 + 0.8 * t) * sin(pi * so * s + 0.8 + 0.9 * t) + 0.5 * nep * t * sin(2.3 * pi * so * s + 2.0 * t)
        g -= 1.6 * nep * smooth(0.78, 1.0, abs(s)) * smooth(0.05, 0.4, t)              # hai mép cuộn nhẹ vào trong
        return c + ngang * (s * w) + ra * (g + lop)
    p = part(ten, ten, tam_(0)[0], coll)
    nc, nr = max(12, int(tam_(L[-1] / 2)[1] * 2 / 3)), max(16, int(dai / 5))
    S, T = lin(-1, 1, nc + 1), lin(0, 1, nr + 1)
    vs = [diem(s, gau(s) * t, k * day / 2) for k in (1, -1) for t in T for s in S]
    n, i = (nc + 1) * (nr + 1), lambda r, c: r * (nc + 1) + c
    f = [(i(r, c), i(r + 1, c), i(r + 1, c + 1), i(r, c + 1)) for r in range(nr) for c in range(nc)]
    f = f if newell([vs[q] for q in f[0]]).dot(ra) > 0 else [tuple(reversed(q)) for q in f]
    st = [(S[k % (nc + 1)], T[k // (nc + 1)]) for k in range(n)]
    px = lambda k: ((st[k % n][0] * tam_(gau(st[k % n][0]) * st[k % n][1])[1]), -gau(st[k % n][0]) * st[k % n][1])       # trải phẳng, px
    m0 = [uv((st[k][0] + 1) / 2, st[k][1]) for k in range(n)] if uv else [px(k) for k in range(n)]
    vien = {(a, b) for q in f for a, b in zip(q, q[1:] + q[:1])}
    vien = [(b, a, n + a, n + b) for a, b in vien if (b, a) not in vien]
    lat = [tuple(n + k for k in reversed(q)) for q in f]
    lot = lot or mat
    shell(vs, f + lat + vien, lot, uv=[[m0[k] for k in q] for q in f] + [[px(k) for k in q] for q in lat + vien], mats=[mat] * len(f) + [lot] * (len(lat) + len(vien)), bevel=0, sharp=70)
    # lưới hạt ở dáng nghỉ (không nếp) và các chuỗi xương dọc
    R, C = hat
    ls, ss = lin(0, dai, R), lin(-0.96, 0.96, C)
    P = [[list(tam_(l)[0] + ngang * (s * tam_(l)[1])) for s in ss] for l in ls]
    co = [[int(l <= gau(s) + dai / R * 0.6) for s in ss] for l in ls]
    h = list(range(ghim - 1, R, buoc))
    xg = {}
    for j, c in enumerate(range(0, C, 2)):
        xg[c] = [f'{goc}{j + 1}_{k + 1:02d}{duoi}' for k in range(len(h) - 1) if co[h[k] + buoc - 1][c]]
    p.extra = dict(luoi=dict(ten=goc, cha=cha, hat=P, co=co, ghim=ghim, hang=h, xuong=xg, toi=list(ra), **({'treo': treo} if treo else {})))
    return p
