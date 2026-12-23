---
name: video-3d
description: Thiết kế nhân vật 2D nhiều góc, dựng mô hình, gắn xương, lắp chuyển động và kiểm tài sản 3D dùng chung cho video-ai. Dùng khi cần dựng, sửa, kiểm hoặc chuyển mô hình giữa trình chiếu, in 3D, phim khoa học, game và ứng dụng tương tác.
---

# Tạo hình 3D trong video-ai

Chọn theo thứ người dùng sẽ nhận. Đọc nhánh phù hợp ngay cả khi được gọi từ [video-ai](../../SKILL.md). Khi mở trực tiếp một nhánh, đọc phần nền tảng bên dưới rồi tiếp tục nhánh đã chọn. Không cần cài riêng từng nhánh.

| Kết quả mong muốn | Nhánh cần đọc | Phép thử quyết định |
|---|---|---|
| Vật thể GLB, mẫu trình chiếu, mẫu in | [static-3d](static-3d/SKILL.md) | Mở lại đúng vật liệu và kích thước. Nếu in, kiểm riêng trong phần mềm cắt lớp. |
| Mecha, robot, nhân vật giáp cứng dựng bằng mã theo ảnh nhiều góc | [Kinh nghiệm dựng mặt cứng](references/hard-surface.md) và [bộ công cụ](kit/README.md) | Trùng đường bao ảnh chuẩn, gập hết tầm khớp không lộ giáp cắm nhau, bản GLB mở lại đúng xương và hành động. |
| Nhân vật để tạo dáng, gắn xương hoặc làm thư viện hành động | [Tạo hình](references/character-design.md) và [rig, pose và clip](references/rigid-motion.md) | Tái tạo được dáng mặc định, kiểm tiếp xúc và mở lại clip độc lập. |
| Cảnh quay, phim giải thích, hoạt hình | [science-video-3d](science-video-3d/SKILL.md) | Cơ chế đúng, nhìn ra hiện tượng ở góc phim và khớp thời gian. |
| Tài sản có thể chơi, nhân vật, vật thể phá hủy, môi trường game | [game-3d](game-3d/SKILL.md) | Chạy trong engine đích, thử va chạm, điều khiển và chi phí mỗi khung. |
| Trình xem 360°, cắt lớp, tháo lắp, điều chỉnh tham số, học liệu | [interactive-3d](interactive-3d/SKILL.md) | Thao tác được trên thiết bị đích, hoàn tác và đặt lại đúng trạng thái. |

Ví dụ, “xuất GLB động cơ để nhúng” đi nhánh tĩnh nếu chỉ giao tệp. “Cho kéo piston, xoay và xem mặt cắt” đi nhánh tương tác. “Quay cảnh piston chạy” đi nhánh phim. Với nhiều đầu ra, làm một bản nguồn chỉnh sửa được, xuất từng biến thể và kiểm độc lập. Các yêu cầu về giọng, chọn phong cách phim, phụ đề và kênh chỉ áp dụng khi có phần việc tương ứng.

## Nền tảng chung

**Trước khi dựng**, tìm theo tên, loại vật và từ khóa trong kho của dự án. Ở VideoStudio, mở `assets/3d/README.md` và `assets/3d/CATALOG.md` tính từ gốc dự án. Đọc hồ sơ của phiên bản phù hợp, kiểm quyền, đơn vị, khả năng chỉnh sửa và phụ thuộc rồi dùng lại khi đạt yêu cầu. Ghim mã và phiên bản trong hồ sơ phim hoặc ứng dụng. Không sửa trực tiếp tài sản đã lưu.

### Chốt tạo hình 2D trước khi dựng 3D

