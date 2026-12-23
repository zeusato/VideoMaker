"""Tư thế và hành động cho rig cơ khí, tính thuần toán trên ma trận nghỉ (không chờ depsgraph) rồi ghi khoá một lượt.

    d = Dang(rig)
    d.hai('Thigh', x=20, z=-8)                       # hai bên, bên trái tự soi gương (y, z đổi dấu)
    d.chan('R', co_chan, xoay_ban, goi=(0, -1, 0))   # đặt cổ chân đúng chỗ, bàn chân đúng hướng, gối nhìn về phía `goi`
    d.tay('R', co_tay, R_ban_tay, khuyu=(-.5, 1, 0)) # tương tự cho tay; phần xoắn tự chia về ForearmRoll
    ghi(rig, '01 Tên', range(1, 151), ham)              # ham(d, f) đặt tư thế cho khung f; trả dict thuộc tính Root nếu có

Quy ước góc cục bộ: xoắn Y trước, dạng Z sau, gập X cuối, tức R = Rx·Rz·Ry (euler 'YZX'). Bản lề chỉ dùng X.
Bộ giải hai đoạn nhận trục bản lề nằm nghiêng tuỳ ý so với xương, nên khớp gối, khuỷu thật không cần thẳng hàng trục X."""
import bpy, json, math
from mathutils import Matrix, Vector as V, Quaternion as Q, Euler
RAD = math.radians
X_ = V((1, 0, 0))


def em(t):
    """Vào ra êm: vận tốc và gia tốc bằng 0 ở hai đầu."""
    t = min(1.0, max(0.0, t))
    return t * t * t * (t * (6 * t - 15) + 10)


def moc(ds, kieu=em):
    """Nội suy theo mốc [(khung, giá trị), ...]; giá trị là số hoặc tuple. Ngoài khoảng thì giữ mốc đầu, cuối."""
    def f(t):
        if t <= ds[0][0]:
            return ds[0][1]
        for (a, u), (b, v) in zip(ds, ds[1:]):
            if t <= b:
                k = kieu((t - a) / (b - a))
                return tuple(p + (q - p) * k for p, q in zip(u, v)) if isinstance(u, (tuple, list)) else u + (v - u) * k
        return ds[-1][1]
    return f


def truc(y, x):
    """Khung trực chuẩn (cột) có Y trùng y, X gần x nhất."""
    y = V(y).normalized()
    x = V(x)
    x = (x - y * x.dot(y)).normalized()
    return Matrix((x, y, x.cross(y))).transposed()


