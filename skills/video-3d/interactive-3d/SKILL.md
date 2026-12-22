---
name: interactive-3d
description: Dựng tài nguyên 3D tương tác cho trình duyệt, triển lãm hoặc bài học, gồm xoay, cắt lớp, tháo lắp, điều khiển tham số và kiểm thao tác.
---

# Học liệu và trình xem 3D tương tác

Áp dụng [nền tảng chung](../SKILL.md#nền-tảng-chung). Xác định người xem cần làm gì và quan sát điều gì sau thao tác. Chọn trình xem GLB có sẵn nếu chỉ cần xoay. Dùng ứng dụng riêng khi cần thay đổi cấu trúc, điều khiển thí nghiệm hoặc liên kết dữ liệu.

1. Tách dữ liệu vật thể, trạng thái thao tác, camera và nhãn. Giữ ID ổn định cho chi tiết có thể chọn. Tách mặt cắt khỏi phần nguyên vẹn. Nút đặt lại khôi phục cả camera, lớp ẩn, tham số, lựa chọn và thời gian.
2. Với mô hình khoa học, mỗi thanh kéo có tên, đơn vị, miền và giá trị ban đầu. Ví dụ kéo góc tới thì cập nhật tia phản xạ và số đo theo cùng một phép tính. Thử hai biên, một điểm giữa, nhập không hợp lệ và kéo ngược. Xoay camera không làm đổi kết quả vật lý.
3. Dùng chung nguồn hình với [mô hình tĩnh](../static-3d/SKILL.md), giữ tên nhóm, pivot và tỉ lệ. Nếu tháo lắp, lưu tọa độ gốc, thứ tự và hành trình. Tính tư thế từ tham số hiện tại để tránh tích lũy sai lệch khi kéo đi kéo lại. Kiểm nhãn ở phía khuất và sau khi thay đổi tỉ lệ cửa sổ.
4. Kiểm chuột, cảm ứng, bàn phím, nút đặt lại, độ rõ của chữ, trạng thái tải và báo lỗi. Đo thời gian hiển thị lần đầu, độ trễ kéo, bộ nhớ trên thiết bị đích. Giảm độ phân giải khi đang kéo nếu cần. Cung cấp hình tĩnh hoặc bảng dữ liệu dự phòng khi không dựng được 3D.
5. Bàn giao ứng dụng, tài sản, hướng dẫn mở đúng cơ chế tải tệp và danh sách tương tác đã chạy. Khi yêu cầu ngoại tuyến, thử mất mạng, khởi động sạch và kiểm đường dẫn tương đối. Chỉ kết luận chạy trực tiếp từ tệp nếu đã thử thật.
