# Phát hành song ngữ Việt – Anh

**29/11/2026.** Khi chuẩn bị đăng một video của Lát cắt khoa học, giao metadata và phụ đề cho cả hai ngôn ngữ. Áp dụng cho từng bản Long và từng Short. Tên kênh tiếng Anh là **Slice of Science**.

- Trong `metadata.md` của từng video, giữ phần tiếng Việt và thêm mục `YouTube Studio · English` có hai khối dễ sao chép riêng cho **Title** và **Description**. Viết theo bản dựng cuối. Tiêu đề đặt câu hỏi cụ thể mà video trả lời, dài tối đa 100 ký tự. Mô tả giữ đúng số liệu, điều kiện, nguồn, ghi công và mốc chương thực tế. Short giới thiệu đúng video dài liên quan.
- Lưu `captions/<mã-video>.srt` cho tiếng Việt và `captions/<mã-video>.en.srt` cho tiếng Anh cạnh nhau trong thư mục của chính video. Dịch từ phụ đề hiển thị đã chốt theo bản thu. Có thể chia lại câu tiếng Anh để dễ đọc, giữ mốc đầu và cuối của câu nói. Soát tên riêng, thuật ngữ, đơn vị, phủ định và mức độ chắc chắn.
- Đọc lại hai khối đăng độc lập, kiểm tra SRT UTF-8, số thứ tự và thời gian tăng dần, không chồng cue, không vượt độ dài MP4. Xuống dòng theo cụm nghĩa và xem ở khổ dọc với Short. Khi thay lời hoặc đổi bản dựng, so lại cả hai ngôn ngữ.
- Nếu làm thumbnail cho cả hai ngôn ngữ, giao một JPG mỗi ngôn ngữ theo khổ của video, `thumbnail-v2.jpg` và `thumbnail-v2.en.jpg`. Giữ nhận diện của series và ghi đúng tên các tệp trong metadata.
