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
- Mỗi cú máy ít nhất hai giây, không zoom đảo chiều, không để vật so sánh lọt khung.
- Dọc Video-Studio: phụ đề một dòng y 1428–1500, nội dung chính trên khoảng y 1410. Chia phụ đề nếu dài, không thêm nghỉ để đủ thời gian đọc.
- Báo cáo/font audit/manifest ảnh phải khớp hash nguồn hiện tại; sửa nguồn sau review thì chạy lại các kiểm phụ thuộc. Không tạo sẵn báo cáo đạt.

## 3. Render khi đã sạch lỗi

PNG → lossless yuv444p → bản giao một lần slow CRF19–20/tune grain/yuv420p/AAC256. Không grain ở mux. Chọn build của tập chuẩn, không dùng nguyên template lịch sử của skill cho Video-Studio. Timeout và đóng đúng tiến trình của lượt render; đủ lossless/mix thì chỉ mux lại khi cần.

## 4. Đo bản MP4

Ví dụ PowerShell, chạy trong thư mục chứa bản giao (`$film` là đường dẫn MP4 thật):

```powershell
ffmpeg -hide_banner -i $film -af 'ebur128=peak=true' -f null - 2>&1 | Select-String 'I:|LRA:|Peak:'
ffmpeg -hide_banner -i $film -vf 'blackdetect=d=0.1:pix_th=0.05' -an -f null - 2>&1 | Select-String 'black_start'
ffprobe -v error -show_entries 'format=duration,size:stream=codec_name,pix_fmt,r_frame_rate,width,height' -of json $film
```

Master mục tiêu −14 LUFS, true peak ≤−1,2 dBTP trên MP4; xem mọi đoạn đen bất ngờ. Kiểm codec/khổ/fps, thời lượng, dung lượng. Với Video-Studio, đối chiếu thời lượng Short 1–3 phút cả đuôi hoặc Long từ 8 phút. Mục tiêu dưới 20 MB/90 giây áp dụng cho bản dọc Risograph 1080×1920, 24 fps. Nhạc fade và tắt hẳn ở khung cuối.

Khi render song song, so khung MP4 với toàn bộ ảnh trong `review/frames.json`, kiểm hai phía mỗi mối nối và quét các khoảng dải phụ đề trống bất thường. Nếu mất nét hoặc mất lớp hình, render lại đoạn lỗi trong trình duyệt mới rồi so lại bản ghép.

## 5. Giao

Đủ MP4, poster/cover frame 0, captions/SRT, FACTS/TREATMENT/CREDITS/metadata/technical-review theo series. SRT không cạnh MP4; metadata không có chi tiết đã cắt. Gom lỗi sửa trước render, kiểm lại đến khi sạch thay vì dừng ở một vòng máy móc.

Nêu rõ kiểm tự động nào đã chạy và phần chưa kiểm; ASR không thay nghe thực tế. Chưa có người nghe thì ghi **“chưa ai nghe kiểm”**.
