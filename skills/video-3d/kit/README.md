# Bộ công cụ dựng mecha và nhân vật giáp cứng

Dựng mô hình bằng mã theo ảnh ba góc, từ tấm giáp đến bản GLB có hành động và trình xem ngoại tuyến. Đọc [kinh nghiệm dựng mặt cứng](../references/hard-surface.md) trước khi bắt đầu mẫu mới.

![Mẫu Vệ Binh 12 m](mau/anh/ba-goc.jpg)

Kèm mẫu nhỏ **VB-12** (người máy 12 m cầm giáo) để thử máy và làm khuôn. Ảnh ba góc của mẫu chụp từ chính mô hình, chỉ để các công cụ so ảnh có dữ liệu chạy.

## Cần có

- Blender 4.5. Đường dẫn khác mặc định thì đặt biến `BLENDER`.
- Python có NumPy và Pillow, Node 18 trở lên, `ffmpeg` nếu quay clip.
- Trình xem cần three.js và Chrome: đặt biến `LEMO` trỏ tới `lemo-opuscar` đã cài deps, hoặc để dự án nằm dưới thư mục có `vendor/lemo-opuscar`.
- Script `.sh` chạy trong Git Bash trên Windows.

## Bắt đầu

```powershell
python -X utf8 "$skill/skills/video-3d/kit/khoi_tao.py" "D:/du-an/ten-mau"          # kèm mẫu VB-12
python -X utf8 "$skill/skills/video-3d/kit/khoi_tao.py" "D:/du-an/ten-mau" trong    # chỉ công cụ và cấu hình
```

```sh
cd ten-mau/src
sh dau_cuoi.sh                 # VB-12: khoảng một phút rưỡi từ vân tới bản giao
node thu-xem.cjs khop && node thu-xem.cjs nut && node thu-xem.cjs vai
```

Công cụ được chép vào dự án để mỗi mẫu tự đứng được về sau. Sửa lỗi chung thì sửa cả ở đây.

| Thư mục | Nội dung |
|---|---|
| `thong-so.json` | Tên, chiều cao, tỉ lệ ảnh, vật liệu, nhóm lưới |
| `src/` | Công cụ, cùng các tệp của mẫu: `chung.py`, mỗi cụm một tệp, `xuong.py`, `hanh_dong.py`, `xem.json` |
| `anh/`, `textures/` | Ảnh chuẩn, ảnh vân |
| `work/`, `review/` | Tệp trung gian và ảnh soát, không cần giữ |
| `<tệp>.blend`, `.glb`, `-web.glb`, `.html` | Bản giao |

## Trình tự

| Bước | Lệnh trong `src/` |
|---|---|
| Đo đỉnh trên ảnh mẫu | `python luoi_anh.py ../review/o.jpg F,x0,y0,x1,y1,3` |
| Vẽ vân | `python -X utf8 textures.py [tên vân]` |
| Dựng một cụm | `sh run.sh than` |
| So với ảnh mẫu | `sh v.sh than o.jpg F,x0,y0,x1,y1,3 S,...`, nhiều vùng một lượt: `sh ss.sh` |
| Biết mặt đang lộ ở đâu | `blender -b ../work/rap.blend -P cham.py -- F:cột,hàng S:cột,hàng` |
| Bóng khe và ráp rig | `sh lai.sh than tay`, tất cả: `sh lai.sh het` |
| Gập khớp đo va chạm | `blender -b ../work/rap.blend -P khop.py -- Shin.R:x Thigh.R:xz` |
| Ngón ôm cán, chỗ cầm | `nam.py`, `mot_tay.py`; hai tay: `hai_tay.py` |
| Hành động tới bản giao | `sh xuat.sh` |
| Xem nhanh động tác | `sh clip.sh "02 Bước" 87 ../review/buoc.mp4` |
| Quay clip đủ vân | `node quay.cjs ../clip/ra.mp4 "act=02 Bước mat=... dich=... mo=22"` |
| Ảnh Cycles từ bản giao | `blender -b ../<tệp>.blend -P anh.py -- ra=anh/01.jpg may="Toàn thân"` |

