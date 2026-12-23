# Dựng mecha, robot và giáp cứng theo ảnh chuẩn

Đọc khi đã chốt bộ ảnh 2D nhiều góc và cần ra mô hình có xương, có vân, có hành động. Bộ mã đi kèm nằm ở [kit](../kit/README.md): dựng tấm giáp từ điểm ảnh, vẽ vân, lắp rig, mô phỏng vải, xuất GLB, đóng trình xem và tự kiểm.

Rút từ một mecha 49 m dựng trọn bằng mã (116 cụm, 296 xương, 660 nghìn tam giác, tám hành động). Số đo trong bài là của mẫu đó, chỉ dùng để ước lượng.

## Thứ tự làm

1. **Đọc ảnh thành số.** Chọn một tờ ba góc làm chuẩn tỉ lệ, đổi px sang mét. Kẻ lưới tọa độ lên từng vùng phóng to rồi ghi tọa độ các đỉnh giáp ở cả ba góc. Ghi rõ tờ nào quyết định phần nào khi các tờ lệch nhau.
2. **Đặt khớp trước, giáp sau.** Vai, khuỷu, cổ tay, hông, gối, cổ chân, mũi chân. Trục gối lấy vuông góc với cả đùi lẫn cẳng, vì chân thật không nằm gọn trong một mặt phẳng.
3. **Dựng khung máy tối bên trong**, rồi tới trống khớp, rồi mới ốp giáp. Khe giữa hai tấm giáp phải nhìn thấy máy, không nhìn thấy khoảng trống.
4. **So từng vùng**: ảnh mẫu, bản dựng và hai lớp chồng nhau, cạnh nhau trên một tờ. So cả bóng khối lẫn chi tiết. Đừng đợi xong toàn thân mới so.
5. **Lắp rig và gập thử ngay** khi mới có khối thô. Gập tới 95% giới hạn, đo giáp cắm vào nhau, sửa hình trước khi chạm vào vân.
6. **Vân, rồi bóng khe, rồi hành động, rồi vải**, cuối cùng mới xuất và đóng trình xem.
7. **Bản xuất phải tự kiểm**: mở lại trong Blender trống, so xương và diện tích với bản nguồn.

Giữ mỗi lệnh dưới hai phút bằng cách tách phần và chạy song song. Trên máy tính xách tay, dựng lại mẫu 49 m từ cụm tới bản giao mất bảy phút rưỡi trong lúc máy còn render việc khác; mẫu 12 m đi kèm mất 75 giây.

## Đọc đúng ảnh thiết kế

- **Vệt trắng trên pha lê, kính, thép bóng là ánh sáng.** Không dựng vệt sáng thành thanh nổi. Dựng viên đá có mặt cắt, độ nhám thấp, gờ sáng và để ánh sáng chạy theo góc nhìn.
- **Ô phát sáng nhỏ trên giáp thường là tinh thể sáng từ trong**, có viền sẫm hơn lõi. Đo bề rộng vệt sáng trên ảnh rồi mới đặt, vệt sáng hay bị dựng to gấp đôi.
- **Mảng trống trên bản vẽ là chủ ý.** Không rải ốc, khe, ống vào chỗ ảnh để phẳng.
- **Nơi không thấy ở ảnh nào** thì suy từ cơ cấu, ghi là phần suy đoán trong README của mô hình.
- Chi có thể xoay lệch so với thân, nên mỗi chi cần một góc xoay riêng. Góc đó suy từ bề rộng ở ảnh ngang và ảnh thẳng: `tan ψ = rộng ngang / rộng thẳng`.
- Ghép mốc phía trong ở ảnh thẳng với mốc phía ngoài ở ảnh ngang khi chi có hai bản giáp đối xứng. Ghép nhầm thì tấm bị xoắn.

## Tấm giáp

- **Mỗi tấm là một khối kín** có mặt trên, vát, thành và đáy. Vát hẹp ở cạnh trên, rộng ở cạnh dưới. Mép dùng vật liệu riêng sáng hơn mặt, cho ra đường bắt sáng mảnh.
- **Tấm cong quấn quanh chi** phải có sống bám mặt thân (`ridge='om'`). Tấm phẳng căng giữa các đỉnh viền sẽ bị thân đâm qua.
- **Chỏm giáp gập nhiều hướng** thì tách mỗi mảng một tấm, ghép sát bằng `manh`. Gộp một tấm thì lớp đáy cắt ngang và lòi ra mặt trước. Diện bốn đỉnh không phẳng thì tách tam giác.
- **Vảy phủ thân** bỏ các lá nằm gọn dưới giáp (`skip=cover(...)`), lùi các lá trồi lên mặt giáp (`lui`).
- **Khe ghép** giữa hai tấm cùng mảng chỉ cỡ 0,4 px ảnh, là nét mảnh chứ không phải rãnh.
- **Tấm quay xuống đất** lộ thành dày. Làm mỏng mũi bằng hệ số dày theo đỉnh.
- **Trước khi đặt tấm**, bắn tia theo hướng nhìn để biết mặt đang lộ sâu bao nhiêu (`cham.py`). Đoán độ sâu là nguyên nhân chính của tấm chìm hoặc bay.
- **Không trộn tọa độ ảnh với tọa độ dựng.** Chạy `lac.py` sau mỗi lần ráp để bắt mảnh bay lạc.
- Vàng và đồng chạm nổi: vành sáng mảnh, mặt sẫm rộng, một sống. Sọc đều một hướng trên khối vàng nhìn thành vỏ ca cao.

