# Papercraft Pop-up Diorama (`papercraft-diorama`)

Style riêng của skill (house style), không nằm trong lemo-opuscar. Bộ nghề lấy từ papercraft (`vendor/papercraft/`, MIT, ghim commit ở `vendor/papercraft/UPSTREAM.md`). Render, giọng, nhạc, phụ đề vẫn đi qua lemo như mọi style khác.

## 1. Bản chất

Một trang in phẳng gấp dựng thành một thế giới giấy dày đặc, nhìn từ bên trong qua ống macro. Mỗi vật là thẻ giấy bìa có độ dày, in như một collage nhiều lớp, dựng lên quanh bản lề, có vọt nhẹ rồi lặng. Bóng mềm nhuộm theo màu của thế giới. Vùng nét tilt-shift hẹp. Không có chân trời, bàn hay mép sách trong khung.

Khác các style giấy có sẵn:
- `paper-popup` (lemo): sách pop-up đặt trên bàn thật, HDRI, nhân vật giấy phẳng viền trắng.
- `papercut-red`, cắt giấy màu Việt (Mười hai con giáp): giấy cắt phẳng 2D, hình đến từ phần bị cắt đi.
- Style này: đất in tràn khung, cấu trúc gấp thật (chữ thập, hộp, lăng trụ, bậc thang), ống macro nhìn xuống.

Hợp với: nơi chốn, cảnh quan, hệ sinh thái, công trình và quá trình diễn ra trên một vùng đất (đập, làng, rạn san hô, núi lửa). Kém với: vi mô (tế bào, phân tử), biểu đồ số liệu, trang nhiều chữ.

## 2. Luật gốc: đọc trước khi dựng

Luật chất liệu, ánh sáng, ống kính, bảng màu và chuyển động là `vendor/papercraft/PAPERCRAFT.md` §1 (12 luật) và §6 (danh sách cấm). Đọc theo bảng định tuyến §4 của file đó, không đọc cả bộ `references/`:

| Việc | Đọc |
|---|---|
| Phim (bắt buộc) | `references/motion.md` §11, `references/formats.md` §2, §5 |
| Dựng vật | `references/structures.md` 0–4, `references/procedural-art.md` 3 |
| Ánh sáng, màu | `references/look.md` 8b, `references/palettes.md` 3, `assets/lights.json` |
| Đời sống cảnh (chim, khói, mưa) | `references/motion.md` §12, `lib/paper-life.js` |

`assets/examples/` và scene mẫu của template là thế giới đồng quê của tác giả: chỉ đọc để hiểu cách viết, không lắp lại. Ảnh `assets/gallery/` là chuẩn chất lượng, không lấy nội dung.

## 3. Luật kênh đè lên luật gốc

Luật dự án và `branding/NHAN-DIEN-KENH.md` thắng mọi mặc định của papercraft.

| Mục | papercraft nói | Kênh làm |
|---|---|---|
| Chữ ở 1/3 dưới | cấm | Phụ đề ở dải thấp nhất an toàn: đáy y = 1.500 trên khung 1080×1920 (overlay 2D trong `scene.js`) |
| Khung 0 | 0,5–1 s trang in phẳng | Khung 0 là ảnh bìa: câu hỏi in to trên một thẻ giấy, wordmark nhỏ; trang phẳng vẫn được nhưng phải đọc được như hình đại diện |
| Màu | bảng màu theo chủ đề | Giữ, nhưng hổ phách `#d99a2b` chỉ dành cho nhát cắt, phần bên trong và con số đắt nhất |
| Khoảnh khắc nhìn vào bên trong | không có | Hộp gấp mở một mặt, hoặc một nhát cắt viền hổ phách tách đôi vật; con vật thì đẩy máy vào, không cắt |
| Âm thanh | tiếng giấy dưới nhạc 16–20 dB | Giọng dẫn; tiếng giấy ≥ 10 dB dưới thoại, thưa; có tiếng lát cắt `branding/sound/lat-cat.wav` |
| Nhạc | felt piano của kit | Được dùng `lib/paper-music.js` hoặc nhạc của series, theo cue map |
| Xuất video | `capture.py` | Bản cuối qua lemo (`video.mjs`, `mux.sh` với `LEMO_COLOR=bt709`). `capture.py` chỉ để thử nhanh |
| Chữ trên hình | chữ giấy cắt trên thẻ | Giữ; ít chữ (video ngắn chỉ câu hỏi bìa, phụ đề, nhãn cần thiết) |

