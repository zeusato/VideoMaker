"""Mô phỏng lại vải cho hành động bất kỳ trong tệp giao, kể cả hành động tự tạo: vải rơi theo trọng lực, vướng vào chân và vật cầm, theo đà của thân.
blender -b <tệp>.blend --python-exit-code 1 -P src/vai_lai.py -- act="Tên hành động" [lap=0|1] [gio=1.2] [huong=20] [ghi=tệp.blend]
  lap     1: hành động lặp, vải khung cuối nối liền khung đầu; 0: chạy một lượt, vải rủ yên trước khung đầu; bỏ trống thì tự xét (dáng khung cuối trùng khung đầu là lặp)
  gio     cỡ gió m/s, 0 là lặng; huong: hướng gió thổi tới, độ quanh trục đứng (0 là thổi từ trước ra sau)
  ghi     tệp để lưu; bỏ trống thì lưu vào tệp đang mở
Trong giao diện Blender: chọn bộ xương cùng hành động cần làm, mở vai_lai.py có sẵn trong Text Editor, sửa dòng MAC nếu cần rồi bấm Run Script (không tự lưu). Cần cài Node."""
import bpy, sys, math, time
from pathlib import Path
import numpy as np
MAC = dict(lap='', gio='1.2', huong='20')


def tim_src():
    for p in (Path(__file__).resolve().parent if '__file__' in globals() else None, Path(bpy.data.filepath).parent / 'src'):
        if p and (p / 'vai_bay.py').exists():
            return p
    raise FileNotFoundError('không thấy src/vai_bay.py cạnh tệp blend')


def vai_lai(rig, act, lap=None, gio=1.2, huong=20.0):
    """Ghi khoá cho mọi xương vải của act trên cả khoảng khung của nó; các kênh khác giữ nguyên."""
    sys.path.insert(0, str(tim_src()))
    import vai_bay
    from tu_the import khoa_du
    sc = bpy.context.scene
    V = vai_bay.VaiRig(bpy, rig)
    P, root, giu = rig.pose.bones, rig.pose.bones['Root'], sc.frame_current
    rig.animation_data_create()
    rig.animation_data.action = act
    fc = getattr(act, 'fcurves', None)
    a, b = (int(round(x)) for x in act.frame_range)
    F = list(range(a, b + 1))
    if len(F) < 3:
        raise ValueError(f'hành động {act.name} quá ngắn')
    if 'vai_tu' in root:                                    # vải theo khoá, không tự né đùi
        for c in [c for c in fc if c.data_path == 'pose.bones["Root"]["vai_tu"]']:
            fc.remove(c)
        c = fc.new('pose.bones["Root"]["vai_tu"]')
        c.keyframe_points.insert(a, 0.0)
    KM = {n: [] for n in V.ten}
    for f in F:
        sc.frame_set(f)
        for n in V.ten:
            KM[n].append(np.array(P[n].matrix))
    KM = {n: np.array(v) for n, v in KM.items()}
    if lap is None:                                         # cùng dáng ở hai đầu, chỉ khác quãng tiến của gốc
        q = V.tam[0].cha
        lap = all(np.abs((v[-1] - v[0]) - (KM[q][-1] - KM[q][0]) * np.array([[0, 0, 0, 1]] * 4)).max() < 0.03 for v in KM.values())
    N, fps = len(F) - 1, sc.render.fps / sc.render.fps_base
    w, g = 2 * np.pi * np.arange(N) / N, math.radians(huong)
    k = max(1, round(N / fps / 4))                          # gió lên xuống khoảng bốn giây một lần
    m = 0.75 + 0.35 * np.sin(k * w) + 0.2 * np.sin(2 * k * w + 1.3)
    G = gio * np.stack([m * math.sin(g) + 0.3 * np.sin(k * w + 0.7), m * math.cos(g), 0.2 * np.sin(2 * k * w), 0 * w], 1)
    tien = KM[V.tam[0].cha][-1][:3, 3] - KM[V.tam[0].cha][0][:3, 3]
    X, so = V.mo_phong(KM, N, Path(bpy.app.tempdir), fps=fps, chu_ky=max(2, math.ceil(9 * fps / N) + 1), gio=G, tien=tien if lap else None, mot_lan=not lap)
    Q, sai = V.goc(X, KM)
    for n, q in Q.items():
        P[n].rotation_mode = 'QUATERNION'
        d = f'pose.bones["{n}"].rotation_quaternion'
        for i in range(4):
            c = fc.find(d, index=i)
            if c:
                fc.remove(c)
            c = fc.new(d, index=i, action_group=n)
            c.keyframe_points.add(len(F))
            c.keyframe_points.foreach_set('co', np.stack([np.array(F, 'f4'), q[:, i].astype('f4')], 1).ravel())
            c.keyframe_points.foreach_set('interpolation', [1] * len(F))
            c.update()
    act.use_fake_user = True
    khoa_du(rig, [a for a in bpy.data.actions if a is act or a.name[:2].isdigit()])      # đổi sang hành động này không sót dáng của hành động trước
    sc.frame_set(giu)
    return so, sai, lap


args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
opt = lambda k, d='': next((x.split('=', 1)[1] for x in args if x.startswith(k + '=')), MAC.get(k, d))
rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE' and 'vai' in o)
act = bpy.data.actions[opt('act')] if opt('act') else rig.animation_data and rig.animation_data.action
if not act:
    raise SystemExit('chưa chọn hành động')
t0 = time.time()
so, sai, lap = vai_lai(rig, act, None if opt('lap') == '' else opt('lap') == '1', float(opt('gio')), float(opt('huong')))
print(f"vải của {act.name}: {time.time() - t0:.0f}s, {'lặp' if lap else 'một lượt'}, {so}, đuôi xương lệch hạt { {k: round(v, 2) for k, v in sai.items()} } m", flush=True)
if bpy.app.background:
    d = opt('ghi')
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(d).resolve()) if d else bpy.data.filepath, compress=True, relative_remap=True)
