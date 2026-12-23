#!/bin/sh
# So nhiều vùng một lượt, mỗi vùng một ảnh ss-<tên>.jpg: sh ss.sh <tệp.blend> <số luồng chạy cùng lúc> tên:F,x0,y0,x1,y1,k ...
cd "$(dirname "$0")"; P=$1; N=$2; shift 2
for q in "$@"; do echo "$q"; done | xargs -P $N -I{} sh -c 'q="{}"; X="cy s=${S:-8} $XX" sh v.sh '"$P"' ss-${q%%:*}.jpg ${q#*:} 2>&1 | grep -E "Error|rror:|No such"; echo "xong ${q%%:*}"'
