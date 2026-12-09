# Giọng đọc và timing

Đối chiếu quy tắc giọng Video-Studio đến 02/12/2026. Luật workspace và phạm vi giọng đã được Đại ca cho phép quyết định nhánh; không đổi giọng chỉ vì hết credit.

## Luồng chung

```text
script/spec + lexicon → lời không chữ số → bản thu hoặc TTS được phép
→ kiểm đúng lời/nguồn take → ghép giọng liên tục → mốc câu/từ
→ VO/cues → hình, phụ đề, nhạc bám giọng → kiểm WAV và MP4
```

Tách ba việc: có nguồn tiếng thật, lời đúng, timing chính xác đến cấp nào. WAV không chứng minh đúng lời; `estimated:false` không chứng minh forced-align từng từ.

## Chọn nguồn

- **Bản ElevenLabs Đại ca giao** (`audio/full.mp3` hoặc file trong script): giữ lời/nhịp, không tự gọi TTS. Video-Studio bỏ cách đưa câu lên lưới nhạc vì đã chèn gần 20 giây nghỉ ở ct05 (07/11/2026).
- **ElevenLabs API:** chỉ khi được phép. `scripts/eleven.mjs`, `voice.mjs` hỗ trợ timestamps/alignment; kiểm model, giọng, quyền tài khoản lúc dùng. Lỗi 402 Voice Library gói Free trong thử nghiệm cũ không bảo đảm tài khoản hiện nay giống nhau. Alignment cũng có thể hết quota.
- **OmniVoice qua VoiceStudio/Kaggle:** trong phạm vi cho phép cho tập/giọng/mẫu/nơi upload. Đọc [kaggle-voice.md](kaggle-voice.md) trước mỗi lượt Kaggle, cả redo. Có sẵn mẫu không đồng nghĩa được upload tùy ý.
- **VieNeu dự phòng của Video-Studio:** v3 Turbo, giọng Thiện Minh; venv máy này `D:/Dev/Video AI/vieneu-venv`, mẫu `films/Co the ban/Code/ct10/tools/`. Chỉ đổi khi Đại ca đã cho phép; ghi nguồn vào CREDITS/metadata.
- Edge TTS từng dùng nháp, không tự dùng làm giọng kênh.

Không in key/đọc `.env` vào chat. Khi cần xác minh giấy phép cho phát hành cụ thể, đọc bản hiện hành; ghi chú giấy phép cũ của VoiceStudio không phải kết luận pháp lý hiện tại.

## Lời và nhịp

- `ref_text` khớp mẫu **từng chữ**. Không đưa file dài để app tự cắt/đoán lời. Mốc căn cũ có thể lệch; ct06 từng lệch khoảng 0,7 giây.
- Một take một câu; có thể batch nhiều câu độc lập. Đưa cả đoạn một lượt đã gây lặp/thừa từ, trôi nhịp.
- Tham số thử nghiệm kênh: 4,6 âm tiết/giây, khoảng 0,37 giây mỗi dấu phẩy/hai chấm. Đây là tham số tổng hợp, không phải tốc độ ép WAV đã thu. Mẫu 9 giây/8 bước từng được duyệt cho máy nhà; Kaggle dùng 9 giây/32 bước.
- Dùng script Python gọi VoiceStudio; truyền tiếng Việt trực tiếp qua `curl` Git Bash từng hỏng dấu. Subprocess curl do Python truyền đối số là cách đã dùng.
- Lexicon từng tập áp cách đọc riêng. `voice_lines.py` của **Bí mật đồ quen** dừng nếu còn chữ số. Soát `job.items[].text`; không giả định bản Cơ thể bạn cũ có cùng kiểm tra.
- ElevenLabs chỉ dùng `[pause]`. Với OmniVoice, câu mở đầu giữ `pace: 1.0`, nghỉ 0,28–0,35 giây trước câu hai. Bìa theo giọng thật. Khi Đại ca yêu cầu thoại thử cảm xúc, tra mục “Cảm xúc và thoại nhân vật” trong `docs/voicestudio-omnivoice.md` cho đúng tag và mẫu giọng của vai.
- Theo [quy tắc lời Việt](vietnamese.md), ghép lời gửi model và lời hiển thị bằng ID câu. Với giọng Quang, ưu tiên bản ElevenLabs cho câu chào và lời mời đăng ký. Nếu thiếu bản đó thì ghi câu cần thay trong `technical-review.json` khi dùng tạm take OmniVoice.
- Gag đọc tỉnh bơ, tách câu, nghỉ thiết kế 0,6–0,8 giây trước gag. Tối đa hai gag có lời, không phải chỉ tiêu. Không cộng pause hai lần ở join và local-voice.

## Soát take

Whisper nhận âm thanh, không gợi ý trước kịch bản. So với lời thực gửi model, giữ phủ định, đặc biệt **“không”**. Bộ so cũ lọc từ chỉ số: có thể điểm cao dù đọc sai số; đọc transcript/kiểm số riêng. Điểm 0,97 hay 1,00 không chứng nhận cách phát âm hoặc độ giống giọng.

Đo `interior_pauses` và so với dấu câu. Loại take ngắt từ 0,25 giây giữa cụm không có dấu câu hoặc bị cắt cụt âm cuối. Câu có số cần hai seed và người nghe kiểm riêng trước khi chốt.

Chỉ sửa câu lỗi. Lời/lexicon/pace đổi thì bản cũ không còn là ứng viên tự động; `pick_takes.py --fresh` của Bí mật đồ quen hỗ trợ trường hợp đó. Kiểm job nó chọn vì bản này tìm job mới nhất theo mtime. Không chọn take chỉ vì mới nhất/hòa điểm. Giữ bản cũ để so; không báo “đã nghe” khi chỉ ASR.

## Ghép và căn thời gian

1. Xác minh mã tập, lời, phiên và hash trước nhập take; Kaggle theo [kaggle-voice.md](kaggle-voice.md).
2. `voice_lines.py join` tạo `lNN.wav`/`lines.json`. Tập có `sentence-spans.py` thì chạy sau join để đo mốc câu và kiểm hash/waveform. `local-voice.mjs` ghép nguồn liên tục và ghi provenance.
3. Sinh `VO` từ offsets thật bằng công cụ tập chuẩn rồi chạy skill `voice.mjs`. Hướng dẫn mới **không tự sửa hành vi code cũ**. Không dời câu theo phách/kéo phụ đề bằng im lặng.
4. ElevenLabs: cache đúng audio/text, kiểm forced alignment và số từ; không dùng ước tính để giao.
5. OmniVoice: mốc dòng/câu đo trên WAV; mốc từ có thể nội suy trong từng câu, không rải vào gap. Ghi `forced_alignment:false`, phương pháp và SHA-256 giọng ở alignment provenance/technical review.
6. So nguồn và stem sau mix: không thêm im lặng nội bộ, mất âm đầu/cuối, đổi tốc độ. Timing thay thì dựng lại caption và review liên quan.

Bỏ câu đã thu: `~` đầu dòng script, vẫn căn bản thu/cache, loại khỏi phim theo **id `lN`**, không theo vị trí mảng. Metadata bỏ chi tiết đã cắt.

## Mix và giao

Mẫu mix: high-pass 90 Hz → nén → giọng cao hơn nhạc khoảng 10 dB, nhạc duck khi nói. Soạn lại cue/foley theo tập. Master −14 LUFS, true peak ≤ −1,2 dBTP trên MP4 AAC 256k. Đuôi theo loại phim/series, nhạc tắt hẳn cuối. Chưa có người nghe thì ghi **“chưa ai nghe kiểm”**.
