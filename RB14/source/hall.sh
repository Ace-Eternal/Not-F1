#!/bin/bash
# Rebuild the new stands while preserving the existing physical collection.
set -eu
cd "$(dirname "$0")/../../Hall"
BLENDER=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
PYTHON=${PYTHON:-../RB14/.venv/bin/python}
mkdir -p work
if [ ! -e work/mac26.blend ]; then
    "$BLENDER" -b --disable-autoexec Vale-Dourado.blend --python-exit-code 1 -P ../RB14/source/retain_hall.py
fi
node src/geo.mjs rb14 rb14d
node src/walking-test.mjs
ONLY=rb14,rb14d bash src/blender.sh import_cars
node src/occlusion.mjs rb14 rb14d
"$PYTHON" src/bake.py rb14 rb14d
node src/pack.mjs rb14 rb14d
SAVE="$PWD/work/assembled.blend" bash src/blender.sh build
"$BLENDER" -b --disable-autoexec work/assembled.blend --python-exit-code 1 -P src/inspect_scene.py
mv work/assembled.blend Vale-Dourado.blend
node src/bundle.mjs