## Khớp cơ khí

- Khớp kín bằng các trống giáp đồng tâm lồng nhau, pít-tông nằm trong rãnh. Hai đầu trục nằm khuất.
- Tấm che giữa hai cụm chạy theo một phần góc khớp, kèm trượt. Tìm hệ số bằng cách quét và đo độ cắm (`tim_theo.py`), không chỉnh bằng mắt.
- Pít-tông tính bằng hai chốt ngắm nhau. Khớp gập sâu cần ống ba đoạn.
- Khóa xoay các xương phụ theo **tên khớp chính xác**. Khóa theo tiền tố lỏng đã từng khóa nhầm chín xương vải mỗi bên.
- Chuỗi IK cần gập sẵn vài độ ở dáng nghỉ, nếu không gối lật ngược.
- Đo giáp cắm nhau bằng số lần tia cắt lẻ hay chẵn. Hỏi mặt gần nhất cho kết quả sai ở tấm mỏng.

## Vật liệu và vân

- **Có vân khác với làm cũ.** Mặc định là máy được bảo dưỡng tốt: mặt mờ, vân mịn, vài xước mảnh, mép sáng nhẹ. Không gỉ, không tróc, không vệt nước, trừ khi được yêu cầu.
- Mỗi vật liệu cần màu, vân nổi và bản đồ nhám–kim loại. Độ nhám đổi nhẹ trên mặt là thứ làm mất vẻ nhựa bóng.
- Cỡ vân tính bằng mét ngoài đời. Vân đúng cỡ là thứ báo cho mắt biết vật to bao nhiêu.
- Họa tiết lặp phải có số chu kỳ nguyên trong mỗi ô.
- Bóng khe nướng vào màu đỉnh. Vật rời, như vũ khí hay vòng lơ lửng, nướng riêng để không in bóng cố định lên thân.
- Tinh thể và đường năng lượng lấy màu theo một bản UV thứ hai tên `Nong`: trục dọc là nhiệt từ viền sẫm tới lõi sáng. Cách này còn nguyên khi sang glTF.
- Phát sáng giữ từ 1,0 trở xuống khi trình xem dùng Khronos PBR Neutral. Cao hơn thì cháy trắng, mất màu.
- Đo màu theo nhóm vật liệu trên ảnh mẫu và ảnh dựng (`domau.py`), rồi sửa theo số. Duyệt màu ở đúng kiểu chuyển sắc của bản giao.

## Vải

- Một chuỗi xương cho mỗi tà nhìn cứng như ván. Dùng **lưới xương** nhiều cột, nhiều hàng, mỗi đỉnh tối đa bốn xương.
- Dáng vải mô phỏng bằng hạt có trọng lực, sức cản gió, đà của thân và va chạm với khối đo từ lưới thật, rồi ghi thành góc xương ở từng khung. GLB mở ở đâu cũng có vải động.
- Cùng một lõi mô phỏng chạy khi ghi hành động và khi người xem kéo khớp trong trình xem.
- Khối va chạm đo từ lưới gắn xương phải tính theo dáng xương **đang đặt**. Tính theo dáng nghỉ thì khối lệch tới 2 m khi tệp được lưu ở giữa một hành động.
- **Trọng lực theo cỡ:** với vật khổng lồ, dùng `9,81 × (cao / 1,75)^0,29`. Mẫu 49 m ra 26 m/s². Trọng lực thật cho vải rơi quá chậm bên cạnh động tác phim.
- Hành động lặp: chạy vài vòng rồi hòa đoạn cuối vào đoạn đầu. Hành động một lượt: giữ khung đầu cho vải nằm yên trước.
- Vải ra từ sau tấm giáp, nếp tỏa từ chỗ treo, gấu cuộn dày hơn mặt.

## Vũ khí và tay nắm

