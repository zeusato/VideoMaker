# Tiếng Việt

Video-Studio ngày 09/11/2026: lời phải là tiếng Việt nói tự nhiên, không văn dịch. Đọc thầm từng câu, bỏ cấu trúc kiểu “Nó chỉ canh một thứ: …”. Lời model nhận **không còn chữ số**; kiểm sau normalize/export. Cách gọi riêng như `502` → `năm linh hai` đặt trong lexicon từng tập, không tin cách đọc số tổng quát. Bộ `voice_lines.py` của Bí mật đồ quen áp lexicon và dừng nếu còn chữ số; chữ số trong id/cue/tham số pace không phải lời đọc.

## Lời OmniVoice và phụ đề của kênh

- Lưu riêng lời hiển thị và lời gửi model theo cùng ID. SRT và chữ trong hình dùng tên, số, đơn vị chuẩn. Ví dụ với giọng Quang, hình ghi **laser**, lời gửi model dùng `la ze`.
- Với OmniVoice, chuyển số ghép và năm dài thành mốc dễ kể hoặc số một tầng, giữ giá trị chính xác trên hình. Rà cụm số sau khi chuẩn hoá, kể cả khi đã viết bằng chữ. Bảng dưới mô tả kết quả của bộ chuyển số.
- Tra mục “Phiên âm tên khó” của `docs/voicestudio-omnivoice.md` và bảng tên của series đúng giọng đã duyệt. Ví dụ `uranium`, `zirconium`, `hidro`. Với tên mới, phiên âm theo cách người Việt nói, cách các tiếng bằng khoảng trắng. Tên nguyên tố đuôi *-ium* viết liền. Thử trong câu và nhờ Đại ca nghe trước khi tạo cả tập.
- Kiểm văn bản thực xuất cho TTS còn chữ số hoặc dấu nối giữa chữ hay không. Ký hiệu như U-235 thuộc lớp hiển thị, lời đọc là “uranium hai ba lăm”.

## Chuẩn hoá lời đọc (`scripts/normalize.mjs`)

| Viết | Đọc |
|---|---|
| `1.284,56` | một nghìn hai trăm tám mươi tư phẩy năm mươi sáu |
| `0,05` | không phẩy không năm (phần thập phân bắt đầu bằng 0 thì đọc từng chữ số) |
| `21` / `24` / `25` | hai mươi mốt / hai mươi tư / hai mươi lăm |
| `15` / `105` / `1.050` | mười lăm / một trăm linh năm / một nghìn không trăm năm mươi |
| `10%` | mười phần trăm |
| `02/11/2026` | ngày hai tháng mười một năm hai nghìn không trăm hai mươi sáu |
| `HPG`, `FPT` | hát pê giê, ép pê tê (2–4 chữ hoa thì đánh vần) |
| `VN-Index` | tra `scripts/lexicon.json` |

- Câu bắt đầu bằng số thì tự viết hoa chữ đầu ("55 tuổi." thành "Năm mươi lăm tuổi.").
- **Chưa xử lý:** dấu `+` và `−` trước số, đơn vị viết tắt (tr, tỷ đ, bp), số La Mã. Kịch bản nên viết sẵn dạng lời nói, bộ chuẩn hoá chỉ là lưới an toàn.
- Từ chung có thể nằm trong `scripts/lexicon.json`; cách đọc riêng đặt ở `lexicon.json` của tập. Kiểm công cụ đang dùng có nạp từ điển tập trước normalize hay không; không giả định mọi bản script đều hỗ trợ.

## Viết lời

