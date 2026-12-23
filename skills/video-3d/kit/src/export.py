"""Xuất GLB: gộp cụm cứng thành vài lưới gắn xương (trọng số 1), nung mọi hành động từ rig thật, chèn mô tả cơ cấu.
blender -b work/dien.blend -P export.py --                          bản đủ: vân gốc, lưới không nén
blender -b work/dien.blend -P export.py -- web=1                    bản nhẹ <tệp>-web.glb: vân 1024 WebP, lưới Draco
Lưới gộp theo "luoi" trong thong-so.json; nhóm có danh sách rỗng nhận mọi cụm còn lại. Tham số thêm: out= tex= draco= q= net= (tiền tố vân giữ nguyên cỡ trong bản nhẹ).
Màu đỉnh COLOR_0: RGB là bóng che × sắc tấm × bụi, A là mức mòn mép (vật liệu đục nên bộ xem thường bỏ qua A)."""
import bpy, bmesh, sys, time, os, json
from pathlib import Path
import numpy as np
from mathutils import Matrix
SRC = Path(__file__).resolve().parent
sys.path.insert(0, str(SRC))
import vl
import vai_bay
from glb import Glb, quat, gon_khoa
from do_luoi import measure
from cau_hinh import CFG, TEP, CAO, CO_, GOC as ROOT, opt, rig_, hanh_dong
WEB = opt('web', '0') == '1'
OUT = ROOT / opt('out', TEP + ('-web.glb' if WEB else '.glb'))
TEX, NHE = int(opt('tex', 1024 if WEB else 2048)), opt('draco', '1' if WEB else '0') == '1'
GIU_NET = tuple(q for q in opt('net', ','.join(CFG.get('giu_net', []))).split(',') if q)      # vân giữ nguyên cỡ trong bản nhẹ
t0 = time.time()
sc, vlay = bpy.context.scene, bpy.context.view_layer
rig = rig_(bpy)
CO = json.loads(rig['co_cau'])
MO, CAM, NE, NAM = CO.get('mo') or {}, CO.get('cam') or {}, CO.get('ne'), CO.get('nam')
P, B = rig.pose.bones, rig.data.bones
noi = lambda *a: print(*a, f'[{time.time() - t0:.0f}s]', flush=True)

# ------------------------------------------------------------ xương giữ lại
BO = (NE['xuong'],) if NE else ()                                          # xương cơ cấu mà chuyển động được nung vào con
giu = {b.name for b in B if b.use_deform} | {cho for cho, _ in CAM.values()}
for n in list(giu):
    p = B[n].parent
    while p:
        if p.name not in BO:
            giu.add(p.name)
        p = p.parent
XU = [b.name for b in B if b.name in giu]                  # cha luôn đứng trước con


def cha(n):
    p = B[n].parent
    while p and p.name not in giu:
        p = p.parent
    return p.name if p else None


CHA = [XU.index(cha(n)) if cha(n) else -1 for n in XU]
assert all(c < i for i, c in enumerate(CHA)), 'cha phải đứng trước con'
VAI = vai_bay.VaiRig(bpy, rig).goi() if 'vai' in rig else None                      # để trình xem mô phỏng vải sống khi người dùng kéo khớp
NGHI = np.array([np.array(B[n].matrix_local) for n in XU])

# ------------------------------------------------------------ nung hành động trên rig thật, tắt lưới cho nhanh
for lc in vlay.layer_collection.children:
    if rig.name not in lc.collection.objects:
        lc.exclude = True
DS, MAU, CO_PROP = {}, [], sorted(set(MO.values()))
for a in hanh_dong(bpy):
    rig.animation_data.action = a
    f0, f1 = (int(q) for q in a.frame_range)
    M, mo = np.empty((f1 - f0 + 1, len(XU), 4, 4)), {k: np.empty(f1 - f0 + 1) for k in CO_PROP}
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        M[f - f0] = [np.array(P[n].matrix) for n in XU]
        for k in CO_PROP:
            mo[k][f - f0] = P['Root'][k]
        if (f - f0) % 45 == 20 and not NHE:                # mẫu kiểm bộ máy khớp của trình xem
            goc = {}
            for n in XU:
                q, v = P[n].matrix_basis.to_quaternion(), P[n].matrix_basis.translation
                if q.angle > 1e-6 or v.length > 1e-6:
                    goc[n] = [*q, *v]
            MAU.append(dict(act=a.name, f=f, goc=goc, prop={k: float(P['Root'][k]) for k in CO_PROP + [q[1] for q in CAM.values()]}, dk={s: float(P[f"{NAM['dk']}.{s}"].rotation_euler.x) for s in 'RL'} if CO.get('ngon') else {}, M=np.round(M[f - f0][:, :3], 6).tolist()))
    DS[a.name] = (f0, M, mo)
    noi('nung', a.name, f1 - f0 + 1, 'khung')
