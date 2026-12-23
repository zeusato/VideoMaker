"""Ráp rig từ các cụm đã dựng: nạp work/<cụm>.blend theo danh sách "cum" của thong-so.json, dựng bộ xương từ bảng xuong.py, gắn cụm cứng vào xương, cho tấm che chạy
theo khớp, pít-tông tự ngắm chốt, IK tay chân, lưới xương vải, vật cầm tay.
blender -b --factory-startup --python-exit-code 1 -P rap.py -- [out=rap] [van=0]
Mọi thứ riêng của mẫu khai trong xuong.py, xem README mục "Khai bộ xương"; không sửa tệp này cho từng mẫu."""
import sys, time, re, json
from pathlib import Path
SRC = Path(__file__).resolve().parent
sys.path.insert(0, str(SRC))
from cau_hinh import CFG, TEP, WORK, CO_, opt
G = {'__file__': str(SRC / 'kit.py'), '__name__': 'kit'}
for mod in ('kit', 'chung', 'bang_xuong', 'xuong'):
    f = SRC / (mod + '.py')
    if f.exists():
        exec(compile(f.read_text(encoding='utf8'), str(f), 'exec'), G)
G['guong_xuong']()
XG, M_PX, NGON = G['XG'], G['M_PX'], G['NGON']
import bpy
import numpy as np
from math import radians, pi
from mathutils import Vector as V, Matrix
t0 = time.time()
sc = bpy.context.scene
# ------------------------------------------------------------ khai báo riêng của mẫu, đều có thể bỏ trống
KHAI = G.get
THEO = KHAI('THEO', {})                                     # tấm che theo khớp: {tấm: (xương dẫn, tỉ lệ[, tỉ lệ trục Z, trượt dọc Z mỗi radian])}
HUONG = {a: b for a, b in KHAI('HUONG', {'VaiNgam': 'UpperArm'}).items() if a + '.R' in XG}      # xương chỉ hướng: ngắm theo xương kia, bỏ phần xoắn
CAM = KHAI('CAM', {})                                       # vật cầm tay: {xương vật: (xương chỗ nắm, thuộc tính, mô tả)}
MO = KHAI('MO', {})                                         # {tiền tố tên lưới: thuộc tính} lái shape key 'Mo'
NE = KHAI('NE', None)                                       # đồ lơ lửng sau lưng tự lùi khi tay, đòn vai đưa ra sau
VAI = KHAI('VAI', {})                                       # vải: khoi (xương va chạm), truoc_sau, nang, ru, cfg
NAM = KHAI('NAM', dict(dk='DK_Nam', ti=(0.92, 1.0, 0.72)) if NGON else None)
IK = [q for q in KHAI('IK', [
    dict(ten='chan', chuoi=('Thigh', 'Shin', 'Foot'), dk='DK_Chan', cuc='DK_Goi', gap=25.0, mo_ta='Chân: 0 xoay từng khớp, 1 kéo bàn chân bằng DK_Chan'),
    dict(ten='tay', chuoi=('UpperArm', 'Forearm', 'Hand'), dk='DK_Tay', cuc='DK_Khuyu', xoan='ForearmRoll', mo_ta='Tay: 0 xoay từng khớp, 1 kéo bàn tay bằng DK_Tay')]) if all(n + '.R' in XG for n in q['chuoi'])]
for q in IK:
    if q.get('xoan') and q['xoan'] + '.R' not in XG:
        q['xoan'] = None

# ------------------------------------------------------------ nạp cụm
for m in CFG['cum']:
    with bpy.data.libraries.load(str(WORK / f'{m}.blend'), link=False) as (src, dst):
        dst.collections = [c for c in src.collections if c[:2].isdigit()]
    for c in dst.collections:
        same = bpy.data.collections.get(re.sub(r'\.\d{3}$', '', c.name))
        if same and same is not c and same.name in sc.collection.children:
            for o in list(c.objects):
                same.objects.link(o)
            bpy.data.collections.remove(c)
        else:
            sc.collection.children.link(c)
root = lambda n: re.sub(r'\.\d{3}$', '', n)
keep = {}
for d in sorted(bpy.data.materials, key=lambda d: d.name):
    r = root(d.name)
    if r in keep:
        d.user_remap(keep[r])
    else:
        keep[r] = d
        d.name = r
for d in list(bpy.data.materials):
    if d.users == 0:
        bpy.data.materials.remove(d)
for c in sorted(sc.collection.children, key=lambda c: c.name):
    sc.collection.children.unlink(c)
    sc.collection.children.link(c)
obs = {o.name: o for o in sc.objects if o.type == 'MESH'}
bad = [n for n in obs if re.search(r'\.\d{3}$', n)]
if bad:
    raise ValueError(f'trùng tên cụm {bad}')
bpy.context.view_layer.update()
de_ = [o for n, o in obs.items() if n.startswith(KHAI('SAN', ('Foot', 'Toe.')))] or list(obs.values())
san = min((o.matrix_world @ V(c)).z for o in de_ for c in o.bound_box)
LIFT = V((0, 0, -san))
px = lambda p: V(p) * M_PX + LIFT
print('cụm', len(obs), 'vật liệu', len(bpy.data.materials), 'nâng', round(san, 4), f'{time.time() - t0:.1f}s', flush=True)

for _n in KHAI('CHAM_DAT', ()):                             # vật đứng trên sàn: hạ cả cụm lẫn xương của nó cho chạm đúng mặt đất
    _o = obs[_n]
    _h = (min((_o.matrix_world @ v.co).z for v in _o.data.vertices) + LIFT.z) / M_PX
    _o.location.z -= _h * M_PX
    for k in ('dau', 'duoi'):
        XG[_n][k] = XG[_n][k] - V((0, 0, _h))
bpy.context.view_layer.update()

