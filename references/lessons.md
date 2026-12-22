# Luật rút ra từ những lần làm thật

Mỗi luật kèm lỗi đã gặp.

## Động tác có lực từ chân và hông · Lạc Phong 06 · 22/12/2026

Ở bản đầu, nhân vật đứng hai chân ngang vai suốt nhát chém. Khi thêm bước phải, bàn tay và chuôi kiếm lại xuyên giáp gối. Dựng chân trụ, chuyển hông và quỹ đạo đạo cụ cùng nhau. Kể cả khi bàn tay đã khớp cán, kiểm lại đường quét lúc hạ người và lúc thu. Xem [các lỗi thường gặp và cách xử lý](video-to-motion.md#khi-động-tác-nhìn-thiếu-lực-hoặc-bị-trượt).

Nếu chỉ có tên động tác, chủ động tìm tư liệu phù hợp. Chọn cách bước, xoay hoặc đứng trụ theo tình huống. Đo lại lúc chạm sàn sau khi làm mượt và xuất. Trong bài này, chân trượt nhẹ giữa hai khung dù từng khung nguyên đạt. Giải cả tư thế ở 120 mẫu/giây cho cảnh 60 fps đã xử lý lỗi đó.

<a id="nhay-hinh"></a>
## Nháy hình và nhảy phụ đề ở mối nối · 21/12/2026

Đại ca phát hiện ở Dấu vết vũ trụ 05, giây 24–25. Bản ghép cắt khỏi nhẫn 3D tại khung 596, làm nhà giả kim từ cảnh cũ lóe lên trước đôi tay. Cảnh cũ vẫn mang đuôi hòa hình. Kiểm riêng phần 3D đã bỏ sót lỗi. Dựng chiếc nhẫn tới hết khung 604, cắt thẳng sang tay ở khung 605 (25,208 giây tại 24 fps) và giữ nguyên tiếng.

Câu “Những nguyên tử vàng trong chiếc nhẫn…” cũng nhảy từ hai dòng sang một dòng vì lớp 3D dùng xuống dòng trong SRT, còn ảnh cũ đã in chữ một dòng. Khớp cả ngắt dòng lẫn đường chân chữ suốt câu. Mỗi khổ có mẫu riêng. Không lấy tọa độ của tập 05 làm mặc định cho series khác.

Ở sáu Short tập 07–09, bản thử dùng chữ 43 px và đường chân chữ ở hàng 1.480. Khung gốc lại dùng 45 px và hàng 1.483. Khi thu nhỏ để xem bảng cảnh, hai bản gần như giống nhau. Cần trích đúng kích thước gốc, thử khớp nét chữ của cùng một câu và kiểm nền, nhất là với câu dài nhất. Đo lại khi đổi nguồn dựng, kể cả trong cùng một series.

Dùng [quy trình kiểm mối nối](review.md#kiem-moi-noi) trước dựng và sau khi ghép. Giữ bằng chứng ảnh của cả vùng hình và vùng chữ.

## Thời gian và timeline

1. **Không có số giây tuyệt đối trong code hình.** Một cảnh từng gõ cứng `OUT_END = 6.7`. Khi có giọng thật dài hơn, dòng xu tắt trước khi kịp chảy về. Mọi mốc phải suy từ cue, `T` trên lưới, hoặc `DUR`.
2. **Cue làm tròn về khung hình.** Mốc 3,6 giây ở 24 fps rơi vào khung 86,4, nên ô "3,6s" trong contact sheet lấy nhầm khung trước cue, trông như hình bị trễ.
3. **Timing theo giọng thật.** Thử nghiệm cũ ước 4,3 âm tiết/giây, thực tế 3,2–3,6; luồng OmniVoice mới dùng tham số khác. Không dời câu một phách để chữa overlap; sinh VO từ offsets thật và so gap/waveform liên tục.
4. **Key máy quay phải theo thứ tự thời gian kể cả khi cue đổi.** Đặt key theo cue (`C.copper + .9`), không theo một mốc `T` cố định có thể nằm trước cue.

## Máy quay và bố cục

5. **Cú chuyển cảnh dài ít nhất 2 giây.** Từ macro kéo ra toàn cảnh trong 0,74 giây trông như video bị giật.
6. **Hai vật so sánh nằm trọn khung**, kể cả đỉnh tháp cao nhất. Tính chiều cao vật rồi lùi máy cho đủ.
7. **Bảng và nhãn không đè lên nhau.** Bảng đếm từng đè lên verdict. Mỗi bảng có vùng `minY`/`maxY` riêng.
8. **Phân biệt chất liệu ở kích thước thumbnail, cả khi nhìn từ bên hông.** Gỗ `#d8b98a` và đồng `#b86b45` dưới đèn ấm nhìn như nhau. Phải dùng gỗ rất nhạt và nhám (`#ecd6ae`, roughness .78) và đồng sẫm, satin (`#a4532f`, roughness .44). Viền thau phải mảnh để không lẫn với gỗ.
9. **Chữ khắc trên vật phải xoay theo máy quay.** Kiểm bằng một khung nhìn thẳng từ trên xuống (`?cam=top`).

## Chữ, phụ đề, giao file

10. **Không để `.srt` cạnh `.mp4`.** Hai lần người dùng thấy phụ đề bị nhân đôi.
11. **Nhãn giữ đủ lâu** (readcheck: số ký tự ÷ 15 + 1,5 giây). Hai nhãn từng chỉ hiện 1,28 và 2,28 giây.
12. Verdict trùng nội dung với phụ đề mà không đủ thời gian đọc thì **bỏ**, đừng cố nhét.

## Số liệu

13. **Kiểm quy ước công thức.** Code mô phỏng ban đầu góp đầu tháng (ra 4,559 tỷ) trong khi công thức FV là góp cuối tháng (ra 4,521 tỷ). Mốc giao cắt từng ghi 39 tuổi, đúng ra là 37 tuổi 9 tháng. Mọi số phải tính ra từ cùng một script và ghi vào FACTS.md.
14. **Làm tròn sang đơn vị vật thể** (1 miếng = 20 triệu) bằng `Math.round` trên giá trị cộng dồn, rồi kiểm tổng có khớp số hiển thị không.

## Quy trình

15. **Treatment và STYLE.md trước, code sau.** Bản đầu tiên (4 cảnh infographic phẳng) bị chê "lởm" vì bỏ qua phần nghề: không nhạc, không foley, máy đứng yên, chỉ chuyển cảnh bằng mờ dần.
16. **Làm nhiều thứ song song khi chờ người:** trong lúc chờ người dùng tạo giọng thì dựng hình bằng timeline ước lượng.
17. **Không xem video trong lúc máy đang render** (sẽ giật, dễ tưởng file lỗi).
18. **Kiểm quyền của API trước khi hứa tự động hoá.** Gói Free của ElevenLabs chặn giọng Voice Library qua API.

## Render khung hình (đo trên Windows, phim 16:9 dài 8 phút, 14.651 khung, 12/11/2026)

Với HTML có thể nhảy tới từng khung chính xác, ưu tiên [seek2mp4](seek2mp4.md) ở QP 14 và QP 10 cho cảnh nhiều chi tiết. Giữ các bước soát ảnh, kiểm tài nguyên và đối chiếu mối nối. Mục 19 hướng dẫn lấy ảnh kiểm và xuất bằng đường dự phòng.

19. **Lấy khung bằng cách đọc thẳng canvas, không chụp màn hình.** `page.screenshot` PNG mất 0,8–2 s mỗi khung, nhiều khi lâu hơn bước vẽ. Chụp qua CDP (`Page.captureScreenshot`, kể cả `optimizeForSpeed`) nhanh gấp 6–10 lần nhưng lấy ảnh từ compositor, nên **có thể trả khung cũ**: khung đầu mỗi đoạn ra trang trắng, chỗ cắt cảnh trễ 1–3 khung. Cách đúng: trong `page.evaluate` gọi `render(t)` rồi `getImageData` của chính canvas, trả base64 (khoảng 0,1 s), đẩy vào ffmpeg `-f rawvideo -pix_fmt rgba -s WxH`. Đo lại khớp ảnh soát 0,4/255.
20. **Số luồng render bị giới hạn bởi bộ nhớ cam kết của Windows, không phải số lõi CPU.** Mỗi Chrome headless của cảnh nặng (nhiều sprite độ phân giải cao) chiếm 1,5–3 GB cam kết. Vượt trần thì canvas không xin được bộ nhớ và **vẽ ra trống mà không báo lỗi** (mất cả mảng hình), hoặc node báo "Committing semi space failed", CDP báo "Unable to capture screenshot". Trước khi render, xem `Get-Counter '\Memory\Committed Bytes','\Memory\Commit Limit'` rồi chọn số luồng = khoảng trống ÷ 3 GB.
21. **Bắt lỗi canvas thay vì để vẽ trống.** Sau mỗi `getContext('2d')` cho sprite và trước khi đọc khung, kiểm `ctx.isContextLost()`; mất thì `throw`, để luồng chết to tiếng chứ không xuất khung thiếu hình. Giới hạn bộ đệm sprite mỗi trang (vd. 160 MB) để giảm bộ nhớ.
22. **Render theo khúc nhỏ có thử lại, không theo vài đoạn lớn.** Chia phim thành khúc khoảng 500 khung, N luồng nhận khúc lần lượt; khúc nào chết hoặc đếm khung không đủ thì chạy lại (tối đa 3 lần). Một luồng chết chỉ mất một khúc, không mất một phần ba phim. Mẫu: `films/Su song duoi dai duong/Code/nkb01/tools/render_chunks.sh` + chế độ `part a b out.mp4` của `render.mjs` trong repo VideoStudio.
23. **Mọi khúc nối bằng `concat -c copy` phải cùng thiết lập x264.** `veryfast` dùng CABAC, `ultrafast` thì không; trộn hai loại trong một lần nối thì phần sau giải mã sai. Đổi preset thì render lại toàn bộ.
24. **Dọn tiến trình render cũ trước khi chạy lại.** Phiên agent bị tắt giữa chừng để lại node, Chrome headless, ffmpeg còn sống giữ hàng GB bộ nhớ; bộ điều phối có vòng thử lại còn sống sẽ tự đẻ luồng mới. Tắt bộ điều phối trước, rồi node, rồi ffmpeg. Không tắt ffmpeg bằng lệnh chung khi đã có lượt render mới đang chạy (lệnh tắt chạy chậm có thể giết nhầm luồng mới).
25. **Soát thành phẩm ở mọi mối nối.** Sau khi ghép, so khung MP4 với ảnh soát render riêng ở khung cuối và khung đầu của từng khúc, cộng các mốc rải đều; lệch trung bình > 3/255 là có vấn đề. Lần này nhờ bước này mới phát hiện cả lỗi trễ khung lẫn lỗi mất hình.

26. **Truyền RGBA từ canvas về Node.** Khi renderer gửi khung qua `fetch`, bọc `ImageData.data.buffer` bằng `new Blob([data.buffer])` với `data` là mảng pixel. Tránh gửi cả mảng trực tiếp hoặc nén deflate trong trang. Với cảnh 2D nhiều hạt, bỏ `willReadFrequently: true` và tránh `shadowBlur` trên mảng lớn ở mỗi khung (Dấu vết nguyên tử, 02/12).

## Bài học từ Video-Studio

- **07/11, ct05:** không đặt đầu câu lên lưới nhạc hoặc thêm nghỉ theo phụ đề; đã từng làm bản thu khựng với gần 20 giây nghỉ dư.
- **07/11, ct08:** AAC 192k làm true peak vọt sau nén; dùng 256k và đo MP4, không chỉ WAV.
- **08/11:** tương tác và gag tùy nội dung, không phải chỉ tiêu.
- **09/11, Kaggle dùng chung:** trước mỗi lượt lấy khóa OS, kiểm toàn tài khoản đủ trang và Active Events khi có trình duyệt; một tập một dataset/notebook/output, kiểm phiên/hash trước nhập tiếng. Không hủy lượt khác hoặc push thay job còn chờ. Chi tiết [kaggle-voice.md](kaggle-voice.md).
- **09/11, dq04:** số gửi model phải bằng chữ, lexicon cho tên như 502. Nhịp mở đầu theo [voice.md](voice.md), cập nhật ngày 24/11. Whisper phải giữ “không”, điểm cao không bắt được mọi lỗi đọc số.
- **09/11, lời Việt:** bỏ văn dịch, đọc thầm từng câu trước thu; số liệu/claim phải đúng FACTS.
- **09/11, dq03:** tay phải rõ silhouette lòng bàn tay/ngón cái/nhóm ngón/cổ tay; không tái dùng ngón trần gây liên tưởng sai.
- **09/11, provenance:** OmniVoice có WAV thật nhưng mốc từ vẫn có thể nội suy. Báo đúng phương pháp, không ghi đã forced-align/đã nghe khi chưa làm.
- **15/11, Git:** giữ cả MP4 thành phẩm ngoài Git và Git LFS. Nhận diện, metadata, render và giao đủ bộ theo [video-studio.md](video-studio.md), luật nguồn ở AGENTS/SERIES.

## Phân phối và bìa video (13/11/2026)

27. **Phân phối, lựa chọn xem và giữ người xem là các bước khác nhau.** Lần audit Lát cắt khoa học: YouTube Shorts có traffic từ feed nhưng nhiều người lướt; TikTok báo For You 0% dù công khai và Account check sạch. Không quy cả hai cho cùng một lỗi hashtag/thumbnail, cũng không gọi là shadowban khi thiếu bằng chứng. Quy trình và ca dữ liệu có ngày: [publishing-and-discovery.md](publishing-and-discovery.md).
28. **Tiêu đề/thumbnail phải được kiểm tại nơi đang đăng.** Metadata local có thể khác bản live; view cao nhất không tự động là mẫu retention tốt nhất. Trend Google không phải volume YouTube; giờ đăng thử không phải giờ vàng. Mọi phương án mới cần đo hiệu quả, không hứa tăng CTR.
29. **Poster/thumbnail cần quy trình tạo ảnh và kiểm riêng.** Theo yêu cầu Đại ca: Codex đọc và dùng skill imagegen; không áp công cụ Codex lên agent khác. Lần làm bốn bìa Hệ Mặt Trời phát hiện “CÒN” thành “CỒN”, sơ đồ Mộc Tinh có thể bị hiểu là lao vào Mặt Trời, ảnh sinh ra lệch nhẹ 16:9. Đã sửa có mục tiêu, xuất kích thước chuẩn và soát 320×180; bộ ảnh chưa có phép đo CTR. Quy trình: [posters-and-thumbnails.md](posters-and-thumbnails.md).