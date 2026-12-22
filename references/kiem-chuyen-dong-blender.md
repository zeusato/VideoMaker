# Kiểm chuyển động trên rig Blender

Dùng cho đoạn liên tục, không cắt máy hay thay rig giữa chừng. Xem [cách chọn mốc giải phẫu](giai-phau-va-chuyen-dong.md). Hai công cụ cục bộ dùng NumPy có sẵn trong Blender. Không cần mạng, không cài add-on và không thay đổi file nguồn.

Với nhân vật cơ khí có giáp và đạo cụ, xem [bài thử Lạc Phong](../examples/lac-phong/README.md). Báo riêng kết quả đo trên nguồn, trên rig đích và sau khi bake. Hai trạng thái tĩnh không cho biết đường khớp đi qua giữa chúng.

## Lấy mẫu đúng

1. Mở bản làm việc riêng. Nếu nhập BVH, bật cập nhật fps theo tệp trong cảnh trống để đo ở tốc độ gốc. Ví dụ Python trong Blender 4.5 với BVH trục Y hướng lên, quay về −Z, đã xác định hệ số kích thước `scale` và đường dẫn tuyệt đối `path`.

```python
bpy.ops.import_anim.bvh(filepath=path, axis_forward='-Z', axis_up='Y',
    global_scale=scale, update_scene_fps=True, rotate_mode='QUATERNION')
rig = bpy.context.object
print(rig.name, list(rig.pose.bones.keys()), rig.animation_data.action.frame_range)
```

2. Tua vài khung đầu và cuối. Tách tư thế chuẩn dùng để căn rig khỏi cảnh diễn. Đối chiếu tốc độ, tỉ lệ và sai lệch sàn trước khi so. Kiểm đầu xương, đuôi xương, vật phụ và trục trên mô hình. Tên `Foot` hay `ToeBase` không đảm bảo điểm nằm dưới đế.
3. Khi chưa biết khoảng chống, xuất `--tracks` để vẽ độ cao và tốc độ ngang của gót, đệm trước và đầu ngón. Những đoạn thấp và chậm là ứng viên. Đối chiếu hình rồi đánh dấu thủ công cả đoạn đáng lẽ giữ điểm bám, kể cả lúc bị trượt. Nếu chỉ chọn khung có vận tốc gần 0 để kiểm thì sẽ bỏ lọt chính lỗi cần tìm.
4. Lưu cấu hình ở thư mục cảnh. Ví dụ này dùng tên rig `Subject` và điểm gốc ngón trong một bản thử CMU. Đổi tên, mốc khung và dung sai theo cảnh thật. Mốc tính từ khung Blender, gồm cả hai đầu.

```json
{
  "rig": "Subject",
  "frames": [62, 133],
  "points": {
    "hip": {"bone": "LeftUpLeg"},
    "knee": {"bone": "LeftLeg"},
    "ankle": {"bone": "LeftFoot"},
    "toe": {"bone": "LeftToeBase"}
  },
  "contacts": [{"point":"toe", "frames":[72,124], "max_drift_m":0.001}],
  "lengths": [{"points":["hip","knee"], "max_error_m":0.0001},
              {"points":["knee","ankle"], "max_error_m":0.0001}],
  "bends": [{"points":["hip","knee","ankle"], "max_step_deg":15}]
}
```

```powershell
$skill = "$HOME/.codex/skills/video-ai"
$blender = 'C:/Program Files/Blender Foundation/Blender 4.5/blender.exe'
& $blender -b shot.blend --python-exit-code 1 -P "$skill/scripts/motion_check.py" -- motion.json report.json --tracks
```

Thay `$skill` bằng đường dẫn thật của skill khi chạy ngoài Codex. Chạy từ thư mục cảnh. `--tracks` lưu thêm quỹ đạo theo mét, chỉ bật khi cần và giữ nội bộ nếu nguồn hạn chế. Thêm `--strict` để trả mã lỗi nếu vượt ngưỡng. Cần ít nhất một giới hạn khi bật chế độ này. Đọc `checked_limits`, `violations` và tên điểm trong kết quả. Danh sách lỗi trống khi chỉ đo không có nghĩa là phim đạt.

## Đọc và mở rộng cấu hình