# ------------------------------------------------------------ thêm xương cơ cấu: pít-tông và chuỗi mềm
CC = {n: json.loads(o['co_cau']) for n, o in obs.items() if 'co_cau' in o}
NGAM, GIUA, CHUOI, CAP, LUOI = [], [], {}, {}, {}


def them(ten, cha, dau, duoi, x, nhom, phu=False, gh=None, doi=False, ban_le=False):
    y = (duoi - dau).normalized()
    XG[ten] = dict(cha=cha, dau=V(dau), duoi=V(duoi), x=(x - y * x.dot(y)).normalized(), gh=gh, nhom=nhom, phu=phu, doi=doi, ban_le=ban_le)


for n, e in CC.items():
    if 'ngam' in e:
        g = e['ngam']
        a, b = V(g['tu']), V(g['toi'])
        d = (b - a).normalized()
        ax = XG[g['cha']]['x']
        if abs(ax.dot(d)) > 0.8:
            ax = V((0, 1, 0))
        them(n, g['cha'], a, a + d * 12, ax, 'Cơ cấu')
        them('Neo' + n, g['cha'], a, a + d * 6, ax, 'Cơ cấu', phu=True)
        NGAM.append((n, 'Neo' + g['dich'], g['cha'], g['tu'], g['toi']))
for n, e in CC.items():
    if 'giua' in e:                                        # ống giữa của pít-tông ba đoạn: con của thân, trượt nửa hành trình
        g = e['giua']
        a, b = V(g['tu']), V(g['toi'])
        d = (b - a).normalized()
        them(n, g['cha'], a, a + d * 12, XG[g['cha']]['x'], 'Cơ cấu')
        GIUA.append((n, g['dau'], g['cuoi'], g['dai']))


def luoi(q, dt):
    """Lưới xương của một tấm vải: xương gốc tự né đùi khi tạo dáng tay, dưới nó mỗi cột hạt được chọn là một chuỗi. Dữ liệu tấm: xem vai_bay.Tam."""
    H, co, hang = np.array(q['hat']), q.get('co'), q['hang']
    R, C = H.shape[:2]
    toi, goc = V(q['toi']), f"{q['ten']}0{dt}"
    p0, p1 = V(H[0].mean(0)), V(H[min(3, R - 1)].mean(0))
    y0 = (p1 - p0).normalized()
    them(goc, q['cha'], p0, p0 + y0 * 14, y0.cross(toi), 'Cơ cấu', phu=True)
    if q.get('treo'):
        them(f"{q['ten']}Treo{dt}", q['treo'], p0, p0 + y0 * 8, y0.cross(toi), 'Cơ cấu', phu=True)
    for c, ds in q['xuong'].items():
        c, cha = int(c), goc
        for k, n in enumerate(ds):
            a, b = hang[k], hang[k + 1]
            while co and not co[b][c]:
                b -= 1
            y = V(H[b, c] - H[a, c]).normalized()
            x = y.cross(toi) if abs(y.dot(toi)) < 0.95 else V(H[a, C - 1] - H[a, 0])
            them(n, cha, V(H[a, c]), V(H[b, c]), x, 'Vải và cánh')
            cha = n


def chuoi(ten, cha, pts, n, toi, duoi_ten=''):
    """n xương nối tiếp dọc đường pts; trả về [(tên, t tâm)] để chia trọng số."""
    P = [V(p) for p in pts]
    L = [0.0]
    for a, b in zip(P, P[1:]):
        L.append(L[-1] + (b - a).length)

    def tai(s):
        for i in range(1, len(P)):
            if s <= L[i] + 1e-9:
                return P[i - 1].lerp(P[i], (s - L[i - 1]) / max(1e-9, L[i] - L[i - 1]))
        return P[-1]
    q = [tai(L[-1] * i / n) for i in range(n + 1)]
    y0 = (q[1] - q[0]).normalized()
    x = y0.cross(V(toi))
    c0 = cha
    out = []
    for i in range(n):
        y = (q[i + 1] - q[i]).normalized()
        x = y.cross(V(toi)) if abs(y.dot(V(toi))) < 0.95 else x
        nm = f'{ten}{i + 1}{duoi_ten}'
        them(nm, c0, q[i], q[i + 1], x, 'Vải và cánh')
        out.append(nm)
        c0 = nm
    return out, P, L


for n, e in CC.items():
    dt = n[-2:] if n[-2:] in ('.R', '.L') else ''
    if 'nhieu' in e:
        CHUOI[n] = []
        for q in e['nhieu']:
            CHUOI[n].append(None if q is None else (*chuoi(q['ten'], q['cha'], q['pts'], q['n'], q['toi'], dt), q['cha']))
    elif 'luoi' in e:
        luoi(e['luoi'], dt)
        LUOI[n] = e['luoi']
    elif 'chuoi' in e:
        q = e['chuoi']
        if 'tron' in q:
            CAP[n] = q
        else:
            r = chuoi(q['ten'], q['cha'], q['pts'], q['n'], q['toi'], dt)
            CHUOI[n] = [(*r, q['cha'])]
