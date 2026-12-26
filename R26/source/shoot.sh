#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
if [ "${SKIP_MAIN:-0}" = 0 ]; then
 SPP=80 MINSPP=8 THRESHOLD=.023 source/render.sh R26 Premiere:3840 Stage:3840 Berlin:3200
fi
OUT=previews/27 SPP=80 MINSPP=8 THRESHOLD=.023 source/render.sh R26-27 Berlin:3840 Stage:3840 Premiere:3200
for spec in R26 R26-27; do
 folder=previews; if [ "$spec" = R26-27 ]; then folder=previews/27; fi
 OUT=$folder SPP=48 THRESHOLD=.028 source/render.sh "$spec" Profile:3200 Plan:3200 Front:2400 Rear:2560 Face:2000 Tail:2000 Blade:2160 Pilot:2160 HUD:2160 Inlet:2160 Wheel:1800 Wing:2096 Intake:2144 Cockpit:1984
done
SPP=48 source/render.sh R26 Halo:2200 'Studio 39:2304' 'Studio 34:2304' 'Studio 35:2304' Nose:2240 Diffuser:2340
