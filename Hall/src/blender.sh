#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
action="$1"
shift
exec "${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}" --background --factory-startup --disable-autoexec --python-exit-code 1 -P "src/$action.py" -- "$@"
