#!/bin/sh
# Từ work/rap.blend tới bản giao: hành động -> (hai GLB, tệp Blender, kiểm vỏ lạc) song song -> kiểm hai GLB, đổi hành động có sót dáng không, đóng trình xem. sh xuat.sh
cd "$(dirname "$0")"; . ./moi_truong.sh; W=../work
b() { l=$1; shift; "$B" "$@" > $W/$l.txt 2>&1; r=$?; echo "$l $r"; grep -E "Error|KIEM|LAC|LUU|xuất |hụt IK|ĐỘC" $W/$l.txt | cut -c1-260; }
b hd -b $W/rap.blend --python-exit-code 1 -P dien.py
b lac -b $W/rap.blend --python-exit-code 1 -P lac.py &
b ex1 -b $W/dien.blend -t 5 --python-exit-code 1 -P export.py &
b ex2 -b $W/dien.blend -t 5 --python-exit-code 1 -P export.py -- web=1 &
b luu -b $W/dien.blend -t 3 --python-exit-code 1 -P luu.py &
wait
b ki1 -b --factory-startup -t 6 --python-exit-code 1 -P kiem.py -- $T &
b ki2 -b --factory-startup -t 6 --python-exit-code 1 -P kiem.py -- $T-web &
b doc -b ../$T.blend -t 3 --python-exit-code 1 -P doc_lap.py &
python -X utf8 viewer.py &
wait; echo "xong xuat"
