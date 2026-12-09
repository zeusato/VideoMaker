# Đăng bài và chẩn đoán phân phối bằng dữ liệu

Dùng khi Đại ca yêu cầu audit kênh, tìm nguyên nhân ít view/tương tác, nghiên cứu chủ đề đang tăng hoặc thử tiêu đề/thumbnail. Không chạy cả pipeline dựng phim cho một yêu cầu chỉ cần phân tích. Ghi nhận từ lần audit ngày 13/11/2026; số liệu và tính năng nền tảng phải kiểm lại ở lần dùng sau.

## Áp dụng cho kênh Lát cắt khoa học

Khi audit kênh, nghiên cứu trend, đề xuất tiêu đề, lịch đăng hoặc mùa mới, bắt đầu ở `docs/research/README.md`. Đối chiếu danh mục series đang có, ngày lấy dữ liệu và báo cáo liên quan. Với mùa mới, làm mới dữ liệu xu hướng đã quá 30 ngày theo quy ước của kho.

- **Đọc số liệu.** Ghi nền tảng, kỳ báo cáo, khu vực, loại video và nguồn traffic. Tách dữ kiện quan sát, giả thuyết giải thích và phép thử. Google Trends cho mức quan tâm tương đối. APV đo tỷ lệ thời lượng xem trung bình. Account check sạch vẫn cần số liệu phân phối thực tế. Đề xuất giờ đăng dưới dạng phép thử, ghi chỉ số và kỳ đối chiếu.
- **Tiêu đề và hình bìa.** Kiểm cả tiêu đề đang đăng lẫn `metadata.md` local trước khi đề xuất sửa. Mỗi Long trả lời một câu hỏi độc lập. Đưa chủ thể và câu hỏi cụ thể lên đầu, tên series ở sau dấu `|` hoặc trong playlist. Kiểm chữ trên thumbnail ở cỡ nhỏ theo [hướng dẫn hình bìa](posters-and-thumbnails.md).
- **Long và Short.** Chọn 1–3 lát cắt kể độc lập từ Long. Short dẫn về Long thường dài 60–90 giây và có đích `Related Video` là đúng tập gốc. Short kể chuyện có thể dùng 1,5–3 phút khi cần đủ nhân quả. Chuẩn bị [metadata và phụ đề Việt–Anh](phat-hanh-song-ngu.md) theo từng bản dựng.
- **Lưu kết quả.** Ghi báo cáo nghiên cứu vào `docs/research/YYYY-MM-DD-*.md` và thêm vào chỉ mục. Gắn kết luận với nguồn và kỳ đo để lần sau có thể so lại.

## Thu thập đúng trước khi kết luận

- Ưu tiên Analytics/Studio đã được phép truy cập. Trang công khai không cho biết impressions, CTR, retention hay trạng thái hạn chế riêng tư; không bịa các chỉ số thiếu.
- Ghi kênh/video, ngày giờ và múi giờ kiểm, khoảng ngày báo cáo, bộ lọc, loại nội dung và nguồn dữ liệu. Tách realtime, số công khai trọn đời và kỳ báo cáo; không cộng hoặc so trực tiếp các cửa sổ khác nhau.
- Phân tích Shorts và phim dài riêng. So thêm tuổi bài, thời lượng, nguồn traffic và mức đủ dữ liệu trước khi lấy video này làm chuẩn cho video khác.
- Phân biệt ba lớp trong kết quả: **đã quan sát**, **giả thuyết nguyên nhân**, **phép thử kế tiếp**. Một tương quan hoặc một ví dụ thành công không chứng minh quan hệ nhân quả.
- Dữ liệu trống, dấu gạch và “chưa đủ dữ liệu” không phải số 0. “Your video data is being processed” trong Analytics không đủ để kết luận video đang bị kiểm duyệt.

## Xác định chỗ cần cải thiện

