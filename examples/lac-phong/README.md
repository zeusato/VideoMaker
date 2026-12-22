# Lạc Phong · Kiểm rig và chuyển động từ thư viện

**Điểm tiếp tục** — Đã thử hai dáng tĩnh. Bài tiếp theo là chuyển một bước chân từ bản ghi người thật sang bộ xương Lạc Phong. Khi bước chân đạt mới thử vung kiếm. Chưa có clip nào được chuyển thành công lên rig này. Nếu chỉ có một lần thử ngắn, làm mục 1 và 2 trước.

## Mở lại đúng bản

Đường dẫn tính từ gốc VideoStudio. Trên máy khác cần có cả tài sản của dự án lẫn skill.

- Bản gốc để đối chiếu là `assets/3d/library/lac-phong/v005/Lac-Phong-P02.blend`. Dùng **Save As** sang `films/Phim doc lap/Lac Phong/motion-test/` trước khi làm việc. Giữ nguyên v004, v005 và P02.
- `films/Phim doc lap/Lac Phong/P02/Xem-P02.html` cho phép đổi **Hạ kiếm / Thủ cao** ở cùng góc và bật **Hiện khớp**. Nếu thiếu trang, xem `review/side.png`, `review/profile.png` và `review/arm.png` trong v005, hoặc chuyển Rest Position / Pose Position trong Blender.
- Bản GLB lưu lưới tĩnh. Trình xem đổi trực tiếp biến đổi của từng cụm. File Blender có 23 xương điều khiển 44 cụm, chưa có Action. `rig.py` tính IK hai đoạn khi tạo dáng từ `guard.json`, rồi lưu góc khớp. Không có điều khiển IK trực tiếp trong cảnh. Chạy lại `publish` của P02 sẽ ghi lại tệp P02, không dùng lệnh đó để thử chuyển động.

## Kiểm nhanh trước khi làm

Chạy PowerShell tại gốc VideoStudio. Chỉnh hai đường dẫn đầu nếu đổi máy. [Mã kiểm](check_static.py) chỉ đọc bản trong kho, không cần mạng.

```powershell
$skill = "$HOME/.codex/skills/video-ai"
$blender = 'C:/Program Files/Blender Foundation/Blender 4.5/blender.exe'
$src = 'assets/3d/library/lac-phong/v005'
& $blender -b --factory-startup --disable-autoexec "$src/Lac-Phong-P02.blend" --python-exit-code 1 -P "$skill/examples/lac-phong/check_static.py"
if ($LASTEXITCODE -ne 0) { throw 'Lỗi kiểm bản tĩnh Lạc Phong' }
```

Kết quả đã đo với Blender 4.5.10 trên v005 là `REST OK` và `POSE OK`, mỗi trạng thái có 44 cụm và 2 đế chạm sàn. Mã đối chiếu checksum, gắn xương, sự hiện diện của giới hạn tại bốn bản lề, vị trí và hướng từng cụm với GLB, cùng điểm thấp nhất mỗi chân. Đây là kiểm tra tệp và hình học tại hai đầu.

Phép đo riêng khi dựng P02 trong `model.json → stats` cho góc gập gối phải 49,66°, trái 37,77°, khuỷu phải 53,98°, trái 97,67°. Nắm đấm trái thẳng cẳng tay. Không phát hiện cặp giao nhau mới so với v004. Các cặp vốn lồng vào nhau vẫn có thể cấn sâu hơn. Hình chiếu tâm hông nằm trong vùng đỡ, chưa tính khối lượng giáp, kiếm và lực nâng của cánh. Các số này chỉ để đối chiếu P02.

## Các bài chưa kiểm

### 1. Căn xương và thử từng bên

- [ ] Nhập riêng một đoạn BVH có nguồn, quyền sử dụng và mốc thời gian rõ. Có thể bắt đầu với CMU `07_01` trong [bài kiểm Blender](../../references/kiem-chuyen-dong-blender.md). Đã từng đo tệp nguồn này trên rig người. Khung đầu dùng để căn, bỏ khỏi đoạn diễn. Xác nhận lại trục tiến, trục lên, đơn vị và fps thực sau nhập.
- [ ] Chọn tư thế hiệu chuẩn tương ứng trên hai rig. Rest của Lạc Phong là dáng hạ kiếm có gối và khuỷu gập sẵn. Lưu độ lệch từng xương, đổi trục rồi truyền chuyển động tương đối trong hệ cha. Quãng tiến chỉ đặt một lần ở gốc. Nếu thêm xương gốc, tách khỏi nhún và xoay chậu.
- [ ] Thử riêng nhấc chân phải, gập khuỷu phải và xoay cẳng tay. **Đạt khi** đúng bên theo cơ thể, đúng chiều, không giật ở khung đầu, gối không bật ngược, giáp giữ nguyên hình và chiều dài xương. Kiểm cùng khung ở góc trước, ngang và trên cao.

