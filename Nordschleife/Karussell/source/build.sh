#!/bin/bash
set -e
cd "$(dirname "$0")"/..
B="${B:-/Applications/Blender.app/Contents/MacOS/Blender}"
"$B" -b -t 7 --factory-startup --python-exit-code 1 -P source/make.py > work/build.log 2>&1 || { tail -30 work/build.log; exit 1; }
tail -7 work/build.log
if [[ -n "$FRAMES" ]];then
 "$B" -b "${K_FILE:-Karussell-HD.blend}" -t 7 --python-exit-code 1 -P source/render.py >work/render.log 2>&1 || { tail -30 work/render.log; exit 1; }
 tail -8 work/render.log
fi
