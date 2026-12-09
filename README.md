# VideoMaker: skill `video-ai` cho Claude Code và Codex

Sản xuất video ngắn **hoàn toàn bằng code**, có giọng đọc tiếng Việt, phụ đề, nhạc và tiếng động: đưa một yêu cầu, nhận về file MP4 thành phẩm.

![Lãi kép](examples/lai-kep/poster.jpg)

Skill là lớp quy trình đặt trên thư viện style [lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar). Repo này **không** chứa lemo-opuscar; skill hướng dẫn agent clone thư viện về và dùng nó. Style riêng của skill thì gộp sẵn trong repo, cài skill là có: hiện có `papercraft-diorama` (diorama giấy gấp, bộ nghề từ [papercraft](https://github.com/xikhar/papercraft), MIT, ở `vendor/papercraft/`). Phần skill thêm vào:

- tiếng Việt: chuẩn hoá số và mã cổ phiếu, font, phụ đề;
- giọng từ bản thu ElevenLabs hoặc luồng OmniVoice/VoiceStudio/Kaggle đã được cho phép; giữ bản thu liên tục, hình/nhạc/phụ đề bám giọng;
- chạy trên Windows;
- review, và các luật rút ra từ những lần làm thật.

> Hướng dẫn đã đối chiếu Video-Studio ngày 09/11/2026. Đọc [ROADMAP.md](ROADMAP.md) để phân biệt tooling hiện hành với template/ví dụ lịch sử. Kaggle: [quy trình và giới hạn](references/kaggle-voice.md); luật dự án: [Video-Studio](references/video-studio.md).

## Cài

Máy hiện tại giữ một bản gốc tại `D:/Dev/Video AI/video-ai-skill`. Claude dùng junction `~/.claude/skills/video-ai`; Codex dùng junction `~/.agents/skills/video-ai` tới cùng bản gốc để không lệch hướng dẫn. Codex đọc toàn bộ thư mục skill, reference được mở khi cần; không cần chép engine thành skill thứ hai.

Máy mới có thể clone vào một nơi cố định rồi nối vào thư mục skill của từng host. Codex hỗ trợ thư mục skill qua symlink trong `~/.agents/skills` hoặc `.agents/skills` của repo; nếu chưa thấy cập nhật thì khởi động lại Codex. [Tài liệu OpenAI](https://learn.chatgpt.com/docs/build-skills).

Lệnh lịch sử dành cho Claude:

```sh
git clone https://github.com/zeusato/VideoMaker.git ~/.claude/skills/video-ai
```

Sau đó, trong workspace, nói với Claude Code "chuẩn bị máy để làm video", hoặc tự chạy:

```sh
sh ~/.claude/skills/video-ai/scripts/setup.sh          # kiểm tra Git, Node 20+, Python 3.11+, ffmpeg 7+; tải lemo-opuscar
sh ~/.claude/skills/video-ai/scripts/setup.sh deps     # gói của engine, khoảng 350 MB
sh ~/.claude/skills/video-ai/scripts/setup.sh all      # hoặc một lượt: thư viện, deps, HDRI và 3 bộ nhạc cụ (~1,5 GB)
```

Thư viện nằm ở `<workspace>/vendor/lemo-opuscar`, phim ở `<workspace>/films/<tên>/`. HDRI và mẫu nhạc cụ tải theo style (`setup.sh assets …`). Chi tiết: [references/setup.md](references/setup.md).

- **Mọi máy cùng một engine:** `setup.sh` cài lemo-opuscar đúng commit ghi trong `scripts/lemo.ref` (bản mọi phim đã dựng), không theo `main`. Muốn thử bản mới: `LEMO_REF=main sh …/setup.sh`, soát ảnh tĩnh của một phim đang làm, rồi mới sửa `lemo.ref`.
- **Style riêng gộp sẵn:** `papercraft-diorama` (bộ nghề ở `vendor/papercraft/`, three.js cục bộ) không cần tải gì thêm.
- **Codex:** nối cùng thư mục vào `~/.agents/skills/video-ai` (Windows, PowerShell: `New-Item -ItemType Junction "$HOME\.agents\skills\video-ai" -Target "$HOME\.claude\skills\video-ai"`).

Key ElevenLabs đặt trong biến `ELEVENLABS_API_KEY`, hoặc file `.env` ở thư mục dự án hay thư mục cha. Key cần quyền `text_to_speech` và `forced_alignment`. **Không commit file `.env`.**

## Dùng

Trong Claude Code, ở thư mục làm việc (workspace):

> làm video 45 giây giải thích lãi kép cho người mới đi làm, giọng ElevenLabs `<voice ID>`, gói Free

Agent đi theo [SKILL.md](SKILL.md):

1. Brief: một lượt hỏi, gồm nơi đăng và khổ hình (16:9, 9:16, 4:5, 1:1).
2. Chọn style trên trang trực quan: phim mẫu của 66 style lemo và các style riêng, mô tả tiếng Việt, 2–3 gợi ý cho chủ đề.
3. Viết treatment.
4. Kịch bản có cue.
5. Làm giọng.
6. Dựng hình.
7. Làm âm thanh.
8. Build.
9. Review theo giọng thật, sửa hết lỗi trước render cuối.
10. Giao file.

## Cấu trúc

```
SKILL.md                quy trình chính
references/             cài đặt, lemo-opuscar, chọn style, khổ hình, giọng, tiếng Việt, review, chia việc, bài học
scripts/                setup.sh, env.sh, styles.mjs (trang chọn style), normalize.mjs, lexicon.json,
                        narration.mjs, voice.mjs, eleven.mjs, fonts.mjs, export.mjs,
                        papercraft.mjs (khởi tạo phim style papercraft-diorama)
styles/                 style riêng của skill: STYLE.md, style.json, template/ (papercraft-diorama)
vendor/papercraft/      bộ nghề papercraft gộp sẵn, ghim commit (UPSTREAM.md), three.js r187 cục bộ
templates/              script.json, timeline.js, voice-brief.md, build.sh, TREATMENT.md, FACTS.md
examples/lai-kep/       phim mẫu (mã nguồn, không có audio/video): Data Physicalization, 43 giây
ROADMAP.md              việc cần làm trước khi dùng thật
```

## Ví dụ: `examples/lai-kep`

"Lãi kép": hai người cùng góp 2 triệu/tháng, một người bắt đầu sớm hơn 10 năm. Mỗi miếng là 20 triệu: gỗ sồi là tiền tự góp, xu đồng là tiền lãi. Năm 37 tuổi 9 tháng, đồng vượt gỗ. Đến 55 tuổi: 4,52 tỷ so với 1,52 tỷ. Số liệu là ví dụ minh hoạ tính theo công thức ([FACTS.md](examples/lai-kep/FACTS.md)), không phải khuyến nghị đầu tư.

Dựng lại **ví dụ lịch sử ngoài khuôn Video-Studio** (cần `audio/full.mp3` thu từ `narration.txt`); không dùng mẫu 43 giây/lưới câu này cho tập kênh mới:

```sh
cd <workspace>/films && cp -r ~/.claude/skills/video-ai/examples/lai-kep . && sh lai-kep/build.sh
```

## Giấy phép tài nguyên

- lemo-opuscar: MIT (code), CC BY 4.0 (phim demo của họ).
- papercraft (`vendor/papercraft/`): MIT, Copyright (c) 2026 Shikhar; three.js r187: MIT. Giữ nguyên các file `LICENSE`.
- Font: OFL.
- Mẫu nhạc cụ và HDRI: CC0.
- Chi tiết ở [examples/lai-kep/CREDITS](examples/lai-kep/CREDITS).
