# Dựng cảnh 3D và phối âm theo góc máy

Khi làm mô hình hoặc chọn bộ dựng, đi từ [video-3d](../skills/video-3d/SKILL.md) để tra kho dùng chung và chọn nhánh theo đầu ra.

Đọc phần liên quan khi dựng cảnh 3D, thiết kế tiếng môi trường hoặc sửa một đoạn nghe chưa hợp lý.

<a id="xuat-3d"></a>
## Xuất phim 3D theo quy trình của tập chuẩn

Đại ca chốt giữ cách xuất hiện tại cho phim dài và Short dựng bằng ModernGL hoặc Blender. Khi làm phim kết hợp nhiều nguồn, chọn cách xuất theo bộ dựng của từng cảnh.

- Với *Dấu vết vũ trụ*, dùng `films/Dau vet vu tru/dung-3d/`. ModernGL vẫn vẽ trên GPU. Sau khi hoàn tất hiệu ứng và phụ đề, `core.py` đọc RGB bằng `finished.read`. Hàm `encode` trong `film.py` chuyển `rgb24` qua pipe sang FFmpeg để mã hóa H.264 bằng `libx264`. Giữ fps, phép lật ảnh, ma trận màu, preset và CRF theo đúng tập. Không lấy thông số của đoạn thử tập 10 áp cho cả series.
- Với Blender, giữ cách xuất đã duyệt của dự án. Nếu Blender cung cấp mô hình cho ModernGL, xuất hình bằng bộ dựng ModernGL của tập.
- Giữ mã thử chia sẻ texture với D3D11 và mã hóa trực tiếp bằng Quick Sync trong thư mục nghiên cứu. Không dùng seek2mp4 hay QP 14/10 cho các cảnh này. Chỉ nén thêm H.265 khi Đại ca yêu cầu riêng và giữ nguyên bản gốc.
- Cảnh vẽ trực tiếp trong trình duyệt bằng HTML/Canvas/WebGL/Three.js tương thích vẫn theo [quy trình seek2mp4](seek2mp4.md). Sau khi ghép, [kiểm hình và phụ đề ở mọi mối nối](review.md#kiem-moi-noi).

## Nhân vật có chuyển động

Đọc [Giải phẫu và chuyển động](giai-phau-va-chuyen-dong.md) từ lúc đặt khớp. Kiểm chuyển tải, bàn chân, tay cầm và đường đi của đầu trước khi phủ vật liệu. Với Blender, [đo trên rig đã tính ràng buộc](kiem-chuyen-dong-blender.md) và so với hình sau biến dạng. Khi đổi tỉ lệ hoặc đổi rig, kiểm lại thời điểm chạm dùng cho tiếng.

## Từ kết cấu đến chất liệu

- Chọn một chi tiết để kiểm ở ba góc. Toàn cảnh phải thấy hình khối và phân biệt được vật liệu. Góc xiên phải thấy chỗ gồ, lõm, bờ sứt và độ bóng. Khi máy chạy ngang, vân phải bám vật, còn phản chiếu thay đổi theo hướng nhìn. Kiểm lại ở kích thước xem thực tế sau nén.
- Dựng hình học cho các chi tiết thay đổi đường viền, tạo khe hở hoặc đổ bóng như giằng ban công và gờ thấu kính. Với bề mặt, đặt đúng tỷ lệ bản đồ màu, pháp tuyến và độ nhám. Đặt vệt nước dưới mép nhô, gỉ quanh mối nối, vùng đá ướt gần tầm sóng. Nếu mọi vật cùng lốm đốm, kiểm lại nguồn vân và kích thước từng lớp.
- Chọn điểm nhìn đầu và cuối mỗi cú máy. Ghi rõ chi tiết nào vừa lộ ra. Cho vật gần lướt qua nhanh hơn vật xa, giữ một mốc nhận ra được khi đổi cỡ cảnh. Kiểm bóng tiếp xúc, độ che khuất và độ tương phản giữa các lớp khi thu nhỏ hình.
- Khi đổi sáng, so cùng một vật ở ngày, đêm và lúc sáng nhất. Kiểm thêm những khung ngay trước và sau khi nguồn sáng hướng vào máy. Nếu mất đường viền kim loại hoặc vân kính, chỉnh riêng nguồn sáng, quầng lóe và tán xạ. Đừng hạ sáng cả cảnh chỉ để cứu bóng đèn.
- Nếu dùng Blender cùng bộ dựng ngoài, dùng chung lưới, tỷ lệ, đường máy, góc nhìn và thời gian. Kiểm mốc khung đầu vì Blender thường bắt đầu ở 1 còn bộ dựng có thể bắt đầu ở 0. Ghi rõ phần nào xem được trong tệp Blender và phần nào cần bộ dựng ngoài.

## Đặt người nghe trong cảnh

Trên bảng mốc, thêm các cột **sự kiện hình**, **nguồn phát**, **điểm nghe**, **mốc nghe**, **lớp cần hạ**. Chọn người nghe đứng tại máy quay hoặc tại một vị trí cố định có lý do trong chuyện. Khi chỉ đổi tiêu cự, khoảng cách đến nguồn âm vẫn giữ nguyên.

- Tách nhạc, giọng nếu có, nền liên tục và tiếng từng sự kiện thành các đường riêng để nghe tách lớp. Khi cắt giữa hai góc cùng địa điểm, nối nền qua mối cắt và cho đuôi tiếng trước tắt tự nhiên. Khi máy thực sự đến gần, điều chỉnh tỷ lệ tiếng trực tiếp và tiếng xa, độ rõ, hướng trái phải và mức che khuất.
- Dùng cùng sự kiện để kích hoạt chuyển động và tiếng. Chọn những va chạm nổi bật, lấy thời điểm bắt đầu tiếp xúc thay vì đỉnh bọt đã tung lên. Với nguồn xa, ghi độ trễ có chủ ý. Ví dụ, chớp và sấm có chung mốc gốc, tiếng sấm tới sau. Tia sáng quét ngang chỉ cần tiếng nếu có nguồn phát phù hợp hoặc dụng ý nhạc rõ ràng.
- Khi cần hút lặng, thử hạ nhạc và tiếng phụ trước. Giữ một lớp nền nhận biết được nếu biển vẫn động, mưa vẫn rơi. Hạ cả bản phối là lựa chọn diễn đạt đặc biệt. So hai bản cùng mức nghe để phát hiện cảm giác hụt nền hoặc tiếng bật lại quá mạnh.

## Soát từng mốc

1. Xem đoạn có cả hình và tiếng ở tốc độ thật, gồm vài giây hai bên mốc. Nghe riêng nền, tiếng sự kiện, rồi cả bản phối. Tìm tiếng lặp đều, sai chất liệu, sai hướng, mất đuôi, đổi phối cảnh vô cớ hoặc bị nhạc che. Nếu chưa nghe được, ghi rõ phần nào chỉ mới kiểm qua mã hoặc số đo.
2. Khi nghi hụt nền, dùng [cue_levels.py](../scripts/cue_levels.py) với Python 3 và FFmpeg. Chạy trên MP4, rồi trên từng đường tiếng cùng gốc thời gian nếu có. Tham số là giây tính từ đầu tệp.

   ```sh
   python "$SKILL/scripts/cue_levels.py" "film.mp4" 15 21
   ```

   Báo cáo so sánh RMS theo dBFS ở ba khoảng so với mốc, từ −1 đến −0,8 giây, từ −0,18 đến −0,03 giây và từ 0 đến +0,18 giây. Giá trị chênh âm lớn chỉ ra chỗ nên nghe lại. Cửa sổ trước có thể chứa tiếng khác, nên cần đối chiếu với hình. Với mốc sát đầu hoặc cuối, `null` nghĩa là thiếu dữ liệu hoặc im hẳn. Phép đo này không xác định được tiếng nào phát sai, cũng không thay thế đo LUFS và true peak.
3. Khi sửa riêng tiếng, giữ hình đã duyệt. Ghép lại với luồng hình gốc bằng cách chép nguyên video nếu thông số phù hợp. Kiểm lại mốc đầu, cuối, các cú nhấn và độ dài hai luồng sau ghép.

## Bài học từ Hải đăng trong giông, 21/12/2026

Đại ca đánh giá cao phần hình. Có thể tra `films/Phim doc lap/Hai dang/` trong VideoStudio để xem cách phối lưới Blender với vật liệu trong `site.frag`, kính trong `panes.frag` và máy quay trong `timeline.py`. Dùng lại kỹ thuật theo cảnh, để đề tài và phong cách đã duyệt quyết định bố cục.

Đại ca nhận xét vài chỗ tiếng chưa hợp lý, chưa chỉ mốc. Kiểm mã thấy `sound.py` hạ cả nhạc lẫn nền trước lúc bật đèn và trước tiếng sấm. Mốc sóng vỡ trong `spindrift.py` và tiếng sóng được viết riêng nên có thể lệch khi sửa hình. Đây là hai giả thuyết để kiểm nghe. Bản MP4 đạt −14,1 LUFS và −5,6 dBTP vẫn cần lượt soát theo cảnh.