fps = sc.render.fps / sc.render.fps_base
if MAU:
    (ROOT / 'work' / 'mau-khop.json').write_text(json.dumps(dict(xuong=XU, mau=MAU), ensure_ascii=False), encoding='utf8')

# ------------------------------------------------------------ rig sạch: bỏ ràng buộc, trình điều khiển, xương phụ
for lc in vlay.layer_collection.children:
    lc.exclude = lc.name.startswith('99')
rig.animation_data_clear()
for p in P:
    for c in list(p.constraints):
        p.constraints.remove(c)
    p.custom_shape = None
    p.matrix_basis = Matrix()
for k in list(P['Root'].keys()):
    if k not in CO_PROP:
        del P['Root'][k]
for o in bpy.data.objects:
    if o.type == 'MESH' and o.data.shape_keys:
        o.data.shape_keys.animation_data_clear()
        for k in o.data.shape_keys.key_blocks[1:]:
            k.value = 0.0
for k in list(rig.keys()):
    del rig[k]
vlay.update()
PARTS = [o for o in bpy.data.objects if o.type == 'MESH' and not o.name.startswith('w_')]
CUNG = {o.name: (o.parent_bone, o.matrix_world.copy()) for o in PARTS if o.parent_type == 'BONE'}
for o in bpy.data.objects:
    o.select_set(False)
vlay.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
E = rig.data.edit_bones
for n, c in zip(XU, CHA):
    E[n].use_connect = False
    E[n].parent = E[XU[c]] if c >= 0 else None
for e in list(E):
    if e.name not in giu:
        E.remove(e)
bpy.ops.object.mode_set(mode='OBJECT')
P, B = rig.pose.bones, rig.data.bones
for b in B:
    b.use_deform = True

# ------------------------------------------------------------ gộp lưới
NHOM = {f'{TEP}_{k}': list(v) for k, v in CFG['luoi'].items()}
con = {o.name for o in PARTS}
NHOM = {k: [n for n in v if n in con] if v else [] for k, v in NHOM.items()}
daxep = {n for v in NHOM.values() for n in v}
rong = next(k for k, v in CFG['luoi'].items() if not v)
NHOM[f'{TEP}_{rong}'] = sorted(con - daxep)
NHOM = {k: v for k, v in NHOM.items() if v}
NHAN = {k: next((p for q, p in MO.items() if any(n.startswith(q) for n in v)), None) for k, v in NHOM.items()}      # lưới đổi dạng theo thuộc tính nào
fl = lambda c, k, n, t='f4': (lambda a: (c.foreach_get(k, a), a)[1])(np.empty(n, t))
KHE = (6e-4 if NHE else 5e-5) * CO_                                # tam giác thấp hơn mức này (mét) bị bỏ, vì số thực 32 bit ở toạ độ 60 m và lượng tử Draco sẽ ép nó thành mặt suy biến
dt, GOC = {}, []
for ten, ds in NHOM.items():
    obs = [bpy.data.objects[n] for n in ds]
    for o in obs:
        me = o.data
        if me.users > 1:
            me = o.data = me.copy()
        if o.name in CUNG:
            xg, x = CUNG[o.name]
            me.transform(x)
            o.parent = None
            o.matrix_world = Matrix()
            o.vertex_groups.clear()
            o.vertex_groups.new(name=xg).add(range(len(me.vertices)), 1.0, 'REPLACE')
        else:
            for m in list(o.modifiers):
                o.modifiers.remove(m)
            o.parent = None
            o.matrix_world = Matrix()
        L = len(me.loops) * 4
        if NHAN[ten]:                                      # lưới đổi dạng (cánh sáng) không dùng màu đỉnh
            for k in ('AO', 'Mon'):
                if k in me.color_attributes:
                    me.color_attributes.remove(me.color_attributes[k])
        else:
            a, m = fl(me.color_attributes['AO'].data, 'color', L).reshape(-1, 4), fl(me.color_attributes['Mon'].data, 'color', L).reshape(-1, 4)
            a[:, 3] = m[:, 0]
            me.color_attributes['AO'].data.foreach_set('color', a.ravel())
            me.color_attributes.remove(me.color_attributes['Mon'])
            me.color_attributes.active_color = me.color_attributes['AO']
            me.color_attributes.render_color_index = me.color_attributes.find('AO')
    dau = obs[0]
    if len(obs) > 1:
        for o in bpy.data.objects:
            o.select_set(False)
        for o in obs:
            o.select_set(True)
        vlay.objects.active = dau
        bpy.ops.object.join()
    dau.name = dau.data.name = ten
    me = dau.data
    n = fl(me.corner_normals, 'vector', len(me.loops) * 3)
    tg = 0
    if not me.shape_keys:
        me.attributes.new('n0', 'FLOAT_VECTOR', 'CORNER').data.foreach_set('vector', n)
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3], quad_method='BEAUTY', ngon_method='BEAUTY')
        bad = [f for f in bm.faces if 2 * f.calc_area() <= KHE * max(e.calc_length() for e in f.edges)]
        tg = len(bad)
        bmesh.ops.delete(bm, geom=bad, context='FACES')
        bm.to_mesh(me)
        bm.free()
        n = fl(me.attributes['n0'].data, 'vector', len(me.loops) * 3)
        me.attributes.remove(me.attributes['n0'])
        measure(dau, dt, n)
        me.normals_split_custom_set(n.reshape(-1, 3).tolist())
    else:
        measure(dau, dt)
    dau.parent = rig
    md = dau.modifiers.new('Xương', 'ARMATURE')
    md.object = rig
    GOC.append((ten, dau))
    noi(ten, 'gộp', len(obs), 'cụm', len(me.vertices), 'đỉnh', len(me.polygons), 'mặt, bỏ', tg, 'tam giác dẹt')
