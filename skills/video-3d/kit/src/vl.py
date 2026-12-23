"""Gắn vân PBR vào vật liệu Blender theo bảng vat_lieu của thong-so.json.
    vl.gan(CFG, TEX)             nút đầy đủ cho Blender: vân + bóng che theo đỉnh + mòn mép (Mon.R) + bẩn trong hốc + loang lớn
    vl.gan(CFG, TEX, gon=True)   nút tối giản mà bộ xuất glTF đọc được: màu × màu đỉnh, ORM, normal, phát sáng
Lưới cần UVMap, UV Nong ở chỗ hổ phách (v = nhiệt 0..1), thuộc tính màu AO (bóng che × sắc tấm) và Mon (R sát mép, G sắc tấm, B độ cao trong tấm)."""
import bpy
from pathlib import Path
from cau_hinh import CFG as _CFG, CO_

# màu mép chà sáng, độ kim loại chỗ đó, mức (0..1), màu trong khe, mức. Máy được giữ sạch: ngà và thép sẫm không mòn, đồng chỉ sáng mép.
MON = {
    'I': ((0.700, 0.620, 0.530), 0.00, 0.00, (0.250, 0.200, 0.160), 0.18),
    'G': ((0.900, 0.660, 0.380), 1.00, 0.30, (0.110, 0.066, 0.036), 0.28),
    'T': ((0.930, 0.710, 0.430), 1.00, 0.85, (0.050, 0.030, 0.016), 0.80),
    'D': ((0.330, 0.225, 0.130), 0.85, 0.00, (0.060, 0.048, 0.042), 0.15),
    'W': ((0.720, 0.690, 0.640), 1.00, 0.25, (0.120, 0.100, 0.085), 0.20),
    'K': ((0.560, 0.530, 0.490), 1.00, 0.25, (0.060, 0.048, 0.040), 0.25),
    'M': ((0.260, 0.190, 0.130), 0.80, 0.12, (0.030, 0.024, 0.020), 0.20),
}
MON.update({k: tuple(tuple(q) if isinstance(q, list) else q for q in v) for k, v in _CFG.get('mon', {}).items()})      # ghi đè hoặc thêm bằng mục "mon" trong thong-so.json
SANG = dict(A=1.0, E=1.25)       # hổ phách lấy màu theo dải nhiệt ở UV "Nong"; để 1,0 vì kênh đỏ vượt 1 là PBR Neutral pha trắng, cam ngả hồng


def anh(tep, mau):
    im = bpy.data.images.load(str(tep), check_existing=True)
    if not mau:
        im.colorspace_settings.name = 'Non-Color'
    return im


class Nut:
    """Viết nút gọn: g.math('MULTIPLY', a, b), g.mix(a, b, t), g.ramp(x, lo, hi)."""

    def __init__(self, nt):
        self.nt, self.x = nt, -1700

    def moi(self, k, **kw):
        n = self.nt.nodes.new('ShaderNode' + k)
        for a, b in kw.items():
            setattr(n, a, b)
        n.location = (self.x, -200 * (len(self.nt.nodes) % 7))
        self.x += 45
        return n

    def noi(self, a, o):
        if hasattr(a, 'is_output'):
            self.nt.links.new(a, o)
        elif a is not None:
            o.default_value = (*a, 1.0) if isinstance(a, tuple) and len(a) == 3 and len(o.default_value) == 4 else a

    def math(self, op, a, b=0.0, c=None, kep=False):
        n = self.moi('Math', operation=op, use_clamp=kep)
        for v, o in zip((a, b, c), n.inputs):
            if v is not None:
                self.noi(v, o)
        return n.outputs[0]

    def mix(self, a, b, t, kieu='MIX'):
        n = self.moi('Mix', data_type='RGBA', blend_type=kieu)
        self.noi(t, n.inputs[0]), self.noi(a, n.inputs[6]), self.noi(b, n.inputs[7])
        return n.outputs[2]

    def bac(self, x, lo, hi, a=0.0, b=1.0):
        n = self.moi('MapRange', interpolation_type='SMOOTHSTEP')
        for v, o in zip((x, lo, hi, a, b), n.inputs):
            self.noi(v, o)
        return n.outputs[0]

    def nhieu(self, toa, buoc, chi_tiet=4.0, nham=0.55, keo=None):
        n = self.moi('TexNoise', noise_dimensions='3D')
        if keo:
            m = self.moi('Mapping')
            m.inputs['Scale'].default_value = keo
            self.noi(toa, m.inputs[0])
            toa = m.outputs[0]
        self.noi(toa, n.inputs['Vector'])
        n.inputs['Scale'].default_value, n.inputs['Detail'].default_value, n.inputs['Roughness'].default_value = 1 / buoc, chi_tiet, nham
        return n.outputs[0]


