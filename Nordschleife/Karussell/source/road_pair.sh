#!/bin/sh
# Present matching pixels from two Cycles renders. The only graphics are the
# small captions and the narrow divider. No retouching or denoising is applied.
set -eu
cd "$(dirname "$0")/.."
p=work/photographic/texture-check
font="${KAR_FONT:-/System/Library/Fonts/STHeiti Medium.ttc}"
mkdir -p previews/Photo
ffmpeg -nostdin -v error -y -i "$p/raw/Shot-24.png" -i "$p/finished/Shot-24.png" \
-filter_complex "[0]crop=1612:790:234:420,drawtext=fontfile='$font':text='调整前':fontcolor=white:fontsize=29:box=1:boxborderw=13:boxcolor=0x141917@0.82:x=36:y=34[a];[1]crop=1612:790:234:420,drawtext=fontfile='$font':text='调整后':fontcolor=0xdcff73:fontsize=29:box=1:boxborderw=13:boxcolor=0x141917@0.82:x=36:y=34[b];[a][b]vstack,drawbox=x=0:y=788:w=iw:h=4:c=0x151917:t=fill,format=rgb24" \
-frames:v 1 previews/Photo/Road-comparison.png