Áp dụng cho mọi nhánh khi sáng tạo mới hoặc thay đổi ngoại hình. Theo [ví dụ của OpenAI, mục From concept art to animated characters](https://openai.com/index/next-generation-game-development/), lấy ảnh 2D làm mẫu cho mô hình 3D, dùng mô hình đã kiểm để làm chuyển động, sau đó mới thêm hiệu ứng. Quy trình kiểm dưới đây dành cho dự án này.

Với nhân vật, kể cả khi chỉ làm ảnh để chờ duyệt, đọc [bộ ảnh nhiều góc và cách kiểm hình học](references/character-design.md). Giữ phạm vi mới nhất của từng chi tiết. Khi chỉ thiết kế 2D, dừng trước bước dựng lưới.

1. **Tìm căn cứ.** Xem tài sản sẵn có, ảnh thật, bản vẽ và clip chuyển động hợp lệ. Ghi kích thước, cấu trúc, điểm nhận dạng và góc người xem sẽ thấy. Với sinh vật và máy móc, đối chiếu giải phẫu hoặc cơ chế bằng nguồn tin cậy. Ảnh sinh bằng AI có thể sai cả khớp lẫn tỉ lệ.
2. **Hoàn thiện ảnh chủ thể.** Khi chưa có mẫu đủ rõ, dùng `imagegen` tạo ảnh thiết kế 2D trước khi viết mã dựng hình hoặc tạo lưới. Ưu tiên toàn thân hoặc toàn vật ở góc 3/4, tư thế dễ đọc, nền đơn giản và ánh sáng đủ thấy chất liệu. Xem ảnh thật sự, chỉnh lặp trên cùng mẫu đến khi dáng, tỉ lệ, gương mặt, cấu tạo, phụ kiện và bề mặt thuyết phục. Ảnh chọn bối cảnh hay phong cách phim chưa đủ nếu chủ thể còn nhỏ hoặc bị che. Giữ lựa chọn phong cách Đại ca đã chốt theo [quy trình phim](../../SKILL.md).
3. **Chốt một thiết kế nhất quán.** Với hình thể phức tạp, dùng chính ảnh đã chọn làm đầu vào cho các góc trước, bên, sau và cận chi tiết cần dựng. So cùng tư thế và tỉ lệ. Nếu số chi tiết, vị trí khớp hoặc đường bao mâu thuẫn, sửa ảnh hoặc ghi rõ cách giải theo tư liệu trước khi dựng. Lưu ảnh chuẩn cùng các mốc phải giữ, kích thước và phần còn suy đoán. Ví dụ chó trắng cần thấy đường ngực tới khuỷu, khóe miệng và bản lề hàm. Mecha cần thấy tỉ lệ đầu, vai, hông, chân và hành trình giáp khi co gối.

Nếu đã có thiết kế đạt yêu cầu, dùng thẳng và chỉ bổ sung góc còn thiếu. Khi dựng chính xác từ CAD, số liệu đo hoặc thông số khoa học, dùng bản vẽ và dữ liệu làm chuẩn hình học. Khi chỉ xuất lại, sửa kỹ thuật hoặc dùng nguyên mẫu trong kho, giữ thiết kế hiện có. Nếu thiếu công cụ tạo ảnh và chưa có mẫu đủ rõ, báo thiếu gì trước khi coi thiết kế đã chốt.

### Từ ảnh chuẩn tới mô hình và chuyển động

1. **So khối lớn với ảnh chuẩn.** Đặt mốc xương hoặc trục cơ khí, dựng khối thô rồi render lưới trần cùng góc, tiêu cự và tư thế với ảnh thiết kế. Đặt cạnh nhau hoặc chồng đường bao. Kiểm cả góc khuất và góc ngoài ảnh mẫu. Nếu lệch dáng, sửa khối và so lại trước khi làm chi tiết. Nếu phát hiện thiết kế bất khả thi, sửa lại mẫu và ghi lý do.
2. **Dựng từ cấu trúc.** Chốt đơn vị, trục, tâm quay, tỉ lệ và tư thế nghỉ. Xem lưới trần, thử ở giới hạn chuyển động. Cơ khí cần trục, khoảng hở, độ dày và hành trình thật. Với nhân vật, đọc [giải phẫu, da và tập tính](../../references/giai-phau-va-chuyen-dong.md), [đo trên Blender](../../references/kiem-chuyen-dong-blender.md) và [ví dụ Mây trắng](../../examples/may-trang/README.md) khi phù hợp.
3. **Vật liệu gắn với cấu tạo.** Mặc định làm bề mặt sạch, mờ và có vân; chỉ làm cũ khi thiết kế hoặc người dùng muốn thế. Vệt trắng trên pha lê hay thép trong ảnh mẫu là ánh sáng, không dựng thành khối. Dựng thật chi tiết làm đổi đường bao hoặc cản chuyển động. Dùng UV, normal và roughness cho vân nhỏ. Tách lớp phủ, nền bên dưới, mặt mới cắt, mép mòn và hướng vân. So dưới ánh sáng trung tính, ánh sáng xiên và ở cỡ xem cuối. Xem [bài học vật liệu](../../references/canh-3d-va-am-thanh.md).
4. **Kiểm mẫu hoàn chỉnh rồi mới diễn hoạt.** Xem vòng quay của mô hình có vật liệu và so lại các góc chuẩn. Mở lại bản xuất trong công cụ nhận nếu chuyển qua GLB hoặc định dạng trung gian. Với đầu ra tĩnh, chuyển sang phép kiểm trình chiếu hoặc in. Với đầu ra động, dùng đúng phiên bản vừa kiểm, hoàn thiện rig, thử chuyển động chính rồi thêm chuyển động phụ và phản ứng theo tập tính. Xem thử ở máy cố định trước khi thêm bụi, nước, phát sáng hoặc hiệu ứng che hình. Có thể thử khớp và va chạm từ bước dựng thô.
5. **Tách thế giới khỏi máy quay.** Giữ vị trí, vận tốc, mục tiêu nhìn và thời gian trong hệ tọa độ phù hợp. Đóng băng thời điểm, đổi camera 90° rồi so tọa độ và tiếp xúc. Cho phép chữ, hiệu ứng màn hình và vật luôn hướng về máy khi có chủ đích. Đổi góc máy không được tự đổi đường bay của bướm hay đường truyền tia sáng.
6. **Lưu trước khi bàn giao hoặc dọn tệp.** Đưa mô hình công phu có thể dùng lại vào kho dự án. Lưu ảnh thiết kế đã chốt, hình so sánh 2D/3D và tư liệu được phép lưu cùng nguồn chỉnh sửa, mã tạo hình, rig, vật liệu, phụ thuộc, ảnh xem trước và bản xuất. Tách nguồn khỏi bản giảm lưới hoặc cố định tư thế. Ghi đơn vị, trục, mốc gốc, kích thước, nguồn, giấy phép, phiên bản công cụ và giới hạn theo đầu ra. Kiểm mở lại từ kho, cập nhật mục lục, ghi phần chưa kiểm trên phần mềm đích. Cải tiến bằng phiên bản mới, giữ đường dẫn bản cũ. Không đưa dữ liệu riêng của dự án vào thư mục cài skill.

### Khớp cơ khí và chuyển động từ thư viện

- **Khi dựng mecha hoặc nhân vật mặc giáp từ đầu**, dùng [bộ công cụ](kit/README.md). Bộ này có sẵn cách dựng tấm giáp từ điểm ảnh, bảng khai xương, pít-tông, vải mô phỏng, cầm vũ khí một tay và hai tay, bước đi theo chiều cao, bản xuất và trình xem. Chạy mẫu nhỏ đi kèm trước để biết máy đủ điều kiện.
- **Khi có clip mẫu hoặc chỉ có tên hành động**, xem [quy trình đo chuyển động từ video](../../references/video-to-motion.md). Tự tìm nguồn phù hợp, tách nhịp và điểm tiếp xúc, lắp lên rig rồi kiểm bằng chuyển động thật của model. Ghi rõ phần nào suy ra từ một góc quay.

- **Tách cụm theo trục thật.** Đặt tâm xoay tại ổ trục. Gắn cứng từng mảnh vào xương phù hợp, kiểm ở tư thế nghỉ và một tư thế khác. Giữ chiều dài đốt, tách xoay dọc cẳng tay khỏi gập khuỷu. Kiểm cả chiều gập, lòng bàn tay, trục nắm đấm và khoảng hở của phụ kiện ở góc trước, ngang và trên cao. Dùng cùng góc máy để so hai dáng.
- **Căn nguồn trước khi chuyển.** Đo tư thế nghỉ của đích, kể cả góc gập đã có sẵn. Ánh xạ theo chức năng, truyền độ xoay tương đối trong hệ cha sau khi đổi trục. Giữ một nguồn dịch chuyển gốc. Thử một chi, một bước có chuyển tải rồi mới ghép động tác toàn thân. Giải lại tiếp xúc theo tỉ lệ đích. Giữ nguyên quan hệ tay–đạo cụ trong pha nắm.
- **Kiểm trên rig đích.** Ghi riêng ba kết quả gồm kiểm tư thế tĩnh, chuyển clip thật và phát lại bản đã bake. Chỉ xác nhận chuyển mocap khi có tệp nguồn, bảng ánh xạ và đoạn chạy trên rig đích. Đo trượt, lún, độ dài và góc bằng [công cụ Blender](../../references/kiem-chuyen-dong-blender.md). Kiểm thêm chiều gập, xoắn, giáp lồng sâu và đường quét của đạo cụ giữa các khung. Hình chiếu hông trong vùng đỡ chỉ là phép kiểm hình học.
- Khi cần lắp xương hoặc dùng lại động tác, đọc [rig cụm cứng, tiếp xúc và quán tính](references/rigid-motion.md). Có mẫu lệnh [kiểm trực tiếp bản song kiếm Lạc Phong 06](../../examples/lac-phong/README.md). Phân biệt IK tính lúc tạo dáng với điều khiển IK đang hoạt động trong cảnh.

### Công cụ và kiểm tệp

Khi đổi máy hoặc chọn bộ dựng cho bối cảnh phức tạp, game hay ứng dụng 3D, [kiểm cấu hình, bản cài và cách tải Unreal Engine](references/unreal.md). Nếu phù hợp, có thể dùng Unreal Editor qua Python và xuất cảnh bằng Movie Render Queue. Không suy cấu hình máy mới từ máy đã thử trước đó. Khi kiểm GLB hoặc STL đơn, dùng [hướng dẫn kiểm tệp](references/asset-check.md).