| Điều quan sát được | Kiểm tiếp | Hướng thử phù hợp |
|---|---|---|
| Ít/không có traffic đề xuất | Quyền xem, trạng thái bài/tài khoản, nguồn xem, tuổi bài, độ trễ báo cáo | Chẩn đoán phân phối trước; chưa thể quy cho thumbnail hoặc hook |
| Nhiều impressions nhưng CTR thấp so với các video tương đồng của kênh | Tách Search/Home/Suggested, tiêu đề và bìa thực tế đang đăng | Thử lời hứa/câu hỏi, thứ tự từ, chủ thể và bố cục thumbnail |
| Shorts feed đã có traffic nhưng nhiều người lướt | Stayed to watch/swiped away, hình đầu, câu mở | Làm hiện tượng hoặc nghịch lý dễ nhận ra ngay, giữ nhận diện |
| Người xem dừng lại nhưng xem ngắn | Đường giữ chân, AVD, APV, độ dài và cấu trúc lời | Đưa minh chứng sớm, giảm đoạn giải thích vòng; không tự cắt giọng/phim ngoài phạm vi |
| Có view nhưng ít bình luận/chia sẻ/đăng ký | Chỉ số từng bài và nội dung người xem nhận được | Một lời mời phản hồi cụ thể khi hợp nội dung; không ép tương tác mỗi tập |

AVD là thời lượng xem trung bình; APV là phần trăm thời lượng được xem trung bình, **không phải tỷ lệ xem hết**. Stayed to watch cũng không phải phép chia tùy ý engaged views cho views. Theo định nghĩa Shorts cập nhật 31/03/2025, views có thể tính khi bắt đầu phát/phát lại; khi so lịch sử phải kiểm định nghĩa đang dùng trong Studio.

Không áp một ngưỡng “CTR tốt”, “retention chuẩn” hoặc tỷ lệ đủ để viral cho mọi kênh. Dùng mẫu tương đồng trong chính kênh và ghi rõ mục tiêu thử nghiệm là mục tiêu nội bộ. Không kết luận người xem rời ở giây nào nếu mới chỉ đọc AVD/APV mà chưa xem đường giữ chân.

## Trường hợp TikTok 0 view hoặc For You 0%

1. Kiểm đúng tài khoản, cửa sổ Analytics, privacy của tài khoản và từng bài, trạng thái đăng, thông báo trên hồ sơ/Inbox. Nguồn xem phải có nhãn rõ; không suy từ số view tổng rằng bài đã vào For You.
2. Kiểm **Account check** trong ứng dụng: Hồ sơ → Menu → TikTok Studio → More tools → Account check; hoặc Settings and privacy → Support → Safety Center → Account check. Giao diện có thể thay đổi; đối chiếu hỗ trợ chính thức. Dấu tích chỉ có nghĩa không có vấn đề được mục kiểm tra đó ghi nhận, không đảm bảo mọi bài đang được đề xuất.
3. Kiểm cấp bài: mở bài → More insights hoặc More options → Analytics → thông báo không đủ điều kiện For You. Đọc nguyên văn lý do; có thông báo thì dùng luồng appeal theo phạm vi Đại ca yêu cầu. Account check sạch không thay bước này.
4. Khi cần phân biệt bài công khai với chỉ chủ tài khoản xem được, mở một URL cụ thể bằng phiên chưa đăng nhập/tài khoản khác được phép dùng. Xem được chỉ chứng minh khả năng truy cập bài ấy, không chứng minh đủ điều kiện For You. Không tạo lượt xem lặp để “kích thuật toán”; nhớ lượt kiểm tra có thể ảnh hưởng số đếm rất nhỏ.
5. Nếu chưa có lý do rõ, lập yêu cầu hỗ trợ với tên kênh, URL bài mẫu, ngày đăng, kỳ báo cáo, quyền xem và các kết quả kiểm. Chỉ gửi khi yêu cầu của Đại ca đã bao gồm gửi hỗ trợ; việc audit không tự cho phép gửi tin.

Không gọi hiện tượng này là “shadowban” khi không có bằng chứng. Không biến các giả thuyết như đăng dồn, đăng qua desktop, thiếu hashtag, chưa xác minh doanh nghiệp hoặc tài khoản mới thành nguyên nhân đã xác định. Không coi nút gợi ý tài khoản cho danh bạ là công tắc bật For You. Không tự đổi vùng, đồng bộ danh bạ, xóa/đăng lại hàng loạt hoặc tạo tài khoản khác để chữa một nguyên nhân chưa biết.

Nếu phần quyết định chỉ hiện trên ứng dụng điện thoại mà agent không truy cập được, hỏi Đại ca **đúng trạng thái/thông báo còn thiếu**, không hỏi lại những mục đã có bằng chứng. Tiếp tục phần phân tích độc lập; ghi rõ giới hạn nếu chưa chốt được nguyên nhân.

## Tiêu đề, thumbnail và từ khóa

