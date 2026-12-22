# Mở lại GLB và STL

Chạy [check_asset.py](../scripts/check_asset.py) trong tiến trình Blender nền riêng. Thư mục hiện hành là gốc video-ai. Ví dụ với mẫu 80 × 50 × 10 mm, thay số đo và tên tệp cho từng việc.

```powershell
$blender = 'C:/Program Files/Blender Foundation/Blender 4.5/blender.exe'
$check = (Resolve-Path './skills/video-3d/scripts/check_asset.py').Path
& $blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P $check -- model.glb --expected-mm 80 50 10 --report view.json
if ($LASTEXITCODE) { throw 'Kiểm lại bản trình chiếu' }
& $blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P $check -- model.stl --expected-mm 80 50 10 --tolerance-mm 0.1 --print-mesh --report solid.json
if ($LASTEXITCODE) { throw 'Kiểm lại mẫu in' }
```

- Chạy phần tương ứng. Tùy chọn kích thước dùng thứ tự XYZ trong Blender sau nhập, tính theo hộp bao thế giới ở khung đầu. [glTF](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html#coordinate-system-and-units) dùng mét. Công cụ giả định STL ghi số theo mm. Dung sai mặc định 0,1 mm chỉ để so kích thước tệp. Với mô hình nghiêng, xác định lại hộp bao đích.
- Công cụ báo số tam giác, ô vật liệu, cạnh biên, đỉnh và cạnh không đa tạp, cặp mặt ngược chiều, mặt suy biến và thể tích có dấu. GLB có thể tách đỉnh ở biên UV hoặc pháp tuyến. Chỉ bật `--print-mesh` trên lưới đặc đã chuẩn bị cho in. Không tự hàn đỉnh để qua kiểm.
- Ví dụ đã thử trong Blender 4.5 với khối hộp. GLB và STL đúng kích thước qua kiểm, STL thiếu một mặt báo bốn cạnh hở, đặt sai chiều X báo lỗi. Đọc mã thoát trước khi dùng báo cáo. Dùng đường dẫn báo cáo mới.
- Chỉ xét các đối tượng mesh trực tiếp trong scene. Không xác nhận instance, texture, rig, va chạm, giao mặt, khoang bên trong, bề dày hay độ khít. Vẫn cần mở trong trình đích. [PrusaSlicer](https://help.prusa3d.com/article/supported-file-formats_1772?product=prusaslicer) ưu tiên 3MF. Kiểm đơn vị, từng lớp, hướng in và khe lắp trong slicer thực tế.