(ROOT / 'work' / f'do-{OUT.stem}.json').write_text(json.dumps(dt, ensure_ascii=False), encoding='utf8')

# ------------------------------------------------------------ vật liệu gọn, mặt hai phía chỉ dùng khi lưới hở
vl.gan(CFG, ROOT / 'textures', gon=True)
ho = {}
for _, o in GOC:
    me = o.data
    c = np.bincount(fl(me.loops, 'edge_index', len(me.loops), 'i4'), minlength=len(me.edges))
    lm = np.repeat(fl(me.polygons, 'material_index', len(me.polygons), 'i4'), fl(me.polygons, 'loop_total', len(me.polygons), 'i4'))
    le = c[fl(me.loops, 'edge_index', len(me.loops), 'i4')] == 1
    for i, m in enumerate(me.materials):
        ho[m.name] = ho.get(m.name, 0) + int((le & (lm == i)).sum())
for m in bpy.data.materials:
    if m.get('key'):
        m.use_backface_culling = ho.get(m.name, 0) == 0 and m['key'] not in 'CQE'
if TEX < 2048:
    for im in bpy.data.images:
        if im.size[0] > TEX and not im.name.startswith(GIU_NET):
            r = TEX / im.size[0]
            im.scale(int(im.size[0] * r), int(im.size[1] * r))
            im.pack()
for o in list(bpy.data.objects):
    if o is not rig and o not in [g for _, g in GOC]:
        bpy.data.objects.remove(o)
vlay.update()
tam = OUT.with_suffix('.tam.glb')
bpy.ops.export_scene.gltf(filepath=str(tam), export_format='GLB', export_apply=False, export_yup=True, export_animations=False, export_extras=False, export_skins=True, export_morph=True, export_morph_normal=True,
                          export_image_format='WEBP' if NHE else 'AUTO', export_image_quality=int(opt('q', 82)), export_vertex_color='NAME', export_vertex_color_name='AO', export_all_vertex_colors=False,
                          export_draco_mesh_compression_enable=NHE, export_draco_mesh_compression_level=7, export_draco_position_quantization=17, export_draco_normal_quantization=10, export_draco_texcoord_quantization=14, export_draco_color_quantization=8,
                          export_tangents=False, export_cameras=False, export_lights=False)
noi('lưới và vân', round(os.path.getsize(tam) / 1e6, 1), 'MB')

# ------------------------------------------------------------ chèn hành động
g = Glb(tam)
noi('bỏ', g.bo_uv_thua(), 'lớp UV không dùng, còn', round(len(g.bin) / 1e6, 1), 'MB')
nut = g.nut()
C = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1]], 'f8')      # Z lên -> Y lên


def rieng(M):
    """(khung, xương, 4, 4) trong hệ rig -> (vị trí, xyzw) cục bộ theo cha."""
    T, Q = np.empty(M.shape[:2] + (3,)), np.empty(M.shape[:2] + (4,))
    for i, c in enumerate(CHA):
        L = (np.linalg.inv(M[:, c]) if c >= 0 else C[None]) @ M[:, i]
        T[:, i], Q[:, i] = L[:, :3, 3], quat(L[:, :3, :3])
    return T, Q


