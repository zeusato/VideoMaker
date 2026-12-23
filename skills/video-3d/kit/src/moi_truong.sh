# Nạp bằng `. ./moi_truong.sh` ở đầu các script: B là đường dẫn Blender (đặt BLENDER để đổi), T là tên tệp của mẫu
B="${BLENDER:-C:/Program Files/Blender Foundation/Blender 4.5/blender.exe}"
T=$(python -X utf8 -c "import json;print(json.load(open('../thong-so.json',encoding='utf8'))['tep'])")
PHAN=$(python -X utf8 -c "import json;print(*json.load(open('../thong-so.json',encoding='utf8'))['cum'])")
mkdir -p ../work ../review
