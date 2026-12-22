# Giải phẫu và chuyển động của người, sinh vật

Đọc trước khi dựng hình, gắn xương hoặc sửa chuyển động nhân vật. Với đồ họa 2D, áp dụng cách quan sát, thứ tự truyền lực và kiểm hình nghiêng. Với Blender, xem thêm [cách đo trên rig](kiem-chuyen-dong-blender.md). Không cần rig toàn thân cho một cận cảnh nếu các khớp lân cận đã truyền lực thuyết phục.

## 1. Bắt đầu từ hành động quan sát được

- Viết động từ, mục tiêu, thứ đang mang, địa hình, tốc độ và điểm chịu lực. “Một người lách qua cửa hẹp, giữ cốc nước đầy” cho biết tay nào cần ổn định, vai nào phải né, lúc nào hông xoay. “Đi tự nhiên” chưa đủ để đặt khóa.
- Tìm video thật cùng loài, dáng, tải và kiểu vận động. Ưu tiên một góc ngang để đo bước, một góc trước hoặc chéo để thấy đổi trọng lượng. Ghi URL, tác giả, mốc thời gian, tốc độ phát và quyền sử dụng. Tách quan sát để học, nhập dữ liệu vào rig, dùng lại mesh và phát hành tư liệu. Không lấy giấy phép mã nguồn thay cho điều khoản của từng tài sản.
- Xem từng hình quanh chạm, nhấc, đổi hướng và hãm. Ghi một dòng cho mỗi pha trong treatment theo mẫu dưới. Đánh dấu chỗ bị che hoặc chưa chắc. Nếu chỉ có một góc, kiểm lại chiều sâu bằng góc khác hoặc mô hình thử. Không đo mét từ ảnh phối cảnh khi thiếu chuẩn tỉ lệ.

| Khung | Chạm vào đâu, bằng phần nào | Hông, ngực, đầu | Đường đi của tay, chân tự do | Điểm đổi lực và tiếng |
|---|---|---|---|---|
| Ghi theo cảnh | Gót, ức bàn chân, đầu ngón, bàn tay, cánh, vật giữ | Hướng, độ nghiêng, nhô lên hoặc hạ xuống | Cung chuyển động, khoảng hở | Vào tải, rời tải, tiếp đất, dư chấn |

Dựng nháp với khối chậu, lồng ngực, đầu, bàn tay, bàn chân và các đoạn chi. Chạy máy cố định ngang và trước ở tốc độ thật trước khi thêm da, giáp, rung máy, nhòe chuyển động hoặc hiệu ứng. Nếu động tác chưa đọc được, sửa tư thế, điểm tựa hoặc khoảng cách giữa các tư thế trước.

## 2. Cơ thể người

### Tạo hình và gắn xương

