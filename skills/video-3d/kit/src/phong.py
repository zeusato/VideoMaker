"""Phòng chụp đi kèm tệp giao: trời xám lam chuyển dần, bốn đèn mềm, sàn bê tông kẻ ô, ba người 1,75 m làm thước và các máy quay.
    import phong; phong.dung(bpy.context.scene)      chỉ dùng nút của Blender, không cần tệp HDR ngoài
Mọi toạ độ viết cho mẫu cao 49 m rồi nhân theo chiều cao thật (CO_), riêng người giữ đúng 1,75 m. Máy quay riêng của mẫu: mục "may" trong thong-so.json, viết bằng mét thật."""
import bpy, math
from math import radians
from mathutils import Vector as V, Matrix
from cau_hinh import CFG, CAO, CO_
TEN = '90 Phòng chụp'
_MAY = {  # tên: (mắt, đích, tiêu cự mm, rộng, cao)
    'Toàn thân': ((-36, -116, 15), (-2.2, 0, 29.2), 64, 1500, 2000),
    'Từ mặt đất': ((-12.0, -44, 1.7), (-2.6, 0, 24.6), 26, 1500, 2000),
    'Chính diện': ((-1.5, -150, 28), (-1.5, 0, 29.4), 82, 1500, 2000),
    'Sau lưng': ((36, 124, 33), (-1.0, 0, 29.0), 66, 1700, 2000),
    'Chân dung': ((-9, -28, 45.0), (-0.4, 0, 43.4), 62, 1500, 1500),
}

MAY = {k: tuple(v) for k, v in CFG['may'].items()} if CFG.get('may') else {k: (tuple(a * CO_ for a in m), tuple(a * CO_ for a in d), *q) for k, (m, d, *q) in _MAY.items()}
O_SAN = 10.0 if CAO > 30 else 5.0 if CAO > 14 else 2.0 if CAO > 5 else 1.0      # cạnh ô sàn (m)


def _vat(ten, mau, nham=0.9):
    m = bpy.data.materials.new(ten)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value, b.inputs['Roughness'].default_value, b.inputs['Specular IOR Level'].default_value = (*mau, 1), nham, 0.3
    return m


def _nguoi(coll, cho, xoay, vat):
    """Thợ máy cao 1,75 m: khối đơn giản, đủ đọc tỉ lệ ở cự ly cả thân robot."""
    vs, fs, mi = [], [], []

    def ong(a, b, r0, r1, m, n=10, dep=1.0):
        a, b = V(a), V(b)
        d = (b - a).normalized()
        x = d.orthogonal().normalized() if abs(d.z) < 0.9 else V((1, 0, 0))
        y = d.cross(x).normalized()
        i0 = len(vs)
        for t, r in ((0.0, r0 * 0.6), (0.06, r0), (0.94, r1), (1.0, r1 * 0.6)):
            for k in range(n):
                q = k * 2 * math.pi / n
                vs.append(a.lerp(b, t) + x * math.cos(q) * r + y * math.sin(q) * r * dep)
        for j in range(3):
            for k in range(n):
                fs.append((i0 + j * n + k, i0 + j * n + (k + 1) % n, i0 + (j + 1) * n + (k + 1) % n, i0 + (j + 1) * n + k)), mi.append(m)
        fs.append(tuple(i0 + k for k in reversed(range(n)))), mi.append(m)
        fs.append(tuple(i0 + 3 * n + k for k in range(n))), mi.append(m)
    for s in (-1, 1):
        ong((s * .10, 0, .86), (s * .115, .01, .10), .088, .058, 0)
        ong((s * .115, .05, .05), (s * .125, -.17, .045), .058, .045, 1, dep=.9)
        ong((s * .20, 0, 1.40), (s * .27, .01, 1.10), .055, .045, 2)
        ong((s * .27, .01, 1.10), (s * .255, -.06, .84), .044, .036, 2)
        ong((s * .255, -.06, .85), (s * .25, -.08, .76), .036, .03, 3)
    ong((0, 0, .84), (0, 0, 1.12), .155, .150, 0, 14, .68)
    ong((0, 0, 1.08), (0, 0, 1.46), .150, .185, 2, 14, .62)
    ong((0, 0, 1.44), (0, -.005, 1.54), .055, .050, 3)
    ong((0, -.01, 1.51), (0, -.01, 1.70), .072, .082, 3, 12)
    ong((0, -.01, 1.65), (0, -.01, 1.765), .108, .080, 4, 14)
    me = bpy.data.meshes.new('Người 1,75 m')
    me.from_pydata(vs, [], fs)
    for v in vat:
        me.materials.append(v)
    me.polygons.foreach_set('material_index', mi)
    me.shade_smooth()
    o = bpy.data.objects.new('Người 1,75 m', me)
    o.location, o.rotation_euler = cho, (0, 0, radians(xoay))
    coll.objects.link(o)
    return o


