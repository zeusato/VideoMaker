---
name: game-3d
description: Chuẩn bị mô hình và cảnh 3D để chạy trong game, gồm quy ước engine, khớp, va chạm, cấp chi tiết, hoạt ảnh và đo hiệu năng khi chơi.
---

# Tài sản cho game

Áp dụng [nền tảng chung](../SKILL.md#nền-tảng-chung). Chọn engine, bản đích, thiết bị, góc nhìn, số bản sao cùng lúc và thao tác cần thử. Nếu chưa có dự án đích, ghi giả định, giao nguồn dễ đổi và kiểm được tới đâu báo tới đó.

- **Từ tương tác đến cấu trúc.** Chốt trạng thái và điều kiện chuyển. Ví dụ van có đóng, đang xoay và mở hết. Đặt pivot trên trục thật, giới hạn góc, điểm cầm và phản hồi khi chạm chặn. Tách collider đơn giản khỏi lưới nhìn thấy. Đặt socket theo vị trí lắp. Chỉ tạo mặt trong và cấp phá hủy cần thiết nếu vật có thể vỡ.
- **Tỉ lệ và định dạng.** Nhập thử một vật chuẩn đã biết chiều dài. Kiểm trục lên, hướng tiến, tỉ lệ, pivot, đối xứng và chirality sau chuyển hệ. Dùng quy ước importer thật của engine. GLB cho luồng hỗ trợ glTF, FBX hoặc gói native khi cần tính năng riêng. Kiểm khả năng giữ rig, morph, texture và từng clip qua nhập lại.
- **Nhân vật.** Tách chuyển động gốc khỏi chuyển động tại chỗ để tránh đi hai lần. Xem chuyển trạng thái đi → chạy → dừng, quay gấp, lặp và gián đoạn. Kiểm chân trụ, chạm tay, phần mềm theo đà, phản ứng có điều kiện và trạng thái nghỉ. Tham khảo [Mây trắng](../../../examples/may-trang/README.md), chuyển mốc giây của phim thành sự kiện và thử khi kích thích xảy ra sớm hoặc muộn.
- **Chi phí thật.** Theo dõi thời gian CPU và GPU mỗi khung, đỉnh bộ nhớ, số lần vẽ, vật liệu, xương và texture trong cảnh đại diện. Ngân sách toàn khung bằng 1000 chia fps mục tiêu, không dành hết cho một vật. Thử cận, xa và nhiều bản sao, quan sát khi chuyển LOD. Giảm chi phí ở điểm nghẽn đo được.
- **Giao.** Kèm nguồn, biến thể dùng trong game, quy ước đơn vị và cảnh thử nếu có engine đích. Kiểm trong bản chạy ngoài editor khi có yêu cầu phát hành. Không coi một đoạn video quay sẵn là bằng chứng về thao tác hoặc hiệu năng game.
