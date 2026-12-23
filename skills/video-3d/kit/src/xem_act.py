"""Xem nhanh hành động trong work/dien.blend bằng Workbench: blender -b work/dien.blend -P xem_act.py -- act="01 Tên" khung=1,20 goc=truoc,trai ra=review/act [cao=440 rong=80 theo=1]"""
import bpy, sys
from pathlib import Path
from mathutils import Vector as V
SRC = Path(__file__).resolve().parent
sys.path.insert(0, str(SRC))
args = sys.argv[sys.argv.index('--') + 1:]
opt = lambda k, d: next((a.split('=', 1)[1] for a in args if a.startswith(k + '=')), d)
from cau_hinh import rig_, CO_, hanh_dong
rig = rig_(bpy)
rig.animation_data.action = bpy.data.actions[opt('act', hanh_dong(bpy)[0].name)]
sc = bpy.context.scene
GOC = {'truoc': ((0, -1, .06), (-1, -4, 27)), 'cheo': ((-.62, -1, .10), (-1, -6, 27)), 'phai': ((-1, -.02, .05), (0, -10, 27)), 'trai': ((1, -.35, .08), (0, -10, 27)), 'sau': ((.35, 1, .10), (0, -4, 27)),
       'vai': ((-.45, -1, .05), (0, -8, 17)), 'vaisau': ((.55, 1, .05), (0, -3, 17)), 'vaitrai': ((1, -.55, .05), (0, -8, 17))}
r = sc.render
r.engine = 'BLENDER_WORKBENCH'
s = sc.display.shading
s.light, s.color_type, s.show_cavity, s.show_shadows, s.cavity_type = 'STUDIO', 'MATERIAL', True, False, 'BOTH'
sc.display.render_aa = '5'
sc.view_settings.view_transform = 'Standard'
MAU = {'I': (.80, .74, .66), 'G': (.62, .40, .16), 'D': (.12, .10, .09), 'P': (.22, .16, .12), 'A': (1, .55, .12), 'W': (.75, .76, .80), 'T': (.60, .42, .22), 'R': (.55, .03, .04), 'L': (.08, .05, .05), 'Q': (.62, .03, .04), 'C': (.42, .02, .03)}
for m in bpy.data.materials:
    m.diffuse_color = (*MAU.get(m.get('key', 'D')[:1], (.2, .17, .15)), 1)
sc.world = sc.world or bpy.data.worlds.new('w')
s.background_type, s.background_color = 'VIEWPORT', (.30, .32, .38)
cam = bpy.data.cameras.new('xt')
co = bpy.data.objects.new('xt', cam)
sc.collection.objects.link(co)
sc.camera = co
cam.type, cam.clip_end = 'ORTHO', 900
h = int(opt('cao', '440'))
r.resolution_x, r.resolution_y, r.resolution_percentage = int(h * float(opt('ti', '1'))), h, 100
r.image_settings.file_format = 'PNG'
for f in opt('khung', '1').split(','):
    sc.frame_set(int(f))
    ti = rig.pose.bones['Root'].matrix.translation if opt('theo', '1') == '1' else V()
    for g in opt('goc', 'truoc').split(','):
        v, t = GOC[g]
        cam.ortho_scale = float(opt('rong', str(80 * CO_))) * (.52 if g.startswith('vai') else 1)
        t = V(t) * CO_ + ti
        co.location = t + V(v).normalized() * 300 * CO_
        co.rotation_euler = (t - co.location).to_track_quat('-Z', 'Y').to_euler()
        r.filepath = str(SRC.parent / f"{opt('ra', 'review/the')}-{rig.animation_data.action.name[:2]}_{int(f):03d}-{g}.png")
        bpy.ops.render.render(write_still=True)
