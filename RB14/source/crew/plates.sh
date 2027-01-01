#!/bin/sh
# Inspect a freshly generated RB14 driver on a separate, headless stage.
set -eu
cd "$(dirname "$0")/../../.."
export BLENDER="${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}"
export RIG=1 SAMPLES="${SAMPLES:-24}" WIDTH="${WIDTH:-1840}" STUDY_LIGHT="${STUDY_LIGHT:-0}"
for car in RB14D RB14
do
  export CAR="$car"
  export SHOTS="Portrait,Helmet,HelmetL,HelmetR,HelmetRear,Crown,Wheel,Reverse,Macro,Oblique,Release,Reach,Pull,Clutch,Harness,Gauntlet"
  "$BLENDER" -b --factory-startup --python-exit-code 1 -P RB14/source/crew/survey.py
  export SHOTS="Eye,Hands,Seat,Frame,Halo,Empty,Card,Top,LeftLock,RightLock,Cutoff,Grip,Elevation"
  BODY=1 "$BLENDER" -b --factory-startup --python-exit-code 1 -P RB14/source/crew/survey.py
done

