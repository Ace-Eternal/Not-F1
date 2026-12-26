#!/bin/sh
# Rebuild from the signed-off project sources in RB22.
set -eu
cd "$(dirname "$0")/.."
BLENDER=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
PYTHON=${PYTHON:-python3}
mkdir -p work previews checks
"$PYTHON" source/parts.py --cache-only
SAVE=1 CHECK=1 "$BLENDER" -b --python-exit-code 1 -P source/build.py
RIG=0 EXPORT=1 "$BLENDER" -b --python-exit-code 1 -P source/build.py
"$PYTHON" source/glb_finish.py RB22.glb
"$PYTHON" source/check_geometry.py
"$BLENDER" -b RB22.blend --disable-autoexec --python-exit-code 1 -P source/check.py
node source/validate.cjs > checks/validate.log
if [ "${GAME:-0}" = 1 ]; then
  "$PYTHON" game/prepare.py work
  node game/pack.cjs work
  "$PYTHON" -c 'import json;open("game/groups.json","w").write(json.dumps(json.load(open("work/rb22_03/parts.json"))["groups"],indent=2))'
  "$PYTHON" game/install.py
fi
