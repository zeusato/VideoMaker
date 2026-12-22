# Review trước render và trước giao

Luật repo/series ưu tiên. Với Video-Studio, đọc [video-studio.md](video-studio.md), [voice.md](voice.md); Kaggle thêm [kaggle-voice.md](kaggle-voice.md).

## 1. Khóa nguồn và timing

- Có giọng thật đúng tập, lời, take, hash/receipt; ASR còn unresolved thì không tự đánh dấu đạt.
- `out/cues.json` có `estimated:false`; đọc alignment provenance để phân biệt forced alignment với nội suy từ. Không dùng cờ này làm bằng chứng duy nhất.
- So waveform/gap trước và sau dựng, không đổi tốc độ/thêm khoảng nghỉ nội bộ. Caption bám giọng, không bẻ giọng theo caption/phách.

## 2. Soát hình trước render cuối

- Chụp PNG mỗi 1–2 giây theo giọng thật, cộng các khung ngay trước/trong/sau mọi chuyển cảnh. Contact sheet chỉ định hướng; xem từng ảnh ở cỡ 50%.
- Chạy TEXTS(t) mọi frame: không chồng chữ/chữ đè hình/tràn vùng an toàn/chữ cảnh trước còn sót. Kiểm đúng font và glyph tiếng Việt; sau thay chữ/font phải kiểm lại.
- Bìa frame 0/thẻ cuối đặt cạnh tập chuẩn: font, cỡ, màu, vị trí, tên series/tập khớp.
- Silhouette tay, khuỷu tay và hình cơ cấu/giải phẫu đúng; đối chiếu hình nguồn và pha chuyển động, không chỉ nhãn minh họa.
- Với [người và sinh vật](giai-phau-va-chuyen-dong.md), so pha chuyển tải với mẫu thật ở tốc độ gốc. Xem góc ngang và góc phim, kiểm biến dạng da, chân trụ, tay bám, đổi IK/FK và đầu cuối vòng lặp. [Đo lại sau bake](kiem-chuyen-dong-blender.md) khi dùng Blender. Ghi các mốc thiếu hoặc chưa kiểm.
- Với [thú bốn chân có mõm và môi](giai-phau-va-chuyen-dong.md#thú-bốn-chân-có-mõm-và-môi), kiểm riêng ngực khi vươn từng chân và khóe miệng khi khép, hé, mở hàm. So da trần với bản phủ lông ở cùng tư thế. Kết quả đo chân trụ không thay thế hai lượt xem này.
- Với nhân vật sống, [so hành vi và độ trễ](giai-phau-va-chuyen-dong.md#hành-vi-và-chuyển-động-theo-đà) ở tốc độ thật và chậm. Kiểm phần mềm ở lúc đảo chiều và dừng, phản ứng trước kích thích, tiếp xúc và đồng bộ với tiếng. Nếu khó nhận ra chuyển động ở góc cuối, xem lại máy quay và độ tương phản trước khi phóng đại cử động.
- Mỗi cú máy ít nhất hai giây, không zoom đảo chiều, không để vật so sánh lọt khung.
- Dọc Video-Studio: phụ đề một dòng y 1428–1500, nội dung chính trên khoảng y 1410. Chia phụ đề nếu dài, không thêm nghỉ để đủ thời gian đọc.
- Báo cáo/font audit/manifest ảnh phải khớp hash nguồn hiện tại; sửa nguồn sau review thì chạy lại các kiểm phụ thuộc. Không tạo sẵn báo cáo đạt.

## 3. Render khi đã sạch lỗi

Với ModernGL và Blender, [giữ quy trình xuất 3D của tập chuẩn](canh-3d-va-am-thanh.md#xuat-3d). Đối chiếu cấu hình và khung hình với tập chuẩn, kể cả khi chỉ dựng lại một đoạn.

Với trang cục bộ tương thích, dùng [seek2mp4](seek2mp4.md) ở QP 14, cảnh nhiều chi tiết QP 10. Xác nhận encoder, từng khoảng khung, màu, PTS và cả hai phía mọi lần đổi QP. Chép nguyên video khi ghép và thêm AAC 256k. Khi cần đường dự phòng, dùng PNG → lossless yuv444p → bản giao một lần slow CRF19–20/tune grain/yuv420p/AAC256. Không grain ở mux. Chọn build của tập chuẩn, không dùng nguyên template lịch sử của skill cho Video-Studio. Timeout và đóng đúng tiến trình của lượt render; đủ lossless/mix thì chỉ mux lại khi cần.

## 4. Đo bản MP4

Với cảnh có nhiều lớp tiếng, kiểm các điểm cắt và cú nhấn theo [hướng dẫn soát từng mốc](canh-3d-va-am-thanh.md#soát-từng-mốc). Ghi riêng số đo toàn phim, nghi vấn theo mốc và nhận xét của người đã nghe. Khi soát lại bản có phản hồi chung, giữ nguyên mức độ cụ thể của phản hồi.

Ví dụ PowerShell, chạy trong thư mục chứa bản giao (`$film` là đường dẫn MP4 thật):

```powershell
ffmpeg -hide_banner -i $film -af 'ebur128=peak=true' -f null - 2>&1 | Select-String 'I:|LRA:|Peak:'
ffmpeg -hide_banner -i $film -vf 'blackdetect=d=0.1:pix_th=0.05' -an -f null - 2>&1 | Select-String 'black_start'
ffprobe -v error -show_entries 'format=duration,size:stream=codec_name,pix_fmt,r_frame_rate,width,height' -of json $film
```

Master mục tiêu −14 LUFS, true peak ≤−1,2 dBTP trên MP4; xem mọi đoạn đen bất ngờ. Kiểm codec/khổ/fps, thời lượng, dung lượng. Với Video-Studio, đối chiếu thời lượng Short 1–3 phút cả đuôi hoặc Long từ 8 phút. Mục tiêu dưới 20 MB/90 giây áp dụng cho bản dọc Risograph 1080×1920, 24 fps. Nhạc fade và tắt hẳn ở khung cuối.

Khi render song song, so khung MP4 với toàn bộ ảnh trong `review/frames.json`, kiểm hai phía mỗi mối nối và quét các khoảng dải phụ đề trống bất thường. Nếu mất nét hoặc mất lớp hình, render lại đoạn lỗi trong trình duyệt mới rồi so lại bản ghép.

<a id="kiem-moi-noi"></a>
## 4a. Kiểm mối nối trên MP4 đã ghép

Áp dụng cho phim ngang và từng bản dọc, kể cả khi chỉ thay một cảnh. Xem [bài học từ Dấu vết vũ trụ](lessons.md#nhay-hinh).

1. **Trước khi chèn hình**, đánh dấu khung sạch ở hai phía trên nguồn. Ghi khung bắt đầu và khung dừng theo khoảng nửa mở [đầu, dừng). Xem cả phần giữ lại để phát hiện đuôi hòa hình, lớp chữ và cảnh trung gian. Dời biên cho tới khung sạch rồi dựng lại chuyển động đến biên ấy. Tránh kéo dài khung đứng, lặp khung, chèn đen, phủ thêm một lượt hòa hình hoặc dịch tiếng để che lỗi.
2. **Đặt chữ theo câu.** Ưu tiên một lớp phụ đề xuyên suốt trên cả lớp chuyển cảnh. Nếu tư liệu đã có chữ, lấy mẫu trực tiếp từ khung phim. Với mỗi câu vượt qua điểm cắt, hai phía phải khớp nội dung, ngắt dòng, font, cỡ, căn ngang, đường chân chữ, độ rộng và nền chữ theo đúng khổ. Giữ nguyên mốc giọng. SRT rời có thể ngắt dòng khác bản in hình. Không cho hai bộ dựng tự dàn lại cùng một câu. Kiểm cả chữ có sẵn trên biểu đồ, tên trục, nguồn ảnh và chú thích dưới hình khi phụ đề dài nhất xuất hiện. Nếu hai dòng đè nhau, dành hàng riêng cho chú thích, giữ chân phụ đề và mốc giọng. So lại vùng đồ thị phía trên sau khi sửa.
3. **Sau ghép**, giải mã MP4 theo thời điểm trình chiếu (PTS). Quét từng khung trong hai giây mỗi bên của từng mối nối, tương ứng 48 khung mỗi bên ở 24 fps. Bao gồm đầu và cuối đoạn nguồn cũ. Tách vùng hình khỏi vùng phụ đề. Tìm hai lần đổi hình quá gần nhau, cảnh cũ lóe lại, bóng đôi, đổi sáng đột ngột và khung đen hoặc lặp. Kiểm cả chuyển cảnh ở giữa một đoạn giữ lại. Ngưỡng chênh lệch chỉ gợi chỗ cần xem. Đối chiếu với chủ ý của cảnh, chẳng hạn chuỗi ảnh đo theo năm hoặc cánh chim chuyển động.
4. Xem lại ở tốc độ thật và bước từng khung quanh chỗ nghi vấn. Ghép dải chữ hai phía cạnh nhau với từng câu bắc qua biên. Nếu bộ giải mã khởi tạo lại bộ lọc khi đổi thông số màu, đối chiếu theo PTS và time_base của tệp. Kiểm thời điểm ảnh đã trích trước khi quy lỗi cho phim.
5. Lưu mốc cũ và mới, ảnh trước/sau, ảnh dải phụ đề và những ngoại lệ đã xem vào hồ sơ kiểm. Sửa thì tạo lại các kiểm phụ thuộc trên chính MP4 mới. Đối chiếu số khung, PTS, thời lượng và đồng bộ tiếng. Khi dùng lại nguyên luồng âm thanh, đối chiếu SHA-256 luồng tiếng. Không đánh dấu đạt chỉ vì đúng tổng thời lượng, hết khung đen hoặc hai khung sát biên trông ổn.

## 5. Giao

Đủ MP4, poster/cover frame 0, captions/SRT, FACTS/TREATMENT/CREDITS/metadata/technical-review theo series. SRT không cạnh MP4; metadata không có chi tiết đã cắt. Gom lỗi sửa trước render, kiểm lại đến khi sạch thay vì dừng ở một vòng máy móc.

Nêu rõ kiểm tự động nào đã chạy và phần chưa kiểm; ASR không thay nghe thực tế. Chưa có người nghe thì ghi **“chưa ai nghe kiểm”**.