T0, Q0 = rieng(NGHI[None])
lech = 0.0
for i, n in enumerate(XU):                                 # nút của bộ xuất phải trùng dáng nghỉ tính tay
    q = g.j['nodes'][nut[n]]
    lech = max(lech, np.abs(np.array(q.get('translation', (0, 0, 0))) - T0[0, i]).max(), 1 - abs(np.dot(q.get('rotation', (0, 0, 0, 1)), Q0[0, i])))
if lech > 1e-4:
    raise ValueError(f'dáng nghỉ của nút lệch {lech}')
KQ = {a: rieng(M) for a, (f0, M, mo) in DS.items()}
dong_t = [i for i in range(len(XU)) if any(np.abs(T[:, i] - T0[0, i]).max() > 1e-4 for T, _ in KQ.values())]
dong_q = [i for i in range(len(XU)) if any((1 - np.abs(Q[:, i] @ Q0[0, i])).max() > 1e-9 for _, Q in KQ.values())]
sai_t, sai_q = (0.0008 * CO_, 0.0004) if NHE else (0.0001 * CO_, 0.00005)
kh = 0
for a, (f0, M, mo) in DS.items():
    T, Q = KQ[a]
    t = np.arange(len(M)) / fps
    ks = []
    for i in dong_t:
        k = gon_khoa(t, T[:, i], sai_t)
        ks.append((nut[XU[i]], 'translation', t[k], T[k, i]))
    for i in dong_q:
        k = gon_khoa(t, Q[:, i], sai_q, True)
        ks.append((nut[XU[i]], 'rotation', t[k], Q[k, i]))
    for n, p_ in NHAN.items():
        if p_:
            k = gon_khoa(t, mo[p_][:, None], 0.0005)
            ks.append((nut[n], 'weights', t[k], mo[p_][k]))
    kh += sum(len(q[2]) for q in ks)
    ti = M[-1, 0, :3, 3] - M[0, 0, :3, 3]                  # quãng tiến của gốc trong một chu kỳ, hệ Y lên
    g.hanh_dong(a, ks, extras=dict(tien=[round(float(q), 5) for q in C[:3, :3] @ ti]))
doi = {n: d[3:] for n, d, _ in CO['ngam']}                 # 'NeoX' đặt đúng đầu xương X
g.j['extras'] = dict(ten=CFG['ten'], cao_m=CAO, truoc='+Z', don_vi='m', co_cau=dict(
    theo=CO['theo'], ngam=doi, giua=[[n, a[3:], b[3:], L] for n, a, b, L in CO['giua']], gioi_han=CO['gioi_han'], chuoi=CO['chuoi'], ngon=CO.get('ngon') or {}, xyz=[n for n in CO['xyz'] if n in giu],
    huong={k + s: v + s for k, v in (CO.get('huong') or {}).items() for s in ('.R', '.L')}, cam=CAM, vai=VAI, mo={k: v for k, v in NHAN.items() if v},
    **(dict(ne=dict(xuong=NE['nhom'], cha=NE['cha'], tay=list(NE['tay']), don=NE['don'])) if NE else {})))
for m in g.j['materials']:                                 # khoá vật liệu và số mòn, bẩn cho bộ xem dựng lại đúng chất liệu
    k = next((k for k, v in CFG['vat_lieu'].items() if v[0] == m['name']), None)
    m['extras'] = dict(key=k, **({'mon': vl.MON[k]} if k in vl.MON else {}))
g.ghi(OUT)
tam.unlink()
j = g.j
dinh = sum(g.j['accessors'][p['attributes']['POSITION']]['count'] for m in j['meshes'] for p in m['primitives'])
tam_ = sum(g.j['accessors'][p['indices']]['count'] // 3 for m in j['meshes'] for p in m['primitives'])
noi(f"xuất {OUT.name} {os.path.getsize(OUT) / 1e6:.1f} MB: {len(j['meshes'])} lưới, {sum(len(m['primitives']) for m in j['meshes'])} phần, {dinh} đỉnh, {tam_} tam giác, {len(XU)} xương, {len(j['materials'])} vật liệu, {len(j['images'])} ảnh, {len(j['animations'])} hành động, {kh} khoá, mặt hai phía {[m.name for m in bpy.data.materials if m.get('key') and not m.use_backface_culling]}")
