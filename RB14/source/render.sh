#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
export DEST=${DEST:-previews/${CAR:-RB14}}
mkdir -p "$DEST"
exec "${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}" -b "${CAR:-RB14}.blend" --python-exit-code 1 -P source/render.py -- "$@"
