# Từ nhân vật đã chốt đến thư viện động tác

## Chọn đường đi

- Chỉ cần ảnh nhiều tư thế thì lưu pose trên cùng rig. Làm phim thì giữ nguồn chỉnh xương, Action và các mốc tiếp xúc. GLB có thể chỉ lưu biến đổi của các cụm cứng. Kiểm riêng khả năng chỉnh xương, phát clip và hiển thị hiệu ứng ở đích.
- Đã có rig thì mở bản chính trên bản sao, kiểm phiên bản, trục, đơn vị, gốc, hành động đang chạy, pose mặc định và các bộ phận có thể tách. Không gắn rig lần hai. Xem [bài kiểm song kiếm](../../../examples/lac-phong/README.md).
- Chỉ có lưới thì xác định mốc từ hình học, ảnh nhiều góc, tâm ổ trục, nếp gấp và giới hạn giáp. Kiểm trước, bên và trên cao. Một khối liền cần tách phần cứng hoặc tô trọng số da trước. Với da mềm dùng [kiểm trọng số, mốc và tiếp xúc](../../../references/kiem-chuyen-dong-blender.md).
- Có tên động tác thì tìm trong kho dự án trước. Tại Video-Studio xem `assets/3d/motions/README.md` và `catalog.json`, đối chiếu quyền, hash và trục của tệp thực. Có clip mẫu hoặc cần nghiên cứu động tác mới thì dùng [đo từ video](../../../references/video-to-motion.md). Ghi riêng dữ liệu tham chiếu, khóa tự dựng và phần đã kiểm trên từng rig. Một clip có trong kho chưa chứng minh nó chạy được trên nhân vật.

## Gắn xương cho cụm cứng

[assemble.py](../../../scripts/assemble.py) chạy trong Blender 4.5 trên bản sao chứa các mesh độc lập ở tư thế bind, không parent, không modifier hay shape key, Z lên, tiến theo −Y. Chuẩn bị các tệp UTF-8 sau. Đường dẫn tính từ thư mục làm việc. Chọn biến `$skill` trỏ đến gốc video-ai và `$b` đến Blender.

- `skeleton.json` có `bones` và `parts`. Với từng xương khai báo tên, `parent` (cha trước con, gốc dùng null), `head`, `tail`, `roll_z` trong hệ rig. Tránh trục roll song song với xương. `limits` là ba cặp min/max tính bằng radian quanh XYZ cục bộ, null cho trục tự do. Tính đến góc gập có sẵn. `parts` ánh xạ tên mỗi mesh sang tên xương. Đối chiếu số mesh gắn được với danh sách dự kiến. Hàm `capture` trong [rig_actions.py](../../../scripts/rig_actions.py) lấy mẫu rig theo quy ước này, chỉ giữ một số thuộc tính và giới hạn góc cục bộ.
- `profile.json` có `roles` ánh xạ một-một vai trò sang tên xương, `root` là vai trò chậu không có cha. `chains` liệt kê theo thứ tự từng bộ ba vai trò đùi, cẳng chân, bàn chân nối tiếp. Khớp giữa gập theo X dương. Pole là một điểm cùng hệ, tránh thẳng hàng khi duỗi hết.
- Pose là các ma trận `matrix_basis` 4×4 theo vai trò, lấy từ `pose(rig)` rồi đổi khóa từ tên xương sang vai trò. Bù dịch chuyển theo tỉ lệ đích. Clip `rigid-step-1` do `pack_step` tạo từ rig đã căn. Gốc, cổ chân và gối được chuẩn hóa theo chiều dài chân trung bình. Xoay thân tính tương đối với tư thế nghỉ. Clip cần đủ các vai trò và cùng quy ước trục nghỉ. Định dạng bước chỉ lưu dịch chuyển của gốc và mục tiêu chân. Với phụ kiện có dịch chuyển riêng, dùng hàm `bake` để đặt khóa theo từng khung thay vì đóng gói chung vào bước. Không đưa thẳng BVH, GLB hay đường cong `side-step-1` vào `--clip`.

```powershell
& $b -b --factory-startup --disable-autoexec ./parts.blend --python-exit-code 1 -P "$skill/scripts/assemble.py" -- ./skeleton.json ./profile.json ./take.blend --pose ./neutral.json --clip ./walk.json
if ($LASTEXITCODE) { throw 'Lỗi lắp rig' }
```

Chọn ít nhất một trong `--pose`, `--clip`. Có thể lặp, dùng tên khác nhau, cùng fps và tệp đích mới. Đặt lại dải phát theo Action đang xem. `apply_step` giải IK lúc tạo khóa, không cài bộ điều khiển IK tương tác. Thử nhấc từng chân, xoay cẳng tay, gập khuỷu, mở ngón rồi mới tạo đoạn dài. Nếu đổi tỉ lệ chi, căn lại gót và mũi trên đế thật, sửa quỹ đạo chậu khi quá tầm. Không tăng chiều dài xương để với tới.

## Tay, đạo cụ và thế đứng