- Tiêu đề nêu câu hỏi/lợi ích/nội dung cụ thể sớm; tên series và số tập thường đặt sau, trừ nhận diện hoặc yêu cầu đã chốt. Viết đúng nội dung thật, không đổi phạm vi khoa học để câu chữ mạnh hơn.
- Xem **tiêu đề/thumbnail đang đăng**, không chỉ file metadata local; hai nơi có thể khác nhau. Bìa và tiêu đề bổ sung cho nhau, không cần chép toàn bộ cùng một đoạn chữ.
- Thiết kế bìa theo [posters-and-thumbnails.md](posters-and-thumbnails.md). Đổi thumbnail không phải nút “reset thuật toán”; ảnh hưởng cần đo qua phản ứng người xem.
- Từ khóa chính xuất hiện tự nhiên trong tiêu đề và câu đầu mô tả. Tags của YouTube có vai trò nhỏ ngoài các từ hay viết sai; không dành phần lớn thời gian cho nhồi tags khi vấn đề là giữ người xem hoặc CTR.
- Nếu Shorts chủ yếu nhận traffic từ feed, ưu tiên trải nghiệm trong feed: nội dung, khung đầu và câu mở. Điều đó không có nghĩa thumbnail không còn giá trị ở tìm kiếm hoặc trang kênh.
- Quy tắc xem bìa, tải thumbnail và A/B có thể thay đổi theo nền tảng/tài khoản/khổ. Kiểm giao diện hiện tại, không dùng một tuyên bố cũ như “Shorts luôn không tải được thumbnail” làm luật.

## Nghiên cứu trend có thể hành động

- Ghi **nguồn, nền tảng tìm kiếm, quốc gia, thời điểm và cửa sổ thời gian**. Google Trends Web Search không phải lượng tìm kiếm YouTube/TikTok.
- Một hàng Trending Now có thể gộp nhiều truy vấn. Không gán tổng volume của cả nhóm cho từng từ khóa tự đề xuất; chỉ số Explore chuẩn hóa 0–100 cũng không phải số lượt tìm kiếm tuyệt đối.
- Tách “truy vấn đang tăng thật” khỏi “chủ đề biên tập suy ra từ trend”. Ví dụ thời tiết lạnh tăng có thể gợi ý chăn giữ ấm/nổi da gà, nhưng chưa chứng minh các cụm đó đang tăng trên YouTube.
- Chỉ chọn trend nối tự nhiên với nội dung/khoa học của kênh. Nội dung mới vẫn cần kiểm nguồn. Không đưa tin nóng không liên quan vào caption để lấy traffic.
- Video nổi bật trong Research/Inspiration hoặc kênh lân cận là dấu hiệu có người quan tâm chủ đề, không phải số lượng tìm kiếm hay bằng chứng rằng một kiểu tiêu đề tạo ra thành công.
- Không tái dùng danh sách “đang trend hôm nay” từ một audit cũ. Các trend thời tiết, Thứ Sáu ngày 13, Black Friday quan sát ngày 13/11/2026 là dữ liệu có hạn sử dụng, không phải lịch nội dung cố định.

## Thử có kiểm soát, không hứa hiệu quả trước

- Nêu thay đổi cần thử, nhóm/video, chỉ số chính, cửa sổ theo dõi và yếu tố gây nhiễu. So ở cùng tuổi bài (ví dụ 48 giờ và 7 ngày); đó là mốc thực hành, không phải thời hạn thuật toán đảm bảo phân phối.
- Với thumbnail/tiêu đề phim dài, ưu tiên A/B đồng thời nếu tài khoản có tính năng. Theo tài liệu kiểm ngày 13/11/2026: tối đa ba biến thể, cần tính năng nâng cao, chưa hỗ trợ Shorts, có thể mất hai tuần; kết quả dựa trên thời gian xem và có thể không kết luận khi ít impressions. Kiểm lại trước khi triển khai.
- Đổi bìa trước/sau ở hai giai đoạn không phải A/B ngẫu nhiên: đối tượng và traffic có thể đổi. Không quy toàn bộ chênh lệch cho bìa.
- Nếu chưa đủ báo cáo giờ khán giả online, chọn giờ thuận tiện và ghi là giờ thử. Không gọi 19:30 hoặc bất kỳ giờ nào là “giờ vàng” khi chưa đo. YouTube không xác nhận giờ đăng quyết định hiệu quả dài hạn hoặc bắt buộc đăng mỗi ngày.
- Đăng tách bài có thể giúp đo và giữ quy trình ổn định, nhưng một lần thấy đăng dồn không chứng minh nền tảng phạt spam. Không ép tăng sản lượng khi chưa cải thiện chất lượng.
- Độ dài theo luật dự án và lượng nội dung có nghĩa. Thử nhóm 60–80 giây trong audit này không phải luật chung “càng ngắn càng tốt”; không tự đổi giới hạn thời lượng của series.