- Bàn tay ôm cán: khép từng đốt tới khi chạm (`nam.py`), ngón cái ở phía đối diện. Kiểm trục lòng bàn tay so với trục cán.
- **Cầm một tay:** quét chỗ nắm mà mọi khớp còn dư tầm (`mot_tay.py`). Gõ đại một điểm nắm thường làm cổ tay vượt giới hạn.
- **Cầm hai tay:** cho trước dáng thân và hướng cán, giải vị trí tay bằng bình phương tối thiểu với phần dư là giới hạn khớp, tầm với và khoảng hở với thân. Thử nhiều điểm đầu (`hai_tay.py`).
- **Đường đánh:** giải cả đoạn cùng lúc, phạt gia tốc. Giải từng khung sẽ giật. Hông đi trước, rồi lưng, ngực, sau cùng là lưỡi. Lưỡi luôn hướng theo vận tốc.
- Coi chừng gối gần duỗi thẳng, chỗ đó IK nhảy.

## Hành động

- Vật càng lớn càng chậm: thời gian một bước tỉ lệ với căn bậc hai của chiều cao, bước dài hơn.
- Bàn chân trụ không được xoay. Khi lăn bàn chân, xoay quanh gót lúc đặt và quanh mũi lúc đẩy.
- Đo trượt ở **các đỉnh đế đang chạm đất**, không đo ở xương cổ chân.
- **Khóa mọi kênh người dùng chỉnh được trong mọi hành động**, kể cả ô thuộc tính. Thử bằng cách phá dáng trước khi đổi hành động (`doc_lap.py`).
- Phần lơ lửng né giáp bằng trình điều khiển theo góc thân. Đo khoảng hở ở mọi khung.

## Xuất và trình xem

- Gộp cụm cứng thành vài lưới gắn xương trọng số 1. Bỏ lưới UV thừa, bỏ mảnh vụn mỏng hơn độ phân giải của Draco.
- Nướng hành động khi đã tắt lưới, rồi chèn thẳng vào GLB bằng numpy. Nhanh hơn nhiều so với bộ xuất mặc định.
- Bộ máy khớp viết lại trong trình xem phải so với mẫu lấy từ Blender. Euler `YZX` của Blender là `XZY` của three.js.
- Bộ nhập của Blender thêm `.001` khi trùng tên, đừng so tên thô.
- Mỗi nút trong trình xem cần thử cả lúc bật lẫn lúc trở về ban đầu.

## Cho thấy độ lớn

- Máy thấp ngang tầm người, cách 60–70 m, góc mở khoảng 55°, có vài người đứng cạnh bàn chân.
- Chừa khung cho vật dài nhất ở mọi khung của động tác.
- Quay từ trình xem thì gộp nhiều lượt vẽ mỗi khung để có nhòe chuyển động (`quay.cjs`). Ghi rõ dải màu `tv` và `bt709` khi mã hóa, nếu không ảnh bạc màu ở trình phát khác.

## Kiểm trước khi giao

| Phép đo | Công cụ | Mức của mẫu 49 m |
|---|---|---|
| Trùng đường bao với ảnh ba góc | `bong.py` | 86–92% |
| Khớp vượt giới hạn, hụt IK | `dien.py` | 0 khớp vượt, hụt tối đa 3 cm ở một hành động |
| Giáp cắm nhau khi gập và khi diễn | `khop.py`, `va_cham.py` | chỉ còn tấm che lồng nhau, xem bằng mắt không lộ |
| Trượt chân, lún đất | `soat_dien.py` | nhát chém trượt dưới 1,5 cm mỗi khung |
| Vải lún vào thân, khung cuối khớp khung đầu | `soat_vai.py` | dưới 0,2 m; lúc nhấc cao đùi có 1% mặt vải lún 1 m ở sát hông |
| Khoảng hở phần lơ lửng | `khoang_ho.py` | trên 1,7 m |
| Tay còn bám cán | `tay_can.py` | lệch dưới 2 cm |
| Bản xuất trùng bản nguồn | `kiem.py` | 2 mm bản đủ, 16 mm bản web |
| Đổi hành động không sót dáng | `doc_lap.py` | 0 |
| Trình xem | `thu-xem.cjs` | không gọi mạng, không lỗi |

**Chạy phép kiểm trên chính tệp giao**, không chỉ trên tệp trung gian. Tệp giao mở ra ở dáng khác nên lộ lỗi mà tệp trung gian giấu đi.

Đạt hết các phép đo vẫn phải xem ảnh. Xem từng vùng cận, xem lưng, xem ở cỡ người dùng sẽ nhìn. Sai số tính theo cỡ mẫu: 1 cm trên người máy 2 m là lỗi, trên mecha 49 m thì không ai thấy.

Khi sửa bộ công cụ, dựng lại một mẫu đã giao rồi so số xương, ràng buộc, trọng số và số tam giác với bản cũ. Cách này bắt được lỗi khóa nhầm xương mà nhìn ảnh không ra.
