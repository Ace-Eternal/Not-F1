#!/bin/sh
# Build and test a candidate. Publish the verified bytes by atomic rename.
set -eu
cd "$(dirname "$0")/.."
PYTHON=${PYTHON:-python3}
BLENDER=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
export NODE_PATH="$PWD/game/node_modules${NODE_PATH:+:$NODE_PATH}"
export PYTHONDONTWRITEBYTECODE=1
log="$PWD/work/release"
extracted="$PWD/work/Play/离线 验收"
export ENTRY="$extracted/index.html"
export GALLERY="$extracted/SF26/index.html"
unset ENTRIES RACE SHOTS FINE
if [ "${RETEST:-0}" != 1 ]; then
 "$PYTHON" source/package.py
fi
run_test(){
 key="$1";shift
 if ! "$@" > "$log/$key.log" 2>&1; then tail -30 "$log/$key.log";exit 1;fi
 tail -1 "$log/$key.log"
}
check_model(){
 "$BLENDER" -b --factory-startup --disable-autoexec "$extracted/SF26/SF26.blend" --python-exit-code 1 -P source/packed_model.py || return 1
 node -e 'const fs=require("node:fs");require("gltf-validator").validateBytes(new Uint8Array(fs.readFileSync(process.argv[1])),{maxIssues:100000}).then(r=>{if(r.issues.numErrors||r.issues.numWarnings)process.exit(1);console.log("GLB OK")})' "$extracted/SF26/SF26.glb" || return 1
}
run_test links "$PYTHON" source/links.py "$extracted"
run_test geometry check_model
run_test gallery node game/gallery.cjs
run_test garage node game/garage.cjs
run_test entry node game/entry.cjs
run_test driving node game/road.cjs
run_test pit node game/pit.cjs
run_test race node game/race.cjs
"$PYTHON" source/package.py --publish
unset ENTRY GALLERY
run_test live-gallery node game/gallery.cjs
shasum -a 256 -c SHA256SUMS