# xương điều khiển IK. Hướng cực là phía ngược chiều gập của đoạn dưới; chuỗi giải gập sẵn vài chục độ, vì chi gần duỗi thẳng làm bộ giải kẹt ở điểm kỳ dị
dv = 'Điều khiển'
for q in IK:
    tren, duoi, cuoi = q['chuoi']
    for s in 'RL':
        T, D, C = XG[f'{tren}.{s}'], XG[f'{duoi}.{s}'], XG[f'{cuoi}.{s}']
        XG[f"{q['dk']}.{s}"] = dict(C, cha='Root', gh=None, nhom=dv, phu=True, doi=True, ban_le=False)
        yd = (D['duoi'] - D['dau']).normalized()
        xd = (D['x'] - yd * D['x'].dot(yd)).normalized()
        p = D['dau'] - xd.cross(yd) * (D['dau'] - T['dau']).length * 0.65
        XG[f"{q['cuc']}.{s}"] = dict(cha='Root', dau=p, duoi=p + V((0, 0, 14)), x=V((1, 0, 0)), gh=None, nhom=dv, phu=True, doi=True, ban_le=False)
        if q.get('gap'):
            XG[f'IK{tren}.{s}'] = dict(T, gh=None, nhom='Cơ cấu', phu=True, ban_le=False)
            XG[f'IK{duoi}.{s}'] = dict(D, cha=f'IK{tren}.{s}', duoi=D['dau'] + Matrix.Rotation(radians(q['gap']), 3, xd) @ (D['duoi'] - D['dau']), gh=None, nhom='Cơ cấu', phu=True, ban_le=False)
        if q.get('xoan'):
            r = XG[f"{q['xoan']}.{s}"]
            XG[f"Xoay{q['xoan']}.{s}"] = dict(r, cha=f"{q['dk']}.{s}", dau=r['duoi'], duoi=r['duoi'] + (r['duoi'] - r['dau']) * 0.2, gh=None, nhom='Cơ cấu', phu=True, ban_le=False)
if NAM and 'Middle1.R' in XG:                               # cần nắm tay: một xương khép cả bốn ngón
    for s in 'RL':
        m1, h = XG[f'Middle1.{s}'], XG[f'Hand.{s}']
        dh = h['duoi'] - h['dau']
        ho = m1['dau'] - h['x'].cross(dh.normalized()) * dh.length * 0.57
        XG[f"{NAM['dk']}.{s}"] = dict(m1, cha=f'Hand.{s}', dau=ho, duoi=ho + (m1['duoi'] - m1['dau']), gh=dict(x=(-15, 90)), nhom=dv, phu=True, doi=True, ban_le=True)

# ------------------------------------------------------------ dựng xương
thieu = sorted({o['bone'] for n, o in obs.items() if n not in CHUOI and n not in CAP and n not in LUOI} - set(XG))
if thieu:
    raise ValueError(f'cụm chưa có xương: {thieu}')
arm = bpy.data.armatures.new(TEP + '_Rig')
rig = bpy.data.objects.new(TEP + '_Rig', arm)
c0 = bpy.data.collections.new('00 Khung xương')
sc.collection.children.link(c0)
c0.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
todo = list(XG)
while todo:
    lui_ = []
    for n in todo:
        b = XG[n]
        if b['cha'] and b['cha'] not in arm.edit_bones:
            lui_.append(n)
            continue
        e = arm.edit_bones.new(n)
        e.head, e.tail = px(b['dau']), px(b['duoi'])
        y = (e.tail - e.head).normalized()
        x = (b['x'] - y * b['x'].dot(y)).normalized()
        e.align_roll(x.cross(y))
        e.parent = arm.edit_bones[b['cha']] if b['cha'] else None
        e.use_deform = not b['phu']
    if len(lui_) == len(todo):
        raise ValueError(f'xương mồ côi {lui_[:5]}')
    todo = lui_
bpy.ops.object.mode_set(mode='OBJECT')
arm.display_type = 'STICK'
rig.show_in_front = True
MAU = {'Điều khiển': 'THEME09', 'Thân': 'THEME03', 'Chân': 'THEME04', 'Tay': 'THEME01', 'Ngón': 'THEME06', 'Phụ kiện': 'THEME02', 'Vải và cánh': 'THEME11', 'Cơ cấu': 'THEME13'}
NH = [n for n in MAU if n != 'Cơ cấu'] + sorted({b['nhom'] for b in XG.values()} - set(MAU)) + ['Cơ cấu']
bc = {n: arm.collections.new(n) for n in NH}
P_ = rig.pose.bones
for n, b in XG.items():
    pb = P_[n]
    bc[b['nhom']].assign(arm.bones[n])
    pb.color.palette = MAU.get(b['nhom'], 'THEME07')
    pb.rotation_mode = 'XYZ' if b['ban_le'] else 'QUATERNION'
    pb.lock_scale = (True,) * 3
    if b['cha'] and not b['doi']:
        pb.lock_location = (True,) * 3
bc['Cơ cấu'].is_visible = False


def gh_xoay(pb, g):
    c = pb.constraints.new('LIMIT_ROTATION')
    c.name, c.owner_space, c.use_transform_limit = 'Giới hạn khớp', 'LOCAL', True
    c.euler_order = 'XYZ' if pb.rotation_mode == 'XYZ' else 'YZX'         # xoắn trước, dạng sau, gập cuối: không khoá trục trong tầm khớp
    khoa = []
    for i, k in enumerate('xyz'):
        r = g.get(k, (0, 0))
        khoa.append(k not in g)
        if r is not None:
            setattr(c, f'use_limit_{k}', True)
            setattr(c, f'min_{k}', radians(r[0]))
            setattr(c, f'max_{k}', radians(r[1]))
    if pb.rotation_mode == 'XYZ':
        pb.lock_rotation = khoa
    return c


prop = P_['Root']


def thuoc_tinh(ten, mac, mo_ta, lo=0.0, hi=1.0):
    prop[ten] = mac
    prop.id_properties_ui(ten).update(min=lo, max=hi, soft_min=lo, soft_max=hi, description=mo_ta, default=mac)


for ten_, *q_ in KHAI('THUOC_TINH', []):
    thuoc_tinh(ten_, *q_)
if LUOI:
    thuoc_tinh('vai_tu', 1.0, 'Vải khi tạo dáng tay: 1 tự né đùi, 0 chỉ theo khoá (các hành động đã mô phỏng dùng 0)')
for n, (cho, ten_, mo_ta) in CAM.items():
    thuoc_tinh(ten_, 0.0, mo_ta)
for q in IK:
    for s in 'RL':
        thuoc_tinh(f"ik_{q['ten']}_{s}", 0.0, q['mo_ta'])


