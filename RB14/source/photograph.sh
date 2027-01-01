#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
export CAR=${CAR:-RB14}
SPP=64 source/render.sh Hero:3840
SPP=36 source/render.sh Driver:2560 Headgear:2050 DRS:2140 Closed:2140 Left:2880 Right:2880 HeadOn:2400 Back:2400 Overhead:3000 Tail:2560 Halo:2160 Front:2280 Inlet:2200 Rim:2320 Brake:2160 Service:1850 Suspension:2160 Rear:2180 Cabin:2160 Airbox:1760
if [ "$CAR" = RB14D ]; then
    SPP=32 source/render.sh Launch:1920 Silverstone:2330 Wake:2090 Port:2500 Starboard:2500 Crown:2600 Garage:2600
else
    SPP=36 source/render.sh Spielberg:2800
fi
