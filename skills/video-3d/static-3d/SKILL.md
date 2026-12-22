---
name: static-3d
description: Dựng mô hình tĩnh, xuất GLB trình chiếu hoặc chuẩn bị biến thể in 3D cho máy cắt lớp. Dùng khi sản phẩm là vật thể, không yêu cầu điều khiển tương tác hay dựng phim hoàn chỉnh.
---

# Mô hình tĩnh

Áp dụng [nền tảng chung](../SKILL.md#nền-tảng-chung). Tách mục tiêu trình bày khỏi mục tiêu chế tạo ngay khi xác định kích thước. Giữ GLB nếu người dùng yêu cầu. Khi cần in, kèm bản đúng định dạng máy nhận nếu có đủ dữ liệu.

## Trình chiếu và GLB

- Đặt tâm xoay và mặt đáy theo cách trưng bày. Loại vật thử, camera, đèn không cần và đối tượng ẩn ngoài phạm vi. Nếu vật đang có rig, chọn tư thế và xuất bản tĩnh từ lưới đã biến dạng khi yêu cầu.
- Dùng vật liệu glTF tương thích. Bake vân thủ tục hoặc shader riêng khi cần. Kiểm ảnh màu ở sRGB, dữ liệu normal, roughness, metallic ở chế độ dữ liệu. Kiểm alpha, mặt sau, UV và vật liệu bị gộp. Đừng kỳ vọng GLB tự mang ánh sáng môi trường hoặc các hiệu ứng riêng của engine.
- Mở GLB trong thư mục sạch, kiểm ở trình xem đích, xoay 360°, thu nhỏ và phóng sát. Kiểm kích thước theo mét, sau khi chuyển trục. So ảnh với bản nguồn cùng góc. Giao GLB tự chứa khi có yêu cầu dùng ngoại tuyến.

## In 3D

- Xác định đơn vị mm, kích thước đích, công nghệ in và bộ phận cần lắp. Nếu chưa có loại máy hoặc vật liệu, ghi giả định và để hở kết luận về thành mỏng, khe lắp, bù co. Chi tiết chỉ có trên bản đồ normal sẽ không hiện thành khối khi in.
- Trên bản sao, đóng mặt hở, kiểm tự giao, pháp tuyến, vùng chồng lấn, khe thoát và độ dày. Giữ riêng phần chuyển động cần tháo lắp. Không hàn mọi vật thành một khối theo mặc định. In thử mối ghép khi dung sai quan trọng.
- Ưu tiên 3MF nếu phần mềm đích hỗ trợ và cần giữ đơn vị hoặc nhiều phần. STL cần quy ước đơn vị rõ ràng. Mở lại trong slicer, so ít nhất một chiều với số đo nguồn, duyệt các lớp đầu, thành mỏng, đảo rời, mặt nhô và đỡ. Chỉ ghi “đã kiểm cắt lớp” khi có kết quả thực. [Định dạng PrusaSlicer](https://help.prusa3d.com/article/supported-file-formats_1772?product=prusaslicer).
- Dùng [kiểm GLB và STL](../references/asset-check.md) để phát hiện sai tỉ lệ hoặc lưới hở sớm. Báo rõ phần nào đã kiểm hình học, phần nào cần kiểm trên máy in.