- `frames` mặc định theo timeline, lấy mẫu từng khung nguyên sau khi Blender tính constraint. Mặc định một đơn vị bằng `scene.unit_settings.scale_length` mét. Ghi `metres_per_unit` khi đã hiệu chuẩn khác. `points` dùng đầu xương mặc định, `tail: true` để đo đuôi. `offset` là ba thành phần theo trục cục bộ xương hoặc vật, đơn vị Blender trước biến đổi. Có thể chỉ định `{"object":"Sole.L"}` cho Empty gắn dưới đế sau khi căn hình học. Khi biến dạng da mạnh, kiểm thêm các đỉnh mesh đã qua modifier.
- `contacts` đo trong thế giới, hoặc đặt `"support":"DeckFrame"` để đo trong hệ một vật cứng có trục Z vuông góc mặt tựa, gốc đi theo nền. Dùng Empty không scale, không shear. Cho tay nắm chạy cùng tay cầm, đặt hệ này trên đạo cụ và dùng `max_3d_m`. Đổi vật tựa thì chia khoảng. Không đo khoảng tuột có chủ ý như trượt băng bằng ràng buộc ghim.
- `max_drift_m` giới hạn độ lệch XY xa nhất so với điểm đầu khoảng. `path_xy_m` cộng đường đi để nhận ra rung qua lại. `height_m` là cao độ tham chiếu theo trục Z của hệ đang đo. Dùng `max_gap_m` cho khoảng nổi và `max_sink_m` cho phần lún. Muốn kiểm xuyên suốt cả pha vung, thêm một khoảng cả cảnh chỉ đặt `height_m` và `max_sink_m` bên cạnh khoảng chống. Điểm bám đầu khoảng có thể đã ở sai vị trí.
- `lengths` so với khoảng cách đầu đoạn hoặc `length_m` đã biết. Chọn cặp mốc cố định cùng một đoạn xương. `bends` báo góc hình học giữa hai đoạn, duỗi thẳng bằng 0°, không phân biệt chiều gập hay xoắn. `max_step_deg` tính theo mỗi khung, cần xét lại khi đổi fps. `peak_velocity_change_m_s` là độ đổi vectơ vận tốc giữa hai khoảng lấy mẫu. Một đỉnh gần va chạm có thể hợp lý. Để bắt gối đổi hướng, xem cả mặt phẳng gập và đường đi của gối quanh lúc duỗi.
- Tự chọn dung sai theo tỉ lệ, độ mềm, độ phóng và mục đích. Một cách ước lượng cho chuyển động ngang song song mặt ảnh là lấy độ rộng thật ở chiều sâu chủ thể chia số pixel ngang, nhân số pixel lệch chấp nhận được. Với máy chuyển động hoặc bước theo chiều sâu, kiểm trực tiếp hình chiếu. Không sao chép các ngưỡng ví dụ cho mọi loài hay cỡ cảnh.

## Kiểm trọng số theo vùng da

Chọn một dải đỉnh nhỏ trên lưới gốc, tránh ranh giới nơi cơ cần trượt. Trên rig dùng nhóm đỉnh, đo tổng ảnh hưởng của nhóm xương nghi ngờ ở từng đỉnh sau khi chuẩn hóa. Chạy trên bản đã làm mượt và giới hạn số xương mỗi đỉnh. Dùng trung vị để thấy lỗi trên cả vùng và đỉnh lớn nhất để tìm chỗ bị kéo nhọn.

```python
from statistics import median

def region_weights(mesh, rig, indices, suspects):
    deform = {b.name for b in rig.data.bones if b.use_deform}
    groups = {g.index: g.name for g in mesh.vertex_groups if g.name in deform}
    check = set(suspects)
    missing = check - set(groups.values())
    ids = sorted(set(indices))
    if not ids or not check or missing:
        raise ValueError(f"Check region and bone groups: {sorted(missing)}")
    samples = []
    for i in ids:
        if not 0 <= i < len(mesh.data.vertices):
            raise IndexError(i)
        weights = mesh.data.vertices[i].groups
        total = sum(g.weight for g in weights if g.group in groups)
        if total <= 0:
            raise ValueError(f"No deform weights on vertex {i}")
        w = sum(g.weight for g in weights if groups.get(g.group) in check)
        samples.append((w / total, i))
    peak, vertex = max(samples)
    return dict(count=len(ids), median=median(w for w, i in samples),
                peak=peak, vertex=vertex)
```

Trong Object Mode, dùng `indices = [v.index for v in mesh.data.vertices if v.select]` sau khi chọn vùng trong Edit Mode. Gọi `region_weights(mesh, rig, indices, suspects)` với đối tượng lưới, đối tượng Armature và danh sách tên xương biến dạng cần kiểm. Khi đổi lưới, chọn lại cùng vùng giải phẫu. Nếu có nhiều modifier, mặt nạ, shape key hay điều khiển cơ, kiểm thêm bề mặt cuối vì hàm chỉ đọc trọng số gốc.

Trong *Mây trắng*, kiểm các xương chân trước trên dải da giữa xương ức. Trung vị trước sửa là 93,6%, sau sửa là 0,97%. Cả hai bản đều qua phép kiểm chân trụ. Số đo này giải thích vì sao phải kiểm riêng từng vùng. Đừng lấy mức 1% làm chuẩn cho loài khác, cho vùng vai hay cho mọi rig.

