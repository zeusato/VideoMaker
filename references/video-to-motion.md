# Từ video tham khảo tới động tác 3D

Khi người dùng chỉ nêu tên hành động, tìm clip có quyền sử dụng, ưu tiên hai góc thấy rõ mặt đất, đầu, hai chân và đạo cụ. Nếu người dùng đưa clip, bắt đầu từ clip ấy. Agent tự chọn đoạn, khớp, mốc và hướng. Chỉ hỏi về lựa chọn diễn xuất thực sự mơ hồ. Lưu URL, tác giả, quyền, mốc thời gian, cách cắt và thông số mô hình cùng dữ liệu dẫn xuất.

Với nhân vật đã có rig, ưu tiên đọc xương hoặc ma trận trực tiếp. MediaPipe ở đây dùng cho hình người. Khi thử trên hai đoạn mở đầu của LP06-Look và LP06-Twin-Idle-6s, công cụ không nhận được dáng mecha. Nếu thiếu điểm, xem lại vùng cắt và chọn nguồn phù hợp. Không tự lấp bằng tư thế giả.

## Thử một động tác

1. Xem từng pha chuẩn bị, lấy đà, bước, tiếp đất, ra đòn, hãm và thu. So góc khác để hiểu điểm bị che. Chọn một máy không cắt, góc ngang cho bước tiến. Xác định trái phải theo người diễn và kiểm video bị lật.
2. Dùng Python 3.11+, MediaPipe 0.10.32, NumPy, OpenCV và [Pose Landmarker Full](https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_full/float16/1/pose_landmarker_full.task). Chạy scripts/video_pose.py trên một người trong vùng cắt cố định. --crop và --anchor là x y rộng cao trên hình gốc tính bằng pixel. Mốc nền có họa tiết đứng yên giúp bù lia ngang/dọc. Bỏ --anchor khi máy đứng yên. Đổi đoạn nếu máy zoom, xoay, đổi cảnh, nhiều người chồng nhau hoặc mốc nền bị che.
3. Xem lại điểm khớp ở các mốc tiếp đất. Kiểm cả khi độ tin cậy cao. Điểm world của MediaPipe tương đối theo hông. Không dùng chúng trực tiếp làm quãng đi toàn cảnh. Tách đóng mở ngón, hướng kiếm, xoắn cổ tay và độ sâu khi hình không đủ rõ.
4. Với bước đơn tiến và hạ hông ở góc ngang, dùng scripts/step_curve.py. --events nhận ba mốc mili giây trên video gốc, lần lượt bắt đầu tiến, đặt chân, nhận tải. --lead nhận R hoặc L. Công cụ loại khung đảo chân đơn lẻ, hỗ trợ --skip theo mili giây, dừng khi mất khớp quá lâu. So các mốc đã loại với video. Chỉ dùng cho bước không bắt chéo. Các đường cong đã chuẩn hóa từ 0 đến 1. Với động tác khác, chọn lại đại lượng và viết bộ chuyển tương ứng từ các mốc đã trích.
5. Đặt nhịp theo rig đích. Chọn tầm bước theo chiều dài chi, cố định chân trụ, giải IK gối và cổ chân theo đế giày. Nối nhịp chậu, vai, khuỷu, cổ tay. Khi nắm, gắn cán theo hệ lòng bàn tay. Hãm rồi chuyển tải trước khi thu. Phân biệt phần đo, phần lấy từ thư viện và phần dựng thêm.
6. Mở lại bản bake, đo trượt và độ lún ở cả giữa khung, so đầu cuối với neutral. Kiểm riêng kiếm với tay, giáp và sàn, rồi kiểm các cặp cụm còn lại. Xem ngang, trực diện và cận ở tốc độ chậm. Nếu cần kết luận cân bằng động, cần thêm phân bố khối lượng và lực tiếp xúc.

## Khi động tác nhìn thiếu lực hoặc bị trượt

