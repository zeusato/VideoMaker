---
name: science-video-3d
description: Làm cảnh 3D cho phim khoa học từ dữ liệu, bản vẽ, mô hình và ảnh quan sát. Dùng cho chuyển động máy, cắt lớp, mô phỏng, ánh sáng, âm thanh và kiểm phim.
---

# Video khoa học 3D

Áp dụng [nền tảng chung](../SKILL.md#nền-tảng-chung) và [quy trình video-ai](../../../SKILL.md) theo phạm vi phim. Giữ khổ, fps, quy ước thời gian và bộ xuất của tập đã duyệt.

## Thiết kế phép giải thích

- Chốt hiện tượng cần nhìn thấy, cơ chế ẩn và kết quả quan sát dùng để đối chiếu. Gắn đơn vị, nguồn và miền giá trị vào tham số có ý nghĩa. Phân biệt mô hình định lượng, minh họa định tính và phần phóng đại để nhìn rõ. Nếu cần, ghi rõ tỉ lệ hoặc thời gian đã thay đổi.
- Với cảnh ánh sáng trên xe buýt, ảnh hoặc đoạn quay cho người xem nhận ra hiện tượng. Lớp 3D cho thấy đường đi của tia và vị trí người quan sát. Khớp điểm nhìn và dấu mốc giữa hai lớp. Xem [ảnh và đồ họa](../../../references/anh-tham-chieu-va-do-hoa-dong.md).
- Tách dữ liệu vật lý, phép biến đổi sang hệ cảnh và trình bày. Thử một trường hợp đơn giản có kết quả biết trước, hai biên và một khung giữa. Ví dụ, đối chiếu góc tới với góc phản xạ, hành trình piston với bản vẽ, quỹ đạo với dữ liệu. Khi dùng hạt làm minh họa, không lấy số hạt trang trí làm bằng chứng định lượng.

## Dựng và kiểm

1. Xem bản trần ở máy cố định. Với chuyển động liên tục, giữ trạng thái khi cắt máy. Kiểm bước thời gian và khung đầu, đặc biệt khi đổi từ Blender khung 1 sang mã đếm từ 0. Đổi tốc độ tua không được đổi kết quả của cùng một thời điểm.
2. Chọn góc để lộ cơ chế đúng lúc lời dẫn nhắc đến. Kiểm mặt cắt có nắp, vân trên mặt trong, khoảng hở, bóng tiếp xúc, điểm lấy nét và âm thanh theo vị trí người nghe. Với tia sáng, màu phổ hoặc đồ thị, kiểm xem bloom và ánh xạ tông màu có làm sai mã màu hay che dữ liệu không.
3. Dựng thử đoạn khó, cùng thời lượng, kích thước, fps và màu với bản đích. So chất lượng, thời gian chỉnh sửa và thời gian xuất. [Unreal](../references/unreal.md) là lựa chọn thử cho môi trường phức tạp. Giữ Blender hoặc ModernGL khi chúng đáp ứng tốt hơn.
4. Theo [cách xuất 3D đã duyệt](../../../references/canh-3d-va-am-thanh.md#xuat-3d). Với Dấu vết vũ trụ, giữ ModernGL → RGB → FFmpeg libx264. Không áp seek2mp4 hay QP của cảnh web vào phim 3D này. Nếu ghép cảnh từ Unreal, kiểm dải màu và số khung trước khi nối.
5. Trên MP4 cuối, kiểm [mối nối, phụ đề và tiếng](../../../references/review.md), gồm khung ngay trước và sau điểm cắt. Lưu thông tin nguồn và cách tái dựng với cảnh. Chỉ khẳng định đã kiểm phần thực sự xem hoặc đo.
