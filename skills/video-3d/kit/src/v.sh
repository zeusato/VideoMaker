#!/bin/sh
# Dựng ảnh soát và ghép so với ảnh ba góc: sh v.sh <phần,phần> <ra.jpg> F,x0,y0,x1,y1,k [S,...]. X="hide=... cy" để thêm tuỳ chọn xem.
cd "$(dirname "$0")"; . ./moi_truong.sh; P=$1; O=$2; shift 2; t=${O%.jpg}; i=0; A=""; C=""
for q in "$@"; do A="$A crop:$(echo $q | sed "s/@[A-Za-z0-9]*//"),$t$i"; C="$C $q:v-$t$i.png"; i=$((i+1)); done
case "$P" in *.blend) W="file=$P";; *) W="with=$P";; esac
"$B" -b --factory-startup -P xem.py -- $W out=v $X $A 2>&1 | grep -E "Error|error|line "
python -X utf8 so.py $O $C