Tham số đầy đủ nằm ở đầu mỗi tệp.

## Tọa độ

- Đơn vị dựng là **px của ảnh ba góc**, đổi sang mét khi lưu. `X` là cột ảnh thẳng, `Y` là cột ảnh ngang, `Z` là hàng đảo ngược. Mặt nhìn −Y, bên phải nhân vật là −X.
- **Chỉ dựng bên phải** rồi `mirror_all`. Phần giữa đối xứng thì dùng `with both():`.
- Góc nhìn: `F` thẳng trước, `S` sườn ngoài, `N` sườn trong, `B` sau lưng (đọc nửa ảnh bên trái).
- `P3(cột thẳng, hàng, cột ngang)` cho điểm 3D. `Limb` đo theo chi: `(ra ngoài, ra trước, hàng)`. Nhầm thứ tự này là lỗi hay gặp nhất.
- Vân, dung sai và vải tính theo mét rồi nhân theo chiều cao thật, nên cùng một công thức dùng được cho mẫu 2 m hay 50 m.

## Khối dựng (`kit.py`)

| Hàm | Dùng cho |
|---|---|
| `part(tên, xương, tâm xoay, nhóm)` | Mở một cụm. Mọi khối sau đó thuộc cụm này |
| `Limb(a, b, xoay).body(rows)`, `Body` | Thân chi, thân mình; trả `Body` để ốp giáp |
| `Body.plate(view, điểm, sống, ...)` | Tấm giáp vẽ bằng điểm ảnh. `'om'` khi tấm quấn quanh thân |
| `Body.vay`, `Body.scales`, `Body.cover` | Vảy lá, vảy ô; bỏ vảy nằm dưới giáp |
| `Body.fr(điểm)` | Hệ trục trên mặt thân để đặt đá, hộp, ốc |
| `chisel`, `mask`, `manh`, `band`, `flat` | Tấm đục cạnh; mặt nhiều diện; nhóm tấm ghép sát; dải uốn |
| `ngoc`, `da` | Tinh thể cắt cạnh sáng từ trong |
| `cyl`, `lathe`, `ball`, `box`, `prism`, `disc`, `bolt` | Khối cơ khí cơ bản |
| `piston(a, b, r, lien=(tên, xương A, xương B))` | Pít-tông tự ngắm. `tang=2` cho khớp gập sâu |
| `tube`, `cable`, `horn`, `blade3`, `thoi` | Ống, cáp, sừng, lưỡi |
| `cau_giap`, `trong`, `lui` | Khớp cầu ốp giáp, đánh dấu chi tiết trong, lùi vảy trồi |
| `tam_vai(tên, xương treo, hàng, ...)` | Tấm vải kèm lưới xương, mô phỏng khi ghi hành động |

## Cấu hình `thong-so.json`

| Khóa | Nghĩa |
|---|---|
| `ten`, `tep`, `cao_m` | Tên hiển thị, tên tệp giao, chiều cao thật |
| `anh_goc`, `met_moi_px`, `khung_nhin`, `khung_anh` | Ảnh ba góc, tỉ lệ, cột trục từng góc và hàng mặt sàn, khung cắt |
| `vat_lieu` | `mã: [tên, vân, cạnh ô mét, mã mép, màu nháp, độ kim loại]` |
| `kieu_tam` | `mã: [mặt, vát, thành, vát trên, vát dưới, bo]`; bỏ trống thì cả tấm một chất |
| `cong_thuc`, `mau`, `nhiet` | Vân mới từ công thức có sẵn, màu sRGB, dải nhiệt của tinh thể. `textures.py mau <công thức>` in màu gốc |
| `cum`, `ao`, `luoi` | Danh sách cụm, nhóm nướng bóng khe, cách gộp lưới khi xuất |
| `ngoai_bong`, `lo_lung`, `bui`, `giu_net` | Cụm bỏ khi so bóng khối, cụm lơ lửng cần đo khoảng hở, bụi chân, vân giữ nguyên cỡ ở bản web |
| `may`, `nhom_mau`, `anh_phu` | Tùy chọn: máy quay riêng, nhóm đo màu, ảnh mẫu phụ |

