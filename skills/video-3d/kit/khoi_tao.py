"""Tạo dự án mô hình mới từ bộ công cụ: python -X utf8 khoi_tao.py <thư mục dự án> [trong]
Chép công cụ (src/) và mẫu nhỏ chạy được (mau/) vào <thư mục dự án>. Thêm `trong` thì chỉ chép công cụ và thong-so.json để sửa lại, không chép phần dựng và ảnh của mẫu.
Không đè tệp đã có: thư mục đích phải chưa có src/."""
import shutil, sys
from pathlib import Path
K = Path(__file__).resolve().parent
if len(sys.argv) < 2:
    raise SystemExit(__doc__)
D, trong = Path(sys.argv[1]).resolve(), 'trong' in sys.argv[2:]
if (D / 'src').exists():
    raise SystemExit(f'{D / "src"} đã có, không ghi đè')
(D / 'src').mkdir(parents=True)
for f in sorted((K / 'src').iterdir()):
    if f.is_file():
        shutil.copy2(f, D / 'src' / f.name)
for f in sorted((K / 'mau').rglob('*')):
    q = f.relative_to(K / 'mau')
    if f.is_file() and '__pycache__' not in q.parts and (not trong or q.name in ('thong-so.json', '.gitignore')):
        (D / q).parent.mkdir(parents=True, exist_ok=True)
        if not (D / q).exists():
            shutil.copy2(f, D / q)
print('đã tạo', D, '| tiếp theo: sửa thong-so.json, viết chung.py và các cụm' if trong else '| dựng thử: cd src && sh dau_cuoi.sh')
