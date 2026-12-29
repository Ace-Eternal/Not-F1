#!/bin/bash
set -eu
cd "$(dirname "$0")"/..
B="${B:-/Applications/Blender.app/Contents/MacOS/Blender}"
P="${P:-python3}"
"$B" -b "${K_FILE:-Karussell-HD.blend}" -t 6 --python-exit-code 1 -P source/verify.py >work/verify-delivery.log 2>&1
"$P" source/clearance.py