- Đọc lại như người lần đầu gặp chủ đề. Dừng trước mỗi suy luận và thử tự trả lời “Tới đây mình đã biết gì để hiểu câu này?”. Nếu chỉ trả lời được nhờ một chi tiết ở đoạn sau, đổi thứ tự kể hoặc đưa quan sát còn thiếu lên trước. Kiểm riêng người trong chuyện có thể biết gì lúc ấy. Ở tập gali, cho người xem thấy cách xếp các nguyên tố thành họ khiến một chỗ bị bỏ trống, rồi mới giải thích vì sao Mendeleev dám dự đoán. Chuyện có bao nhiêu mẫu để cân xuất hiện khi người ta đã tìm được gali.
- Viết mỗi cảnh thành một đoạn để kể cho một người đang nghe. Nếu nhân vật vừa làm gì đó, cho người nghe thấy họ làm vậy để làm gì hoặc nhìn thấy gì tiếp theo. Để câu đủ dài khi cần nối nguyên nhân với kết quả. Dành câu ngắn cho chi tiết đáng dừng lại. Tách thành dòng thu ở ranh giới câu sau khi đoạn đã đọc xuôi.
- Chỗ chuyển cảnh cần có lý do để xem tiếp. Chẳng hạn, khi phép cân cho kết quả thấp hơn dự đoán, kể xem điều gì khiến người cân nghi mẩu kim loại có khe và ông thử lại ra sao. Nếu cảnh vừa đặt ra một thắc mắc, theo nó tới khi có lời giải hoặc chạm giới hạn chứng cứ. Cắt những lời hứa kiểu “chi tiết sau đây sẽ khiến bạn bất ngờ” khi diễn biến đã đủ sức gợi tò mò. Cảnh đã kể trọn ý có thể kết ở kết quả.
- Với nguồn tiếng Anh, ghi lại bằng tiếng Việt ai làm gì, họ thấy gì và biết đến đâu. Rời câu chữ gốc để kể lại theo thứ tự một người Việt sẽ nói, rồi so dữ kiện với nguồn. Thử hình dung cảnh mà một người Việt sẽ nghĩ tới khi nghe cụm từ vừa chọn. “Ông gặp chuyện” thường gợi một chuyện chẳng lành xảy đến với ông. Nếu ông vừa nhận ra hai cách xếp nguyên tố cho kết quả khác nhau, hãy kể cụ thể ông thấy chỗ nào xếp chưa ổn. “Ông nhận ra một vấn đề” cũng dùng được khi vấn đề được nói rõ ngay sau đó. Chẳng hạn, “việc thực hiện phép đo lần hai của ông cho thấy sự gia tăng” đọc lên chỉ toàn danh từ. “Ông đo lại, lần này con số nhích lên” giữ được cả người làm lẫn kết quả.
- Khi đưa thuật ngữ hoặc con số vào lời, gắn nó với điều người xem vừa thấy và lý do nó đáng chú ý lúc này. Chẳng hạn, ở cảnh cân gali, cho người nghe biết ai có mẩu kim loại để cân, ai chỉ có ô trống trên bảng tuần hoàn. Khi ấy hai con số khác nhau mới thành một chuyện đáng theo dõi.
- Đặt giới hạn bằng chứng vào chính câu cần nó. Nếu chỉ đo được nhiệt độ ở mặt ngoài, có thể nói “Đầu dò trên vỏ máy ghi được bốn mươi độ.” Chỉ bàn đến nhiệt độ bên trong khi điều đó ảnh hưởng đến cách hiểu kết quả. Bỏ những lời đệm như “cần lưu ý rằng” khi phần sau đã nói đủ ý. Giữ cảnh báo có hệ quả thực tế ở chỗ người xem cần đến.
- Trước khi khóa lời, ẩn tiêu đề cảnh, cue, phụ đề và đọc liền cả đoạn, kể cả câu chuyển cảnh. Đại từ nào mơ hồ thì gọi tên vật. Chỗ nào phải nhìn nhãn mới hiểu thì bổ sung ý còn thiếu. Thử bỏ câu chuyển chỉ báo trước “có một điều lạ”. Nếu hai câu hai bên vẫn nối ý tự nhiên, cắt câu báo trước. Nếu đọc liền thấy hụt, tìm xem người nghe còn thiếu quan sát nào. Nếu hai câu dè dặt cùng bảo vệ một ý, giữ phần thông tin cụ thể ở đúng chỗ rồi đọc lại đoạn sau khi cắt.
- Đọc to thử trong đầu: số lớn nên làm tròn khi nói ("bốn phẩy năm tỷ"), còn trên màn hình hiện số chính xác ("4,52 tỷ"). Ghi cả hai vào FACTS.md.
- Đặt cue trước chữ mang nghĩa, không trước hư từ: `{stock_down}giá cổ phiếu`, không viết `{stock_down}và giá`.

## Chữ trên hình

- **Font** (OFL, đủ dấu tiếng Việt, đã dùng thật): **Be Vietnam Pro** cho nhãn, verdict, phụ đề; **Inter** 200/300 cho số; **JetBrains Mono** cho đơn vị, tuổi, dòng nguồn; **Noto Serif** cho tiêu đề.
- Font lưu sẵn trong dự án: `scripts/fonts.mjs` tải bản rút gọn chỉ gồm các ký tự phim dùng (Google Fonts CSS2 `&text=`). Không gọi Google Fonts lúc render.
- Canvas chỉ tải webfont khi vẽ: phải `await document.fonts.load('<weight> <size> "<family>"', '<mẫu có dấu>')` trước khi vẽ khung đầu.
- Kiểm dấu ở kích thước thật: ơ, ư, ạ, ỹ, ặ hay bị lỗi với font hiển thị chỉ có Latin.

## Phụ đề

- Một dòng, đo bằng font thật. Rộng hơn vùng an toàn thì **tách thành hai cue tại dấu câu**, không xuống dòng. Vùng an toàn và cỡ chữ theo từng khổ: `references/formats.md` (16:9 khoảng 1.180px ở 36px; 9:16 khoảng 860px ở 48–56px).
- Mốc max(1,8 giây; thời lượng đọc + 0,6 giây) là gợi ý mẫu cũ. Với giọng liên tục, chia/biên tập cụm phụ đề theo lời thật, không đè cue tiếp theo và không thêm im lặng để đạt mốc này.
- Phụ đề in trong hình. File `.srt` xuất riêng vào `captions/`.
- Thời gian đọc nhãn (readcheck, chữ Latin): số ký tự ÷ 15 + 1,5 giây.