def dan(fc, bieu, bien):
    """Trình điều khiển: bien = {tên: (kiểu, xương, kênh)}; biểu thức đơn giản nên chạy cả khi Blender chặn tự chạy mã."""
    d = fc.driver
    d.type, d.expression = 'SCRIPTED', bieu
    for k, (loai, xuong, kenh) in bien.items():
        v = d.variables.new()
        v.name = k
        if loai == 'prop':
            v.type = 'SINGLE_PROP'
            v.targets[0].id = rig
            v.targets[0].data_path = f'pose.bones["Root"]["{kenh}"]'
        else:
            v.type = 'TRANSFORMS'
            t = v.targets[0]
            t.id, t.bone_target, t.transform_type, t.transform_space, t.rotation_mode = rig, xuong, kenh, 'LOCAL_SPACE', 'SWING_TWIST_X'


def theo_prop(con, kenh):
    dan(con.driver_add('influence'), 'a', dict(a=('prop', None, kenh)))


def buoc_(n, loai, ten, dich, **kw):
    c = P_[n].constraints.new(loai)
    c.name, c.target, c.subtarget = ten, rig, dich
    for k, v in kw.items():
        setattr(c, k, v)
    return c


for h, n in HUONG.items():                                  # xương chỉ hướng: ngắm theo đuôi xương kia nên bỏ phần xoắn
    for s in 'RL':
        buoc_(f'{h}.{s}', 'DAMPED_TRACK', 'Ngắm khuỷu', f'{n}.{s}', head_tail=1.0, track_axis='TRACK_Y')
for n, (dan_, k, *rieng) in THEO.items():
    for s in (('.R', '.L') if n + '.R' in XG else ('',)):
        nguon = dan_ + (s if dan_ + s in XG else '')
        for ten_, k_, truc_ in ([('Theo khớp', k, 'xyz')] if not rieng else [('Theo khớp gập', k, 'x'), ('Theo khớp nghiêng', rieng[0], 'yz')]):
            c = buoc_(n + s, 'COPY_ROTATION', ten_, nguon, influence=k_, mix_mode='BEFORE', owner_space='LOCAL', target_space='LOCAL')      # vẫn cộng thêm được góc riêng của tấm
            if rieng:
                c.use_x, c.use_y, c.use_z = 'x' in truc_, 'y' in truc_, 'z' in truc_
                c.euler_order = 'YZX'
        if len(rieng) > 1:                                 # tấm trượt ra khi gập
            dan(P_[n + s].driver_add('location', 2), f'max(0, a) * {rieng[1]}', dict(a=('goc', nguon, 'ROT_X')))
for q in IK:
    tren, duoi, cuoi = q['chuoi']
    for s in 'RL':
        prop_ = f"ik_{q['ten']}_{s}"
        giai = f'IK{duoi}.{s}' if q.get('gap') else f'{duoi}.{s}'
        c = buoc_(giai, 'IK', 'Kéo', f"{q['dk']}.{s}", pole_target=rig, pole_subtarget=f"{q['cuc']}.{s}", chain_count=2, iterations=500, use_stretch=False)
        theo_prop(c, prop_)                                 # tắt hẳn khi không dùng, đỡ tốn giờ tính
        if q.get('gap'):
            for n in (tren, duoi):
                theo_prop(buoc_(f'{n}.{s}', 'COPY_ROTATION', 'Theo chuỗi IK', f'IK{n}.{s}'), prop_)
        if q.get('xoan'):                                   # đoạn dưới tự xoắn theo bàn
            buoc_(f"Xoay{q['xoan']}.{s}", 'DAMPED_TRACK', 'Ngắm khuỷu', f'{duoi}.{s}', head_tail=0.0, track_axis='TRACK_NEGATIVE_Y')
            theo_prop(buoc_(f"{q['xoan']}.{s}", 'COPY_ROTATION', 'Theo điều khiển', f"Xoay{q['xoan']}.{s}"), prop_)
        theo_prop(buoc_(f'{cuoi}.{s}', 'COPY_ROTATION', 'Theo điều khiển', f"{q['dk']}.{s}"), prop_)
        p, g, d = P_[giai], XG[f'{duoi}.{s}']['gh']['x'], q.get('gap') or 0.0
        p.lock_ik_y = p.lock_ik_z = True
        p.use_ik_limit_x, p.ik_min_x, p.ik_max_x = True, radians(max(0.0, g[0]) - d), radians(g[1] - d)
if NAM and NAM['dk'] + '.R' in XG:                          # xoay cần nắm quanh X thì bốn ngón cùng gập, cộng với góc riêng từng đốt
    for ngon, ds in NGON.items():
        if ngon != 'Thumb':
            for n, k in zip(ds, NAM['ti']):
                for s in 'RL':
                    buoc_(f'{n[:-2]}.{s}', 'COPY_ROTATION', 'Nắm', f"{NAM['dk']}.{s}", influence=k, mix_mode='BEFORE', owner_space='LOCAL', target_space='LOCAL', use_y=False, use_z=False)
# giới hạn đặt sau cùng nên kẹp cả tổng góc
for n, b in XG.items():
    if b['gh'] and n in P_:
        gh_xoay(P_[n], b['gh'])
# pít-tông: thân và ty ngắm vào chốt của nhau
for n, dich, *_ in NGAM:
    c = P_[n].constraints.new('DAMPED_TRACK')
    c.name, c.target, c.subtarget, c.track_axis = 'Ngắm chốt', rig, dich, 'TRACK_Y'
    P_[n].lock_rotation = (True,) * 3
    P_[n].lock_rotation_w = True
for n, a, b, L0 in GIUA:
    d = P_[n].driver_add('location', 1).driver
    d.type, d.expression = 'SCRIPTED', f'(d - {L0 * M_PX:.6f}) * 0.5'
    v = d.variables.new()
    v.name, v.type = 'd', 'LOC_DIFF'
    for t, x in zip(v.targets, ('Neo' + a, 'Neo' + b)):
        t.id, t.bone_target, t.transform_space = rig, x, 'WORLD_SPACE'
