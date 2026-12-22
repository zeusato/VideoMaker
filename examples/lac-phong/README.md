# Lạc Phong 06 · Bản song kiếm

Trong Video-Studio xem `films/Phim doc lap/Lac Phong/README.md` rồi mở `twin-idle/LP06-Twin.blend`. Nguồn và clip nằm trong dự án. Skill chỉ chứa hướng dẫn và công cụ. Dùng bản sao Action khi sửa. Rig `LP06 Neutral` có 60 xương và 75 cụm cứng. Z lên, nhìn theo −Y. Phải và trái tính theo cơ thể.

| Action trên bản chính | Cách dùng |
|---|---|
| 00 Neutral | Tư thế mặc định, khung 1. Nhìn thẳng, hai tay xuôi, hai kiếm bắt chéo lơ lửng sát lưng. |
| 07 Twin swords - Idle | Khung 1–360 ở 60 fps, khóa 361 trùng 1. Sword ứng với chuôi vai phải, Sword.L vai trái. Mỗi kiếm có nhịp riêng. |
| 09 Six blades - Orbit and return | Khung 1–720 ở 60 fps, khóa 721 trùng 1. Blade.1 tới Blade.3 mỗi bên .R và .L theo thứ tự trên xuống, cha Flight tương ứng. Có dải sáng đỏ, chưa có pha đánh trúng mục tiêu. |

## Mở lại và đo

Chạy tại gốc Video-Studio với Blender 4.5. Thay đường dẫn nếu khác máy. Lệnh chỉ đọc nguồn. Dùng tệp đóng gói trong dự án, không chạy khôi phục P02.

```powershell
$skill = "$HOME/.agents/skills/video-ai"
$b = 'C:/Program Files/Blender Foundation/Blender 4.5/blender.exe'
$q = 'films/Phim doc lap/Lac Phong/twin-idle'
foreach ($action in @('00 Neutral','07 Twin swords - Idle','09 Six blades - Orbit and return')) {
    $opts = @()
    if ($action.StartsWith('07')) { $opts = @('--loop','--hold','Spine','Grip.R',1,361) }
    if ($action.StartsWith('09')) { $opts = @('--loop') }
    & $b -b --factory-startup --disable-autoexec "$q/LP06-Twin.blend" --python-exit-code 1 -P "$skill/scripts/check_rigid.py" -- 'LP06 Neutral' $action --expect 60 75 @opts
    if ($LASTEXITCODE) { throw "Lỗi kiểm $action" }
}
```

Trên Blender 4.5.10, kiểm 1 mẫu tĩnh, 721 mẫu idle và 1.441 mẫu lục đao. Ở 120 Hz, sai lệch tỉ lệ lớn nhất hai vòng lần lượt dưới 0,00000027 và 0,00000096. Ma trận cuối mỗi vòng khớp khung đầu. Grip.R giữ nguyên so với Spine trong idle. Đây là phép đo biến đổi. Khi sửa, xem thêm phép kiểm đường quét ở `twin-idle/README.md` và `twin-idle/flight/README.md`. Các chương trình xuất của dự án có thể ghi lại báo cáo hoặc GLB, dùng bản làm việc.

## Tạo động tác mới

- Xem `twin-idle/look.py` cho ví dụ tạo bản sao Action trong bộ nhớ rồi quay đầu, gật và trở lại. Kiểm chuyển động ở máy cố định. Không dùng dáng cầm kiếm làm pose mặc định.
- Lấy vị trí, hướng và vận tốc của thanh rời lưng tại khung gọi kiếm. Duy trì nhịp thanh kia. Kiểm cả hai thanh, tay, gối, giáp và cánh. Mốc nắm của bản một kiếm cần căn lại.
- Đao dùng xương con có dịch chuyển riêng. Xem `flight/path.py` và `flight/rig.py`. Khi đặt lại đường bay, tính ngược theo cha đang chuyển động. Giữ chốt và bề rộng khi làm mỏng. Dải sáng lấy 37 điểm trong 1,2 giây gần nhất. Tám cặp tiếp xúc lúc tháo và ráp trong ví dụ này không được miễn kiểm suốt đoạn bay.
- Dùng [hướng dẫn lập rig và chuyển động](../../skills/video-3d/references/rigid-motion.md) cho mẫu khác. Xem [cách suy nhịp từ video](../../references/video-to-motion.md) và `assets/3d/motions/catalog.json` cho kho nguồn.

## Phân biệt các thử nghiệm cũ

`films/Phim doc lap/Lac Phong/sources/` chỉ giữ tư liệu. Các tệp .blend một kiếm, v004 và v005 cũ đã gỡ. [check_static.py](check_static.py) dành riêng cho P02 cũ. Không dùng để kết luận về rig hiện tại.

| Thử nghiệm | Bằng chứng và phạm vi |
|---|---|
| P02, 23 xương, 44 cụm | `sources/motion-test/` giữ skeleton.json, profile.json, guard-pose.json, step.action.json và báo cáo. CMU 07_01 khung 57–255 cho 199 khung. Đã thử đổi tên xương, thu nhỏ đều một nửa, mở lại và xuất chuyển động cụm cứng. GLB này không giữ armature. Có thể thử lắp lại bằng mesh thay thế trùng tên để kiểm dữ liệu, không dùng cách đó để kết luận hình dáng hay va chạm. |
| Một kiếm, tay có ngón | Xem `sources/neutral-v2/concept/LP06-Head.png` và `sources/sword-step/`. Action 06 cũ gọi kiếm, nắm, bước phải, chém rồi trả. Chân lấy từ mốc video Dourdan, nhịp chém từ Sword_slash, phần còn lại dựng theo rig. Mốc 121–349 là pha nắm của riêng bài cũ. |
| Chưa chứng minh trên bản song kiếm | Chuyển nguyên bài bước chém một kiếm sang rig hiện tại, nối đòn thứ hai, chạy nhảy và va chạm mục tiêu. Muốn ghi đạt cần clip đã bake, nguồn, khoảng kiểm, sai số lớn nhất, khung lỗi và kiểm lại sau khi xuất. |
