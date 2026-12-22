# Luật và đường dẫn Video-Studio

Cho kênh **Lát cắt khoa học**, đối chiếu AGENTS.md ngày 08/12/2026. Bản này chỉ đường và nhắc chốt dễ sót; đọc AGENTS/SERIES hiện hành, không thay luật nguồn. Trả lời tiếng Việt, xưng **em**, gọi **đại ca**.

## Nguồn phải đọc

Lấy gốc dự án từ workspace có `AGENTS.md` và thư mục skill từ `SKILL.md` đang dùng. Trên máy đã kiểm ngày 21/12/2026, hai thư mục này lần lượt là `D:/Quyetnm/Dev/VideoStudio` và `D:/Quyetnm/Dev/VideoMaker`.

1. `AGENTS.md`, `branding/NHAN-DIEN-KENH.md` (Cố định).
2. `films/<series>/SERIES-*.md`: Khuôn dựng chung, Metadata và mục chốt về sau.
3. Engine AGENTS, DIRECTOR, TECHNIQUE, toàn bộ STYLE.md cả Pitfalls.
4. Skill chính, lemo-opuscar/voice/lessons; Kaggle thêm kaggle-voice và `docs/voicestudio-omnivoice.md` của repo.
5. Tập chuẩn. **Cơ thể bạn:** ct01/ct02 nhận diện, ct04 bản 07/11 tooling; không lấy ct03/bản đầu ct04. **Bí mật đồ quen:** §13 SERIES chốt Mid-century Cartoon thay Risograph §8; dùng kit được duyệt, không chép tay lỗi dq03.

## Luật dễ bị mẫu cũ ghi đè

| Chủ đề | Quy tắc |
|---|---|
| Giọng | Bản Đại ca giao là mặc định; OmniVoice/Kaggle chỉ trong phạm vi đã cho phép, không quyền clone/đổi giọng bất kỳ. VieNeu Thiện Minh là dự phòng chỉ định, vẫn cần cho phép đổi |
| Lời | Khẩu ngữ Việt tự nhiên, không văn dịch; số gửi model bằng chữ, cách đọc riêng qua lexicon tập |
| Mở đầu | OmniVoice đọc câu đầu ở nhịp thường. Lấy thời gian bìa theo bản thu. Xem tiêu chí nhịp và chọn take ở [voice.md](voice.md) |
| Hài | Không tag cảm xúc; tối đa hai gag có lời, không chỉ tiêu. Câu riêng, đọc tỉnh bơ, pause 0,6–0,8 giây trước; không đùa trong câu số liệu chính |
| Độ dài | Short dọc 1–3 phút cả đuôi, phim dài 16:9 tối thiểu 8 phút. Không kéo phút bằng nghỉ/đọc chậm; kiểm phân loại nền tảng riêng |
| Timing | Giữ bản thu liên tục, không đẩy đầu câu theo phách. Phụ đề/nhạc bám giọng; công khai mốc từ nội suy OmniVoice |
| Tương tác | Tùy chọn, dễ làm, giới hạn trung thực, mời pause nếu cần. Không điện/pin/nhiệt nguy hiểm/keo trên da; chưa thử thì ghi rõ hoặc bỏ lời mời |
| Nhận diện | Giữ font/cỡ/màu/tọa độ/cách ghi tập; so bìa/cuối cạnh chuẩn. Thước đo chỉ hiện khi đại lượng thay đổi |
| Bàn tay | Rõ lòng bàn tay, ngón cái, nhóm ngón, cổ tay; tay găng có cổ tay áo. Kiểm màu và silhouette đen ở 50%; không dùng ngón trần dq03 |
| Giải phẫu | Không cắt/mổ người/động vật, zoom xuyên vào. Đối chiếu hình nguồn: kết nối, van, chiều dòng; “minh họa” không miễn lỗi |

## Hình, tiếng, render

