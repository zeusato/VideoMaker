"""Chụp từ tệp giao: blender -b <tệp>.blend -t 8 -P anh.py -- ra=anh/01.png may="Toàn thân" act="01 Tên:1" [s=64] [k=0.5] [prop=tên:1] [mat=x,y,z dich=x,y,z tc=50 kho=1500,1500] [an=Sàn] [ev=0.1]"""
import bpy, sys, time
from pathlib import Path
from mathutils import Vector as V
sys.path.insert(0, str(Path(__file__).resolve().parent))
import phong
from cau_hinh import rig_
args = sys.argv[sys.argv.index('--') + 1:]
opt = lambda k, d='': next((a.split('=', 1)[1] for a in args if a.startswith(k + '=')), d)
R = Path(__file__).resolve().parent.parent
sc = bpy.context.scene
rig = rig_(bpy)
a, f = opt('act', next(q.name for q in sorted(bpy.data.actions, key=lambda q: q.name) if q.name[:2].isdigit()) + ':1').rsplit(':', 1)
rig.animation_data.action = bpy.data.actions[a]
sc.frame_set(int(f))
for it in opt('prop').split(','):
    if it:
        k, v = it.split(':')
        fc = rig.animation_data.action.fcurves.find(f'pose.bones["Root"]["{k}"]')
        if fc:
            fc.mute = True
        rig.pose.bones['Root'][k] = float(v)
        rig.update_tag()
if opt('mat'):
    c = bpy.data.objects['Máy toàn thân'].copy()
    c.data = c.data.copy()
    sc.collection.objects.link(c)
    c.location = V(map(float, opt('mat').split(',')))
    c.rotation_euler = (V(map(float, opt('dich').split(','))) - c.location).to_track_quat('-Z', 'Y').to_euler()
    c.data.lens = float(opt('tc', '50'))
    c['đích'] = [float(q) for q in opt('dich').split(',')]
    w, h = map(int, opt('kho', '1500,1500').split(','))
else:
    c = bpy.data.objects['Máy ' + opt('may', 'Toàn thân').lower()]
    w, h = c['khổ']
for n in opt('an').split(','):
    if n:
        bpy.data.objects[n].hide_render = True
sc.camera = c
k = float(opt('k', '1'))
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = int(w * k), int(h * k), 100
sc.cycles.samples = int(opt('s', '96'))
sc.view_settings.exposure = float(opt('ev', str(sc.view_settings.exposure)))
sc.render.filepath = str(R / opt('ra', 'review/anh.png'))
sc.render.image_settings.file_format = 'JPEG' if opt('ra').endswith('.jpg') else 'PNG'
sc.render.image_settings.quality = 92
bpy.context.view_layer.update()
phong.quang(sc)
t = time.time()
bpy.ops.render.render(write_still=True)
print(opt('ra'), f'{time.time() - t:.0f}s', flush=True)
