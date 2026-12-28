#!/bin/bash
set -eu
cd "$(dirname "$0")"/..
B="${B:-/Applications/Blender.app/Contents/MacOS/Blender}"
mkdir -p previews
: "${FRAMES:=1 3 6 2 5 7 4 8}"
export FRAMES
WIDTH=${WIDTH:-2560} SAMPLES=${SAMPLES:-80} OUT=previews/Karussell "$B" -b Karussell.blend -t 7 --python-exit-code 1 -P source/render.py >work/finalrender.log 2>&1