# lụa khi tạo dáng tay: xương gốc của tà tránh đùi (VAI['ru'] = {tà: +1 tránh đùi đưa lên, -1 tránh đùi đưa ra sau}), quãng dưới gối rủ lại phương đứng; dải có 'treo' giữ phương rủ.
# Hành động đã mô phỏng khoá vai_tu = 0 nên các dẫn động này đứng yên.
RU = {}
for n, dau_ in VAI.get('ru', {}).items():
    P_[f'{n}0'].rotation_mode = 'XYZ'
    dan(P_[f'{n}0'].driver_add('rotation_euler', 0), f"{'max(a, b, 0)' if dau_ > 0 else 'max(-a, -b, 0)'} * 0.96 * v", dict(a=('goc', 'Thigh.R', 'ROT_X'), b=('goc', 'Thigh.L', 'ROT_X'), v=('prop', None, 'vai_tu')))
    RU[n] = {}
    for ds in LUOI[n]['xuong'].values():
        for x, k in zip(ds[4:7], (0.32, 0.32, 0.28)):
            buoc_(x, 'COPY_ROTATION', 'Rủ lại', f'{n}0', influence=k, mix_mode='BEFORE', owner_space='LOCAL', target_space='LOCAL', use_y=False, use_z=False, invert_x=True)
            RU[n][x] = k
for n, q in LUOI.items():
    if q.get('treo'):
        b = n[-2:] if n[-2:] in ('.R', '.L') else ''
        c = buoc_(f"{q['ten']}0{b}", 'COPY_ROTATION', 'Giữ phương rủ', f"{q['ten']}Treo{b}")
        dan(c.driver_add('influence'), 'a * 0.85', dict(a=('prop', None, 'vai_tu')))
if NE:                                                      # NE = dict(xuong='NeTay', nhom='PhuKien', cha='Chest', tay=(ngưỡng rad, m mỗi rad), don=m mỗi rad của đòn vai)
    e = NE['xuong']
    ne = arm.bones[e].matrix_local.to_3x3().inverted() @ V((0, 1, 0))      # hướng ra sau trong hệ riêng của xương
    truc_ne = max(range(3), key=lambda i: abs(ne[i]))
    dan(P_[e].driver_add('location', truc_ne), f"(max(0, -a - {NE['tay'][0]}, -b - {NE['tay'][0]}) * {NE['tay'][1]} + max(0, -c, d) * {NE['don']}) * {1 if ne[truc_ne] > 0 else -1}",
        dict(a=('goc', 'UpperArm.R', 'ROT_X'), b=('goc', 'UpperArm.L', 'ROT_X'), c=('goc', 'Clavicle.R', 'ROT_Z'), d=('goc', 'Clavicle.L', 'ROT_Z')))
    for v in rig.animation_data.drivers[-1].driver.variables:
        if v.type == 'TRANSFORMS' and v.targets[0].transform_type == 'ROT_Z':
            v.targets[0].rotation_mode = 'SWING_TWIST_Z'
for n, (cho, ten_, _) in CAM.items():
    theo_prop(buoc_(n, 'COPY_TRANSFORMS', 'Trong tay', cho), ten_)
bpy.context.view_layer.update()

# ------------------------------------------------------------ gắn cụm vào xương
AO = np.load(WORK / 'ao.npz') if (WORK / 'ao.npz').exists() else {}
thieu_ao = []


def t_gan(co, P, L):
    """Tham số 0..1 của điểm gần nhất trên đường gấp khúc P (px)."""
    P = np.array([tuple(p) for p in P])
    best, bt = np.full(len(co), 1e18), np.zeros(len(co))
    for i in range(len(P) - 1):
        a, d = P[i], P[i + 1] - P[i]
        q = np.clip(((co - a) @ d) / max(1e-9, d @ d), 0, 1)
        r = ((co - a - q[:, None] * d) ** 2).sum(1)
        m = r < best
        best[m], bt[m] = r[m], (L[i] + q[m] * (L[i + 1] - L[i]))
    return bt / L[-1]


def trong_so(o, idx, t, moc):
    """moc = [(xương, t)] tăng dần; trọng số nội suy mượt giữa hai mốc kề."""
    vt = np.array([m[1] for m in moc])
    k = np.clip(np.searchsorted(vt, t) - 1, 0, len(moc) - 2)
    f = np.clip((t - vt[k]) / np.maximum(1e-9, vt[k + 1] - vt[k]), 0, 1)
    f = f * f * (3 - 2 * f)
    W = np.zeros((len(t), len(moc)))
    W[np.arange(len(t)), k] += 1 - f
    W[np.arange(len(t)), k + 1] += f
    for j, (b, _) in enumerate(moc):
        g = o.vertex_groups.get(b) or o.vertex_groups.new(name=b)
        q = np.round(W[:, j] * 100).astype(int)
        for w in np.unique(q):
            if w:
                g.add(idx[q == w].tolist(), w / 100, 'ADD')


def tham_so_luoi(co, H, n=6):
    """(hàng, cột) thực của từng điểm: điểm gần nhất trên mặt lưới hạt H, dò trên lưới mịn n lần rồi chỉnh một bước theo tiếp tuyến."""
    from mathutils.kdtree import KDTree
    R, C = H.shape[:2]
    r, c = np.linspace(0, R - 1, (R - 1) * n + 1), np.linspace(0, C - 1, (C - 1) * n + 1)

    def mat(r, c):
        i, j = np.minimum(r.astype(int), R - 2), np.minimum(c.astype(int), C - 2)
        u, v = (r - i)[:, None], (c - j)[:, None]
        a, b, d, e = H[i, j], H[i, j + 1], H[i + 1, j], H[i + 1, j + 1]
        return (a * (1 - v) + b * v) * (1 - u) + (d * (1 - v) + e * v) * u, (d - a) * (1 - v) + (e - b) * v, (b - a) * (1 - u) + (e - d) * u
    gr, gc = (x.ravel() for x in np.meshgrid(r, c, indexing='ij'))
    S = mat(gr, gc)[0]
    cay = KDTree(len(S))
    for i, p in enumerate(S):
        cay.insert(p, i)
    cay.balance()
    k = np.array([cay.find(p)[1] for p in co])
    ro, co_ = gr[k], gc[k]
    p, tr, tc = mat(ro, co_)
    d = co - p
    a, b, e = (tr * tr).sum(1), (tr * tc).sum(1), (tc * tc).sum(1)
    x, y = (d * tr).sum(1), (d * tc).sum(1)
    det = np.maximum(a * e - b * b, 1e-9)
    ro = np.clip(ro + np.clip((x * e - y * b) / det, -0.6 / n, 0.6 / n), 0, R - 1)
    return ro, np.clip(co_ + np.clip((y * a - x * b) / det, -0.6 / n, 0.6 / n), 0, C - 1)


