# Khung khai bộ xương, rap.py chạy trước xuong.py của mẫu. Toạ độ px dựng (trục như kit.py). Chỉ khai bên phải (.R), bên trái tự soi gương.
# Quy ước: trục Y dọc xương; quay dương quanh X thì đuôi xương đi về hướng `toi` (gập, đá tới, nắm lại). Cha khai trước con.
XG, NGON = {}, {}


def xg(ten, cha, dau, duoi=None, doc=None, toi=(0, -1, 0), truc=None, gh=None, nhom='Thân', phu=False, doi=False, ban_le=None):
    """gh: giới hạn góc độ {'x': (min, max), ...}; trục không ghi thì khoá 0, None là tự do; không có gh thì xoay tự do.
    phu: xương cơ cấu, không mang cụm nào. doi: cho dời chỗ (vật rời, hông). ban_le: xoay kiểu bản lề XYZ, mặc định khi gh chỉ có trục X.
    truc: trục X thật của bản lề khi nó không vuông góc với hướng gập nhìn thấy."""
    dau = V(dau)
    duoi = V(duoi) if duoi is not None else dau + V(doc)
    y = (duoi - dau).normalized()
    x = V(truc) if truc is not None else y.cross(V(toi))
    x = (x - y * x.dot(y)).normalized()
    XG[ten] = dict(cha=cha, dau=dau, duoi=duoi, x=x, gh=gh, nhom=nhom, phu=phu, doi=doi, ban_le=bool(gh) and set(gh) == {'x'} if ban_le is None else ban_le)


def ngon(ten, goc, doc, mu, dai, gx, gz, cha='Hand.R'):
    """Một ngón ba đốt: goc gốc ngón, doc hướng duỗi, mu hướng mu bàn tay, dai ba chiều dài, gx giới hạn gập từng đốt, gz giới hạn thêm của đốt đầu."""
    d = V(doc).normalized()
    w = (V(mu) - d * V(mu).dot(d)).normalized()
    p = V(goc)
    NGON[ten] = []
    for i, l in enumerate(dai):
        n = f'{ten}{i + 1}.R'
        xg(n, cha, p, p + d * l, toi=-w, gh=dict(x=gx[i], **(gz if i == 0 else {})), nhom='Ngón', ban_le=ten != 'Thumb')
        NGON[ten].append(n)
        p, cha = p + d * l, n


def guong_xuong():
    """Thêm bản .L cho mọi xương .R, giữ thứ tự cha trước con."""
    fx = lambda p: V((-p.x, p.y, p.z))
    for n, b in list(XG.items()):
        if not n.endswith('.R') or n[:-2] + '.L' in XG:
            continue
        g = b['gh']
        if g:
            g = {k: (r if k == 'x' or r is None else (-r[1], -r[0])) for k, r in g.items()}
        XG[n[:-2] + '.L'] = dict(b, cha=b['cha'][:-2] + '.L' if b['cha'].endswith('.R') else b['cha'], dau=fx(b['dau']), duoi=fx(b['duoi']), x=V((b['x'].x, -b['x'].y, -b['x'].z)), gh=g)