## 4. Kỹ thuật dựng

- Khởi tạo: `node "$SKILL/scripts/papercraft.mjs" init films/<series>/Code/<tập>` chép `papercraft/` (lib, three r187 cục bộ, harness có bản vá, `lemo-bridge.js`) và `index.html` + `scene.js` mẫu. Mọi thứ nằm trong thư mục phim vì lemo chỉ phục vụ thư mục phim ở `/@film/`.
- `scene.js`: `createHarness({ autoOpen: false, roam: true, ... })`, dựng thế giới, đặt mốc bằng `H.cue(t, fn)` (`H.setOpen`, `H.fold`), máy quay bằng `H.setCameraController`, ánh sáng đổi bằng `H.mixMood`, rồi `H.start()` và cuối cùng `lemoBridge({ dur, fps, overlay, texts })`.
- `lemoBridge` cung cấp `DUR`, `render(t)`, `EV` (tiếng giấy, `type: 'paper-flap' | 'paper-step'`), `TEXTS`, `READY`. `render(t)` tất định: mọi khung đi qua đúng các bước 1/fps, nên render chia luồng ra kết quả giống từng pixel với render một mạch (đã kiểm 07/12/2026). `fps` trong `scene.js` phải bằng `--fps` khi render.
- Overlay chữ là một canvas 2D chồng lên WebGL. `video.mjs` của lemo chụp cả trang nên overlay có trong khung. Bộ render riêng nào đọc thẳng canvas WebGL thì phải tự ghép overlay.
- Không trộn `/core/three/*` của lemo (three 0.170) vào trang này: hai bản three trong một trang sẽ hỏng. Dùng ống kính và hậu kỳ của papercraft.
- Khổ: viewport do lemo đặt (`--size 1080x1920`). Harness tự giữ ống kính theo cạnh ngắn; khung dọc đưa máy lại gần (`view.closer`).

## 5. Chuyển động

Theo `references/motion.md` §1–§5: giấy xoay quanh nếp gấp, dựng lên nhanh, vọt 8–15 %, rung 2–3 nhịp, lặng sau khoảng 1 giây; gập xuống mềm hơn; các phần lệch nhau 0,05–0,1 s; không phóng to, không mờ dần. Mỗi cảnh tối đa một chuyển động máy. Chỉ cảnh đầu dựng từ phẳng hoàn toàn; các cảnh sau mở ra đã dựng sẵn và đang sống.

## 6. Hiệu năng (đo 07/12/2026, máy nhà)

Cảnh mẫu thưa (16 thẻ), 1080×1920, 30 fps, 3 luồng: 10 giây (300 khung) render trong khoảng 25 giây; ảnh tĩnh khoảng 0,1 s/khung. Thế giới thật đặt 100–250 vật nên sẽ chậm hơn, và mỗi lần nạp trang build mất vài giây (`buildMs` trong console). Đo lại trên cảnh thật trước khi hẹn lịch render; phim dài đọc mục "Render khung hình" trong `references/lessons.md`.

## 7. Lỗi hay gặp

- Thẻ giấy bị cắt mất phần vẽ: đường cắt (`pts` của `H.popup`) phải bao trọn mọi lớp in; lớp vẽ ra ngoài đường cắt sẽ mất (lần thử đầu mất mái nhà).
- Phụ đề tràn khung: ngắt dòng theo bề rộng (mẫu trong `scene.js` đã làm).
- Dùng `__papercraft.step()` thay `advance()`: bước gộp lệch thời gian ở mức sai số làm tròn, cue rơi đúng ranh giới sẽ lệch một khung giữa các khúc render.
- Lấy `harness.js` từ upstream: thiếu `advance()`/`draw()`, cầu nối báo lỗi ngay.