def trong_so_luoi(o, co, q, dt):
    """Đỉnh vải theo lưới xương: nội suy thẳng giữa hai chuỗi kề và hai xương kề trong chuỗi, tối đa bốn xương mỗi đỉnh."""
    H, hang = np.array(q['hat']), np.array(q['hang'])
    cot = sorted(q['xuong'], key=int)
    ds = [q['xuong'][c] for c in cot]
    cot = np.array([int(c) for c in cot])
    ro, s = tham_so_luoi(co, H)
    g = np.interp(s, cot, np.arange(len(cot))) if len(cot) > 1 else np.zeros(len(co))
    k = (ro - hang[0]) / (hang[1] - hang[0]) - 0.5
    k0, c0 = np.maximum(np.floor(k), -1).astype(int), np.minimum(g.astype(int), max(0, len(cot) - 2))
    u, v = np.clip(k - k0, 0, 1), np.clip(g - c0, 0, 1)
    ten = [f"{q['ten']}0{dt}"] + [n for d in ds for n in d]
    vt = {n: i for i, n in enumerate(ten)}
    dau, dai = np.array([vt[d[0]] for d in ds]), np.array([len(d) for d in ds])
    W = np.zeros((len(co), len(ten)))
    r = np.arange(len(co))
    for dc, wc in ((0, 1 - v), (1, v)):
        c = np.minimum(c0 + dc, len(cot) - 1)
        wc = wc * (np.clip((dai[c] + 0.2 - k) / 0.7, 0, 1) + 1e-4)     # cột đã hết xương thì nhường cho cột kề: chóp nhọn không bị xương ở xa kéo giãn
        for dk, wk in ((0, 1 - u), (1, u)):
            x = k0 + dk
            np.add.at(W, (r, np.where(x < 0, 0, dau[c] + np.minimum(x, dai[c] - 1))), wc * wk)
    W = np.round(W / W.sum(1, keepdims=True) * 250).astype(int)
    for j, n in enumerate(ten):
        g = o.vertex_groups.new(name=n)
        for w in np.unique(W[:, j]):
            if w:
                g.add(r[W[:, j] == w].tolist(), w / 250, 'REPLACE')


for n, o in obs.items():
    me = o.data
    if len(AO) and n in AO.files and len(AO[n]) == len(me.loops):
        k = np.clip((AO[n].astype('f4') - 0.04) / 0.62, 0, 1)
        k = 0.30 + 0.70 * k ** 0.85
        mon = np.empty(len(me.loops) * 4, 'f4')
        me.color_attributes['Mon'].data.foreach_get('color', mon)
        tone = 0.90 + 0.13 * mon.reshape(-1, 4)[:, 1]      # mỗi tấm giáp một sắc hơi khác
        # bụi đất bám dày dần về phía bàn chân, mỗi tấm một mức (thong-so.json: bui = {cao: mét, bo: [tiền tố cụm không bám]})
        vi, co_ = np.empty(len(me.loops), 'i'), np.empty(len(me.vertices) * 3, 'f4')
        me.loops.foreach_get('vertex_index', vi), me.vertices.foreach_get('co', co_)
        z_ = co_.reshape(-1, 3)[vi, 2] + o.matrix_world.translation.z
        qb = CFG.get('bui') or {}
        bui = np.clip((qb['cao'] - z_) / qb['cao'], 0, 1) ** 1.5 * (0.55 + 0.45 * ((mon.reshape(-1, 4)[:, 1] * 7.3) % 1)) if qb and not n.startswith(tuple(qb.get('bo', ())) or ('\0',)) else np.zeros(len(k))
        c = np.stack([k ** 0.94 * tone * (1 - 0.16 * bui), k * tone * (1 - 0.25 * bui), k ** 1.03 * tone * (1 - 0.40 * bui), np.ones(len(k))], 1)
        me.color_attributes['AO'].data.foreach_set('color', np.clip(c, 0, 1).astype('f4').ravel())
    elif 'AO' in me.color_attributes and not me.shape_keys:
        thieu_ao.append(n)
    me.color_attributes.active_color = me.color_attributes['AO']
    me.color_attributes.render_color_index = me.color_attributes.find('AO')
    x = o.matrix_world.copy()
    x.translation += LIFT
    if n in CHUOI or n in CAP or n in LUOI:                             # lưới mềm: đưa gốc về gốc rig rồi dùng trọng số
        me.transform(x, shape_keys=True)
        o.matrix_world = Matrix()
        o.parent = rig
        co = np.empty(len(me.vertices) * 3, 'f4')
        me.vertices.foreach_get('co', co)
        co = (co.reshape(-1, 3) - np.array(LIFT)) / M_PX
        if n in CAP:
            q = CAP[n]
            P = [V(p) for p in q['pts']]
            L = [0.0]
            for a, b in zip(P, P[1:]):
                L.append(L[-1] + (b - a).length)
            trong_so(o, np.arange(len(co)), t_gan(co, P, L), [tuple(m) for m in q['tron']])
        elif n in LUOI:
            trong_so_luoi(o, co, LUOI[n], n[-2:] if n[-2:] in ('.R', '.L') else '')
        else:
            ds, i0 = CHUOI[n], 0
            dinh = CC[n].get('dinh') or [len(co)]
            for r, nv in zip(ds, dinh):
                idx = np.arange(i0, i0 + nv)
                i0 += nv
                if r is None:
                    (o.vertex_groups.get(n) or o.vertex_groups.new(name=n)).add(idx.tolist(), 1.0, 'ADD')
                    continue
                xs, P, L, cha = r
                k = len(xs)
                trong_so(o, idx, t_gan(co[idx], P, L), [(cha, 0.0)] + [(b, (i + 0.55) / k) for i, b in enumerate(xs)])
            if i0 != len(co):
                raise ValueError(f'{n}: số đỉnh lệch {i0} {len(co)}')
        for g in list(o.vertex_groups):
            arm.bones[g.name].use_deform = True
        md = o.modifiers.new('Xương', 'ARMATURE')
        md.object = rig
    else:
        b = arm.bones[o['bone']]
        o.parent, o.parent_type, o.parent_bone = rig, 'BONE', o['bone']
        o.matrix_parent_inverse = (b.matrix_local @ Matrix.Translation((0, b.length, 0))).inverted()
        o.matrix_basis = x
    mo_ = next((p for q, p in MO.items() if n.startswith(q)), None)
    if mo_ and me.shape_keys and 'Mo' in me.shape_keys.key_blocks:
        dan(me.shape_keys.key_blocks['Mo'].driver_add('value'), 'a', dict(a=('prop', None, mo_)))
