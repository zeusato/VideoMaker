---
name: video-ai
description: Tạo, lưu và kiểm mô hình 3D, GLB, mẫu in, cảnh phim, tài sản game và học liệu tương tác. Sản xuất và sửa video bằng code với lemo-opuscar, lời Việt, giọng, phụ đề, nhạc và foley, từ kịch bản đến MP4. Dùng cả khi dựng và sửa chuyển động người, động vật hoặc sinh vật bằng rig, IK hay mocap. Dùng khi dựng hoặc sửa Long/Short, làm bìa, chuẩn bị phát hành hay audit kênh Lát cắt khoa học. Hỗ trợ bản thu ElevenLabs và luồng OmniVoice/VoiceStudio/Kaggle đã được cho phép; đọc luật dự án trước khi chọn giọng hoặc dựng.
---

# Video AI — từ yêu cầu tới video thành phẩm

**Lát cắt khoa học · Khi giao metadata hoặc phụ đề:** chuẩn bị gói Việt–Anh cho từng Long và từng Short theo [quy tắc phát hành song ngữ](references/phat-hanh-song-ngu.md).

Skill là lớp quy trình trên **lemo-opuscar**: tiếng Việt, giọng và timing, Windows, kiểm trước render và bài học sản xuất. Engine giữ phần đạo diễn, style, render và âm thanh. Trạng thái công cụ nằm trong [ROADMAP.md](ROADMAP.md); không coi ví dụ cũ là khuôn sản xuất hiện hành.

## Chọn phần việc

