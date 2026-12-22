# Tải và dùng Unreal Engine tùy máy

Khi đổi máy, đổi dự án hoặc cân nhắc Unreal cho cảnh mới, kiểm tại máy chạy. Chỉ chọn Unreal khi phù hợp với đầu ra. Giữ quy trình đã duyệt cho series đang dựng. Máy đã có bản phù hợp thì dùng ngay, không tải lại.

## Kiểm máy và bản cài

Trên Windows, chạy [check_unreal.ps1](../scripts/check_unreal.ps1) từ thư mục gốc video-ai. Không cần quyền quản trị. Công cụ chỉ kiểm kê, không cài hay khởi động Unreal.

```powershell
$check = './skills/video-3d/scripts/check_unreal.ps1'
& $check
# Khi có dự án hoặc cài ở nơi khác, thay đường dẫn ví dụ bằng đường dẫn thật.
& $check -SkipDxDiag -EngineRoot 'D:\Epic Games\UE_5.x' -Project 'D:\Studio\Lab\Lab.uproject'
```

- Xem OS, CPU, RAM, GPU, dung lượng từng ổ và danh sách Editor. DxDiag có thể mất một lúc. Các cấu hình hiển thị trùng được gộp, không dùng số dòng để đếm GPU. Chế độ nhanh `-SkipDxDiag` bỏ thông tin bộ nhớ GPU. Nếu thiếu dữ liệu, kiểm GPU rời và VRAM bằng công cụ hệ thống hoặc hãng. Không cộng RAM dùng chung vào VRAM. Trên máy có nhiều GPU, đối chiếu thiết bị Unreal thực sự chọn trong log.
- Danh sách Editor rỗng chỉ cho biết chưa tìm thấy ở vị trí đã dò. Kiểm bản tùy chỉnh, thư mục cài khác hoặc bản dựng từ nguồn. Đối chiếu `EngineAssociation`, bản vá và plugin với dự án trước khi mở. Danh sách plugin từ tệp dự án chỉ gồm mục bật tường minh. Không tự nâng cấp bản nguồn duy nhất. Trên macOS/Linux, kiểm tương đương theo [hướng dẫn của Epic](https://dev.epicgames.com/documentation/en-us/unreal-engine/install-unreal-engine) cho hệ điều hành đó.
- [Mốc tham khảo Windows của Epic](https://dev.epicgames.com/documentation/en-us/unreal-engine/hardware-and-software-specifications-for-unreal-engine) là 32 GB RAM và bộ nhớ đồ họa từ 8 GB. Đọc cả yêu cầu GPU, driver và tính năng đúng phiên bản. DXR chỉ cần cho đường ray tracing phần cứng tương ứng. Kiểm dung lượng cài trong Launcher và chừa chỗ trên từng ổ cho dự án, cache shader, dữ liệu dẫn xuất và ảnh xuất.
- **Máy phù hợp, chưa cài, cảnh được lợi** — đề xuất bản ổn định tương thích kèm ổ cài, dung lượng và lý do. Nếu Đại ca đã yêu cầu hoặc cho phép tải và cài thì thực hiện trong phạm vi đó. Nếu mới hỏi khả năng hoặc yêu cầu ghi chú, để đây là lựa chọn. **Máy yếu, thiếu dung lượng hoặc chưa có quyền tải** — tiếp tục Blender/ModernGL cho công việc phù hợp, giữ nguồn để chuyển sang máy khác. Không ép Unreal cho GLB tĩnh, in 3D hoặc mọi phim cùng series.

## Cài một lần và chuẩn bị dự án

1. Theo [quy trình cài chính thức](https://dev.epicgames.com/documentation/en-us/unreal-engine/install-unreal-engine), lấy [Epic Games Launcher](https://www.unrealengine.com/download) trên Windows hoặc macOS. Dùng phiên đăng nhập sẵn nếu có. Khi Epic yêu cầu đăng nhập, xác minh hay chấp nhận thỏa thuận, để chủ tài khoản xử lý bước đó. Không lưu thông tin đăng nhập vào skill.
2. Trong Launcher chọn Unreal Engine → Library → Engine Versions → dấu cộng. Chọn phiên bản tương thích, ưu tiên bản phát hành ổn định. Kiểm Options và ổ đích trước khi Install. Chỉ thêm nền tảng, công cụ gỡ lỗi hoặc nội dung mẫu cần thiết. Không cần tự biên dịch engine cho cảnh Blueprint thông thường.
3. Kiểm lại bản cài. Dùng bản sao dự án hoặc tạo dự án Blueprint Blank riêng. Bật **Python Editor Script Plugin**, **Editor Scripting Utilities** và **Movie Render Queue** nếu làm phim, khởi động lại Editor. Lưu map, Level Sequence có Camera Cuts và preset MRQ. Đặt đầu ra vào thư mục riêng cho mỗi lần thử. Giữ đường dẫn máy trong cấu hình local, ghi mã tài sản và phiên bản dùng trong hồ sơ dự án.

## Điều khiển bằng mã trên Windows

Ví dụ dưới đây dùng đường dẫn minh họa. Thay bằng tệp thật, lấy `$ue` theo trường `EditorCmd` của đúng phiên bản. Kiểm script trước khi chạy, chỉ chạy trên dự án tin cậy.

```powershell
$ue = 'D:\Epic Games\UE_5.x\Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
$project = 'D:\Studio\Lab\Lab.uproject'
$setup = 'D:\Studio\Lab\prepare_scene.py'
& $ue $project "-ExecutePythonScript=$setup" -unattended -stdout
if ($LASTEXITCODE -ne 0) { throw 'Kiểm log dựng cảnh trước khi render' }
```

Theo [tài liệu Python của Epic](https://dev.epicgames.com/documentation/en-us/unreal-engine/scripting-the-unreal-editor-using-python), lệnh trên mở Editor đầy đủ và nạp level khởi động. Script cần nạp đúng map, nhập tài sản, đặt đèn và camera, lưu thay đổi rồi ghi kết quả trước khi thoát. Có thể dùng `-run=pythonscript` và `-script=...` cho tác vụ nền không cần giao diện, phải nạp level cần thiết trong script. Python của Editor phục vụ khâu dựng. Logic chạy trong game dùng Blueprint hoặc C++ theo dự án.

Sau khi xác thực map, sequence và preset đã lưu, chạy [MRQ qua dòng lệnh](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-command-line-rendering-with-move-render-queue-in-unreal-engine) trong tiến trình riêng. Lấy đường dẫn đối tượng thật từ Content Browser. Không giao việc render bất đồng bộ cho script sắp thoát. Không tắt thiết bị đồ họa khi xuất hình.

```powershell
$renderArgs = @(
    $project, '/Game/Maps/Lab', '-game',
    '-LevelSequence=/Game/Film/Shot01.Shot01',
    '-MoviePipelineConfig=/Game/Film/Preview.Preview',
    '-unattended', '-stdout'
)
& $ue @renderArgs
if ($LASTEXITCODE -ne 0) { throw 'Kiểm log MRQ' }
```

Lần đầu dùng preset ngắn 1–2 giây, kiểm log trong `Saved/Logs`, số khung mới, camera, lỗi vật liệu, khung đen và màu. Mã thoát thành công chưa xác nhận có ảnh. Khi đạt mới so sánh cảnh đại diện theo phần sau. Không báo đã render nếu mới kiểm phần cứng hoặc đọc tệp cấu hình.

## Chọn Unreal cho một cảnh khoa học

1. Xác định vấn đề cần cải thiện. Ưu tiên thử Unreal khi quay nhiều góc trong một môi trường dùng lại, thay đổi ánh sáng hoặc cần xem nhanh tương tác. Dùng [Sequencer](https://dev.epicgames.com/documentation/en-us/unreal-engine/cinematics-and-movie-making-in-unreal-engine) để chỉnh máy quay, thời gian, đèn và chuyển cảnh. [Niagara](https://dev.epicgames.com/documentation/en-us/unreal-engine/creating-visual-effects-in-niagara-for-unreal-engine) có thể minh họa hạt, bụi và luồng khí. Giữ dữ liệu vật lý độc lập. Khi công thức và mã hiện tại đã cho hình đúng, giữ đường dựng đó.
2. Đối chiếu [yêu cầu theo phiên bản](https://dev.epicgames.com/documentation/en-us/unreal-engine/hardware-and-software-specifications-for-unreal-engine) với GPU, VRAM thực, driver, RAM và SSD còn trống cho dự án, bộ đệm shader và chuỗi ảnh. Đo DXR riêng nếu cần [Path Tracer](https://dev.epicgames.com/documentation/en-us/unreal-engine/path-tracer-in-unreal-engine). Không suy khả năng ray tracing từ nhãn DX12. Với máy đồ họa tích hợp, thử viewport 720p, ánh sáng đơn giản hoặc nướng sẵn, LOD và bóng thường. Tắt Lumen, Nanite và Virtual Shadow Maps khi đo mốc ban đầu. Đánh giá từng tính năng riêng.
3. Dùng bản Unreal dựng sẵn và một dự án nhỏ. Chuyển một mô hình từ kho qua định dạng mà hai đầu hỗ trợ. Kiểm vật chuẩn 1 m tương ứng 100 cm, hướng, tâm quay, xương, vật liệu và màu. Shader GLSL riêng cần chuyển hoặc ghép riêng. Ghim phiên bản engine, plugin, preset và tài sản. [Python](https://dev.epicgames.com/documentation/en-us/unreal-engine/scripting-the-unreal-editor-using-python) dùng tự động hóa trong Editor.
4. So cùng cảnh 8 giây, 24 fps, 192 khung 1080p, cùng camera, nội dung, ánh sáng mục tiêu và quản lý màu. Ví dụ xe buýt, giữ ảnh quan sát và tia sáng từ mã gốc, thử thay phần nội thất và ánh sáng. So trụ cửa sổ, phản xạ, đường tia và hướng nhìn. Đo riêng khởi động/biên dịch lần đầu, thời gian đổi một góc máy, thời gian xuất lại, RAM, VRAM và dung lượng. Không quy đổi FPS viewport thành tốc độ xuất phim.
5. Xuất bằng [Movie Render Queue](https://dev.epicgames.com/documentation/en-us/unreal-engine/movie-render-pipeline-in-unreal-engine), PNG khi đủ dải màu hoặc EXR để ghép tuyến tính. Kiểm khung khởi động, lịch sử hiệu ứng theo thời gian, bóng ma, nhấp nháy, mờ tia và khung cắt. Chỉ đổi tông màu một lần. Ghép tiếng, chữ và hình bằng quy trình phim hiện tại. Giữ bộ xuất đã duyệt cho Dấu vết vũ trụ.
6. Chọn theo cải thiện thấy được, độ đúng và tổng công sửa/xuất. Ghi phần chưa thử. Kiểm [EULA](https://www.unrealengine.com/eula/unreal), [điều kiện seat](https://www.unrealengine.com/license) và quyền từng tài sản trước khi phát hành. Bản phim render sẵn, dự án Unreal giao cho khách và ứng dụng tương tác có điều kiện phân phối khác nhau.