Vân riêng của mẫu viết trong `van_rieng.py` với `TAT = {'tên': hàm}`.

## Khai bộ xương (`xuong.py`)

`xg(tên, cha, đầu, đuôi, gh=dict(x=(min, max)), ...)`, chỉ khai bên phải. `gh` là giới hạn góc theo độ, trục không ghi thì khóa. `ngon(...)` thêm một ngón ba đốt. Các bảng tùy chọn:

| Bảng | Nghĩa |
|---|---|
| `THEO` | Tấm che chạy theo một phần góc khớp: `{'KneeCap': ('Shin', 0.5)}` |
| `CAM` | Vật cầm: `{'Giao': ('CamGiao.R', 'cam_giao', 'mô tả')}` |
| `VAI` | Khối va chạm và cách vải ngả |
| `SAN`, `CHAM_DAT` | Cụm chạm sàn, vật rời hạ cho chạm sàn |
| `MO`, `NE`, `HUONG`, `IK`, `NAM`, `THUOC_TINH`, `HINH` | Đóng mở hình dạng, né va, ngắm, IK, nắm tay, ô điều khiển, hình vòng điều khiển |

Tên xương chuẩn: `Hips`, `Spine`, `Chest`, `Neck`, `Head`, `Clavicle`, `UpperArm`, `Forearm`, `ForearmRoll`, `Hand`, `Thigh`, `Shin`, `Foot`, `Toe`, ngón `Index1`…`Thumb3`, kèm `.R`, `.L`. Giữ đúng tên thì mọi dáng mẫu dùng lại được.

## Hành động (`hanh_dong.py`)

Bắt đầu bằng `from dang_mau import *`, mỗi hành động là một hàm `ham(d, f)`:

- `tho`, `hai_chan`, `cam`, `lua`, `ngon`: thở, khóa bàn chân, cầm vật, gió, ngón tay.
- `Buoc()`: chu kỳ đi có đặt gót, lăn bàn, đẩy mũi. `bai_kiem()`: đi hết từng khớp để soi giáp.
- `DS = [('00 Nghỉ', range(1, 122), nghi), ...]`. Khung cuối trùng khung đầu thì vải tự nối vòng.

Đòn hai tay khai trong `don.py` rồi giải bằng `hai_tay.py`. [Ví dụ một nhát chém 6 giây](mau/vi-du-don.py) có đủ thế mốc, giờ từng kênh và lực thân.

## Kiểm

`xuat.sh` đã chạy `lac.py`, `kiem.py` và `doc_lap.py`. Trước khi giao, chạy thêm `soat_dien.py`, `soat_vai.py`, `va_cham.py`, `tay_can.py`, `khoang_ho.py`, `bong.py` và ba lượt `thu-xem.cjs`. Bảng mức đạt nằm ở [cuối bài kinh nghiệm](../references/hard-surface.md#kiểm-trước-khi-giao).

`check_asset.py` của skill kiểm thêm GLB theo chuẩn chung.

## Giới hạn

- Bộ dáng mẫu viết cho rig dáng người. Thú bốn chân cần `xuong.py` và hàm bước riêng.
- Đã chạy trên Windows 11, Blender 4.5.10, card Intel Iris Xe. Chưa thử macOS và Linux.
- Trình xem đo trên Chrome máy tính. Chưa đo trên điện thoại.
- Vải là mô phỏng hạt cho cảnh phim và trình xem, không thay phần mềm may đo.
