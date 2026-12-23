"""Lưu tệp Blender giao: blender -b work/dien.blend --python-exit-code 1 -P luu.py -> <tệp>.blend
Ảnh vân dùng đường dẫn tương đối //textures/, kèm phòng chụp, máy quay và tờ hướng dẫn trong tệp."""
import bpy, json, os, sys
from pathlib import Path
S = Path(__file__).resolve().parent
R = S.parent
sys.path.insert(0, str(S))
import phong
from cau_hinh import CFG, TEP, rig_, co, hanh_dong
sc = bpy.context.scene
rig = rig_(bpy)
CAU, ACT = co(rig), hanh_dong(bpy)
rig.animation_data.action = ACT[min(1, len(ACT) - 1)]
for a in bpy.data.actions:
    a.use_fake_user = True
sc.frame_start, sc.frame_end = (int(q) for q in rig.animation_data.action.frame_range)
sc.render.fps = 30
phong.dung(sc)
sc.frame_set(1)
P = rig.pose.bones
dong = [f"{CFG['ten']}: cách dùng nhanh", '', f'Hành động   chọn {rig.name}, mở Action Editor, đổi trong danh sách: ' + ', '.join(a.name for a in ACT) + '.',
        'Tư thế tay  bỏ hành động (dấu x), vào Pose Mode, xoay các vòng điều khiển. Khớp tự dừng ở giới hạn cơ khí.']
ik = [k for k in P['Root'].keys() if k.startswith('ik_')]
if ik:
    dong += ['Kéo bằng IK chọn xương Root, thẻ Item, phần Properties:', f"            {', '.join(ik)} = 1 rồi kéo hộp DK_Chan, DK_Tay; quả cầu DK_Goi, DK_Khuyu chỉnh hướng gối, khuỷu.",
             '            Hành động có sẵn khoá các ô này về 0, nên phải bỏ hành động trước khi bật.']
if CAU.get('nam') and CAU['nam']['dk'] + '.R' in P:
    dong.append(f"Nắm tay     xoay {CAU['nam']['dk']} quanh trục X, bốn ngón cùng gập.")
for n, (cho, k) in (CAU.get('cam') or {}).items():
    dong.append(f'Vật cầm     {k} = 1 vật nằm trong tay ({cho}); 0 vật đứng riêng, di chuyển bằng xương {n}.')
for k in sorted(set((CAU.get('mo') or {}).values())):
    dong.append(f'Đóng mở     {k} từ 0 tới 1.')
dong.append(f"Tự chạy theo khớp: {len(CAU['theo'])} tấm che, {len(CAU['ngam'])} thân và ty pít-tông, {len(CAU['giua'])} ống giữa. Đừng khoá tay các xương này.")
if 'vai' in rig:
    dong += ['Vải         Hành động có sẵn đã mô phỏng trọng lực, đà và va chạm.', '            Khi xoay khớp bằng tay, vai_tu = 1 cho tà tự tránh đùi.',
             '            Làm hành động mới xong: mở vai_lai.py trong Text Editor, bấm Run Script để mô phỏng lại vải (cần Node và thư mục src cạnh tệp này).']
dong.append('Ảnh         F12 chụp bằng Cycles; đổi góc ở bộ sưu tập 90 Phòng chụp, Ctrl+Numpad 0 trên máy quay muốn dùng.')
HD = '\n'.join(dong) + '\n'
t = bpy.data.texts.new('HƯỚNG DẪN')
t.write(HD)
if 'vai' in rig:
    t = bpy.data.texts.new('vai_lai.py')
    t.write((S / 'vai_lai.py').read_text(encoding='utf8'))
for o in bpy.context.view_layer.objects:
    o.select_set(False)
bpy.context.view_layer.objects.active = rig
bpy.context.preferences.filepaths.save_version = 0
dich = R / f'{TEP}.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(dich), compress=True, relative_remap=True)
bpy.ops.file.make_paths_relative()
bpy.ops.wm.save_mainfile(compress=True)
bpy.ops.wm.open_mainfile(filepath=str(dich))
ims = [i for i in bpy.data.images if i.source == 'FILE']
mat = [i.name for i in ims if not i.packed_file and not os.path.exists(bpy.path.abspath(i.filepath))]
tuyet = [i.name for i in ims if not i.packed_file and not i.filepath.startswith('//')]
tron = [m.name for m in bpy.data.materials if m.users and m.get('key') and not any(n.type == 'TEX_IMAGE' for n in m.node_tree.nodes)]
lib = [l.filepath for l in bpy.data.libraries]
print('LUU ảnh', len(ims), 'thiếu', mat, 'tuyệt đối', tuyet, 'vật liệu không vân', tron, 'thư viện ngoài', lib, 'hành động', [a.name for a in bpy.data.actions], round(dich.stat().st_size / 1e6, 1), 'MB', ims[0].filepath)
if mat or tuyet or tron or lib:
    raise SystemExit(1)