def gan(cfg, tex, gon=False, chi=None):
    tex = Path(tex)
    thieu = []
    for m in bpy.data.materials:
        k = m.get('key')
        if not k or k not in cfg['vat_lieu'] or (chi and k not in chi):
            continue
        ten, t, o, ke, mau, kim = cfg['vat_lieu'][k]
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        g = Nut(nt)
        ra, b = g.moi('OutputMaterial'), g.moi('BsdfPrincipled')
        ra.location, b.location = (900, 0), (600, 0)
        nt.links.new(b.outputs[0], ra.inputs[0])
        uv = g.moi('UVMap', uv_map='UVMap').outputs[0]

        def lay(suf, la_mau, tep=None):
            p = tex / (tep or f'{t}_{suf}.jpg')
            if not p.exists():
                thieu.append(p.name)
                return None
            n = g.moi('TexImage', interpolation='Linear')
            n.image = anh(p, la_mau)
            nt.links.new(uv, n.inputs[0])
            return n
        if k == 'E':                                          # cánh sáng: tấm mỏng trong, gân phát sáng
            n = lay('', True, f'{t}_CA.png')
            n.extension = 'CLIP'
            b.inputs['Base Color'].default_value = (0.02, 0.012, 0.006, 1)
            b.inputs['Roughness'].default_value = 0.6
            b.inputs['Specular IOR Level'].default_value = 0.0
            g.noi(n.outputs[0], b.inputs['Emission Color'])
            b.inputs['Emission Strength'].default_value = SANG['E']
            g.noi(n.outputs[1], b.inputs['Alpha'])
            m.surface_render_method = 'BLENDED'
            m.use_backface_culling = False
            continue
        C, O, N = lay('C', True), lay('ORM', False), lay('N', False)
        ao = g.moi('VertexColor', layer_name='AO').outputs[0]
        nm = g.moi('NormalMap', uv_map='UVMap')
        nt.links.new(N.outputs[0], nm.inputs['Color'])
        nt.links.new(nm.outputs[0], b.inputs['Normal'])
        sp = g.moi('SeparateColor')
        nt.links.new(O.outputs[0], sp.inputs[0])
        nham, kl = sp.outputs[1], sp.outputs[2]
        c = C.outputs[0]
        if gon:
            c = g.mix(c, ao, 1.0, 'MULTIPLY')
            gr = bpy.data.node_groups.get('glTF Material Output') or bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree')
            if not len(gr.interface.items_tree):
                gr.interface.new_socket('Occlusion', in_out='INPUT', socket_type='NodeSocketFloat')
            q = g.moi('Group', node_tree=gr)
            nt.links.new(sp.outputs[0], q.inputs[0])
        else:
            toa = g.moi('TexCoord').outputs['Object']
            lon = g.nhieu(toa, 3.2 * CO_, 3.0)
            c = g.mix(c, g.mix((0.95, 0.945, 0.94), (1.03, 1.025, 1.02), g.bac(lon, 0.32, 0.68)), 1.0, 'MULTIPLY')      # loang lớn phá đều
            aos = g.moi('SeparateColor')
            nt.links.new(ao, aos.inputs[0])
            hoc = aos.outputs[1]
            if k in MON:
                mm, mk, muc, mb, mucb = MON[k]
                mn = g.moi('VertexColor', layer_name='Mon')
                ms = g.moi('SeparateColor')
                nt.links.new(mn.outputs[0], ms.inputs[0])
                ban = g.math('MULTIPLY', g.bac(hoc, 0.80, 0.25), mucb, kep=True)              # khe sâu sẫm lại theo bóng che
                c = g.mix(c, mb, ban)
                if muc:
                    ria = g.math('ADD', ms.outputs[0], g.math('MULTIPLY', g.nhieu(toa, 0.42 * CO_, 3.0, 0.5), 0.5))
                    mon = g.math('MULTIPLY', g.bac(ria, 0.55, 1.45), muc)                     # mép chà sáng chuyển mềm, không lốm đốm
                    c = g.mix(c, mm, mon)
                    kl = g.math('ADD', g.math('MULTIPLY', kl, g.math('SUBTRACT', 1.0, mon)), g.math('MULTIPLY', mon, mk))
            c = g.mix(c, ao, 1.0, 'MULTIPLY')
            mao = g.moi('Mix', data_type='FLOAT')
            mao.inputs[0].default_value = 0.65
            mao.inputs[2].default_value = 1.0
            nt.links.new(sp.outputs[0], mao.inputs[3])
            cb = g.moi('CombineColor')
            for i in range(3):
                nt.links.new(mao.outputs[0], cb.inputs[i])
            c = g.mix(c, cb.outputs[0], 1.0, 'MULTIPLY')
        g.noi(c, b.inputs['Base Color'])
        g.noi(nham, b.inputs['Roughness'])
        g.noi(kl, b.inputs['Metallic'])
        b.inputs['Specular IOR Level'].default_value = 0.5 if gon else 0.36
        if k in ('C', 'Q'):
            m.use_backface_culling = False
            if not gon:
                b.inputs['Sheen Weight'].default_value, b.inputs['Sheen Roughness'].default_value = 0.35, 0.45
                b.inputs['Sheen Tint'].default_value = (1.0, 0.42, 0.34, 1)
        if k == 'A':                                          # tinh thể: bóng như đá cắt, sáng từ trong, vệt ở gờ mờ đi khi nhìn xiên, bợn mây nằm sâu dưới mặt
            e = lay('E', True)
            nong = g.moi('UVMap', uv_map='Nong').outputs[0]
            if not gon:
                tx, hh = g.moi('SeparateXYZ'), g.moi('NewGeometry')
                nt.links.new(nong, tx.inputs[0])

                def vec(op, a, b_=None, s_=None):
                    n = g.moi('VectorMath', operation=op)
                    nt.links.new(a, n.inputs[0])
                    if b_ is not None:
                        nt.links.new(b_, n.inputs[1])
                    if s_ is not None:
                        g.noi(s_, n.inputs['Scale'])
                    return n.outputs['Value' if op == 'DOT_PRODUCT' else 'Vector']
                N_, I_ = hh.outputs['Normal'], hh.outputs['Incoming']
                nv = g.math('MAXIMUM', vec('DOT_PRODUCT', N_, I_), 0.08)
                xien = g.math('ADD', g.math('MULTIPLY', g.math('POWER', nv, 1.5), 0.90), 0.22, kep=True)
                truot = vec('SCALE', vec('SUBTRACT', I_, vec('SCALE', N_, s_=nv)), s_=g.math('DIVIDE', 0.16 * CO_, nv))      # tia nhìn khúc xạ đi sâu 0,25 m
                ve = g.moi('VectorTransform', vector_type='VECTOR', convert_from='WORLD', convert_to='OBJECT')
                nt.links.new(truot, ve.inputs[0])
                may = g.nhieu(vec('SUBTRACT', g.moi('TexCoord').outputs['Object'], ve.outputs[0]), 0.42 * CO_, 4.0, 0.62)
                h_ = tx.outputs[1]
                h_ = g.math('ADD', g.math('MINIMUM', h_, 0.5), g.math('MULTIPLY', g.math('MAXIMUM', g.math('SUBTRACT', h_, 0.5), 0.0), xien))
                h_ = g.math('ADD', h_, g.math('MULTIPLY', g.math('SUBTRACT', may, 0.5), 0.34))
                gh_ = g.moi('CombineXYZ')
                g.noi(tx.outputs[0], gh_.inputs[0]), g.noi(g.math('MAXIMUM', g.math('MINIMUM', h_, 0.97), 0.03), gh_.inputs[1])
                nong = gh_.outputs[0]
            nt.links.new(nong, e.inputs[0])
            g.noi(e.outputs[0], b.inputs['Emission Color'])
            b.inputs['Emission Strength'].default_value = SANG[k]
            b.inputs['Specular IOR Level'].default_value = 0.5
        for n in nt.nodes:
            n.hide = n.type not in ('BSDF_PRINCIPLED', 'OUTPUT_MATERIAL')
    if thieu:
        raise FileNotFoundError(f'thiếu vân: {sorted(set(thieu))}')
