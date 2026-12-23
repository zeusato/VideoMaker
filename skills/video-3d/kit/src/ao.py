"""Nướng bóng che (AO) cho các cụm trong work/*.blend, lưu work/ao.npz: blender -b --factory-startup -P ao.py -- [s=16] [xa=mét] [nhom=than+tay,dao]
Mỗi nhóm trong "ao" của thong-so.json nướng riêng, để cụm rời (vũ khí, vòng, vải) không in bóng cố định lên thân. rap.py nạp lại theo tên cụm và số góc mặt."""
import bpy, sys, time
import numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from cau_hinh import CFG, WORK, CO_, opt
NHOM = [n.split('+') for n in opt('nhom', ','.join(CFG['ao'])).split(',')]
OUT = WORK / opt('out', 'ao.npz')
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device, sc.cycles.samples = 'CPU', int(opt('s', '16'))
sc.world = bpy.data.worlds.new('w')
sc.world.light_settings.distance = float(opt('xa', '0')) or 1.6 * CO_
res = {}
for grp in NHOM:
    t = time.time()
    obs = []
    for m in grp:
        with bpy.data.libraries.load(str(WORK / f'{m}.blend'), link=False) as (a, b):
            b.objects = list(a.objects)
        obs += [o for o in b.objects if o.type == 'MESH']
    for i, o in enumerate(obs):
        sc.collection.objects.link(o)
        at = o.data.attributes.new('oid', 'INT', 'CORNER')
        at.data.foreach_set('value', np.full(len(o.data.loops), i, 'i'))
        o.select_set(True)
    names, nl = [o.name for o in obs], [len(o.data.loops) for o in obs]
    ed = []                                                # cạnh theo từng cụm để làm mượt sau
    for o in obs:
        e = np.empty(len(o.data.edges) * 2, 'i')
        o.data.edges.foreach_get('vertices', e)
        v = np.empty(len(o.data.loops), 'i')
        o.data.loops.foreach_get('vertex_index', v)
        ed.append((e.reshape(-1, 2), v, len(o.data.vertices)))
    bpy.context.view_layer.objects.active = obs[0]
    if len(obs) > 1:
        bpy.ops.object.join()
    J = bpy.context.view_layer.objects.active
    J.data.color_attributes.active_color = J.data.color_attributes['AO']
    bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
    c = np.empty(len(J.data.loops) * 4, 'f4')
    J.data.color_attributes['AO'].data.foreach_get('color', c)
    g_ = c.reshape(-1, 4)[:, 0]
    oid = np.empty(len(J.data.loops), 'i')
    J.data.attributes['oid'].data.foreach_get('value', oid)
    for i, n in enumerate(names):
        g = g_[oid == i].copy()
        assert len(g) == nl[i], n
        e, vi, nv = ed[i]                                  # xoá đốm tối lẻ dưới đầu ốc rồi làm mượt răng cưa
        av = np.bincount(vi, g, nv) / np.maximum(np.bincount(vi, minlength=nv), 1)
        dg = np.maximum(np.bincount(e.ravel(), minlength=nv), 1)
        for it in range(4):
            lo = np.full(nv, 9.0)
            np.minimum.at(lo, e[:, 0], av[e[:, 1]])
            np.minimum.at(lo, e[:, 1], av[e[:, 0]])
            mn = (np.bincount(e[:, 0], av[e[:, 1]], nv) + np.bincount(e[:, 1], av[e[:, 0]], nv)) / dg
            up = np.where(av < lo, mn - av, 0) if it < 2 else (mn - av) * 0.5
            av, g = av + up, g + up[vi]
        res[n] = np.clip(g, 0, 1).astype('f2')
    bpy.data.objects.remove(J)
    print('+'.join(grp), len(names), 'cụm', sum(nl), 'góc', f'{time.time() - t:.1f}s', flush=True)
if opt('nhom', '') and OUT.exists():                       # nướng riêng vài nhóm: giữ AO cũ của các cụm khác
    cu = np.load(OUT)
    res = {**{k: cu[k] for k in cu.files}, **res}
np.savez_compressed(OUT, **res)
print('đã lưu', OUT.name, len(res))