class Dang:
    def __init__(s, rig):
        s.rig = rig
        s.nghi = {b.name: b.matrix_local.copy() for b in rig.data.bones}
        s.cha = {b.name: b.parent.name if b.parent else None for b in rig.data.bones}
        s.rel = {n: (s.nghi[s.cha[n]].inverted() @ m) if s.cha[n] else m.copy() for n, m in s.nghi.items()}
        s.huong_ = json.loads(rig['co_cau']).get('huong', {}) if 'co_cau' in rig else {}      # {xương chỉ hướng: xương nó ngắm theo}
        s.gh = {}
        for p in rig.pose.bones:
            for c in p.constraints:
                if c.type == 'LIMIT_ROTATION' and c.owner_space == 'LOCAL':
                    s.gh[p.name] = {k: (math.degrees(getattr(c, 'min_' + k)), math.degrees(getattr(c, 'max_' + k))) for k in 'xyz' if getattr(c, 'use_limit_' + k)}
        s.moi()

    def moi(s):
        s.r, s.t, s._m, s.du = {}, {}, {}, {}
        s.gio = (0.0, 0.0, 0.0, 0.0)                       # gió cho vải ở khung này (m/s): đều theo x, y, z và toả ngang

    # ------------------------------------------------ đặt góc
    def xoay(s, n, x=0.0, y=0.0, z=0.0):
        s.r[n] = Q((1, 0, 0), RAD(x)) @ Q((0, 0, 1), RAD(z)) @ Q((0, 1, 0), RAD(y))
        s._m = {}

    def them(s, n, x=0.0, y=0.0, z=0.0):
        """Cộng góc nhỏ vào tư thế đang có."""
        a = s.goc(n)
        s.xoay(n, a[0] + x, a[1] + y, a[2] + z)

    def hai(s, n, x=0.0, y=0.0, z=0.0):
        s.xoay(n + '.R', x, y, z), s.xoay(n + '.L', x, -y, -z)

    def ben(s, n, k, x=0.0, y=0.0, z=0.0):
        """Một bên, viết góc theo bên phải."""
        g = 1 if k == 'R' else -1
        s.xoay(f'{n}.{k}', x, y * g, z * g)

    def goc(s, n):
        q = s.r.get(n)
        if q is None:
            return (0.0, 0.0, 0.0)
        e = q.to_euler('YZX')
        return tuple(math.degrees(a) for a in (e.x, e.y, e.z))

    def doi(s, n, v):
        """Dời gốc xương theo hướng của rig (mét)."""
        s.t[n] = s.nghi[n].to_3x3().transposed() @ V(v)
        s._m = {}

    # ------------------------------------------------ động học thuận
    def co_ban(s, n):
        return Matrix.Translation(s.t[n]) @ s.r.get(n, Q()).to_matrix().to_4x4() if n in s.t else s.r[n].to_matrix().to_4x4() if n in s.r else Matrix()

    def M(s, n):
        if n not in s._m:
            c = s.cha[n]
            s._m[n] = (s.M(c) @ s.rel[n] if c else s.rel[n]) @ s.co_ban(n)
        return s._m[n]

    def that(s, n, theo):
        """Như M nhưng tính cả các tấm tự chạy theo khớp. theo: {gốc tên: (xương dẫn, tỉ lệ, ...)}; xương dẫn là xương chỉ hướng thì lấy hướng của xương nó ngắm, bỏ phần xoắn."""
        g, b = (n[:-2], n[-2:]) if n[-2:] in ('.R', '.L') else (n, '')
        c = s.cha[n]
        P = s.that(c, theo) @ s.rel[n] if c else s.rel[n]
        if g not in theo:
            return P @ s.co_ban(n)
        dan, k = theo[g][:2]
        q = s.r.get(s.huong_.get(dan, dan) + (b if s.huong_.get(dan, dan) + b in s.nghi else ''), Q())
        if dan in s.huong_:
            q = q @ Q((0, 1, 0), 2 * math.atan2(q.y, q.w)).inverted()
        return P @ Q().slerp(q, k).to_matrix().to_4x4()

    def diem(s, n, p=(0, 0, 0)):
        """Vị trí hiện tại của một điểm khai trong dáng nghỉ (hệ rig), gắn cứng với xương n. Không đưa điểm thì lấy gốc xương."""
        return s.M(n) @ (s.nghi[n].inverted() @ V(p)) if tuple(p) != (0, 0, 0) else s.M(n).translation.copy()

    def huong(s, n, R3):
        """Cho xương n có hướng R3 trong hệ rig."""
        c = s.cha[n]
        P = (s.M(c) @ s.rel[n]).to_3x3() if c else s.rel[n].to_3x3()
        s.r[n] = (P.transposed() @ R3).to_quaternion()
        s._m = {}

    # ------------------------------------------------ hai đoạn một bản lề
    def hai_doan(s, tren, duoi, cuoi, dich, cuc):
        """Đưa gốc xương `cuoi` tới `dich`; `cuc` là hướng khớp giữa nhô ra. Trả độ hụt (mét) khi đích xa quá tầm."""
        c = s.cha[tren]
        goc = (s.M(c) @ s.rel[tren]).translation
        Rd, p1 = s.rel[duoi].to_3x3(), s.rel[duoi].translation
        p2 = s.nghi[duoi].inverted() @ s.nghi[cuoi].translation
        a = lambda th: p1 + Rd @ (Matrix.Rotation(th, 3, 'X') @ p2)
        lo, hi = (RAD(q) for q in s.gh.get(duoi, {}).get('x', (0, 140)))
        g = V(dich) - goc
        d = g.length
        if d >= a(lo).length:
            th = lo
        elif d <= a(hi).length:
            th = hi
        else:                                              # |a(th)|² = K + 2(E·cos th + F·sin th), nhánh gập thêm thì ngắn lại
            u = Rd.transposed() @ p1
            E, F = u.y * p2.y + u.z * p2.z, u.z * p2.y - u.y * p2.z
            K = p1.length_squared + p2.length_squared + 2 * u.x * p2.x
            th = math.atan2(F, E) + math.acos(max(-1.0, min(1.0, (d * d - K) / (2 * math.hypot(E, F)))))
            if th > math.pi:
                th -= 2 * math.pi
        w, g = a(th), g.normalized()
        hut, w = d - w.length, w.normalized()
        h = Rd @ X_
        k = V(cuc)
        B0, B1 = truc(w, h), truc(g, (k - g * k.dot(g)).normalized().cross(g))
        s.huong(tren, B1 @ B0.transposed())
        s.r[duoi] = Q((1, 0, 0), th)
        s._m = {}
        s.du[tren] = hut
        return hut

    def chan(s, k, co, ban=None, goi=(0, -1, 0), ten=('Thigh', 'Shin', 'Foot')):
        """ban: ma trận 3x3 xoay thêm so với bàn chân lúc nghỉ (hệ rig)."""
        t, d, c = (f'{n}.{k}' for n in ten)
        s.hai_doan(t, d, c, co, goi)
        s.huong(c, (ban or Matrix.Identity(3)) @ s.nghi[c].to_3x3())

    def tay(s, k, co, R3, khuyu, ten=('UpperArm', 'Forearm', 'ForearmRoll', 'Hand')):
        """R3: hướng bàn tay trong hệ rig (cột của xương Hand)."""
        t, d, r, c = (f'{n}.{k}' for n in ten)
        s.hai_doan(t, d, c, co, khuyu)
        P = (s.M(d) @ s.rel[r]).to_3x3()
        D = (P.transposed() @ R3 @ s.rel[c].to_3x3().transposed()).to_quaternion()
        s.r[r] = Q((0, 1, 0), 2 * math.atan2(D.y, D.w))
        s._m = {}
        s.huong(c, R3)

    # ------------------------------------------------ soát
    def vuot(s, sai=0.05):
        """Khớp vượt giới hạn: {tên: (trục, góc, giới hạn)}."""
        ra = {}
        for n in s.r:
            for k, a in zip('xyz', s.goc(n)):
                if n in s.gh and k in s.gh[n] and not s.gh[n][k][0] - sai <= a <= s.gh[n][k][1] + sai:
                    ra[n + ' ' + k] = (round(a, 1), tuple(round(q) for q in s.gh[n][k]))
        return ra