def troi(sc, manh=0.75):
    w = bpy.data.worlds.new('Trời phòng chụp')
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes['Background']
    tc, sx, r = nt.nodes.new('ShaderNodeTexCoord'), nt.nodes.new('ShaderNodeSeparateXYZ'), nt.nodes.new('ShaderNodeValToRGB')
    e = r.color_ramp.elements
    e[0].position, e[0].color = 0.44, (0.040, 0.040, 0.046, 1)
    e[1].position, e[1].color = 1.0, (0.55, 0.62, 0.78, 1)
    for p, c in ((0.5, (0.115, 0.115, 0.140, 1)), (0.62, (0.20, 0.215, 0.265, 1))):
        q = e.new(p)
        q.color = c
    m = nt.nodes.new('ShaderNodeMath')
    m.operation, m.inputs[1].default_value, m.inputs[2].default_value = 'MULTIPLY_ADD', 0.5, 0.5
    nt.links.new(tc.outputs['Generated'], sx.inputs[0])
    nt.links.new(sx.outputs[2], m.inputs[0])
    nt.links.new(m.outputs[0], r.inputs[0])
    nt.links.new(r.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = manh
    sc.world = w


def den(sc, coll):
    for ten, loc, p, sz, col, spec in (('Đèn chính', (-52, -72, 66), 84000, 22, (1, .94, .87), .5), ('Đèn đỡ', (64, -54, 26), 26000, 50, (.97, .95, .93), .4), ('Đèn viền lạnh', (34, 66, 58), 56000, 16, (.88, .94, 1), 1), ('Đèn viền ấm', (-52, 62, 50), 38000, 26, (1, .95, .88), 1)):
        d = bpy.data.lights.new(ten, 'AREA')
        d.energy, d.size, d.color, d.specular_factor = p * CO_ ** 2, sz * CO_, col, spec
        o = bpy.data.objects.new(ten, d)
        coll.objects.link(o)
        o.location = V(loc) * CO_
        o.rotation_euler = (V((0, 0, 24)) - V(loc)).to_track_quat('-Z', 'Y').to_euler()


def san(coll):
    me = bpy.data.meshes.new('Sàn')
    n, R = 96, 420.0 * CO_
    me.from_pydata([(0, 0, 0)] + [(R * math.cos(2 * math.pi * k / n), R * math.sin(2 * math.pi * k / n), 0) for k in range(n)], [], [(0, k + 1, (k + 1) % n + 1) for k in range(n)])
    o = bpy.data.objects.new('Sàn', me)
    coll.objects.link(o)
    m = _vat('Sàn bê tông', (0.10, 0.10, 0.11), 0.92)
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = N['Principled BSDF']
    tc, sx = N.new('ShaderNodeTexCoord'), N.new('ShaderNodeSeparateXYZ')
    L.new(tc.outputs['Object'], sx.inputs[0])

    def math_(op, a, b_=None, c=None):
        q = N.new('ShaderNodeMath')
        q.operation = op
        for v, s in zip((a, b_, c), q.inputs):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                s.default_value = v
            else:
                L.new(v, s)
        return q.outputs[0]

    def ke(truc, o_, w):                                   # khe co giãn: 1 trong khe
        a = math_('PINGPONG', math_('ADD', truc, o_ * 1000), o_ / 2)
        return math_('LESS_THAN', a, w)
    khe = math_('MAXIMUM', ke(sx.outputs[0], O_SAN, 0.005 * O_SAN), ke(sx.outputs[1], O_SAN, 0.005 * O_SAN))
    to, nho = N.new('ShaderNodeTexNoise'), N.new('ShaderNodeTexNoise')
    to.inputs['Scale'].default_value, to.inputs['Detail'].default_value = 0.07 / CO_, 8
    nho.inputs['Scale'].default_value, nho.inputs['Detail'].default_value = 1.7 / CO_, 6
    for q in (to, nho):
        L.new(tc.outputs['Object'], q.inputs['Vector'])
    t = math_('ADD', math_('MULTIPLY', to.outputs[0], 0.7), math_('MULTIPLY', nho.outputs[0], 0.3))
    r = N.new('ShaderNodeValToRGB')
    r.color_ramp.elements[0].position, r.color_ramp.elements[0].color = 0.36, (0.060, 0.060, 0.068, 1)
    r.color_ramp.elements[1].position, r.color_ramp.elements[1].color = 0.66, (0.150, 0.147, 0.150, 1)
    L.new(t, r.inputs[0])
    mx = N.new('ShaderNodeMix')
    mx.data_type = 'RGBA'
    L.new(khe, mx.inputs[0]), L.new(r.outputs[0], mx.inputs[6])
    mx.inputs[7].default_value = (0.022, 0.022, 0.025, 1)
    L.new(mx.outputs[2], b.inputs['Base Color'])
    bp = N.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value, bp.inputs['Distance'].default_value = 0.5, 0.05
    L.new(nho.outputs[0], bp.inputs['Height']), L.new(bp.outputs[0], b.inputs['Normal'])
    me.materials.append(m)


def may(sc, coll):
    ds = {}
    for ten, (mat, dich, tc, w, h) in MAY.items():
        d = bpy.data.cameras.new(ten)
        d.lens, d.clip_end, d.sensor_fit, d.sensor_height, d.sensor_width = tc, 3000, 'AUTO', 36, 36
        o = bpy.data.objects.new('Máy ' + ten.lower(), d)
        o.location, o.rotation_euler = mat, (V(dich) - V(mat)).to_track_quat('-Z', 'Y').to_euler()
        o['khổ'], o['đích'] = [w, h], list(dich)
        coll.objects.link(o)
        ds[ten] = o
    sc.camera = next(iter(ds.values()))
    sc.render.resolution_x, sc.render.resolution_y = sc.camera['khổ']
    return ds


def quang(sc, px_m=None, lop=((0.22, 0.55), (0.80, 0.30)), mau=(1.0, 0.60, 0.26, 1)):
    """Quầng sáng dịu quanh chỗ phát sáng: lấy riêng lượt Emit, làm mờ theo mét thật rồi cộng vào ảnh. Vùng ngà sáng không bị loang.
    lop: (bán kính mét, mức). px_m: số điểm ảnh trên một mét ở chủ thể, bỏ trống thì tính theo máy quay đang chọn và gốc toạ độ."""
    for l in sc.view_layers:
        l.use_pass_emit = True
    if px_m is None:
        c = sc.camera
        d = (c.matrix_world.translation - V(c.get('đích', (0, 0, CAO / 2)))).length
        px_m = c.data.lens / 36 * max(sc.render.resolution_x, sc.render.resolution_y) * sc.render.resolution_percentage / 100 / d
    sc.use_nodes = True
    nt = sc.node_tree
    nt.nodes.clear()
    rl, ra = nt.nodes.new('CompositorNodeRLayers'), nt.nodes.new('CompositorNodeComposite')
    anh = rl.outputs['Image']
    for i, (r, muc) in enumerate(lop):
        b = nt.nodes.new('CompositorNodeBlur')
        b.filter_type, b.size_x, b.size_y = 'FAST_GAUSS', max(1, round(r * CO_ * px_m)), max(1, round(r * CO_ * px_m))
        t, m = nt.nodes.new('CompositorNodeMixRGB'), nt.nodes.new('CompositorNodeMixRGB')
        t.blend_type, m.blend_type = 'MULTIPLY', 'ADD'
        t.inputs[2].default_value, m.inputs[0].default_value = mau, muc
        nt.links.new(rl.outputs['Emit'], b.inputs[0]), nt.links.new(b.outputs[0], t.inputs[1])
        nt.links.new(anh, m.inputs[1]), nt.links.new(t.outputs[0], m.inputs[2])
        anh = m.outputs[0]
        for q, x in ((b, 250), (t, 450), (m, 650)):
            q.location = (x + 250 * i, -220 * i)
    nt.links.new(anh, ra.inputs[0])
    ra.location = (1250, 0)
    return px_m


def dung(sc, nguoi=((-10.5, -9.5, 20), (-9.3, -10.6, 160), (5.0, -12.0, -30))):
    c = bpy.data.collections.new(TEN)
    sc.collection.children.link(c)
    troi(sc), den(sc, c), san(c)
    v = [_vat('Người: quần', (.030, .035, .048)), _vat('Người: giày', (.012, .011, .010)), _vat('Người: áo', (.62, .20, .035)), _vat('Người: da', (.40, .24, .17), .7), _vat('Người: mũ', (.75, .72, .66), .5)]
    for x, y, g in nguoi:
        _nguoi(c, (x * CO_, y * CO_, 0), g, v)
    ds = may(sc, c)
    sc.render.engine = 'CYCLES'
    k = sc.cycles
    k.device, k.samples, k.use_adaptive_sampling, k.adaptive_threshold, k.use_denoising, k.denoiser = 'CPU', 96, True, 0.03, True, 'OPENIMAGEDENOISE'
    k.max_bounces, k.diffuse_bounces, k.glossy_bounces, k.transparent_max_bounces = 6, 3, 3, 12
    sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure = 'Khronos PBR Neutral', 'None', 0.1
    sc.render.film_transparent = False
    quang(sc)
    return ds
