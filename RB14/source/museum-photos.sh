#!/bin/bash
set -eu
cd "$(dirname "$0")/../../Hall"
python=${PYTHON:-../RB14/.venv/bin/python}
export OUT="$PWD/work/rb14-photos"
"$python" src/print.py 3200 42 rb14_portrait rb14d_portrait
"$python" src/print.py 2560 32 rb14_front rb14d_front rb14_tail rb14d_tail rb14_plan rb14d_plan rb14_cockpit rb14d_cockpit rb14_wing rb14d_wing
"$python" src/print.py 4096 48 Hall Arrival Balcony
"$python" src/print.py 3200 36 East West
for f in "$OUT"/*.png; do cp -p "$f" Originals/; done
"$python" src/package.py