## Ca tham chiếu: Lát cắt khoa học, kiểm ngày 13/11/2026

Đây là ảnh chụp số liệu lịch sử để giải thích cách ra quyết định, không phải benchmark nền tảng hoặc trạng thái hiện tại của kênh.

- YouTube Advanced Mode, **15/10–11/11/2026**: 30.446 views, tăng ròng 74 subs, 7 bình luận, 15 chia sẻ. Shorts: 95,4% traffic từ feed, 2,9% từ search; ở lại 40,9%, lướt 59,1%.
- Bút bi: 5.732 views, ở lại 39,6%, AVD 37 giây, APV 53,6%. Keo 502: 1.571 views, ở lại 62,3%, AVD 45 giây, APV 62,9%. Bài học: video nhiều view nhất không tự động là mẫu tốt nhất về giữ người xem; tuổi bài/chủ đề còn khác nhau.
- Tai nghe: 720 views, ở lại 31,0%, AVD 21 giây, APV 19,9%. Khăn giấy: 764 views, ở lại 16,5%, AVD 24 giây, APV 21,0%. Gợi ý thử đưa hiện tượng lên sớm; **chưa chứng minh đoạn nào gây rời** nếu chưa đọc retention theo giây.
- Hai phim dài tập 1/2: lần lượt 10.844/4.103 impressions, cùng CTR 1,7%. Tiêu đề live có tiền tố series dài; đề xuất thử câu hỏi lên trước và thumbnail chủ thể lớn. Bộ bốn thumbnail tạo sau audit **chưa có số liệu hậu thử nghiệm**.
- TikTok Studio: 39 bài; 64 views/7 ngày, 66/28 ngày. Traffic 7 ngày: hồ sơ 85,9%, search 14,1%, For You 0%. Các bài mới kiểm tra để Everyone, tài khoản không riêng tư, vùng Việt Nam.
- Đại ca xác nhận Account check toàn dấu tích. Agent mở bài QR `https://www.tiktok.com/@latcatkhoahoc/video/7707275239188745480` trong phiên chưa đăng nhập và thấy phát được. Chưa có kết quả thông báo đủ điều kiện For You ở ứng dụng cho từng bài, nên **nguyên nhân không có traffic For You vẫn chưa chốt**.
- Có bảy bài TikTok đăng trong 27 phút tối 12/11; đây chỉ là dữ kiện lịch đăng, không phải bằng chứng bị phạt.

## Nguồn chính thức cần đối chiếu khi dùng

Các nguồn này đã được đọc qua web/trình duyệt trong audit 13/11/2026. Tính năng và đường dẫn giao diện có thể đổi; kiểm lại các chi tiết phụ thuộc thời gian.

- [YouTube: Search and discovery cho Shorts](https://support.google.com/youtube/answer/11914225?co=YOUTUBE._YTVideoType%3Dshorts&hl=en).
- [YouTube: hiệu quả, giờ đăng, thay tiêu đề/thumbnail](https://support.google.com/youtube/answer/141805).
- [YouTube: tiêu đề và thumbnail](https://support.google.com/youtube/answer/12340300?hl=en).
- [YouTube: A/B tiêu đề và thumbnail](https://support.google.com/youtube/answer/16391400).
- [YouTube: vai trò của tags](https://support.google.com/youtube/answer/146402).
- [YouTube: cập nhật cách đếm Shorts views](https://support.google.com/youtube/thread/333869549?hl=en&msgid=346145541).
- [TikTok: Account check](https://www.tiktok.com/support/faq_detail?id=7543604781319756294&category=web_account).
- [TikTok: điều kiện lên For You và appeal cấp bài](https://www.tiktok.com/support/faq_detail?id=7543897463728642616&category=web_privacy_user_safety).
- [TikTok: tài khoản không được đề xuất](https://www.tiktok.com/support/faq_detail?id=7543604783110969862&category=web_privacy_user_safety).
- [Google Trends: Trending Now Việt Nam](https://trends.google.com/trending?geo=VN).
