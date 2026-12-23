#!/bin/sh
# Dựng song song từng phần: sh run.sh [phần ...] (không ghi tên thì dựng mọi phần trong "cum"), mỗi phần ra work/<ten>.blend. D=draft để bỏ vát.
cd "$(dirname "$0")"; . ./moi_truong.sh
for m in ${@:-$PHAN}; do (timeout ${HAN:-300} "$B" -b --factory-startup --python-exit-code 1 -P dung.py -- $D only=$m out=$m > ../work/$m.txt 2>&1; echo "== $m $?"; grep -E "Error|error|File |line |!|tam giác|vát lại|bake|^$m" ../work/$m.txt | tail -25) & done; wait
