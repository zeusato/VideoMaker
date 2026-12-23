"""Ảnh soát nhanh. blender -b --factory-startup -P xem.py -- with=chan,than [wb|cy] [s=32] [out=ten] viec...
Việc: F | S | B                                  toàn thân trực giao, trùng khung ảnh ba góc
      crop:F,x0,y0,x1,y1,k,ten                   cắt trực giao theo px ảnh ba góc, phóng k lần
      cam:ten,ex,ey,ez,tx,ty,tz,lens,w,h         phối cảnh, toạ độ mét; thêm theo=tên xương thì toạ độ tính từ gốc xương ấy
Thêm: file=tệp.blend mở bản đã ráp; hide=tên,... ẩn cụm có tên chứa chuỗi; only=tên,... chỉ hiện cụm ấy
      dang=Thigh.R:40/0/-5;Shin.R:60  góc x/y/z từng khớp (độ); 'Thigh:..' không đuôi thì đặt cả hai bên, bên trái tự đổi dấu y, z
      prop=tên:1,tên:0                thuộc tính trên xương Root; act=tên:khung  xem một khung của hành động"""
import bpy, sys, time, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import phong
from cau_hinh import CO_
from math import radians
from mathutils import Vector as V
from pathlib import Path
SRC = Path(__file__).resolve().parent
ROOT = SRC.parent
OUT = ROOT / 'review'
OUT.mkdir(exist_ok=True)
CFG = json.loads((ROOT / 'thong-so.json').read_text(encoding='utf8'))
M = CFG['met_moi_px']
CV = CFG['khung_nhin']
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
opt = lambda k, d='': next((a.split('=', 1)[1] for a in args if a.startswith(k + '=')), d)
if opt('file'):
    bpy.ops.wm.open_mainfile(filepath=str(ROOT / opt('file')))
else:
    bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
for n in opt('with').split(','):
    if n:
        with bpy.data.libraries.load(str(ROOT / 'work' / f'{n}.blend'), link=False) as (a, b):
            b.objects = list(a.objects)
        for o in b.objects:
            sc.collection.objects.link(o)
for o in sc.objects:
    if o.type == 'MESH':
        if any(k and k in o.name for k in opt('hide').split(',')) or (opt('only') and not any(k in o.name for k in opt('only').split(','))):
            o.hide_render = True
if opt('key'):                                            # key=Mo:1 đặt dạng thứ hai cho mọi cụm có shape key ấy
    kn, kv = opt('key').split(':')
    for o in sc.objects:
        if o.type == 'MESH' and o.data.shape_keys and kn in o.data.shape_keys.key_blocks:
            o.data.shape_keys.key_blocks[kn].value = float(kv)
rig = next((o for o in sc.objects if o.type == 'ARMATURE'), None)
if rig:
    from mathutils import Quaternion as Q
    P_ = rig.pose.bones

    def dat(n, x=0.0, y=0.0, z=0.0):
        p = P_[n]
        if p.rotation_mode == 'QUATERNION':                # xoắn trước, dạng sau, gập cuối
            p.rotation_quaternion = Q((1, 0, 0), radians(x)) @ Q((0, 0, 1), radians(z)) @ Q((0, 1, 0), radians(y))
        else:
            p.rotation_euler = [radians(a) for a in (x, y, z)]
    if opt('act'):
        an, af = opt('act').rsplit(':', 1)
        rig.animation_data_create().action = bpy.data.actions[an]
        sc.frame_set(int(float(af)))
    for it in opt('dang').split(';'):
        if it.strip():
            n, g = it.strip().split(':')
            g = [float(a) for a in g.split('/')] + [0.0, 0.0]
            if n in P_:
                dat(n, *g[:3])
            else:
                dat(n + '.R', *g[:3])
                dat(n + '.L', g[0], -g[1], -g[2])
    if opt('nam'):                                       # nam=cam:R | nam=doi.Index:R  góc ngón tìm bằng nam.py
        kn, ben = opt('nam').split(':')
        q = json.loads((ROOT / 'work' / 'nam.json').read_text(encoding='utf8'))
        q = q['doi'][kn[4:]] if kn.startswith('doi.') else q[kn]
        if 'cai' in q:
            q = {'Thumb': q['cai'], kn[4:]: q['ngon']}
        for n, g in q.items():
            for i, a in enumerate(g):
                a = a if isinstance(a, list) else [a, 0, 0]
                dat(f'{n}{i + 1}.{ben}', a[0], a[1] * (1 if ben == 'R' else -1), a[2] * (1 if ben == 'R' else -1))
    for it in opt('prop').split(','):
        if it:
            k, v = it.split(':')
            P_['Root'][k] = float(v)
    rig.update_tag()
    bpy.context.view_layer.update()