if thieu_ao:
    print('chưa có AO:', thieu_ao[:8], len(thieu_ao))
bpy.context.view_layer.update()

# ------------------------------------------------------------ góc cực IK sao cho dáng gốc không đổi
def do_lech(ten):
    bpy.context.view_layer.update()
    return max((P_[n].matrix.translation - arm.bones[n].matrix_local.translation).length + (P_[n].matrix.to_3x3() @ V((0, 0, 1)) - arm.bones[n].matrix_local.to_3x3() @ V((0, 0, 1))).length for n in ten)


for q in IK:
    for s in 'RL':
        cot, xuong = f"ik_{q['ten']}_{s}", [f'{n}.{s}' for n in q['chuoi']]
        c = P_[('IK' if q.get('gap') else '') + f"{q['chuoi'][1]}.{s}"].constraints['Kéo']
        prop[cot] = 1.0
        rig.update_tag()
        r = {}
        for a in range(-180, 180, 15):
            c.pole_angle = radians(a)
            r[a] = do_lech(xuong)
        a = min(r, key=r.get)
        st = 7.5
        while st > 0.0005:
            for g in (a - st, a + st):
                c.pole_angle = radians(g)
                r[g] = do_lech(xuong)
            a = min((a - st, a, a + st), key=r.get)
            st /= 2
        c.pole_angle = radians(a)
        print(cot, 'góc cực', round(a, 2), 'lệch dáng gốc', round(do_lech(xuong) * 1000, 2), 'mm')
        prop[cot] = 0.0
rig.update_tag()
bpy.context.view_layer.update()

# ------------------------------------------------------------ hình điều khiển
wd = bpy.data.collections.new('99 Hình điều khiển')
sc.collection.children.link(wd)
wd.hide_render = wd.hide_viewport = True


def hinh(ten, vs, es):
    me = bpy.data.meshes.new('w_' + ten)
    me.from_pydata(vs, es, [])
    o = bpy.data.objects.new('w_' + ten, me)
    wd.objects.link(o)
    return o


n_ = 32
vong = [(np.cos(a), 0, np.sin(a)) for a in np.linspace(0, 2 * pi, n_, endpoint=False)]
HV_ = {
    'vong': hinh('vong', vong, [(i, (i + 1) % n_) for i in range(n_)]),
    'cau': hinh('cau', [(*p,) for p in vong] + [(p[0], p[2], 0) for p in vong] + [(0, p[0], p[2]) for p in vong], [(k * n_ + i, k * n_ + (i + 1) % n_) for k in range(3) for i in range(n_)]),
    'hop': hinh('hop', [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], [(0, 1), (0, 2), (0, 4), (1, 3), (1, 5), (2, 3), (2, 6), (3, 7), (4, 5), (4, 6), (5, 7), (6, 7)]),
    'goc': hinh('goc', [(0, 0, 0), (0, 0.0, 1)] + [(0, np.sin(a) * 1, np.cos(a) * 1) for a in np.linspace(0, 1.4, 9)], [(0, 1)] + [(i, i + 1) for i in range(2, 10)] + [(10, 0)]),
    'san': hinh('san', [(p[0], p[2], 0) for p in vong] + [(-0.18, -1.0, 0), (0, -1.28, 0), (0.18, -1.0, 0)], [(i, (i + 1) % n_) for i in range(n_)] + [(n_, n_ + 1), (n_ + 1, n_ + 2)]),
}


def ve(n, kieu, r, dy=0.0):
    pb = P_[n]
    pb.custom_shape, pb.use_custom_shape_bone_size = HV_[kieu], False
    pb.custom_shape_scale_xyz = r if isinstance(r, tuple) else (r,) * 3
    pb.custom_shape_translation = (0, dy, 0)


def co_xuong(n):
    """(bán kính, chiều dài) để vẽ vòng điều khiển: bán kính lấy từ các cụm gắn vào xương."""
    b, r = arm.bones[n], []
    A = np.array(b.matrix_local.inverted())
    for o in obs.values():
        if o.parent_type == 'BONE' and o.parent_bone == n:
            c = np.empty(len(o.data.vertices) * 3, 'f4')
            o.data.vertices.foreach_get('co', c)
            m = A @ np.array(o.matrix_world)
            q = c.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
            r.append(np.percentile(np.hypot(q[:, 0], q[:, 2]), 90))
    return (max(r) if r else b.length * 0.35), b.length


