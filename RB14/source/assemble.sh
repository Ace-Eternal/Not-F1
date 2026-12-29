#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
mkdir -p work checks
export CAR=${CAR:-RB14}
SAVE=1 RIG=1 bash source/blender.sh >work/"$CAR"-native.log 2>&1 || { tail -24 work/"$CAR"-native.log; exit 1; }
RIG=0 EXPORT=1 bash source/blender.sh >work/"$CAR"-export.log 2>&1 || { tail -24 work/"$CAR"-export.log; exit 1; }
"${PYTHON:-.venv/bin/python}" source/finish.py "$CAR.glb"
ls -lh "$CAR.glb" "$CAR.blend"