CY = 'cy' in args
sc.render.film_transparent = True
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGBA'
if CY:
    sc.render.engine = 'CYCLES'
    c = sc.cycles
    c.device, c.samples, c.use_adaptive_sampling, c.adaptive_threshold = 'CPU', int(opt('s', '24')), True, 0.03
    c.use_denoising, c.denoiser = True, 'OPENIMAGEDENOISE'
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces = 5, 2, 3
    sc.view_settings.view_transform = opt('mau', 'Khronos PBR Neutral')
    if opt('mau', 'Khronos PBR Neutral') == 'AgX':
        sc.view_settings.look = opt('look', 'AgX - Medium High Contrast')
    sc.view_settings.exposure = float(opt('ev', '0.1'))
    c = bpy.data.collections.new('đèn')
    sc.collection.children.link(c)
    phong.troi(sc), phong.den(sc, c)
else:
    sc.render.engine = 'BLENDER_WORKBENCH'
    sh = sc.display.shading
    sh.light, sh.color_type = 'STUDIO', 'MATERIAL'
    sh.show_cavity, sh.cavity_type = True, 'BOTH'
    sh.cavity_ridge_factor, sh.cavity_valley_factor, sh.curvature_ridge_factor, sh.curvature_valley_factor = 1.0, 1.6, 1.2, 1.4
    sh.show_shadows, sh.shadow_intensity = True, 0.45
    sh.show_specular_highlight = False
    sc.display.light_direction = (-0.45, 0.55, 0.70)
    sc.display.render_aa = '8'
    sc.view_settings.view_transform = 'Standard'
    for m in bpy.data.materials:
        c = m.diffuse_color
        m.diffuse_color = [min(1, (x * 1.25) ** 0.72) for x in c[:3]] + [1]
        m.metallic, m.roughness = 0, 0.8
cd = bpy.data.cameras.new('cam')
cd.clip_end = 2000
cam = bpy.data.objects.new('cam', cd)
sc.collection.objects.link(cam)
sc.camera = cam
DIR = {'F': ((90, 0, 0), lambda x, y: V(((x - CV['F']) * M, -300 * CO_, (CV['san'] - y) * M))),
       'S': ((90, 0, 90), lambda x, y: V((300 * CO_, (x - CV['S']) * M, (CV['san'] - y) * M))),
       'N': ((90, 0, -90), lambda x, y: V((-300 * CO_, (x - CV['S']) * M, (CV['san'] - y) * M))),
       'B': ((90, 0, 180), lambda x, y: V(((CV['B'] - x) * M, 300 * CO_, (CV['san'] - y) * M)))}
FULL = {k: tuple(v) for k, v in CFG['khung_anh'].items()}
PRE = opt('out') + '-' if opt('out') else ''


def shot(name, w_, h_):
    t = time.time()
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = int(w_), int(h_), 100
    sc.render.filepath = str(OUT / f'{PRE}{name}.png')
    bpy.ops.render.render(write_still=True)
    print(f'{name} {time.time() - t:.1f}s', flush=True)


def ortho(name, v, x0, y0, x1, y1, k):
    rot, f = DIR[v]
    cd.type, cd.ortho_scale = 'ORTHO', max(x1 - x0, y1 - y0) * M
    cam.location = f((x0 + x1) / 2, (y0 + y1) / 2)
    cam.rotation_euler = [radians(a) for a in rot]
    shot(name, (x1 - x0) * k, (y1 - y0) * k)


n = 0
for a in args:
    if a in FULL:
        ortho(a, a, *FULL[a], float(opt('k', '1')))
    elif a.startswith('crop:'):
        q = a[5:].split(',')
        ortho(q[6] if len(q) > 6 else f'crop{n}', q[0], *map(float, q[1:6]))
        n += 1
    elif a.startswith('cam:'):
        q = a[4:].split(',')
        f = list(map(float, q[1:]))
        cd.type, cd.lens = 'PERSP', f[6]
        goc = rig.matrix_world @ P_[opt('theo')].head if opt('theo') else V((0, 0, 0))
        cam.location = V(f[:3]) + goc
        cam.rotation_euler = (V(f[3:6]) - V(f[:3])).to_track_quat('-Z', 'Y').to_euler()
        shot(q[0], f[7], f[8])
