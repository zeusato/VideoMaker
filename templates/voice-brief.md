# Bản hướng dẫn đọc: "<Tên phim>" (khoảng <N> giây)

> Mẫu cho nhánh bản thu ElevenLabs, không tự gọi TTS. Chỉ dùng `[pause]`, không tag cảm xúc; số trong lời phải bằng chữ/đã soát lexicon. Tốc độ theo nội dung và quyết định trước thu, không kéo nhanh MP3 đã giao. Tag `[pace N]`/`[pause N]` của parser OmniVoice không dán vào ElevenLabs.

**Dán vào:** ElevenLabs → Text to Speech (giao diện web)
**Giọng:** `<VOICE_ID>`
**Model:** Eleven v3
**Cài đặt:** Stability khoảng <50–60>%, Speed 1.0
**Tải về:** MP3, lưu thành `films/<tên>/audio/full.mp3`

## Cách đọc

<Tính cách giọng theo style, ví dụ: điềm tĩnh, chính xác, câu ngắn, như người dẫn phim tài liệu.>

- <Câu xoay chuyển: đọc thế nào.>
- <Câu cần dừng: dừng ở đâu.>
- <Câu kết.>

## Văn bản để dán

Copy **nguyên văn** file `films/<tên>/narration.txt`. Không thêm, không sửa chữ: bộ căn thời gian sẽ báo lỗi nếu bản thu khác văn bản.

## Kiểm tra trước khi tải

- Đủ <số> đoạn, không sót, không thêm chữ.
- Số đọc đúng: <liệt kê các số khó>.