def ghi(rig, ten, khung, ham, prop='Root', giu=(), giu_doi=(), moi_khung=None, sau=None):
    """Tính mọi khung rồi ghi thẳng vào fcurve. Trả (hành động, khớp vượt giới hạn, độ hụt IK lớn nhất).
    giu, giu_doi: xương phải có khoá góc, khoá chỗ dời dù đứng yên, để đổi hành động không sót dáng cũ.
    moi_khung(d, f, p): gọi sau khi đặt xong mỗi khung; sau(ten, khung) -> {xương: quaternion từng khung} ghi đè (vải mô phỏng)."""
    khung = list(khung)
    d = Dang(rig)
    # mọi thuộc tính điều khiển đều được khoá, để đổi hành động không giữ lại giá trị của hành động trước
    mac = {k: 0.0 for k, v in rig.pose.bones[prop].items() if isinstance(v, (int, float))}
    KQ, vuot, hut, P = [], {}, 0.0, []
    for f in khung:
        d.moi()
        p = {**mac, **(ham(d, f) or {})}
        KQ.append((dict(d.r), dict(d.t)))
        P.append(p)
        if moi_khung:
            moi_khung(d, f, p)
        for a, (goc, gh) in d.vuot().items():                 # giữ khung vượt nặng nhất
            qua = max(gh[0] - goc, goc - gh[1])
            if a not in vuot or qua > vuot[a][3]:
                vuot[a] = (f, goc, gh, round(qua, 1))
        hut = max([hut] + [v for v in d.du.values()])
    if sau:
        for n, qs in sau(ten, khung).items():
            for (r, _), q in zip(KQ, qs):
                r[n] = Q(q)
    act = bpy.data.actions.get(ten)
    if act:
        bpy.data.actions.remove(act)
    act = bpy.data.actions.new(ten)
    act.use_fake_user = True
    ad = rig.animation_data_create()
    ad.action = act
    for b in rig.pose.bones:
        b.matrix_basis = Matrix()
    kenh = {}
    xoay_ = sorted({n for r, _ in KQ for n in r} | set(giu))
    doi_ = sorted({n for _, t in KQ for n in t} | set(giu_doi))
    for n in xoay_:
        pb = rig.pose.bones[n]
        qt, truoc = [], None
        for r, _ in KQ:
            q = r.get(n, Q())
            if truoc and q.dot(truoc) < 0:
                q = -q
            truoc = q
            qt.append(q)
        if pb.rotation_mode == 'QUATERNION':
            kenh[pb, 'rotation_quaternion'] = [tuple(q) for q in qt]
        else:
            kenh[pb, 'rotation_euler'] = [tuple(q.to_euler(pb.rotation_mode)) for q in qt]
    for n in doi_:
        kenh[rig.pose.bones[n], 'location'] = [tuple(t.get(n, V())) for _, t in KQ]
    for k in sorted({k for p in P for k in p}):
        kenh[rig.pose.bones[prop], f'["{k}"]'] = [(float(p.get(k, 0.0)),) for p in P]
    for (pb, path), gt in kenh.items():
        pb.keyframe_insert(path, frame=khung[0], group=pb.name)
    fc = {(c.data_path, c.array_index): c for c in act.fcurves}
    for (pb, path), gt in kenh.items():
        dp = pb.path_from_id() + path if path.startswith('[') else pb.path_from_id(path)
        for i in range(len(gt[0])):
            c = fc[dp, i]
            y = [g[i] for g in gt]
            tinh = max(y) - min(y) < 1e-7                       # đứng yên thì chỉ cần hai khoá
            fs, ys = ([khung[0], khung[-1]], [y[0], y[0]]) if tinh and len(khung) > 1 else (khung, y)
            c.keyframe_points.add(len(fs) - len(c.keyframe_points))
            c.keyframe_points.foreach_set('co', [q for a in zip(fs, ys) for q in a])
            for kp in c.keyframe_points:
                kp.interpolation = 'LINEAR'
            c.update()
    act['khung'] = [khung[0], khung[-1]]
    act.frame_start, act.frame_end, act.use_frame_range = khung[0], khung[-1], True
    return act, vuot, hut


def khoa_du(rig, acts):
    """Kênh nào có khoá ở một hành động thì hành động nào cũng phải có, nếu không đổi hành động sẽ sót lại giá trị cũ (ví dụ gốc đứng lệch sau khi bước đi).
    Hành động thiếu kênh được thêm một khoá ở dáng nghỉ. Trả {hành động: số kênh thêm}."""
    K = {}
    for a in acts:
        for c in a.fcurves:
            K.setdefault((c.data_path, c.array_index), c.group.name if c.group else '')
    ra = {}
    for a in acts:
        co = {(c.data_path, c.array_index) for c in a.fcurves}
        for (dp, i), nhom in K.items():
            if (dp, i) not in co:
                c = a.fcurves.new(dp, index=i, action_group=nhom) if nhom else a.fcurves.new(dp, index=i)
                c.keyframe_points.insert(a.frame_range[0], 1.0 if dp.endswith('rotation_quaternion') and i == 0 or dp.endswith('scale') else 0.0)
                ra[a.name] = ra.get(a.name, 0) + 1
    return ra