- Thiết kế nhân vật mới, chỉnh riêng đầu, giáp hoặc phụ kiện theo [hướng dẫn ảnh nhiều góc](skills/video-3d/references/character-design.md). Với rig cứng và thư viện hành động, xem [gắn xương và kiểm trên bản bake](skills/video-3d/references/rigid-motion.md).
- Dựng, sửa, lưu hoặc xuất mô hình theo [video-3d](skills/video-3d/SKILL.md). Tra kho 3D của dự án trước khi dựng. Khi thiết kế mới hoặc đổi ngoại hình, [tạo và chốt ảnh mẫu 2D trước khi dựng lưới](skills/video-3d/SKILL.md#chốt-tạo-hình-2d-trước-khi-dựng-3d). Chọn nhánh theo đầu ra. Khi đổi máy hoặc cân nhắc Unreal Engine, [kiểm bản cài, cấu hình và cách tải Unreal](skills/video-3d/references/unreal.md) trước khi chọn bộ dựng. Nếu chỉ làm mô hình, game hoặc học liệu, bỏ qua các bước chọn phong cách phim, giọng và phát hành. Với nhiều đầu ra, dùng chung bản nguồn và kiểm từng bản xuất.

- Làm poster, ảnh bìa hoặc thumbnail theo [hướng dẫn hình bìa](references/posters-and-thumbnails.md). Riêng Codex dùng thêm skill `imagegen` cho ảnh raster.
- Audit kênh, khảo sát xu hướng, tối ưu tiêu đề, lịch đăng hoặc lên khung mùa theo [hướng dẫn nghiên cứu và phát hành](references/publishing-and-discovery.md). Với yêu cầu chỉ liên quan đến phát hành, đi thẳng vào phần đó.
- Với tập bám tin thời sự, đọc [quy trình làm phim thời sự](references/thoi-su.md) trước treatment để kiểm thời hạn dữ kiện, nguồn tư liệu và lời đọc.
- Khi ghép tư liệu quan sát, ảnh lưu trữ hoặc cảnh Flow với đồ họa theo lời dẫn, đọc [Ảnh tham chiếu và đồ họa động](references/anh-tham-chieu-va-do-hoa-dong.md) trước khi chia cảnh, kể cả khi dựng lại từ voice có sẵn.
- Khi tạo hình hoặc làm chuyển động người, động vật, sinh vật hay nhân vật có khớp, đọc [Giải phẫu và chuyển động](references/giai-phau-va-chuyen-dong.md) trước khi chia cảnh hoặc gắn xương. Tìm mẫu chuyển động thật, xác định điểm chịu lực và thử động tác ở máy cố định. Với thú bốn chân, thử riêng từng chi và hàm trên da trần trước khi phủ lông. Khi nhân vật còn cứng, so [hành vi và chuyển động theo đà](references/giai-phau-va-chuyen-dong.md#hành-vi-và-chuyển-động-theo-đà) với [ví dụ chó Mây trắng](examples/may-trang/README.md). Với Blender, dùng [cách đo tiếp xúc và kiểm khớp](references/kiem-chuyen-dong-blender.md) khi cần kiểm trượt, xuyên nền, gập hoặc đổi tỉ lệ.
- Dựng mecha, robot hoặc giáp cứng từ ảnh nhiều góc thì đọc [kinh nghiệm dựng mặt cứng](skills/video-3d/references/hard-surface.md) rồi khởi tạo dự án bằng [bộ công cụ có mẫu chạy sẵn](skills/video-3d/kit/README.md).
- Với mecha, nhân vật lắp từ cụm cứng hoặc khi chuyển mocap sang rig khác, đọc [cách kiểm khớp cơ khí](skills/video-3d/SKILL.md#khớp-cơ-khí-và-chuyển-động-từ-thư-viện). Khi có tên hành động hoặc clip mẫu, xem [cách lấy chuyển động và xử lý lỗi tiếp xúc](references/video-to-motion.md). Khi làm tiếp Lạc Phong, mở [bản chính song kiếm và cách thử động tác](examples/lac-phong/README.md). Phân biệt tạo dáng tĩnh, chuyển dữ liệu lên rig đích và kiểm cả đoạn sau khi bake.
- Khi dùng model bên ngoài để phản biện, đọc `docs/api-claude-gpt.md` trong workspace trước khi gửi nội dung theo phạm vi được phép.

## Đọc đúng bối cảnh trước

- Đọc `AGENTS.md` của workspace. Với kênh **Lát cắt khoa học**, theo thứ tự mục 0: nhận diện → kế hoạch series (cả cập nhật sau cùng) → engine và toàn bộ STYLE.md → reference của skill → tập chuẩn. [references/video-studio.md](references/video-studio.md) chỉ đường; luật trong repo là nguồn hiện hành.
- Yêu cầu người dùng và luật dự án ưu tiên hơn ví dụ/template trong skill. Không đổi giọng, style, nhận diện hoặc thời lượng vì mặc định của mẫu.
- `SKILL` là thư mục chứa file này; `LIB` là `<workspace>/vendor/lemo-opuscar`. Phim nằm ngoài `LIB`. Không sửa `core/` hay `styles/` của engine.
- Claude và Codex có thể dùng chung một thư mục skill. Có tên trong danh sách chỉ có nghĩa là được phát hiện; nội dung/reference phải được đọc khi dùng, không tự coi mọi tài liệu đã nạp.

## Nguyên tắc

1. Chất lượng phim xét âm thanh → nhịp → máy quay → đạo diễn, theo `DIRECTOR.md`.
2. **Giọng thật là nguồn timing.** Giữ nhịp bản thu liên tục; hình, phụ đề, nhạc bám giọng. Không đẩy đầu câu lên lưới nhạc, thêm nghỉ theo phụ đề hoặc kéo tốc độ WAV đã giao. Lưới nhạc dùng thiết kế tiếng/chuyển động quanh cue.
3. Treatment trước demo. Demo chỉ để học kỹ thuật, không chép câu chuyện, shot hoặc timeline.
4. Số liệu có nguồn/công thức trong `FACTS.md`; hình/ví dụ minh họa ghi đúng bản chất.
5. Gom lỗi và sửa trước render cuối. Nếu kiểm lại vẫn lỗi thì tiếp tục sửa; không giao lỗi vì đã đủ một vòng review.

## 1. Chuẩn bị và brief

Đọc [references/setup.md](references/setup.md). Workspace đã chạy được thì kiểm phần thiếu, không tự cập nhật vendor/cài lại toàn bộ mỗi tập. Workspace mới dùng `scripts/setup.sh`, `deps`, `assets` theo nhu cầu. Setup mặc định cài commit ghi trong `scripts/lemo.ref`. Setup có thể reset clone do nó quản lý: không chạy lên vendor cần giữ nguyên. Cài công cụ hệ thống trong phạm vi đã được cho phép.

Đọc `$LIB/AGENTS.md`, `$LIB/DIRECTOR.md`, `$LIB/TECHNIQUE.md` và [references/lemo-opuscar.md](references/lemo-opuscar.md). Gom thông tin còn thiếu trong một lượt brief: chủ đề/thông điệp, nơi đăng/khổ, nội dung/nguồn, thời lượng, style, giọng được phép, GPU khi cần 3D, duyệt storyboard. Không hỏi lại điều đã có trong series/phiên làm việc.

- Khổ và vùng an toàn: [references/formats.md](references/formats.md); ghi `SIZE`, `FPS` vào timeline.
- Style đã chốt thì giữ nguyên. Series mới hoặc đoạn thử của kênh chưa chốt style thì mở trang có 3–4 phương án kèm lý do và chờ Đại ca chọn. Công cụ và tiêu chí nằm ở [references/styles.md](references/styles.md), dùng `scripts/styles.mjs` gợi ý theo ẩn dụ; đọc **toàn bộ** `styles/<slug>/STYLE.md`, gồm Pitfalls.
- Trang chọn style còn có các style đi kèm skill và style người dùng lưu ở `~/lemo-my-styles/`. Với style đi kèm, đọc `$SKILL/styles/<slug>/STYLE.md` rồi học kỹ thuật từ template và bộ nghề tương ứng. Riêng [papercraft-diorama](styles/papercraft-diorama/STYLE.md) cần GPU; dùng `node "$SKILL/scripts/papercraft.mjs" init <thư-mục-code>` để khởi tạo từ `vendor/papercraft/` cục bộ.
- Độ dài theo nội dung/brief. Riêng Video-Studio: Short dọc 1–3 phút cả đuôi, phim dài 16:9 từ 8 phút. Ước lượng theo tốc độ từng vai trước khi xin duyệt. Short dẫn về Long thường gọn trong 60–90 giây.
- Key trong biến môi trường/`.env`; không in giá trị, không commit. Không chạy API tạo tiếng chỉ để kiểm skill.

## 2. Treatment và kịch bản

Viết `TREATMENT.md` theo DIRECTOR: ba cấu trúc và lý do chọn, logline, benchmark, shot list với lý do máy quay, beat sheet, cue map, nhạc/foley, thiết kế chữ. Kiểm số liệu vào `FACTS.md` trước thu giọng. Dùng kit/công cụ của tập chuẩn do series xác định.

`script.json` giữ id câu ổn định; cue `{ten_cue}` đứng trước chữ có nghĩa. Tập có `script.spec.txt` thì sửa nguồn đó và sinh lại file phụ thuộc bằng công cụ của tập.

- Với kịch bản của kênh, viết một dòng mạch lập luận rồi soát riêng chứng cứ, trình tự hiểu biết và động cơ ở mỗi bước ngoặt. Cuối kịch bản ghi bảng **Soát logic** gồm câu, lỗ hổng và cách sửa. Khi viết Long, đánh dấu 1–3 lát cắt có thể kể độc lập làm Short.
- Viết lời dẫn liền theo cảnh trước khi tách câu thu. Đọc liền bằng tiếng Việt khi ẩn hình. Ở chỗ chuyển cảnh, kiểm xem người nghe vừa biết thêm điều gì và vì sao họ muốn theo chuyện sang cảnh sau. Kiểm xem từ ngữ có gợi đúng việc đang xảy ra khi nghe bằng tiếng Việt. Gọt câu báo trước và lời rào đón thừa. Làm lượt [soát văn trước khi khóa lời](references/vietnamese.md#viết-lời) rồi đối chiếu FACTS trước khi tạo tiếng.
- **Lời gửi model không còn chữ số.** Viết số thành chữ hoặc dùng `lexicon.json` từng tập, ví dụ `502` → `năm linh hai`; phụ đề có thể giữ chữ số. Không chỉ tin chuẩn hóa chung. Xem [references/vietnamese.md](references/vietnamese.md).
- `scripts/narration.mjs` xuất lời; OmniVoice dùng cả `narration.txt` và `narration-tagged.txt`. Tag điều khiển không được lọt vào lời model đọc.
- Hài/tương tác tùy nội dung, theo giới hạn dự án; không tạo định mức gag hay khoảng chờ giả định người xem đã làm thử.

## 3. Giọng và timing

Đọc [references/voice.md](references/voice.md), chọn đúng nhánh:

| Nguồn | Cách làm |
|---|---|
| Bản thu Đại ca giao | Giữ lời/nhịp, dùng bản thu và cache đúng hash; không tự gọi TTS |
| ElevenLabs API được phép | Kiểm quyền/model hiện có, dùng timestamps/alignment; không tự chuyển từ bản thu sang API |
| OmniVoice/VoiceStudio/Kaggle được phép | Từng câu; Kaggle phải đọc [references/kaggle-voice.md](references/kaggle-voice.md), kiểm hàng đợi, khóa, tài nguyên riêng và provenance |
| Giọng dự phòng | Theo phê duyệt dự án; hết credit không tự đổi giọng |

Với Kaggle, ưu tiên agent tự chạy Run All trong editor, Quick Save kèm output và tải bằng CLI ghim đúng phiên bản vào thư mục run_id. Với T4 ×2, chia câu giữa hai worker và đối chiếu số câu từng GPU trong log. Xem [quy trình Kaggle](references/kaggle-voice.md).

Giữ authorization đã có cho đúng tập/giọng/nơi gửi mẫu, không hỏi lại trong cùng phạm vi. Sửa tài liệu không cấp phép tạo tiếng/upload mẫu mới.

Trong lúc chờ giọng có thể dựng nháp `estimated:true`. Bản cuối cần WAV thật, đối chiếu waveform/gap, `out/cues.json` có `estimated:false`. Với OmniVoice đọc `out/alignment-provenance.json`: mốc câu đo được nhưng mốc từ có thể nội suy; không gọi đó là forced alignment.

`scripts/voice.mjs` vẫn nhận vị trí `VO`. Sinh `VO` từ offsets thực (công cụ `plan-vo.mjs` của tập chuẩn), không chép phách cố định từ `templates/timeline.js`. Overlap thì sửa mapping/cắt phụ đề theo nguồn thật, không tự dời câu một phách.

## 4. Hình và âm thanh

- Sau treatment mới đọc/tải demo. Giữ `render(t)` tất định, `READY`, `DUR`, `EV`, `TEXTS(t)`; mốc hình theo cue/timeline, không gõ thời điểm sự kiện rải rác trong scene.
- Dựng đúng khổ; giữ tọa độ/font nhận diện. Soát bìa, thẻ cuối, chủ thể ở 50%, cả silhouette bàn tay. Đối chiếu sơ đồ giải phẫu/cơ cấu với hình nguồn.
- Với cảnh 3D hoặc cảnh có nhiều lớp âm thanh, đọc [Dựng cảnh 3D và phối âm theo góc máy](references/canh-3d-va-am-thanh.md). Soát vân vật liệu ở cận cảnh và toàn cảnh khi máy chạy. Chọn điểm nghe và ghi mốc chung cho hình, tiếng.
- Nhạc soạn mới theo cue map và bảng âm style, foley đúng vật liệu, hai khoảng hút lặng trước hai cú nhấn. Hạ chọn lọc các lớp che tiếng chính, giữ nền liên tục khi cảnh còn tiếp diễn. Không gián đoạn giọng để đặt cú nhấn.
- Giọng cao hơn nhạc khoảng 10 dB; master −14 LUFS, true peak ≤ −1,2 dBTP **trên MP4**. Luật đuôi/tiếng lát cắt/render: [references/video-studio.md](references/video-studio.md).

## 5. Review, build và giao

Đọc [references/review.md](references/review.md), [references/lessons.md](references/lessons.md). Trước render: PNG mỗi 1–2 giây theo giọng thật và quanh chuyển cảnh, xem từng ảnh; kiểm TEXTS mọi frame, glyph/font, camera, caption, cơ chế và nguồn tiếng. Không còn lỗi. Không tạo sẵn báo cáo đạt.

**Kiểm mọi mối nối trên MP4 cuối, cả Long và Short.** Theo [quy trình chống nháy hình và nhảy phụ đề](references/review.md#kiem-moi-noi), quét cả hai phía của điểm cắt, kể cả cảnh giữ lại. Với câu đang hiện qua điểm cắt, so cả dải chữ trước và sau. Còn cảnh thừa, hòa hình cũ hoặc chữ đổi dòng thì sửa và kiểm lại trước khi giao.

**Phim 3D dựng bằng ModernGL hoặc Blender như *Dấu vết vũ trụ* giữ nguyên [quy trình của tập chuẩn](references/canh-3d-va-am-thanh.md#xuat-3d).** Với ModernGL, tiếp tục dựng hình trên GPU, đọc khung RGB và chuyển cho FFmpeg mã hóa bằng libx264. Không áp QP 14/10, không tự chuyển sang mã hóa GPU trực tiếp hoặc thêm bước nén H.265. Quy tắc này áp dụng cho cả phim dài và Short.

**Mặc định dùng [seek2mp4](references/seek2mp4.md) cho HTML/Canvas/WebGL/Three.js cục bộ tương thích.** Đọc hướng dẫn và chạy `scripts/seek2mp4.mjs`. Dùng **QP 14 mặc định, QP 10 cho trọn cảnh nhiều chi tiết**. Đánh dấu khoảng khung trước khi xuất. Giữ đồng hồ phim liên tục qua mọi lần đổi QP. Ghép hình và thêm âm thanh bằng `-c:v copy`, kiểm bản sau mux.

Giữ build của tập chuẩn cho nguồn khác hoặc khi dự án cần trung gian không tổn hao, GPU không tương thích hay bản thử không qua kiểm tra. Đường dự phòng cho canvas dùng PNG → lossless yuv444p → mã hóa có tổn hao một lần theo luật dự án. Với phim dài và cảnh nặng, đọc mục “Render khung hình” trong `references/lessons.md`. `templates/build.sh` và `examples/lai-kep` là mẫu lịch sử.

Giao theo series: MP4, `cover.png`/`poster.jpg` khung 0, SRT Việt và Anh trong `captions/`, TREATMENT, FACTS, CREDITS, metadata, technical-review. Nếu giao thumbnail quảng bá riêng, lưu master, bản đăng có phiên bản, prompt hoặc manifest và ảnh kiểm cỡ nhỏ theo [hướng dẫn hình bìa](references/posters-and-thumbnails.md). Báo đường dẫn, độ dài, dung lượng, kiểm đã làm/giới hạn. Chưa có người nghe thì ghi **“chưa ai nghe kiểm”**; ASR không thay cho nghe kiểm.

## Chia việc khi được phép

Chỉ dùng agent khác khi yêu cầu/quy định áp dụng cho phép. [references/delegation.md](references/delegation.md) hướng dẫn spec, kit, review; không tự chia agent chỉ vì nhiều cảnh. Mọi agent cùng tài khoản Kaggle vẫn phải dùng khóa chung và kiểm hàng đợi.
