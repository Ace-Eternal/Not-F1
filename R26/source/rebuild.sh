#!/bin/bash
# Regenerate into this folder. Use a copy to preserve manual edits.
set -eu
cd "$(dirname "$0")/.."
mkdir -p work checks
export PYTHON="${PYTHON:-python3}"
export BLENDER="${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}"
"$PYTHON" source/parts.py > work/parts.log
if [[ "${PAINT:-0}" == 1 ]]; then
  "$PYTHON" source/paint.py rubber
  "$PYTHON" source/paint.py
  "$PYTHON" source/cluster.py
fi
source/export.sh
"$BLENDER" -b --factory-startup --python-exit-code 1 -P source/check.py >checks/check.log
"$BLENDER" -b --factory-startup --python-exit-code 1 -P source/clearance.py >checks/clearance.log
if [ -d source/node_modules ] || [ -n "${NODE_PATH:-}" ]; then
    node source/check-glb.cjs >checks/gltf.log
    if [[ "${STUDIO:-0}" == 1 ]]; then
        source/shoot.sh
        node source/bundle.cjs
    fi
fi
