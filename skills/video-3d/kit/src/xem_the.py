"""Xem nhanh thế mốc hoặc đường đã giải của hai_tay.py bằng Workbench: blender -b work/rap.blend -P xem_the.py -- the=G,T | khung=1,20,40 [goc=truoc,cheo,phai,trai,tren] [ra=review/the] [cao=520]"""
import bpy, sys, json, math
import numpy as np
from pathlib import Path
from mathutils import Matrix, Vector as V
SRC = Path(__file__).resolve().parent
sys.path.insert(0, str(SRC))
from hai_tay import *
W = SRC.parent / 'work'
rig = rig_(bpy)
PROP = vat(rig)[2]
sc = bpy.context.scene
ng = Nguoi(rig)
NAM = json.loads((W / 'nam.json').read_text(encoding='utf8'))['cam']
GOC = {'truoc': ((0, -1, .06), (-3, -4, 27)), 'cheo': ((-.62, -1, .10), (-3, -6, 27)), 'phai': ((-1, -.02, .05), (0, -10, 27)), 'trai': ((1, -.35, .08), (0, -10, 27)), 'tren': ((0, -.02, 1), (-3, -8, 30))}
GOC = {k: (v, tuple(a * U for a in t)) for k, (v, t) in GOC.items()}
r = sc.render
r.engine = 'BLENDER_WORKBENCH'
s = sc.display.shading
s.light, s.color_type, s.show_cavity, s.show_shadows, s.cavity_type = 'STUDIO', 'MATERIAL', True, False, 'BOTH'
sc.display.render_aa = '5'
sc.view_settings.view_transform = 'Standard'
MAU = {'I': (.80, .74, .66), 'G': (.62, .40, .16), 'D': (.12, .10, .09), 'P': (.22, .16, .12), 'A': (1, .55, .12), 'W': (.75, .76, .80), 'T': (.60, .42, .22), 'R': (.55, .03, .04), 'L': (.08, .05, .05)}
for m in bpy.data.materials:
    m.diffuse_color = (*MAU.get(m.get('key', 'D')[:1], (.2, .17, .15)), 1)
sc.world = sc.world or bpy.data.worlds.new('w')
s.background_type = 'VIEWPORT'
s.background_color = (.30, .32, .38)
cam = bpy.data.cameras.new('xt')
co = bpy.data.objects.new('xt', cam)
sc.collection.objects.link(co)
sc.camera = co
cam.type, cam.clip_end = 'ORTHO', 900
h = int(opt('cao', '520'))
r.resolution_x, r.resolution_y, r.resolution_percentage = int(h * float(opt('ti', '0.95'))), h, 100
cam.ortho_scale = float(opt('rong', '74')) * U
r.image_settings.file_format = 'PNG'


def ap():
    """Ghi tư thế đang có trong ng.d vào rig."""
    for b in rig.pose.bones:
        b.matrix_basis = ng.d.co_ban(b.name)
    p = rig.pose.bones['Root']
    for k in p.keys():
        if isinstance(p[k], (int, float)):
            p[k] = 0.0
    p[PROP] = 1.0
    rig.update_tag()
    bpy.context.view_layer.update()


def ngon():
    for k in 'RL':
        for n, g in NAM.items():
            for i, a in enumerate(g):
                a = a if isinstance(a, (list, tuple)) else (a, 0, 0)
                if f'{n}{i + 1}.{k}' in ng.d.nghi:
                    ng.d.ben(f'{n}{i + 1}', k, *a)


def chup(ten):
    for g in opt('goc', 'truoc,cheo,phai').split(','):
        v, t = GOC[g]
        t = V(t)
        co.location = t + V(v).normalized() * 300 * U
        co.rotation_euler = (t - co.location).to_track_quat('-Z', 'Y').to_euler()
        r.filepath = str(SRC.parent / f"{opt('ra', 'review/the')}-{ten}-{g}.png")
        bpy.ops.render.render(write_still=True)


if __name__ == '__main__' and opt('khung', ''):              # xem đường chém: khung=1,20,40...
    ds = json.loads((SRC / 'don.json').read_text(encoding='utf8'))['khung']
    for f in opt('khung', '').split(','):
        dat(ng, ds[int(f) - 1])
        ngon()
        ap()
        chup(f'k{int(f):03d}')
elif __name__ == '__main__':
    for m in opt('the', 'G').split(','):
        dat(ng, json.loads((W / f'don_{m}.json').read_text(encoding='utf8')))
        ngon()
        ap()
        chup(m)