| Dấu hiệu | Kiểm trước | Cách xử lý |
|---|---|---|
| Tay vung mạnh, thân và chân đứng yên | Xem riêng hông, gối và hai bàn chân. Người thật bước, xoay trụ hay giữ thế tại chỗ? | Chọn cách tạo lực theo clip. Nếu bước, xác định chân chịu tải trước khi nhấc chân kia. Xếp nhịp hông, thân, vai và tay quanh mốc đặt chân. |
| Khớp đổi bên dù độ tin cậy cao | So khung trước và sau, kiểm thứ tự hai cổ chân và hướng gối. | Bỏ điểm lỗi đơn lẻ khi clip xác nhận. Khi chân bắt chéo thật hoặc đổi hướng, giữ chuyển động đó và đổi cách theo dõi. |
| Kiếm xuyên gối sau khi thêm bước | Xem cả chuôi, tay, đầu gối và giáp ở góc ngang lẫn chính diện trong lúc hạ người. | Sửa hướng gối, độ cao tay và mặt phẳng quét rồi kiểm lại từ lấy đà tới thu. Giữ nguyên kích thước tay và chiều dài đốt. |
| Cán trượt hoặc lọt qua nắm tay | So vị trí và hướng cán trong hệ lòng tay từ lúc chạm tới lúc nhả. | Để khe đón cán, khép từng ngón, khóa cán theo tay khi nắm. Khi nhả, nối vị trí, hướng và vận tốc ở điểm chuyển sang bay tự do. |
| Đế đứng yên ở khung chính nhưng rung khi quay chậm | Đo các đỉnh đế ở giữa khung, phân biệt lúc lăn gót với lúc áp phẳng. | Giải lại cả chậu và hai chân ở mẫu trung gian trước khi lưu. Chỉ tăng tốc độ phát hoặc lặp ảnh sẽ giữ nguyên lỗi. |
| Nối hai đòn thấy giật | So chân trụ, hướng tiến, tốc độ hông, hướng kiếm và tay đang nắm ở hai đầu nối. | Cùng trụ thì căn theo điểm tì, nối vận tốc và giải lại khớp. Khác trụ thì thêm pha chuyển tải. Giữ cán trong tay nếu đòn sau còn dùng kiếm. |

## Ghi lại để dùng cho cảnh khác

Ghi cạnh mỗi clip đã thử những thông tin sau. Khi chuyển sang nhân vật khác, giữ thứ tự sự kiện nếu cùng ý đồ, đo lại biên độ và thời gian.

- **Trạng thái đầu và cuối** gồm hướng nhìn, chân trụ, tay đang giữ vật gì, vận tốc và tư thế có thể nối tiếp.
- **Nguồn cho từng phần** gồm tệp hoặc URL, đoạn thời gian, quyền dùng, phần đo từ video, phần dùng thư viện và phần tự dựng.
- **Sự kiện và tiếp xúc** gồm nhấc chân, chạm đầu tiên, áp đế, nhận tải, đổi trụ, nắm, nhả. Ghi riêng mốc điều khiển và mốc đo lại sau khi làm mượt.
- **Kết quả và giới hạn** gồm phiên bản rig, tốc độ lấy mẫu, lỗi đã sửa, các cặp va chạm được loại, góc xem, lệnh kiểm và kết quả sau xuất. Phân biệt tốc độ đầu vũ khí với thời điểm va chạm thật.

Ví dụ ở Lạc Phong, nửa khung giữa đặt chân và tốc độ mũi kiếm cực đại là kết quả của một nhát chém gió. Khi đâm, đỡ, xoay hoặc đánh trúng vật, chọn lại mốc theo hành động và mục tiêu.

## Mẫu đã chạy

Trong Video-Studio xem dữ liệu lịch sử ở `films/Phim doc lap/Lac Phong/sources/sword-step` và dùng bản chính ở twin-idle cho các động tác mới. [Video Dourdan 10 của Shev123](https://commons.wikimedia.org/wiki/File:Coupe_du_Monde_juniors_Dourdan_-_10.webm) theo CC0. Chạy từ gốc skill với video và mô hình cục bộ. Nếu chỉ kiểm bước thì dùng thẳng reference.json đã lưu và so kết quả với step.json trong thư mục nguồn. Lưu đầu ra vào thư mục thử riêng. Hai lệnh sau sử dụng mốc của đúng clip Dourdan 10. Chọn lại toàn bộ tham số cho clip khác.

```powershell
python scripts/video_pose.py s10.webm pose.task reference.json --start 16.74 --end 17.8 --crop 450 190 1090 820 --anchor 1020 170 280 120
python scripts/step_curve.py reference.json step.json --events 17058 17309 17434 --lead R
```

Đường cong này cần chuyển thành mục tiêu IK trên rig cụ thể theo [quy trình lắp động tác](../skills/video-3d/references/rigid-motion.md). Đã thử trích 33 điểm trên từng khung. Bản Lạc Phong dùng bốn đường cong của hông và cổ chân. Một góc đơn chưa đủ để tự suy ra chính xác toàn bộ tư thế 3D hay lực tác dụng.