- Dọc 1080×1920: phụ đề một dòng y 1428–1500, nội dung chính kết thúc khoảng y 1410; tránh 220 px trên/420 px dưới. Frame 0 là bìa câu hỏi. Thông số chi tiết lấy từ series.
- Risograph khi áp dụng: giấy trơn, một mảng đặc/shot; tối đa hai bản mực/vùng, một tint; khối tint ≥0,4 hoặc knock-out, nét ≥18 px, nhãn ≥42 px; không tint nhạt kín khung. Không áp bảng mực riso lên Mid-century Cartoon.
- Máy chuyển ít nhất hai giây, không quyết lại từng frame, không zoom đổi chiều. Khuỷu tay bẻ ra ngoài, tay thả gần thẳng, bàn tay ngang hông.
- Với series lai 3D PBR và 2D Graphite, cộng thời lượng theo shot, tính cả 3D lồng HUD. Long nhắm 45–55% 3D, mỗi chuỗi 2D tối đa khoảng 60–75 giây. Short cần ít nhất 45% 3D, mỗi chuỗi 2D tối đa 25 giây. Dùng chuyển động để thể hiện cơ chế.
- Với phim 3D ModernGL hoặc Blender, giữ [cách xuất của tập chuẩn](canh-3d-va-am-thanh.md#xuat-3d). *Dấu vết vũ trụ* tiếp tục dùng ModernGL → RGB → FFmpeg/libx264.
- Với HTML/Canvas/WebGL tương thích, dùng [seek2mp4](seek2mp4.md) ở QP 14, QP 10 cho cảnh nhiều chi tiết. Khi nối đoạn và thêm tiếng, giữ nguyên video bằng `-c:v copy`. Nếu vượt mục tiêu dung lượng, báo số đo và giữ mức QP đã duyệt.
- Đường dự phòng dùng PNG → `libx264 -crf 0 -pix_fmt yuv444p`; giao một lần `-preset slow -crf 19..20 -tune grain -pix_fmt yuv420p`, AAC 256k. Không thêm grain mux; hình/hạt 12 fps, lệch bản in cố định shot khi style áp dụng. Mục tiêu dưới 20 MB/90 giây, đo thực tế.
- Nhạc mới, foley đúng vật liệu, hai khoảng hút lặng; giọng hơn nhạc khoảng 10 dB, master −14 LUFS, true peak ≤−1,2 dBTP **đo MP4**.
- Tiếng lát cắt `branding/sound/lat-cat.wav`; thiếu thì `films/Co the ban/Code/ct03/out/lat-cat.wav`, không tự soạn lại.
- Sau “Đây là Lát cắt khoa học.”, thêm dòng riêng “Hãy đăng ký kênh để biết thêm nhiều kiến thức thú vị.” Tính đuôi từ cuối lời mời đăng ký theo định dạng, dọc khoảng hai giây, phim dài YouTube 5,5 giây, chương ghép 2,2 giây; nhạc tắt hẳn cuối.
- Review PNG mỗi 1–2 giây và quanh chuyển cảnh, xem từng ảnh 50%; TEXTS mọi frame không lỗi, glyph font thật, timing `estimated:false`, báo cáo hash đúng nguồn sau sửa. Chỉ render cuối khi sạch lỗi.
- Windows: timeout render/đóng Chrome, chỉ dừng tiến trình lượt mình. Đủ segment thì concat; hỏng moov mà còn lossless+mix thì mux lại. Chép mix.py phải soạn lại cue/foley.

## Giao và giữ file

`films/<series>/tap-NN/`: `<mã-tập>.mp4`, poster.jpg/cover.png khung 0, `captions/<mã-tập>.srt` và `captions/<mã-tập>.en.srt`, TREATMENT, FACTS, CREDITS, metadata, technical-review. Không SRT cạnh MP4. Metadata đủ khuôn, không chi tiết đã cắt; công cụ sinh chỉ cập nhật tập đang làm.

Giữ `.env`, audio, `out/`, segment, preview và mọi MP4 thành phẩm ngoài Git, kể cả Git LFS. Giữ nguyên ct01/ct02 khi làm tập khác. Báo file/dài/nặng/kiểm đã làm và chưa làm; ghi “chưa ai nghe kiểm” khi chưa có người nghe.

Luật mới ghi đúng mục AGENTS kèm ngày/lý do; luật series ghi SERIES. Cập nhật reference liên quan để không tiếp tục chỉ sang luồng cũ.
