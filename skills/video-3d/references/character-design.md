# Thiết kế nhân vật để dựng 3D

## Chọn mẫu và xử lý góp ý

- Tách yêu cầu theo từng nhân vật. Ghi phần giữ nguyên, phần lấy cảm hứng từ từng ảnh, phần vừa thay, phần bỏ và điểm chưa rõ. Một ảnh có thể chỉ cho dáng cánh. Không tự mang theo màu, mặt, biểu tượng, vũ khí hay chữ trên ảnh. Ghi trái và phải theo cơ thể nhân vật.
- Dùng ảnh gốc được chọn làm đầu vào cho mọi lần sửa. Đang sửa một cụm thì giữ dáng, tỉ lệ, góc máy, ánh sáng và các cụm còn lại. Khi người dùng bỏ cánh, dùng bản thân không cánh, bỏ cả chốt thừa, bóng và đối tượng lơ lửng ở mọi góc. Tách ảnh nháp đã loại khỏi bộ giao.
- Với hình học dễ hiểu nhầm, cô lập vùng đó. Vẽ sơ đồ chính diện và mặt cạnh với trục, số lớp **đang gắn** và **lơ lửng** mỗi bên, độ cong, khe sáng và thứ tự che khuất. Ví dụ ba chữ C có thể gồm một giáp gốc và hai lớp rời đồng hướng. So mặt cạnh để thấy bề rộng trước–sau của từng giáp. Một góc duy nhất dễ biến giáp cong thành thanh mảnh. Nếu ảnh sinh vẫn sai quan hệ đã mô tả, đặt cạnh sơ đồ, chỉ ra phần lệch và đổi cách thể hiện trước khi nhân ra các góc khác.
- Phân biệt chiều dài, bề rộng mặt và độ dày. Muốn làm mỏng lưỡi thì đo theo pháp tuyến cục bộ từng lát cắt. Giữ sống giữa, hai trục trong mặt, chốt và điểm bám. Chuyển dần từ chốt tới phần mỏng, cập nhật pháp tuyến và hình va chạm. So ảnh cạnh và chính diện cùng tỉ lệ trước và sau.

## Bộ ảnh chờ duyệt

| Ảnh | Kiểm để dựng |
|---|---|
| Toàn thân có trang bị, ưu tiên góc 3/4 | Thấy hết đỉnh đầu, đế chân, phụ kiện và tay. Ghi rõ vật đeo, vật cầm, vật tự bay và vật đã tháo. |
| Thân trước, nghiêng 90°, sau | Cùng hướng đứng, tư thế thả hoặc A nhẹ, khớp mốc đế, gối, chậu, vai và mắt. Dùng máy song song hoặc tiêu cự dài. Có thêm bản tháo phụ kiện nếu chúng che thân. |
| Đầu riêng cỡ lớn | Chính diện, 3/4 và nghiêng 90° cùng nét mặt. So trục giữa, khoảng mắt, sống mặt, khóe miệng, cằm, tai, vành nón và khoảng quay cổ. Thêm sau gáy khi có liên kết khuất. |
| Cận chi tiết khó | Tách mặt ngoài và mặt trong, mép, gốc, khớp và tay mở. Đạo cụ có ảnh toàn chiều dài và cận điểm gá hoặc vị trí cả hai bàn tay. Cánh có ảnh sau toàn sải, số lá theo từng ổ, cạnh mỏng và khoảng hở. |

Lưu ảnh gốc đủ lớn để phóng, mỗi nhân vật một thư mục trong dự án. Kèm ghi chú ảnh nào quyết định tỉ lệ, mặt, số chi tiết, vị trí gá và vật liệu. Ảnh cận dùng cho chi tiết cục bộ, tránh suy chiều dài từ vỏ kiếm bị cắt khung. Ghi riêng phần suy đoán. Nếu người dùng yêu cầu duyệt, dừng ở ảnh 2D đến khi chốt. Duyệt đầu chỉ áp dụng cho đầu. Không yêu cầu duyệt lại phần đã được chốt và giữ nguyên.

## Đối chiếu với lưới sau khi duyệt

1. Đo theo chiều cao từ đế tới đỉnh sọ, tách nón và sừng. Ghi đơn vị thật nếu có. Căn máy cùng tầm mắt, đường chân và tiêu cự. Chồng đường bao ảnh trước và bên lên khối thô, so vai, khớp, tỉ lệ tay chân và khoảng âm. Không kéo dãn riêng từng hình cho trùng.
2. Dựng khối mặt và nón riêng. Thử tháo nón, dùng ánh sáng xiên, so cùng ba góc với ảnh đầu. Sửa hình miệng bằng độ nhô môi, đường khép, độ sâu khóe và quan hệ với cằm. Mặt nạ cứng cần kiểm mép, hốc mắt và khe hàm. Đặt lại nón rồi kiểm hướng nhìn thẳng trong tư thế nghỉ.
3. Tách giáp, đốt ngón, vỏ, cán, lưỡi, gá và các phần có chuyển động riêng trước khi gắn xương. Đánh dấu trục, chiều gập, giới hạn, mức lồng ở khớp và bề mặt tiếp xúc. Quay thử một bên rồi kiểm bên đối xứng, nhất là ngón cái và chiều pháp tuyến.
4. Tách bind pose, tư thế mặc định và trạng thái vào hành động. Tạo dáng chỉ cầm vũ khí khi cảnh yêu cầu. Với nhân vật có đạo cụ hoặc cần tái dùng clip, tiếp tục [gắn rig và kiểm động tác](rigid-motion.md).