HINH = KHAI('HINH', {})                                     # {gốc tên xương: (kiểu, cỡ mét, dời dọc xương)} ghi đè cỡ tự tính; None là không vẽ
ve('Root', 'san', 9.0 * CO_)
for n, b in XG.items():
    g = n[:-2] if n[-2:] in ('.R', '.L') else n
    if g in HINH:
        if HINH[g]:
            ve(n, *HINH[g])
    elif b['nhom'] in ('Thân', 'Chân', 'Tay', 'Phụ kiện') and not b['phu'] and g not in THEO:
        r_, l = co_xuong(n)
        ve(n, 'vong', r_ * 1.05, l * 0.5)
for q in IK:
    for s in 'RL':
        l = arm.bones[f"{q['dk']}.{s}"].length
        ve(f"{q['dk']}.{s}", 'hop', (l * 0.5, l * 0.6, l * 0.25), l * 0.5)
        ve(f"{q['cuc']}.{s}", 'cau', 0.8 * CO_)
if NAM and NAM['dk'] + '.R' in XG:
    for s in 'RL':
        ve(f"{NAM['dk']}.{s}", 'goc', arm.bones[f'Hand.{s}'].length * 0.66)

# xương cơ cấu chạy theo ràng buộc và trình điều khiển: khoá cứng để không ai xoay nhầm
CO_CAU = {n for n, b in XG.items() if b['phu'] and b['nhom'] != 'Điều khiển'} | {n for n, *_ in NGAM} | {n for n, *_ in GIUA}
for n in CO_CAU:
    P_[n].lock_location = P_[n].lock_rotation = (True,) * 3
    P_[n].lock_rotation_w = True
# ------------------------------------------------------------ kiểm dáng gốc, ghi mô tả cơ cấu
sai = {n: (P_[n].matrix.translation - arm.bones[n].matrix_local.translation).length * 1000 for n in XG}
quay = {n: P_[n].matrix.to_quaternion().rotation_difference(arm.bones[n].matrix_local.to_quaternion()).angle * 57.29578 for n in XG}
quay = {n: min(a, abs(360 - a)) for n, a in quay.items()}
print('dáng gốc: lệch vị trí lớn nhất', max(sai, key=sai.get), round(max(sai.values()), 3), 'mm; lệch góc', max(quay, key=quay.get), round(max(quay.values()), 4), 'độ')
lo = [min((o.matrix_world @ V(c))[i] for o in obs.values() for c in o.bound_box) for i in range(3)]
hi = [max((o.matrix_world @ V(c))[i] for o in obs.values() for c in o.bound_box) for i in range(3)]
print('hộp bao', [round(a, 2) for a in lo], [round(a, 2) for a in hi], 'xương', len(arm.bones), 'cụm', len(obs))
hai = lambda n: [n + s for s in ('.R', '.L')] if n + '.R' in XG else [n]
CO = dict(theo=[[a, d + (a[-2:] if d + a[-2:] in XG else ''), *q] for n, (d, *q) in THEO.items() for a in hai(n)], ngam=[[n, dich, cha] for n, dich, cha, *_ in NGAM], giua=[[n, 'Neo' + a, 'Neo' + b, L * M_PX] for n, a, b, L in GIUA],
          gioi_han={n: b['gh'] for n, b in XG.items() if b['gh']}, nang=LIFT.z, chuoi={n: [r[0] for r in ds if r] for n, ds in CHUOI.items()} | {n: list(q['xuong'].values()) for n, q in LUOI.items()}, ru=RU,
          huong=HUONG, cam={n: list(q[:2]) for n, q in CAM.items()}, mo=MO, ne=NE, nam=NAM, ngon={g: NAM['ti'] for g in NGON if g != 'Thumb'} if NAM else {}, xyz=[n for n, b in XG.items() if b['ban_le']])
rig['co_cau'] = json.dumps(CO, ensure_ascii=False)
# vải: lưới hạt mô phỏng (mét, hệ rig), khối thân mà vải va phải, cặp tà không được đi xuyên nhau. vai_bay.py và vai.js đọc mục này
NANG = VAI.get('nang', 0.0)                                 # vải có đôi (.R, .L) được đẩy nhẹ ra ngoài (m/s²) để giữ thế xoè của bản vẽ


def tam_vai(n, q):
    b = n[-2:] if n[-2:] in ('.R', '.L') else ''
    r = dict(q, ten=n, goc=f"{q['ten']}0{b}", hat=[[[round(a, 5) for a in px(p)] for p in h] for h in q['hat']])
    if b and NANG:
        r['nang'] = [round(a, 4) for a in arm.bones[q['cha']].matrix_local.to_3x3().transposed() @ V((-NANG if b == '.R' else NANG, 0, 0))]
    return r


if LUOI:
    rig['vai'] = json.dumps(dict(tam=[tam_vai(n, q) for n, q in LUOI.items()], truoc_sau=VAI.get('truoc_sau', []), khoi={a: q for n, q in VAI.get('khoi', {}).items() for a in hai(n)}, cfg=VAI.get('cfg', {})), ensure_ascii=False)
(WORK / 'co-cau.json').write_text(json.dumps(CO, ensure_ascii=False, indent=1), encoding='utf8')
for a, b in dict(ten=CFG['ten'], don_vi='m', huong_truoc='-Y').items():
    rig[a] = b
bpy.context.preferences.filepaths.save_version = 0
bpy.data.orphans_purge(do_recursive=True)
if opt('van', '1') == '1':
    import vl
    vl.gan(G['CFG'], SRC.parent / 'textures')
bpy.ops.wm.save_as_mainfile(filepath=str(WORK / f"{opt('out', 'rap')}.blend"), compress=False, relative_remap=True)
print(f'xong {time.time() - t0:.1f}s', flush=True)