- Giữ kích thước lòng bàn tay và chiều dài đốt khi mở, nắm và nhả. Tách xoay cẳng tay khỏi gập cổ tay. So hướng lòng tay, khớp gốc ngón, phía ngón cái và mặt móng. Gập lần lượt các đốt theo cung quanh cán, ngón cái đối diện các ngón còn lại. Kiểm ở cận nghiêng và trên cao.
- Đạo cụ đeo hông có chốt trên đai, vỏ và phần rút ra riêng. Kiểm đường rút dọc lòng vỏ và khoảng hở với tay còn lại, giáp hông và gối. Với vật bay vào tay, giữ khe đón trước khi chạm. Tại khung tiếp quản lưu `M_tay⁻¹ @ M_vật` trong cùng hệ. Giữ ma trận này khi nắm. Khi nhả, nối vị trí, hướng và vận tốc tại đúng khung chuyển quyền.
- Vật cầm hai tay cần hai mốc trên cùng vật cứng. Dùng tay chính điều khiển vật hoặc cho cả hai tay bám một bộ điều khiển chung. Giải IK tay phụ đến mốc đỡ, kiểm cả hai cổ tay và tầm vai. Tránh vòng phụ thuộc giữa vật và bàn tay. Đánh dấu pha tay phụ được trượt có chủ đích.
- Đứng nghỉ, pose cầm vật và tư thế bind là ba mốc riêng. Xem đầu nhìn thẳng so với hướng thân, hai chân chịu tải theo tư thế và trạng thái đạo cụ đúng yêu cầu. Khi đổi động tác, kiểm nhấc chân, đặt gót, áp đế, nhận tải và hãm theo hành vi thực. Không buộc động tác nào cũng bước cùng một chân.

## Nối clip, chuyển động phụ và va chạm

1. Chọn đoạn có cùng hướng tiến, chân trụ và vật đang nắm. Căn hướng và gốc theo điểm tì, chỉ áp chuyển động gốc một lần. Khác chân trụ thì thêm pha chuyển tải. Dùng [motion_blend.py](../../../scripts/motion_blend.py) với `fade(u)` cho trọng số, `join(u,a,b,va,vb,duration)` cho cầu nối Hermite giữ vận tốc hai đầu. Dùng giây và cùng hệ tọa độ. Xoay dùng quaternion cùng bán cầu rồi slerp, đo lại tốc độ góc. Giải lại chân và tay sau khi trộn.
2. `follow(samples,fps,omega)` lọc trễ vị trí theo thời gian, omega tính bằng radian/giây. Tăng omega để bám nhanh hơn. Chỉ áp vào phần được phép trễ. Với vòng lặp, chạy đệm vài chu kỳ tới khi vị trí và vận tốc nối êm. Bake trước để tua ngẫu nhiên vẫn cho cùng kết quả.
3. Phần tách rời có ID, điểm neo, trục bay và biến đổi riêng. Tách → bay → hãm → về đúng vị trí gắn đang chuyển động. Tính lại ma trận theo cha và tư thế nghỉ ở mỗi thời điểm. Thử cả khi nhân vật di chuyển. Dải lụa lấy lịch sử điểm neo trong không gian cảnh, dựng hai mép theo tiếp tuyến và pháp tuyến liên tục, thu hẹp và giảm sáng về đuôi. Xóa lịch sử khi nhảy thời gian hoặc tái tạo từ mẫu đã bake. Loại hình hiệu ứng khỏi va chạm vật lý.
4. Với cụm cứng, tạo `Contacts(objects)` từ [rig_contacts.py](../../../scripts/rig_contacts.py) một lần rồi gọi `sample()` sau mỗi `scene.frame_set`, kể cả subframe. So cặp tên và số tam giác giao theo pha. Chỉ loại tiếp xúc đã xem ở đúng pha ráp hoặc nắm. Kiểm lại độ lồng cặp cũ. Công cụ bỏ cặp chung xương, không đo độ xuyên, vật nằm lọt hoàn toàn, sàn ngoài tập mesh hoặc khoảng giữa hai mẫu. Quét thêm đường đi của đầu mút và tăng mật độ lấy mẫu khi chuyển động nhanh.

## Kiểm sau khi mở lại

Chạy [check_rigid.py](../../../scripts/check_rigid.py) trong Blender nền trên Action đã bake. Dùng tên xương thực và khoảng giữ vật thật của clip. Ví dụ dưới giả định tay phải giữ vật suốt khung 20–80.

```powershell
& $b -b --factory-startup --disable-autoexec ./take.blend --python-exit-code 1 -P "$skill/scripts/check_rigid.py" -- "Motion Rig" walk --substeps 2 --hold Grip.R Sword 20 80 --report ./rig-check.json
```

- `--expect` nhận số xương và số mesh cứng gắn trực tiếp. `--hold` có thể lặp, đo thay đổi vị trí và ma trận cơ sở tương đối so khung đầu của khoảng. `--loop` chỉ dùng khi Action có cả khóa cuối lặp lại đầu. `--substeps 2` lấy thêm nửa khung. Báo cáo JSON cần đường dẫn mới.
- So độ co giãn và biến dạng xiên của từng biến đổi so với mẫu đầu. `--tolerance` mặc định 0,0001 cho sai số tỉ lệ, phần tử ma trận và vị trí theo đơn vị cảnh. Điều chỉnh theo kích thước cảnh. Kiểm thêm tư thế ban đầu, pha tiếp xúc, trượt chân, va chạm, tốc độ ở mối nối và bản xuất. Kết quả đạt không xác nhận kích thước ban đầu, vị trí nắm hay động lực học đúng.

Để thử công cụ khi chưa có model, chạy `& $b -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$skill/tests/rigid.py"`. [Bài thử](../../../tests/rigid.py) tạo hai khối tạm trong bộ nhớ, kiểm giao nhau, chuyển động trễ, nối vận tốc, trượt vật và thay đổi kích thước tay.
