#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
export WIDTH=${WIDTH:-2048} HEIGHT=${HEIGHT:-1152}
export NODE_PATH="$PWD/game/node_modules${NODE_PATH:+:$NODE_PATH}"
mkdir -p work/game previews/game checks
node game/entry.cjs >checks/entries.log
for k in Salon Nose Tyre Helmet Dash Gloves; do cp work/entry/$k.jpg previews/game/$k.jpg; done
cp work/entry/Salon.jpg previews/garage.jpg
for k in road pit race poses; do
  node game/$k.cjs >checks/$k.log
  tail -1 checks/$k.log
done
cp work/game/straight.jpg previews/game/Straight.jpg
cp work/game/pit-service.jpg previews/game/Pit.jpg
cp work/game/two-lights.jpg previews/game/Race.jpg
node game/shoot.cjs >checks/studio.log
node game/check.cjs "${ENTRY:-work/site/index.html}" >checks/switch.log
