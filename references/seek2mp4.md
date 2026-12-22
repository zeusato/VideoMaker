# Xuất phim bằng seek2mp4

Đại ca duyệt **QP 14 mặc định, QP 10 cho cảnh nhiều chi tiết**. Dùng [seek2mp4](https://github.com/TongDucThanhNam/seek2mp4) 0.2.9 với [trình chạy của skill](../scripts/seek2mp4.mjs). Dùng cho bản ngang, bản dọc và đoạn thử khi trang HTML/Canvas/WebGL/Three.js đáng tin cậy có thể vẽ chính xác từng khung theo thời gian. Chỉ mở trang cục bộ đã kiểm mã và tài nguyên vì Electron có thể chạy ngoài sandbox. Không đưa URL lạ vào trình chạy.

## Chọn mức cho từng cảnh

1. Duyệt timeline ở độ phân giải xuất. Mặc định QP 14. Đặt QP 10 cho trọn cảnh có trường sao, sợi, tóc, sóng, mưa, vân đá hoặc kim loại, halftone mịn, hạt dày, đường đồ thị mảnh, chữ nhỏ hoặc nhiều vật thể nhỏ chuyển động nhanh. Nếu chuyển cảnh hòa hai lớp, bao cả đoạn hòa vào mức 10. Dựa vào hình thực tế và kiểm lại vùng tối, không tự động coi mọi cảnh 3D đều phức tạp.
2. Lập `detailRanges` theo chỉ số khung toàn phim, bắt đầu từ 0, lấy đầu và bỏ cuối. Từ giây sang khung chỉ làm tròn **một lần trên timeline chung** theo quy tắc của tập. Sắp xếp và gộp phần chồng nhau. Mốc lấy từ timeline của đúng bản ngang hoặc dọc. Không dùng mốc làm tròn theo giây của bản khác. Bỏ trường này nếu toàn phim QP 14, dùng `[[0,frames]]` với số khung cụ thể nếu toàn cảnh QP 10. Trình chạy gộp các khoảng kề nhau cùng QP.
3. QP ghi trong biên lai là tham số yêu cầu cho encoder phần cứng. QP thấp hơn thường giữ nhiều chi tiết và tăng dung lượng. Nếu vượt mức dung lượng của kênh, báo số đo, giữ cấu hình đã duyệt. Không tự đổi QP thành CRF hoặc ép bitrate.

## Cài và kiểm máy

Máy Windows hiện có bản riêng trong `%LOCALAPPDATA%\video-ai\seek2mp4\0.2.9`. Có thể trỏ `VIDEO_AI_SEEK_HOME` tới thư mục chứa `node_modules`. Dùng Node 22, ffmpeg và ffprobe trong PATH. Tại máy mới, chạy PowerShell sau. Chỉ cài vào thư mục riêng khi thiếu gói.

```powershell
$skill = Join-Path $HOME '.codex/skills/video-ai'
$homeSeek = Join-Path $env:LOCALAPPDATA 'video-ai/seek2mp4/0.2.9'
if ($env:VIDEO_AI_SEEK_HOME) { $homeSeek = $env:VIDEO_AI_SEEK_HOME }
$cli = Join-Path $homeSeek 'node_modules/seek2mp4/dist/cli.js'
if (!(Test-Path -LiteralPath $cli)) {
  New-Item -ItemType Directory -Force -Path $homeSeek | Out-Null
  npm install --prefix $homeSeek --save-exact seek2mp4@0.2.9
}
node $cli setup --json
```

Kiểm kết quả tự thử và encoder thật khi đổi máy, driver hoặc phiên bản. Intel Iris Xe trên máy dựng dùng `qsv` qua Media Foundation. Với máy khác, chọn `nvenc` hoặc `amf` sau khi thử đúng GPU. Không tự sửa tùy chọn GPU của Windows. Dòng GPU trong log phải xác nhận đường Direct nếu báo truyền trực tiếp. Tên encoder riêng lẻ chưa chứng minh khung nằm trên GPU.

## Nối với trang dựng

Dùng một entry HTML riêng trong thư mục tập nếu không muốn sửa trang đang duyệt. Nạp xong font, ảnh, cue và shader, gán `window.render` của tập rồi mới khai báo đoạn sau trong trang, trước khi báo READY. Thay alias `window.seek=window.render` cũ ở bản xuất. Mọi thời điểm phụ đề, chuyển cảnh, hạt và camera phải dùng cùng thời gian tuyệt đối. Thử nhảy đi, nhảy lại cùng một khung. Không dựa vào đồng hồ thật hoặc bước tích lũy phụ thuộc khung trước.

```js
const q=new URLSearchParams(location.search);
const start=Number(q.get('videoAiStartFrame')||0);
const fps=Number(q.get('videoAiFps')||24);
window.seek=t=>window.render((start+Math.round(t*fps))/fps);
window.READY=true;
window.seek(0);
```

Ví dụ trên chỉ dùng một mẫu cho mỗi khung. Không tự bật nội suy hay motion blur qua điểm cắt. Nếu cảnh cần tích lũy nhiều mẫu, giữ cơ chế của chính cảnh, khóa phụ đề ở thời điểm đúng và kiểm chuyển động độc lập.

Tệp `render.json` mẫu cho 6 giây, cảnh chi tiết ở khung 47 đến hết 97. Đường dẫn entry tính từ tệp JSON. Thay số bằng thông số tập thật. Trước khi dựng dài, thử một đoạn có chữ và mối nối. Chọn số worker theo RAM cam kết, hạ nếu GPU hoặc bộ nhớ quá tải.

```json
{"entry":"index.html","width":1920,"height":1080,"fps":24,"frames":144,"detailRanges":[[47,98]],"encoder":"qsv","workers":3}
```

```powershell
$runner = Join-Path $skill 'scripts/seek2mp4.mjs'
node $runner render.json picture.mp4 --plan
node $runner render.json picture.mp4
if ($LASTEXITCODE) { throw 'Kiểm lại bản dựng hình' }
ffmpeg -n -v error -xerror -i picture.mp4 -i mix.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 256k -movflags +faststart final.mp4
```

Giữ metadata, track và quy ước tên của tập. Đồng bộ độ dài mix trước khi mux. Nếu tiếng AAC đã đạt chuẩn, dùng `-c:a copy` khi phù hợp. Không dùng `-shortest` để che lệch thời lượng.

## Kiểm và dự phòng

- Trình chạy xuất video không tiếng, gọi CLI riêng cho mỗi nhóm QP, ghép bằng stream copy và kiểm H.264, kích thước, fps, số khung, PTS và giải mã toàn tệp. Biên lai `picture.mp4.json` ghi kế hoạch, mã băm HTML/manifest, encoder và GPU theo đoạn. Lưu thêm hash nguồn JS, font, tài nguyên, mix và báo cáo kiểm của tập.
- PTS đúng vẫn có thể vẽ sai khung nếu trang bỏ qua offset. Đối chiếu ảnh tham chiếu tuyệt đối của đầu, giữa, cuối từng đoạn và hai bên mỗi mối nối, gồm cả biên worker và biên đổi QP. Chọn khung có chuyển động rõ. So màu, nét chữ, vùng tối và chi tiết nhỏ. [Kiểm mối nối](review.md#kiem-moi-noi) yêu cầu quét hai giây mỗi phía của điểm cắt, tách riêng hình và dải phụ đề. Kiểm lại MP4 cuối, đo tiếng và đồng bộ sau mux. Giữ nguyên bước soát PNG và TEXTS trước khi dựng.
- Khi GPU không đạt, trang thiếu tính tất định, sai màu, cần alpha, trung gian 4:4:4 hoặc hậu kỳ hình tiếp, dùng build tập chuẩn từ nguồn gốc. Giữ nguyên master không tổn hao và chỉ nén mất dữ liệu một lần ở cuối. Không mã hóa lại MP4 QP 14 để tạo QP 10. Không áp CLI HTML trực tiếp cho Blender, ModernGL hay video đã nén.

## Thử nghiệm ModernGL tách riêng

**Chỉ lưu kết quả nghiên cứu.** Đại ca đã chọn [giữ quy trình 3D của tập chuẩn](canh-3d-va-am-thanh.md#xuat-3d) cho ModernGL và Blender. QP 14/10 trong hướng dẫn này chỉ áp dụng cho trang web dựng hình tương thích.

Ngày 22/12/2026, thử thành công trên hai cảnh GPS của *Dấu vết vũ trụ* tập 10. Trên Intel Iris Xe, ModernGL chuyển hình qua một lần blit GPU sang texture D3D11 dùng chung. Shader chuyển sang NV12 rồi Quick Sync mã hóa H.264. Với 144 khung 1080p24, trung vị 5 lượt xuất phần hình sau khi nóng máy đạt 1,503 giây ở QP 14 và 1,669 giây ở QP 10. Đường đọc RGB về CPU và dùng x264 veryfast CRF 18 mất 2,932 giây. Dung lượng tương ứng 19,42 MB, 42,77 MB và 6,40 MB. Số đo thuộc riêng cấu hình này.

Mã thử và báo cáo nằm tại `VideoStudio/output/gpu-dvvt10/README.md`. Giữ tách khỏi build tập chuẩn. Trước khi đưa vào sản xuất cần kiểm bản dài, cảnh nhiều mẫu, ổn định bộ nhớ, màu và phụ đề trên đúng GPU đích. Chưa kiểm Blender.
