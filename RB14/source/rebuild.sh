#!/bin/bash
# Run in a checkout with the RB22, W11, Hall and Garage project assets restored.
set -eu
cd "$(dirname "$0")/.."
export BLENDER=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
export PYTHON=${PYTHON:-"$PWD/.venv/bin/python"}
mkdir -p work checks livery/work
shasum -a 256 -c original/SHA256SUMS
"$PYTHON" source/audit.py >checks/original.txt
"$PYTHON" source/extract.py
"$PYTHON" source/rubber.py
"$PYTHON" source/markings.py
"$PYTHON" source/linkage.py
"$PYTHON" source/drs.py
"$PYTHON" source/paint/build.py --from-svg
"$PYTHON" source/match.py
for k in RB14 RB14D; do
  CAR=$k bash source/assemble.sh
  "$BLENDER" -b --disable-autoexec "$k.blend" --python-exit-code 1 -P source/check.py
done
node source/validate.cjs
node source/studio-build.cjs
if [ "${PHOTOS:-0}" = 1 ]; then
 for k in RB14 RB14D; do CAR=$k bash source/photograph.sh; done
 node source/images.cjs
 node source/proofs.cjs
fi
