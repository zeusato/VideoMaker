# Trạng thái công cụ video-ai

Đối chiếu mã và tài liệu dự án ngày 09/11/2026. Tách công cụ có trong skill với tooling riêng Video-Studio; cập nhật hướng dẫn không có nghĩa đã chạy lại render/TTS.

## Đã có và đã dùng trong dự án

- Engine lemo-opuscar, render(t), Windows setup, chọn style, font, normalize, lời/cue, xuất phụ đề; ví dụ lịch sử Lãi kép 43 giây.
- Video-Studio đã có phim dọc, nhiều cảnh, khuôn series, render PNG/lossless, review ảnh dày/TEXTS, AAC256 và kiểm MP4. Không còn đúng khi nói “chưa dựng phim dọc nào”.
- Luồng OmniVoice/VoiceStudio/Kaggle từng câu, lexicon/pace, guard khóa/hàng đợi ở bộ Bí mật đồ quen. Runner riêng dq05 có receipt/hash; đọc giới hạn thực trong references/kaggle-voice.md.

- Bộ công cụ dựng mecha `skills/video-3d/kit` (23/12/2026): đã dựng trọn một mecha 49 m và mẫu nhỏ 12 m đi kèm, từ ảnh ba góc tới GLB, tệp Blender và trình xem ngoại tuyến. Chạy trên Windows 11, Blender 4.5.10.

## Giới hạn còn lại

- `scripts/voice.mjs` vẫn đặt câu theo VO: Video-Studio sinh VO theo offsets thật bằng tooling từng tập; không dùng VO mẫu theo phách.
- `templates/build.sh`, `templates/timeline.js`, `examples/lai-kep` là mẫu lịch sử, chưa chuyển thành preset sản xuất mới. Dùng build tập chuẩn thay vì mặc định chúng đã được nâng cấp.
- Runner chung chưa đủ kiểm receipt/hash trước join; runner dq05 là công cụ local riêng, chưa phải runner tổng quát được phân phối. Không hứa máy mới có `work/dq05-voice`.
- OmniVoice không tự có forced alignment từng từ; provenance phải ghi nội suy khi áp dụng. ASR không chứng minh đã nghe kiểm.
- API ElevenLabs trả phí, setup trên máy sạch, style chưa dùng và hiệu năng máy khác phải kiểm đúng môi trường; không suy từ thử nghiệm cũ.

Khi phát triển tiếp, ưu tiên hợp nhất runner có guard/receipt và template giọng liên tục. Không đổi core/styles vendor hoặc dùng việc này làm lý do tạo giọng/render ngoài yêu cầu.
