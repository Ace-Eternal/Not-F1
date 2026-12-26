#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
BLENDER=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
export SPP=${SPP:-128}
render_set(){
  "$BLENDER" -b --factory-startup --disable-autoexec SF26.blend --python-exit-code 1 -P source/render.py -- "$@"
}
render_set Hero:5120 Ground:4096 Flank:4096 Tail:4096 Rosso:4096 Pitwall:3680 Front:3240 Driver:3200 Inlet:3240 Rim:3000 Service:2880 Helmet:2880 Rear:3120
render_set Halo:2880 Lock:2304 Vent:2560 Brake:2880 Foils:2880 HotEnd:2560 Suspension:2720 HeadOn:3440 Spine:3120 Onboard:3200
AERO=1 DEST=previews/open render_set Front:2640 Rear:2640
STEER=-7 UPSHIFT=1 THROTTLE=.88 DEST=previews/steer render_set Driver:2720 Ground:3120
export WIDTH=2304 SPP=56 FOLDER=previews
if [ "${RENDER_BEFORE:-1}" = 1 ]; then
 OUT=Before "$BLENDER" -b --factory-startup --python-exit-code 1 -P source/reference.py
fi
RIG=0 OUT=After "$BLENDER" -b --factory-startup --python-exit-code 1 -P source/build.py
