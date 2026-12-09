# Poster, ảnh bìa và thumbnail

Áp dụng khi tạo bìa tập mới hoặc làm lại bìa của video đã có. Quy trình này được bổ sung theo yêu cầu của Đại ca ngày 13/11/2026, sau khi audit kênh Lát cắt khoa học và làm lại thumbnail bốn tập Hệ Mặt Trời.

## Chọn công cụ theo agent

- **Riêng Codex: phải đọc và dùng skill `imagegen` để tạo hoặc chỉnh poster/thumbnail raster.** Dùng công cụ tạo ảnh tích hợp theo hướng dẫn hiện hành của skill đó. Không thay bằng một ảnh tạm vẽ toàn bộ bằng code chỉ để hoàn thành cho nhanh.
- Tìm `imagegen` trong danh mục skill của phiên; trên máy đã kiểm ngày 13/11/2026, file ở `C:/Users/zeusa/.codex/skills/.system/imagegen/SKILL.md`. Không đóng đinh đường dẫn nếu máy khác có danh mục mới.
- Không âm thầm chuyển sang API trả phí/CLI khi công cụ tích hợp không dùng được. Theo chính sách fallback của skill `imagegen` và quyền Đại ca đã cấp trong phiên.
- **Agent khác không bị bắt buộc dùng công cụ riêng của Codex.** Dùng khả năng tạo ảnh phù hợp của agent, nhưng vẫn tuân thủ nhận diện, nội dung, bước kiểm và cách giao bên dưới.
- Chuyển định dạng, xuất kích thước và tạo ảnh nhỏ để kiểm là bước kỹ thuật riêng; tuân thủ công cụ/quyền mà môi trường đang cho phép. Không dùng bước xuất file để thay thế công cụ tạo/chỉnh hình đã chọn.

## Xác định đúng loại bìa

Với Lát cắt khoa học, đọc `branding/NHAN-DIEN-KENH.md`, khuôn bìa của series và xem khung 0 tập chuẩn. Một thumbnail quảng bá riêng cho YouTube không nhất thiết là khung đầu của phim.

- Nếu dự án quy định `poster.jpg`/`cover.png` phải là **khung 0**, giữ quy định đó. Với tập mới, tạo bìa trước rồi đưa bìa đã chốt vào khung 0 và kiểm bản phim xuất ra. Không giao hai hình khác nhau dưới cùng cam kết “khung 0”.
- Nếu chỉ được yêu cầu làm lại thumbnail của phim đã đăng, lưu thành `thumbnail-<version>.jpg/png`; không thay `poster.jpg`, khung 0 hoặc dựng lại phim ngoài phạm vi yêu cầu.
- Ảnh dọc phải theo bố cục và vùng an toàn của series; không ép crop thumbnail 16:9 sang 9:16.
- Tạo bìa, đặt tiêu đề thử và tải lên nền tảng là các việc khác nhau. Chỉ thực hiện phần đăng/thay bìa trực tiếp khi yêu cầu hiện tại đã bao gồm việc đó.

## Brief đủ để ra đúng ảnh

1. Đọc nhận diện cố định, kế hoạch series, `STYLE.md`, kịch bản/metadata và nguồn của chi tiết sẽ lên bìa. Xem ảnh bìa đang dùng và một tập chuẩn. Series đã chốt style thì tiếp tục style đó; không yêu cầu chọn lại hoặc tự đổi style.
2. Chọn **một câu hỏi hoặc nghịch lý thật trong tập**, một chủ thể chính và ít yếu tố hỗ trợ. Bìa phải hứa đúng điều phim giải đáp, không thêm cảnh nguy hiểm hoặc kết luận mà phim không có.
3. Viết nguyên văn chữ trên ảnh, xuống dòng có chủ đích; ghi rõ tên kênh, series và số tập. Chữ ngắn là phương tiện để đọc nhanh, không phải giới hạn số từ cứng cho mọi bìa.
4. Giữ vị trí/font/màu nhận diện đã cố định. Bố cục quảng bá được phép đổi theo phạm vi Đại ca yêu cầu; không tự biến bản thử thành nhận diện mới của series.
5. Mỗi ảnh đầu vào phải được gọi rõ là ảnh đích cần chỉnh, ảnh tham chiếu style hay tài nguyên nhận diện. Xem ảnh local trước khi đưa vào lệnh chỉnh.

## Prompt và bố cục

Prompt nên nêu: mục đích, khổ, vai trò ảnh tham chiếu, style/chất liệu, chủ thể, bố cục chữ–hình, bảng màu, toàn bộ chữ chính xác, phần cố định phải giữ và điều phải tránh.

