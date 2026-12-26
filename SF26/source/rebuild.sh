#!/bin/sh
# Reproducible, local-only SF26 build. No shared file is published by this script.
set -eu
cd "$(dirname "$0")/.."
BLENDER=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
PYTHON=${PYTHON:-python3}
export PYTHONDONTWRITEBYTECODE=1
export NODE_PATH="$PWD/game/node_modules${NODE_PATH:+:$NODE_PATH}"
unset AERO STEER ROLL BRAKE THROTTLE UPSHIFT DOWNSHIFT SERVICE OUT SAVE EXPORT CHECK RIG
mkdir -p work previews/open previews/steer checks
export SF26_LOD=2
"$PYTHON" source/parts.py --cache-only > checks/parts.log
"$PYTHON" source/measure.py
"$PYTHON" source/grip_field.py
if [ "${ART:-0}" = 1 ]; then
  "$PYTHON" source/artwork.py
  "$PYTHON" source/finishes.py
fi
SAVE=1 "$BLENDER" -b --factory-startup --python-exit-code 1 -P source/build.py > work/blender.log 2>&1 || { tail -60 work/blender.log; exit 1; }
RIG=0 EXPORT=1 "$BLENDER" -b --factory-startup --python-exit-code 1 -P source/build.py > work/gltf.log 2>&1 || { tail -60 work/gltf.log; exit 1; }
"$PYTHON" source/glb_finish.py SF26.glb
"$PYTHON" source/check_geometry.py > checks/geometry.log
"$PYTHON" source/inventory.py
node source/validate.cjs > checks/validate.log
"$BLENDER" -b --factory-startup --disable-autoexec SF26.blend --python-exit-code 1 -P source/check.py
"$BLENDER" -b --factory-startup --disable-autoexec SF26.blend --python-exit-code 1 -P source/envelope.py
if [ "${GAME:-1}" = 1 ]; then
  "$PYTHON" game/prepare.py work
  node game/pack.cjs work
  "$PYTHON" game/entries.py
  if [ "${STAGE:-0}" = 1 ]; then "$PYTHON" game/install.py; fi
fi
if [ "${PHOTOS:-0}" = 1 ]; then sh source/photos.sh; fi
