#!/bin/bash
set -eu
cd "$(dirname "$0")"/..
B="${B:-/Applications/Blender.app/Contents/MacOS/Blender}"
FILE="${K_FILE:-Karussell-HD.blend}"
mkdir -p previews/HD work/reference
: "${FRAMES:=1 3 5 9 10 7 2 8 4 11 12 6}"
export FRAMES
WIDTH=${WIDTH:-2560} SAMPLES=${SAMPLES:-112} OUT=previews/HD/Karussell "$B" -b "$FILE" --disable-autoexec -t 7 --python-exit-code 1 -P source/render.py >work/render-HD.log 2>&1
PANO_WIDTH=${PANO_WIDTH:-6144} PANO_SAMPLES=${PANO_SAMPLES:-56} PANO_OUT=previews/HD/Karussell-360.jpg "$B" -b "$FILE" --disable-autoexec -t 6 --python-exit-code 1 -P source/panorama.py >work/pano-HD.log 2>&1
if [[ -f "Karussell.blend" ]]; then
  FRAMES='9 10 11 12' WIDTH=1920 SAMPLES=48 OUT=work/reference/Karussell "$B" -b Karussell.blend --disable-autoexec -t 6 --python-exit-code 1 -P source/previous_views.py -P source/render.py >work/render-reference.log 2>&1
fi
