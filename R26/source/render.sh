#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
asset="$1";shift
exec "${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}" -b --factory-startup -t 7 "$asset.blend" --python-exit-code 1 -P source/render.py -- "$@"