| Chức năng nguồn | Xương đích v005 | Chỗ dễ sai |
|---|---|---|
| Hông, ngực, đầu | `Pelvis`, `Spine`, `Head` | Gộp các đoạn sống lưng phù hợp, tránh nhân đôi chuyển động gốc. |
| Đùi, cẳng chân, bàn chân | `Thigh`, `Shin`, `Foot` với hậu tố `.R` hoặc `.L` | Gối gập quanh X cục bộ. Đo gót và mũi trên đế thật. |
| Đai vai, bắp tay, cẳng tay | `Shoulder`, `Upper`, `Forearm` hai bên | Cho đai vai tham gia. Khuỷu là bản lề X. Giới hạn gập 0–145° tính cả độ gập ban đầu, chỉ là giả định thử. |
| Xoay cẳng tay, cổ tay, kiếm | `Radius.R → Grip.R → Sword` | `Radius.R` xoay quanh Y dọc cẳng tay. Giữ kiếm cố định trong tay. Bên trái `Fist.L` đi theo `Forearm.L`. |
| Cánh điện trường | `Emitter.R/L`, `Flight.R/L` | Giữ theo thân khi kiểm bước. Thử độ trễ và khoảng hở riêng sau khi thân đạt. |

### 2. Chuyển một bước chân thật

- [ ] Chọn đoạn có chuyển tải, nhấc chân, chạm đất và nhận tải. Lưu clip nguồn, dải khung, bảng ánh xạ và bản bake đích. Xem nguồn và đích song song ở cùng thời điểm. Phân biệt bước lấy từ bản ghi với chuyển động tự đặt khóa.
- [ ] Đánh dấu pha trụ bằng hình. Gắn mốc gót và mũi, ghim đúng điểm tì theo pha. Giải lại gối theo chiều dài đốt đích. Nếu ngoài tầm, sửa bước hoặc quỹ đạo chậu. Trong `guard.json`, pole tay là **hướng**. Hàm `two_bone` của skill nhận **vị trí** cùng hệ tọa độ với khớp.
- [ ] **Đạt khi** chân trụ không trượt, nổi hoặc lún quá dung sai đã đặt, chân vung thoát sàn, gối theo hướng bàn chân và không đổi phía đột ngột. Xem cả khung ngay trước và sau khi chân đổi pha. Kiểm hình chiếu ở máy cố định, không suy ra cân bằng động chỉ từ tâm hông.

### 3. Bước tới, vung kiếm, thu về thế thủ

- [ ] Dùng đoạn có động tác tương ứng và được phép sử dụng. Nếu chỉ có mocap bước chân và tự đặt khóa phần tay, ghi rõ từng phần. Thử riêng tay trước rồi ghép với chân. Hai dáng P01 và P02 có vị trí chân khác nhau, cần pha nhấc và đặt chân khi chuyển thế.
- [ ] Kiểm từ trên cao để thấy vai, khuỷu, cổ tay và đốc kiếm. So tư thế bàn tay với P02, ngón ôm chuôi, tránh ngửa lòng bàn tay đỡ kiếm. Theo dõi trục chuôi–lưỡi, nắm trái và đường đi của mũi kiếm cả lúc hãm. Phân biệt độ xoay cẳng tay với bẻ cổ tay.
- [ ] **Đạt khi** biến đổi của kiếm trong hệ tay giữ nguyên trong pha nắm, không đảo khuỷu, không xuyên sàn, thân, cẳng tay hay cánh. So lại cả mức lồng ở các cặp giáp đã tiếp xúc. Kiểm mọi khung và lấy thêm mẫu giữa khung ở đoạn quét nhanh. Quan sát chuyển tải, đà và nhịp thu kiếm ở tốc độ thật lẫn quay chậm.

### 4. Đo và mở lại bản đã bake

- [ ] Làm theo [hướng dẫn đo](../../references/kiem-chuyen-dong-blender.md). Tạo `motion.json` cho chính cảnh đích, dùng tên rig `LP06 | P01 - P02` nếu chưa đổi tên. Đặt khoảng tiếp xúc và giới hạn theo độ lớn mô hình, fps và cỡ cảnh. Chạy từ thư mục làm việc với biến PowerShell ở trên và tên tệp thực tế.

```powershell
& $blender -b --factory-startup --disable-autoexec ./take.blend --python-exit-code 1 -P "$skill/scripts/motion_check.py" -- motion.json report.json --strict --tracks
```

- [ ] Đọc `checked_limits`, `violations` và quỹ đạo. Công cụ đo mốc, không tự phát hiện giao nhau của toàn bộ lưới, chiều gập hay xoắn. Kiểm riêng các lỗi này bằng hình và kiểm hình học. Mở lại bản bake độc lập với rig nguồn, nhảy khung bất kỳ rồi so với phát tuần tự. Nếu giao GLB động, nhập lại tệp đã xuất và kiểm clip, nhịp, tay kiếm và điểm tì.
- [ ] Lưu cùng bản thử một video máy cố định, ảnh khung lỗi và bảng kết quả. Chỉ đánh dấu đạt từng bài có bằng chứng. Chỉ ghi vào quy trình dùng chung phần đã tái hiện được, kèm giới hạn còn lại.

| Bài | Tệp nguồn và quyền | Bản đích, fps, khung | Ngưỡng và số đo xấu nhất | Khung lỗi, cách sửa, bằng chứng thử lại | Kết luận |
|---|---|---|---|---|---|
| Căn xương | | | | | Chưa thử |
| Bước chân | | | | | Chưa thử |
| Vung và thu kiếm | | | | | Chưa thử |
| Mở lại bản bake | | | | | Chưa thử |