```text
Mục đích: thumbnail YouTube cho tập [tên/nội dung thật].
Khổ: 16:9; chữ đọc được khi thu nhỏ 320×180.
Tham chiếu: [ảnh nào giữ nhận diện, ảnh nào là đích chỉnh].
Style: [style series đã duyệt; các đặc điểm bắt buộc].
Hình: [một chủ thể lớn, chi tiết cơ chế cần thiết].
Chữ nguyên văn và xuống dòng: [headline, wordmark, series/tập].
Giữ: [font, màu, vị trí nhận diện; chi tiết bất biến nếu chỉnh].
Tránh: [chữ đè hình, quá nhiều nhãn, lỗi khoa học cụ thể].
Giới hạn khoa học: [giả thuyết/không theo tỉ lệ nếu có].
```

- Để nền chữ đủ sạch và tương phản rõ. Chừa vùng phù hợp cho huy hiệu thời lượng/giao diện nền tảng; kiểm trên khổ đích thay vì coi một số pixel là đúng cho mọi app.
- Nếu làm một bộ nhiều tập: dùng chung đặc tả nhận diện, nhưng mỗi tập có prompt riêng và chủ thể/câu hỏi đúng tập đó. Không tạo một ảnh ghép rồi cắt ra thành các thumbnail riêng.
- Khi chỉ sai một chi tiết, ra lệnh chỉnh đúng chi tiết ấy và lặp lại các phần cần giữ. Không tạo lại toàn bộ khiến nhận diện và bố cục trôi.
- Font do mô hình vẽ ra không mặc nhiên đúng font gốc chỉ vì đã ghi tên font trong prompt. So với tài nguyên nhận diện chuẩn và sửa nếu lệch; không tuyên bố khớp tuyệt đối khi chưa kiểm được.

## Kiểm trước khi giao

- **Chữ:** đọc toàn bộ tên, dấu và số tập ở cỡ lớn. Lỗi thực tế 13/11: “CÒN” bị vẽ thành “CỒN”; sửa riêng chữ đó rồi kiểm lại. OCR chỉ hỗ trợ, không thay việc nhìn ảnh.
- **Cỡ nhỏ:** mở bản 320×180 với bìa 16:9, hoặc kích thước xem tương đương cho ảnh dọc. Câu hỏi và chủ thể phải nhận ra ngay; ghi rõ phần chữ phụ nếu chỉ còn đọc được ở cỡ lớn.
- **Khoa học:** kiểm số lượng/thứ tự thiên thể, cấu trúc, chiều mũi tên, tỷ lệ mang ý nghĩa, che khuất và nhãn. “Minh họa không theo tỉ lệ” không miễn trừ sai cơ chế.
- **Giả thuyết:** trình bày bằng câu hỏi và/hoặc nhãn rõ khi cần; không biến giả thuyết thành sự kiện đã chứng minh để tăng độ giật gân.
- **Ví dụ tập 4:** đã bỏ sơ đồ nhỏ dưới ảnh Mộc Tinh vì mũi tên có thể bị hiểu là hành tinh lao vào Mặt Trời. Chi tiết gây hiểu nhầm phải sửa hoặc bỏ, dù hình đẹp.
- **Nhận diện:** đặt cạnh tập chuẩn, so wordmark, màu, font, tên series/số tập và style. Nếu dự án yêu cầu bìa trùng khung 0, so cả khung 0 từ MP4 đã xuất.
- **Kỹ thuật:** đọc kích thước thật từ file; prompt “16:9” không đảm bảo kết quả đúng tỉ lệ/pixel. Lần 13/11 công cụ trả 1672×941; đã xuất bản giao 1280×720. Kiểm lại bản giao sau resize/nén và dung lượng theo yêu cầu hiện hành của nền tảng.

## Lưu và giao

- Sao chép mọi ảnh cuối vào thư mục tập/dự án, không chỉ để ở thư mục mặc định của công cụ. Giữ PNG master và bản đăng JPG/PNG; đặt phiên bản để không ghi đè bản cũ ngoài yêu cầu.
- Bìa YouTube 16:9 có thể giao JPG 1280×720 dung lượng gọn; kiểm yêu cầu tải lên hiện tại nếu định đăng trực tiếp. Không cố định chất lượng nén bằng một con số cho mọi style.
- Lưu prompt cuối, ảnh tham chiếu, các lệnh sửa đã chọn, công cụ và tên file trong một manifest JSON hoặc TXT cạnh bộ ảnh. Không lưu khóa API/thông tin đăng nhập.
- Ghi kích thước pixel và dung lượng của cả master lẫn bản đăng. Nếu giao hai ngôn ngữ, theo [quy ước tên file](phat-hanh-song-ngu.md).
- Hiển thị ảnh để Đại ca xem và đưa đường dẫn tải. Báo số ảnh, khổ, dung lượng, điều đã kiểm và giới hạn còn lại. Không hứa tăng CTR khi chưa có phép thử.

Ví dụ đã làm: repo VideoStudio, `films/He mat troi/thumbnail-redesign-2026-11-13/prompts-and-manifest.json`; ảnh ở `films/He mat troi/tap-1…4/thumbnail-v2-2026-11-13.*`. Đây là ví dụ theo series, không phải mẫu phải sao chép sang mọi series. Hiệu quả CTR của bộ ảnh này **chưa được đo** tại thời điểm ghi bài học.
