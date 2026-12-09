# Video khoa học bám tin thời sự

**30/11/2026.** Rút từ series *Khoa học thời sự* của Lát cắt khoa học (ts01 bụi mịn Hà Nội, ts02 máy đo nồng độ cồn, giao 29/11/2026) và bản phản biện ts01. Đọc khi làm một video lấy tin nóng làm cửa vào. Khuôn dựng, màu, font, công cụ và trạng thái từng tập nằm trong `films/Khoa hoc thoi su/SERIES-khoa-hoc-thoi-su.md` của dự án; file này chỉ giữ phần dùng chung.

## Chọn tin và câu hỏi

- Trước khi xếp lịch, viết được ba câu: chuyện gì vừa xảy ra, người xem cần hiểu điều gì, hình hoặc số liệu nào sẽ phân xử. Không viết được câu thứ ba thì chưa làm.
- Tin là cửa vào, phần lớn thời lượng là cơ chế. Bỏ ngày tháng khỏi phần mở, lời giải vẫn phải đáng xem vào mùa sau.
- Mở bằng câu hỏi của chính người chịu tác động. Đưa nhận định đầu tiên trước giây 20.
- Khi chứng cứ đủ mạnh, người dẫn nói thẳng lập luận nào đứng vững, lập luận nào sai ở đâu. Câu nào chưa đủ dữ liệu thì nói rõ cần phép đo gì. Bỏ câu chốt kiểu "mỗi bên đều có lý" khi phim đã đủ chứng cứ. Câu hỏi cho khán giả đến sau nhận định.
- Thử câu kết trước khi khóa lời: viết câu trả lời cho chính câu hỏi trên bìa, chỉ ra hình hoặc dữ liệu ngay trước đó cho phép nói như vậy.

## Dữ kiện có hạn dùng

- Ghi ngày, nơi và trạng thái áp dụng ("đã áp dụng", "sắp áp dụng", từng mốc lộ trình) ở lần đầu đưa tin. Gọi đủ tên đối tượng bị điều chỉnh.
- Đối chiếu lại phần có thể đổi ngay trước khi đăng Long và từng Short.
- Lỗi làm đổi kết luận sau khi đăng: ghi mốc phút, câu đính chính và nguồn ở đầu mô tả, bình luận ghim và các Short liên quan.
- Sửa một dữ kiện thì sửa ở mọi nơi dùng nó: lời đọc, chữ trên hình, Short, treatment, FACTS, nguồn, credits. Kiểm trên phim đã dựng, không chỉ trên ảnh tĩnh.

## Văn bản pháp luật

- Đọc bản gốc trên cổng chính phủ; bản quét thì đọc ảnh trang (PyMuPDF dựng PNG), không dựa vào OCR mất dấu hay lời báo.
- Ghi số hiệu, ngày ký, hiệu lực, văn bản bị thay thế và Điều/khoản/điểm vào FACTS.
- Lời đọc diễn giải; nguyên văn để trên hình kèm điều khoản.
- Không kết luận đúng/sai quy định khi thiếu lệnh vận hành, số đo và văn bản liên quan. Câu chưa đối chiếu được thì bỏ.

## Số liệu trên hình

- Mỗi con số ghi năm, đơn vị, phạm vi và loại đại lượng (phát thải, nồng độ, đo trực tiếp, ước tính mô hình).
- Hai số khác mẫu số không chung một khung, không nhân chia với nhau.
- Kết quả nơi khác giữ đúng chất, nơi, năm và kịch bản đối chứng của nó.
- Tiêu đề và chữ trên hình không hứa quá dữ liệu. Không gán nhân quả, không xếp hạng "thủ phạm" khi số liệu không cho phép.
- Mô phỏng so sánh cho hai bên cùng đầu vào; ghi rõ là minh họa và giả định nào.
- Không kẻ đường dữ liệu lên ảnh thật như thể đó là kết quả đo. Ảnh trước, rồi cắt sang sơ đồ.
- Tắt tiếng xem lại và hỏi "con số này là của cái gì?".

## Tư liệu thật

- Ưu tiên ảnh của chủ kênh, rồi CC0/Public Domain (Commons, NASA, NOAA, USGS, Internet Archive PD), rồi CC BY có ghi công. Không dùng CC BY-SA, ảnh không rõ giấy phép, clip re-up hoặc có logo đài.
- Báo người dùng danh sách nguồn và giấy phép trước khi tải.
- Chú thích trung thực: ngày chụp, "ảnh minh họa" nếu không đúng nơi đang nói. Ảnh vệ tinh mang dữ liệu màu thì giữ màu gốc kèm chú giải. Ghi crop và chỉnh màu trong credits.
- Cảnh dựng lại từ một bản tin thì ghi "vẽ lại theo tường thuật" và dẫn bài báo.

## Lời đọc hai lớp

- `text` hiện trên hình và SRT giữ chữ số, ký hiệu (`PM2.5`, `NO₂`, `0,067 mg/L`). `spoken_text` gửi TTS không có chữ số, `!`, `…`, `—`, và không có số ghép nhiều tầng. Hai lớp phải cùng số câu.
- Câu có số đọc hai seed và nghe kiểm.

## Đo sau khi đăng

Đo ở ngày 14: lượt hiển thị và CTR theo Browse/Suggested kèm số hiển thị, tỷ lệ còn xem ở 0:30, điểm tụt đầu tiên, AVD, tỷ trọng YouTube Search. Một tập chỉ đủ để tìm chỗ sửa. Ghi thời gian thực làm cho tìm nguồn, khóa lời và dựng hình để biết nút thắt ở đâu. Xem thêm `publishing-and-discovery.md`.
