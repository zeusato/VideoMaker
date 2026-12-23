#!/bin/sh
# Clip xem nhanh động tác bằng Workbench: sh clip.sh "01 Tên" <số khung> ../review/ra.mp4 [góc,góc,...]   (J tiến trình song song, H chiều cao, TI tỉ lệ khung mỗi góc)
cd "$(dirname "$0")"; . ./moi_truong.sh; A="$1"; N=$2; O=$3; G=${4:-cheo,trai,vaitrai}; J=${J:-5}; H=${H:-640}; TI=${TI:-.72}
M=$(echo "$A" | cut -c1-2); D=../work/clip-$M; rm -rf "$D"; mkdir -p "$D"
for i in $(seq 1 $J); do
  "$B" -b ../work/dien.blend -t 3 --python-exit-code 1 -P xem_act.py -- "act=$A" khung=$(seq -s, $i $J $N) goc=$G cao=$H ti=$TI ra=work/clip-$M/k > "$D/log$i.txt" 2>&1 &
done; wait
grep -lE "Error" "$D"/log*.txt
I=; F=; n=0; for g in $(echo $G | tr , ' '); do I="$I -framerate 30 -start_number 1 -i $D/k-${M}_%03d-$g.png"; F="$F[$n:v]"; n=$((n+1)); done
[ $n -gt 1 ] && F="${F}hstack=inputs=$n,format=yuv420p" || F="[0:v]format=yuv420p"
ffmpeg -y -v error $I -filter_complex "$F" -c:v libx264 -crf 18 -preset medium -movflags +faststart "$O" && ls -la "$O"
