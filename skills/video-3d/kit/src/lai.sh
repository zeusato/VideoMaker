#!/bin/sh
# Dựng lại các phần đã đổi, nướng AO rồi ráp: sh lai.sh chan than ... | sh lai.sh het (mọi phần) | sh lai.sh (chỉ ráp). AO=0 để giữ AO cũ, S số mẫu AO.
cd "$(dirname "$0")"; . ./moi_truong.sh
[ "$1" = het ] && set -- $PHAN
if [ -n "$1" ]; then D= sh run.sh "$@" | grep -E "== .* [1-9]|Error|line|^!"; fi
if [ -n "$1" ] && [ "$AO" != 0 ]; then "$B" -b --factory-startup --python-exit-code 1 -P ao.py -- s=${S:-16} > ../work/ao.txt 2>&1; grep -E "Error|line" ../work/ao.txt; fi
"$B" -b --factory-startup --python-exit-code 1 -P rap.py > ../work/rap.txt 2>&1; grep -E "Error|line [0-9]|lệch dáng|dáng gốc|AO|xong" ../work/rap.txt
