#!/bin/sh
# Chạy trọn chuỗi cho một dự án: vân -> dựng các cụm -> AO -> ráp -> nắm tay -> hành động -> GLB, tệp Blender, trình xem và mọi phép kiểm. sh dau_cuoi.sh
cd "$(dirname "$0")"; . ./moi_truong.sh; L=../work; t0=$(date +%s)
[ -d ../textures ] && [ -n "$(ls ../textures 2>/dev/null)" ] || { echo "vân..."; python -X utf8 textures.py > $L/textures.txt 2>&1 || { tail -5 $L/textures.txt; exit 1; }; }
sh lai.sh het || exit 1
python -X utf8 -c "import json;exit(0 if json.load(open('../work/co-cau.json',encoding='utf8')).get('cam') else 1)" 2>/dev/null && { "$B" -b $L/rap.blend --python-exit-code 1 -P nam.py > $L/nam.txt 2>&1; grep -E "Error|đụng|cách mặt cán" $L/nam.txt; }
sh xuat.sh; echo "xong trọn chuỗi: $(( $(date +%s) - t0 )) giây"