## Sửa trượt bằng hai đoạn cứng

[Hàm hỗ trợ](../scripts/motion_ik.py) trả về điểm trong cùng một hệ 3D, không ghi khóa Blender. Thêm thư mục `scripts` vào `sys.path`. Ví dụ cho một chân đặt trên mặt cố định, đã biết tư thế và hướng bàn chân.

```python
from motion_ik import pin_delta, two_bone
# Các vectơ ở cùng khung thời gian, cùng đơn vị và cùng hệ tọa độ.
delta = pin_delta(toe, toe_anchor, weight, normal=(0, 0, 1))
goal = ankle + delta
new_knee, new_ankle, residual = two_bone(
    hip, goal, knee_pole, (thigh_length, shin_length), previous=prev_knee)
```

1. Chọn mốc tì theo pha. Dùng trọng số biến thiên êm khi chạm và nhả, giữ 1 ở giữa pha đã xác nhận. `normal` chỉ loại độ trượt tiếp tuyến khỏi quỹ đạo, vẫn cho phép nhấc theo pháp tuyến. Bỏ `normal` để ghim cả ba chiều. Khi điểm bám chuyển động, biến đổi neo theo vật mỗi khung trước khi giải.
2. `knee_pole` và `previous` là vị trí, không phải hướng. Đặt pole ổn định ngoài đường hông–cổ chân. Nếu gần thẳng trục, hàm có thể dùng điểm gối liền trước. Khi render nhảy khung, tính trước chuỗi theo thời gian và bake. Không dựa vào thứ tự khung mà renderer gọi. Trường hợp gập đến trùng gốc hoặc không đủ hướng gập cần chủ động đặt tư thế.
3. Đo chuẩn vectơ `residual`. Nếu còn dư vì quá xa hoặc quá gần, chỉnh quỹ đạo chậu, độ dài bước hoặc mốc nhả. Xét cả hai chân cùng chống trước khi dời chậu. Không kéo dài xương để che lỗi. Với cánh tay, thử bước thêm hoặc cho đai vai hỗ trợ. Không dùng lời giải hai đoạn để thay cho toàn bộ chân thú có nhiều khớp.
4. Chuyển các điểm đã giải sang mục tiêu IK hoặc hướng xương trong hệ cha, giữ độ xoắn và góc bàn chân có chủ đích. Bake rồi đo lại trên rig đích. Xem cả hai khung lân cận khi nối pha. Kiểm cổ chân, ngón, gối và da sau biến dạng.

## Ca thử đã đo trên Blender 4.5.10

- Nhập hai clip người `07_01`, `09_01` từ [CMU BVH](https://github.com/una-dinosauria/cmu-mocap/tree/09a07f54f3bbb58797325f009282d0b2048a2871/data) và 800 khung đầu mỗi tệp `dog_quad_walk_001`, `dog_quad_run_001` từ [Lifelike Agility](https://github.com/Tencent-RoboticsX/lifelike-agility-and-play/tree/cc9eaa9e79b35f1dd03983f28b669365098e30a5/data/raw_mocap_data). Cả bốn gần 120 Hz. Hệ số thử lần lượt 0,056444 cho người và 0,01 cho chó, một đơn vị cảnh bằng một mét. Đây là tỉ lệ của bài thử.
- Cả hai bản người có tư thế dang tay đầu tệp. Ở `07_01`, cổ tay trái đổi khoảng 0,61 m từ khung 1 sang 2, các khung sau đổi tối đa khoảng 0,025 m mỗi bước. Tách tư thế căn xương trước khi ghép. Với chó, hai điểm chân trước mang tên `b__LeftFinger` và `b_RightFinger`, chân sau là `b_LeftToe` và `b_RightToe`. Tên trái và phải không đối xứng. Kiểm cả đoạn đứng trước khi tính nhịp.
- Thử ghim ngang mốc `LeftToeBase` khung 72–124 của `07_01` để kiểm công cụ. Độ lệch XY ban đầu 17,66 mm. Dời riêng cổ chân sẽ vượt tầm khoảng 6,87 mm trong khoảng ghim. Thử hạ điểm hông tối đa 12 mm với chuyển tiếp êm, dùng hai chiều dài cố định và giải lại gối. Đo lại các mốc bằng Empty trong Blender cho độ lệch XY dưới 0,1 mm. Điểm vẫn thay đổi theo Z. Đây là phép thử ràng buộc một chân, không chứng minh bản ghi sai, không phải công thức hạ chậu chung hay kiểm tra cân bằng toàn thân.
