#!/bin/bash
# All artwork and fitted cameras are local; no web services are needed.
set -eu
cd "$(dirname "$0")/.."
export PYTHON=${PYTHON:-"$PWD/.venv/bin/python"}
export BLENDER=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
mkdir -p work livery/work checks
test -f original/source/rb14.glb || unzip -qo original/2018-redbull-rb14.zip -d original
shasum -a 256 -c original/SHA256SUMS
"$PYTHON" source/audit.py >checks/original.txt
"$PYTHON" source/extract.py
"$PYTHON" source/paint/build.py --from-svg
for k in RB14 RB14D; do
 CAR=$k bash source/assemble.sh
 "$BLENDER" -b --disable-autoexec "$k.blend" --python-exit-code 1 -P source/check.py -P source/interference.py
done