- Dựng từ các mốc nhìn thấy và tâm khớp ước lượng nằm bên trong. Đối chiếu đỉnh vai, xương đòn, cung sườn, mào chậu, mấu chuyển lớn, bánh chè, hai mắt cá, gót và gốc ngón. Đo tỉ lệ trên chính nhân vật. Cơ thể trẻ nhỏ, người già, vận động viên hoặc cơ thể có hạn chế vận động cần mẫu riêng.
- Tách chuyển động toàn thân, chậu, lồng ngực, cổ và đầu. Chia cúi, nghiêng, xoay qua các đoạn cột sống phù hợp. Khi giơ tay, cho đai vai tham gia, xương bả vai trượt và xoay theo lồng ngực. Quan sát xương đòn và khoảng hở nách. Không ép một tỉ lệ xoay vai cố định ở mọi góc. Xem [bản đồ Z-Anatomy](https://github.com/Z-Anatomy/Models-of-human-anatomy), [OpenSim](https://opensimconfluence.atlassian.net/wiki/spaces/OpenSim/pages/53090607/Musculoskeletal%2BModels) và [tổng quan về chuyển động xương bả vai](https://pmc.ncbi.nlm.nih.gov/articles/PMC12398250/).
- Dựng hướng gập khuỷu và gối bằng tư thế nghỉ hơi gập cùng điểm định hướng ngoài trục. Giữ ổn định khi chi gần thẳng. Phân bố sấp ngửa dọc cẳng tay, để cổ tay gập và nghiêng, ngón cái xoay đối diện các ngón cầm. Xem [OpenStax, các kiểu vận động](https://openstax.org/books/anatomy-and-physiology-2e/pages/9-5-types-of-body-movements).
- Chân có tâm hông, gối, cổ chân, gót, đệm trước bàn và ngón. Tạo điểm lăn riêng dưới gót và gốc ngón. Đầu xương cổ chân nằm trên mặt đất khi đang đứng. Chỉ dùng điểm ở đế thực để kết luận bàn chân xuyên sàn.
- Cho các vòng lưới chạy theo nếp gập. Thử ngồi xổm, nâng tay qua đầu, chống tay, xoắn cẳng tay, khép ngón và quay đầu. Xem lưới sau biến dạng từ nhiều hướng. Sửa vùng da bị kéo nhầm bằng trọng số, xoắn bằng xương phân bố xoay, mất thể tích cục bộ bằng shape key hiệu chỉnh. Kiểm cả tư thế phối hợp như giơ tay đồng thời xoay thân. Tách phụ kiện cứng khỏi vùng da co giãn.

### Đặt nhịp và trọng lượng

- **Đi bộ.** Từ lần một chân chạm đất đến lần chính chân đó chạm lại là một chu kỳ. Lần lượt xác định chạm, nhận tải, trụ giữa, nhấc gót, rời ngón, vung qua và hãm đón bước. Khi đổi chân, kiểm hai khoảng cùng chống. Với bước đi thường gặp trên nền phẳng, chậu chuyển về phía chân trụ, gối mềm khi nhận tải, thân lên cao hơn khi đi qua chân trụ. Gót có thể đi trước khi chạm, rồi điểm tựa lăn về trước. Không ghim cả đế suốt pha lăn. Dùng nhịp từ [các pha dáng đi](https://pmc.ncbi.nlm.nih.gov/articles/PMC8599134/) và clip đã chọn, không đóng cứng phần trăm.
- **Phối hợp hai nửa thân.** Ở nhiều nhịp đi thông thường, tay và chân đối bên tiến cùng nhau. Kiểm góc xoay tương đối ngực và chậu, quỹ đạo mắt cá, bàn tay và độ ổn định của đầu. Với bước rất chậm, quay người, chống gậy, bế trẻ hoặc mang vật nặng, đo lại nhịp và tay nào bị ràng buộc. [Tổng quan phối hợp tay chân](https://pmc.ncbi.nlm.nih.gov/articles/PMC6093959/).
- **Chạy, tăng tốc và dừng.** Tìm khoảng chống ngắn, chân thu gót, gối dẫn ra trước và khoảng cả hai chân rời đất nếu mẫu có. Đổi độ nghiêng thân và khoảng đặt chân theo gia tốc. Khi dừng, xem bàn chân hãm, chậu đi tiếp bao nhiêu và tay bù thế ra sao. Tăng tốc một vòng đi bộ đơn thuần vẫn dễ cho ra dáng đi bộ. Nếu bước tại chỗ, khôi phục vận tốc nền dự kiến trước khi đo trượt.
- **Nhảy và đáp.** Đánh dấu hạ trọng tâm, đạp, rời điểm tựa cuối, đỉnh quỹ đạo, chạm đầu tiên, hấp thụ lực rồi ổn định. Khi chỉ có trọng lực, khối tâm đi theo cung đạn đạo. Thu chân thay đổi vị trí chậu so với khối tâm. Không buộc chậu đi đúng cung đó. Chỉ dùng hình chiếu khối tâm so với vùng đỡ như kiểm tra gần tĩnh. Lúc chạy hoặc lao người còn có động lượng.
- **Với, nắm, nhấc, ném.** Xác định vật đủ gần hay phải bước thêm. Với vật nặng, thử cách đổi chân trụ và đưa vật sát người. Khi đã nắm, kiểm khoảng cách bàn tay đến đúng tay cầm trong hệ tọa độ của vật. Hai tay chung một vật cần một chuyển động dẫn, tay kia bám điểm phụ. Khi đổi từ xoay tự do (FK) sang bám mục tiêu (IK), khớp tư thế hai hệ tại khung đổi rồi mới đổi trọng số. Khi thả, vật kế thừa hướng và vận tốc tại điểm thả.
- **Diễn xuất.** Gắn hướng nhìn với điều nhân vật biết. Tùy ý định, thử mắt tìm đích rồi đầu và ngực theo, hoặc cả thân giật đồng thời khi bất ngờ. Khi đứng yên, cho nhịp thở tác động nhẹ đến sườn và vai nếu thấy được. Tóc, vải, mô mềm và đồ đeo đi theo gia tốc, có độ trễ và tắt dần. Không thêm nhiễu độc lập lên mọi khớp.

## 3. Sinh vật khác

**Kiểm hình thể trước khi phủ lông.** Dựng khung xương và tâm xoay trước, rồi đắp khối cơ theo tiết diện dọc xương. Nối da ở vai và lồng ngực, đùi và chậu, gáy, má và sống mõm. Giữ hõm mắt, góc hàm, nếp gấp và chỗ cơ trượt qua nhau. Các khối cầu, trụ chồng nhau chỉ dùng để dò tỉ lệ. Nếu dựng bằng trường khoảng cách, hợp khối có kiểm soát, dựng lại lưới, gán trọng số qua khớp rồi kiểm lại độ đầy khi co và duỗi. Mắt, răng, lưỡi có thể tách riêng. Một lưới kín vẫn có thể sai hình thể.

Xem cùng tư thế trước và sau khi phủ lông ở góc nghiêng, chính diện và ba phần tư, cả lúc chịu lực lẫn khi vươn hết chân. Nếu đường viền bị thắt, lộ mép ghép hoặc khớp lép đi, sửa khối và trọng số trước khi chải lông. Ở pha tì chân, đo cả độ cao lẫn vận tốc ngang so với mặt đỡ để tránh khóa nhầm ngón đang vung sát đất. Kiểm lại phía dưới đệm chân trên lưới đã biến dạng và đo độ trôi trong khoảng tì, tách riêng pha lăn bàn chân. Khi đổi lưới hoặc chuyển động, đo lại tiếp xúc trước khi đặt tiếng bước.

| Chủ thể | Dựng và kiểm |
|---|---|
| Chó, mèo, ngựa | Xác định phần bàn chạm đất. Ở chân sau, khớp cao nhô về trước là gối, chỗ gập thấp hướng ra sau thuộc vùng cổ chân. Xem bả vai trượt theo lồng ngực khi chân trước vươn. Ghi bốn hàng tiếp xúc trái trước, phải trước, trái sau, phải sau. Phân biệt bước đi bốn nhịp, chạy nước kiệu theo cặp chéo, chạy cùng bên và phi theo chân dẫn. Đo lại cột sống, độ gập thân và pha bay theo loài. [Giải phẫu so sánh](https://vanat.ahc.umn.edu/run/) và [thư viện dáng đi của Đại học Minnesota](https://vanat.ahc.umn.edu/gaits/info.html). |
| Chim và dơi | Tách vai, khuỷu, cổ tay, phần ngoài cánh. Quan sát đường đầu cánh, diện tích xòe và góc xoắn cả nhịp đập xuống lẫn thu lên. Đổi pha khi cất cánh, lượn và xòe hãm. Với dơi, xem cả ngón và độ căng màng. [Nghiên cứu chuyển động cánh](https://pmc.ncbi.nlm.nih.gov/articles/PMC3385481/). |
| Cá và thân dài | Chọn vùng sinh lực theo loài, từ toàn thân đến chủ yếu ở đuôi. Đo độ trễ dọc thân và biên độ từng đoạn. Giữ chiều dài đốt, lấy mẫu đường đi theo chiều dài cung. Tích lũy pha bằng tích phân tần số theo thời gian, tránh nhân thời gian tuyệt đối với tần số đang đổi. Kiểm cả lúc tăng tốc và sau nhiều phút. [Các kiểu bơi](https://pmc.ncbi.nlm.nih.gov/articles/PMC3130444/). |
| Loài lạ hoặc hư cấu | Tìm loài thật gần nhất cho từng cơ chế, ghi phần giả định. Vẽ đường truyền lực qua khớp đến nền, cành, nước hoặc không khí. Kiểm từng điểm bám khi leo, bò hay đổi hướng. Với chân cơ khí giữ độ cứng và hành trình chốt, chỉ mượn cách chuyển tải phù hợp. |

### Thú bốn chân có mõm và môi

Từ *Mây trắng*, 22/12/2026. Chân trụ có thể đứng yên trong khi phần ngực bị kéo biến dạng. Kiểm riêng các vùng sau bằng bản da trần dưới ánh sáng xiên, rồi lặp lại ở góc phim có lông.

| Phép thử | Dấu hiệu lỗi | Cách sửa và kiểm lại |
|---|---|---|
| So hình nghiêng lúc đứng với mẫu cùng giống và thể trạng. Đánh dấu bả vai, khuỷu, xương ức, cuối lồng sườn và chỗ bụng thu lên. | Ngực thành túi tròn, đáy ngực quá thấp, gáy và vai nổi thành hai u. | Chỉnh tiết diện lồng sườn dọc thân, tạo riêng đường lưng và đường ức. Nối cổ, vai và bụng theo mẫu. Với chó chăn cừu trắng Thụy Sĩ, đối chiếu [FCI 347, trang 3–4](https://www.fci.be/nomenclature/standards/347g01-en.pdf). Đo lại theo giống khi đổi nhân vật. |
| Giữ thân cố định trên bản thử, lần lượt vươn và thu từng chân trước. Xem tiếp lúc chân tách xa nhất, chịu tải và đổi bên trong chuyển động thật. | Vùng giữa xương ức bị kéo theo một chân, phình xuống giữa hai chân hoặc nhấp nhô theo từng bước dù thân đứng yên. | [Kiểm trọng số theo vùng da](kiem-chuyen-dong-blender.md#kiểm-trọng-số-theo-vùng-da) sau khi làm mượt. Cho lồng sườn đỡ phần giữa, giữ chuyển động của vai và nách hai bên. Theo dõi đáy ngực tương đối với lồng sườn để tách lỗi kéo da khỏi độ nhún toàn thân. |
| Giữ đầu cố định, quay cận nghiêng và ba phần tư khi hàm khép, hé, mở rộng rồi khép lại. Kiểm cả lúc thở và đầu quay. | Khóe miệng có nhiều vệt đen song song, hở xuyên má, răng nổi hoặc lưỡi xuyên môi. | Cho hàm dưới xoay quanh khớp. Nối hai bờ môi ở khóe bằng mô mềm biến dạng theo độ mở. Giữ răng theo đúng hàm, đặt gốc lưỡi trong miệng và cho đầu lưỡi chuyển động riêng. Khi khép, kiểm đường tiếp xúc môi, khi mở kiểm phần trong má và khoảng hở quanh răng. |

Nếu lỗi có ngay ở tư thế nghỉ, sửa hình khối trước. Nếu lỗi xuất hiện khi xoay một khớp, kiểm tâm xoay, trọng số và biến dạng bù. Nếu chỉ có sau khi phủ lông, kiểm hướng mọc và chiều dài sợi. Lưu khung lỗi cùng hai khung kề, so trước và sau ở cùng tư thế, ống kính và ánh sáng. Với nhân vật khác, chọn vùng cần giữ hình và khớp có khả năng kéo nhầm theo cấu tạo của loài.

### Hành vi và chuyển động theo đà

Trước khi gắn xương, xem mẫu thật của loài trong đúng hoàn cảnh, kể cả lúc đứng yên. Đánh dấu tai, đuôi, môi, lưỡi, mí mắt, lông dài, da chùng, mào, vây hoặc cánh tùy loài. Với mỗi phần thấy rõ trên phim, ghi điểm neo, phần điều khiển chủ động, phần mềm đi theo, giới hạn va chạm và lúc trở lại tư thế nghỉ. Một bộ phận có thể vừa chủ động vừa chịu quán tính.

1. **Diễn theo nguyên nhân.** Viết một câu theo thứ tự kích thích → phát hiện → phản ứng → ổn định. Chọn dấu hiệu phù hợp với góc máy. Có thể nghe trước khi quay đầu, khựng lại khi ngửi hoặc chớp mắt khi vật đến sát. Xem nhiều tín hiệu cùng lúc trước khi suy đoán trạng thái. Giữ khoảng yên có chủ đích.
2. **Dẫn động từ gốc.** Xương điều khiển đặt hướng ở gốc. Truyền thay đổi dọc chuỗi, giữ chiều dài từng đốt, giới hạn độ cong, tính độ trễ và dập dao động. Dùng gia tốc của điểm neo và tốc độ đổi hướng làm đầu vào. Kiểm quán tính lúc khởi động, đổi hướng, phanh và dừng. Đuôi đang vẫy có thể ngưng khi tập trung, tai dựng còn chuyển động ở gốc, lưỡi phải thu kịp khi khép hàm.
3. **Khớp hình với tiếng.** Dùng chung mốc cho tai và tiếng động, mũi và tiếng hít, hàm và tiếng thở. Giảm tiếng theo khoảng cách. Tránh buộc mọi bộ phận cùng dao động một nhịp hoặc thêm tiếng cho mọi cử động.
4. **Tính trước từ thời gian thật.** Lưu trạng thái theo giây cho từng đoạn liên tục. Nếu chỉ cắt đổi góc máy giữa một hành động, giữ pha và vận tốc. Nếu đổi bản ghi hoặc nhảy thời gian, khởi tạo lại hay chạy đệm khi cần. Tua ngẫu nhiên phải cho cùng tư thế. Kiểm riêng bản xuất và bản Blender nếu dùng hai bộ dựng.
5. **Duyệt bằng mắt.** So đoạn trước và sau ở tốc độ thật, rồi chậm một nửa, cùng góc và tỉ lệ khi có thể. Nếu đuôi chỉ quét theo chiều sâu, thử góc ba phần tư trước khi tăng biên độ. Xem chỗ đuôi chạm đất, tai xuyên đầu, lưỡi kẹt răng, mí mắt còn lộ tròng. Giữ nguyên dáng chính khi thử tắt lớp phụ và kiểm lại chân trụ.

[Ca thực hành Mây trắng](../examples/may-trang/README.md) có clip đối chiếu, mốc diễn, mã tính chuyển động và phép thử độc lập. Khi đổi loài, thay cả tập tính, hình thể lẫn thông số.

## 4. Chọn nguồn và cách chuyển động lên nhân vật

- **Có bản ghi chuyển động (mocap).** [CMU bản BVH](https://github.com/una-dinosauria/cmu-mocap) có [mục lục hành động](https://github.com/una-dinosauria/cmu-mocap/blob/master/cmu-mocap-index-text.txt). Thử đối chiếu `07_01` và `09_01`. Với chó, xem [Lifelike Agility, thư mục raw_mocap_data](https://github.com/Tencent-RoboticsX/lifelike-agility-and-play/tree/master/data/raw_mocap_data). Kiểm từng tệp vì đầu clip có thể là tư thế căn xương, đoạn đứng chờ hoặc đổi hướng. Xem kỹ quyền dùng bản gốc và bản chuyển đổi. [LAFAN1](https://github.com/ubisoft/ubisoft-laforge-animation-dataset) ghi CC BY-NC-ND 4.0, không mặc định lấy làm chuyển động phái sinh cho kênh.
- **Chỉ có video.** Đánh dấu các mốc trên clip được phép. [DeepLabCut](https://github.com/DeepLabCut/DeepLabCut) hỗ trợ theo dõi điểm tùy loài. [Anipose](https://github.com/lambdaloop/anipose) phù hợp khi có nhiều góc đồng bộ và hiệu chuẩn. Kiểm nhầm trái phải, điểm thiếu và điểm bị che. Không tự gửi video riêng ra dịch vụ ngoài.
- **Dựng bằng Blender.** [Rigify](https://docs.blender.org/manual/en/4.5/addons/rigging/rigify/basics.html) có bộ xương mẫu. Chỉnh tỉ lệ và trục xương trên metarig trước khi tạo bộ điều khiển. Đối chiếu [blender-character-rigging](https://github.com/EL4CTEO/blender-skills/blob/main/skills/blender-character-rigging/SKILL.md) và [blender-animation](https://github.com/EL4CTEO/blender-skills/blob/main/skills/blender-animation/SKILL.md) khi cần kỹ thuật riêng. Các skill này nhắm cả Blender 5.x, kiểm API trên phiên bản thật trước khi dùng mã.
- **Chuyển sang khung xương mới.** Đối chiếu trục lên, hướng tiến, đơn vị, tư thế A/T, trục dọc và góc xoắn từng xương. Ánh xạ theo chức năng, nhất là tay trước của thú bốn chân. So chuyển động tương đối so với tư thế nghỉ trong hệ cha đã đổi trục. Giữ chiều dài đốt của đích, tách chuyển động gốc khỏi độ nhún và chuyển tải của chậu. Căn quãng tiến theo chiều dài chi rồi giải lại từng tiếp xúc trên địa hình đích. Không chép thẳng các kênh Euler, hoặc cộng quãng tiến vào cả gốc lẫn chậu.
- **Kiểm sau chuyển.** Đọc `Frame Time`, tính fps thực bằng `fps / fps_base`. Lấy mẫu theo thời gian, giữ mốc chạm và nhả khi đổi fps. Với quaternion, chọn dấu liên tiếp cho cùng hướng trước nội suy. Nếu chu kỳ lặp, so cả vận tốc và tư thế sau khi trừ bước tiến cùng góc quay tích lũy. Không phát hai lần khung trùng đầu và cuối. Kiểm lại sau bake, sau xuất và trên nền đang chuyển động. Đặt tiếng chân ở mốc va chạm, xét điểm nghe của máy.

## 5. Duyệt động tác

Xem cả chu kỳ ở tốc độ thật, chậm và trong góc máy cuối. So clip tham chiếu với hình nghiêng, chính diện và bóng đen. Ghi cụ thể khung lỗi, chi nào, điểm tựa nào, điều chỉnh gì, kết quả đo lại. Kiểm riêng khoảng chân nâng khỏi nền, tay xuyên thân, gối lật, da sụp, đổi điểm bám, vòng lặp và hai phía chỗ cắt. Chuyển động đúng số đo vẫn có thể thiếu trọng lượng, ý định hoặc nhịp diễn. Nếu thiếu dữ liệu, nêu rõ phần chỉ suy từ hình và phần đã kiểm trên rig.
