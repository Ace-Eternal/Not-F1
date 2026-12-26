#!/bin/sh
# Run each pose in a separate shell. Some /bin/sh implementations retain
# assignments that prefix a function call for the rest of the script.
set -eu
cd "$(dirname "$0")/.."
BLENDER=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
mkdir -p previews/open previews/steer checks work
unset AERO STEER ROLL BRAKE THROTTLE UPSHIFT DOWNSHIFT SERVICE OUT SAVE EXPORT CHECK SHOTS
export DEST=previews SPP=${SPP:-128}
render_set(){
  "$BLENDER" -b --factory-startup --disable-autoexec SF26.blend --python-exit-code 1 -P source/render.py -- "$@"
}
if [ "${RENDER_HERO:-1}" = 1 ]; then
  render_set Hero:5120 Ground:4096 Flank:4096 Tail:4096 Rosso:4096 Pitwall:3680 Front:3240 Driver:3200 Inlet:3240 Rim:3000 Service:2880 Helmet:2880 Rear:3120
  render_set Halo:2880 Lock:2304 Vent:2560 Brake:2880 Foils:2880 HotEnd:2560 Suspension:2720 HeadOn:3440 Spine:3120 Onboard:3200
  (export AERO=1 DEST=previews/open; render_set Front:2640 Rear:2640)
fi
if [ "${RENDER_STEER:-1}" = 1 ]; then
  (export STEER=-7 UPSHIFT=1 THROTTLE=.88 DEST=previews/steer; render_set Driver:2720 Ground:3120)
fi
export WIDTH=2304 SPP=56 FOLDER=previews
if [ "${RENDER_BEFORE:-1}" = 1 ]; then
  OUT=Before "$BLENDER" -b --factory-startup --python-exit-code 1 -P source/reference.py
fi
RIG=0 OUT=After "$BLENDER" -b --factory-startup --python-exit-code 1 -P source/build.py
