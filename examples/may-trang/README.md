# Mây trắng · Diễn xuất của chó lông trắng

[Xem hai bản chạy đồng thời](so-sanh.mp4) · [Bảng phản ứng](instinct.py) · [Tính chuyển động theo đà](follow.py) · [Chạy thử](demo.py)

Phim 3D 30 giây, 30 hình/giây. Chú chó nghe tiếng chim, chú ý đến bướm, chạy theo rồi ngồi xuống. Bản đầu đã kiểm chân trụ và sửa hình ngực, nhưng phần đuôi, tai và lưỡi vẫn trông cứng. Bản sau giữ thời điểm đặt chân, thêm phản ứng theo hoàn cảnh và điều chỉnh máy quay.

Clip so sánh dài 460 khung, không tiếng. Trái là bản trước, phải là bản sau. Hai bên cùng thời điểm, có thay đổi góc máy ở cảnh đi bộ và ngồi. Xem một lượt bình thường rồi phát lại nửa tốc độ.

| Mốc trong clip | Mốc phim gốc | Điều cần quan sát |
|---|---|---|
| 0–3,33 s | 0,50–3,83 s | Nghe động, hai tai đổi hướng lệch nhau. Đầu nghiêng theo sau. Chó ngừng thở há miệng một lúc, thu lưỡi để hít ngửi, rồi thả lỏng. |
| 3,33–7,33 s | 8–12 s | Góc từ sau chếch sang ngang làm rõ đuôi vẫy từng đợt. Đuôi hạ khi chó cúi mõm, vẫy lại khi ngẩng lên. Theo dõi gốc và ngọn ở lúc đảo chiều. |
| 7,33–9,67 s | 16,33–18,67 s | Khi chạy vòng về, thân đổi hướng trước ngọn đuôi. Tai hơi ngả, lưỡi nảy theo đầu và hàm. |
| 9,67–12,67 s | 24–27 s | Hít ngửi, ngẩng đầu rồi hạ hông. Đuôi lượn sang bên khi ngồi. Xem khoảng hở giữa đuôi, chân và nền. |
| 12,67–15,33 s | 27–29,67 s | Khi bướm tới gần, mõm vươn ra, môi khép dần. Bướm đậu, mắt chớp, đầu giật nhẹ và nghiêng. |

## Dùng lại trong cảnh khác

- Chọn dấu hiệu theo loài và ngữ cảnh. Xem [ASPCApro](https://www.aspcapro.org/resource/canine-body-language-tips) và [Dogs Trust](https://www.dogstrust.org.uk/dog-advice/understanding-your-dog/body-language) để đối chiếu cách quan sát chó. Các mốc diễn và hệ số dưới đây là lựa chọn cho phim này. Không suy ra ý nghĩa cố định từ riêng một cái vẫy đuôi.
- Chạy `python -B demo.py` ở thư mục này bằng Python có NumPy. Chương trình dùng chuyển động giả lập để kiểm độ trễ, hai tai, nhịp thu lưỡi và tính lặp lại. Có thể chạy không cần BVH, Blender hay mạng. Mã minh họa riêng phần điều khiển, không dựng lại toàn bộ phim.
- Khi dùng với rig thật, đưa vào `solve(times, hip, head, heading, side, tail_hint)` theo từng đoạn chuyển động liên tục. Dùng lưới thời gian đều, ít nhất ba mẫu, theo giây của phim. `hip`, `head` là vị trí thế giới N×3 tính bằng mét với Z hướng lên. `heading` là góc thân trên XY tính bằng radian. `side` là vectơ đơn vị sang trái N×3. `tail_hint` là hình chiếu của vectơ từ hông đến chóp đuôi nguồn lên `side`, tính bằng mét. Nếu thiếu mốc đuôi, truyền một dãy số 0. Đặt lại lịch hành động trong cả hai tệp cho phim mới.
- Với sáu đoạn đuôi, lấy `pitch, yaw` từ `tail[frame, i]`. Đây là góc so với thân. Không cộng dồn góc giữa các đốt. Đặt gốc ở chậu rồi tính lần lượt mỗi đốt theo công thức dưới. Trước khi chốt góc, kiểm khoảng cách đến nền theo bán kính đuôi có lông, nhất là lúc hạ hông.

```python
from math import sin, cos
direction = (left*sin(yaw) - forward*cos(yaw))*cos(pitch) + up*sin(pitch)
end = start + rest_length*direction
```

- `ears` và `bend` có trục thời gian, bên trái/phải và ba góc ngả, xòe, xoay. Dùng `ears` ở gốc tai, `bend` ở khớp chóp kế thừa gốc. Đổi dấu theo bên và hệ trục rig. Chó tai cụp cần dựng lại trục và độ mềm.
- `tongue` cho độ thè, lệch bên và độ võng tương đối. Dựng đường giữa trong hệ hàm dưới, giữ gốc trong miệng, tăng ảnh hưởng ra đầu lưỡi. Giới hạn theo độ mở hàm, kiểm lại ở môi và răng. Dùng các mốc `sniffs` và `breaths` cho âm thanh. `performance(t)` trả về cường độ hít, thở, khép miệng, chú ý, góc nghiêng, góc gật, góc quay và mức chớp mắt.
- Khi kiểm, tắt từng lớp để phân biệt tác động của xương, da, lông, góc máy và âm thanh. Nếu tầng chuyển động theo đà vẫn chạy khi đứng yên lâu, kiểm lại tín hiệu dẫn và độ tắt dần. Thử phát ngược thứ tự truy cập khung sau khi tính trước để bắt sai lệch do trạng thái cũ.

[Nguồn phim gốc](CREDITS.txt) · [Điều khoản nguồn chuyển động](LICENSE-motion.txt) · [Quy trình giải phẫu](../../references/giai-phau-va-chuyen-dong.md)
