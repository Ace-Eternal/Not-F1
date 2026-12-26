#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
for id in 0 1; do
  if [ "$id" = 0 ]; then dest=R26; else dest=R26-27; fi
  destfolder="work/dist-$id"
  mkdir -p "$destfolder"
  GLB=1 SAVE=1 OUT="$destfolder" RACE="$id" source/run > "work/export-$id.log" 2>&1 || { tail -30 "work/export-$id.log"; exit 1; }
  "${PYTHON:-python3}" source/glb_finish.py "$destfolder/R26.glb"
  for ext in blend glb; do
    test -s "$destfolder/R26.$ext"
    mv "$destfolder/R26.$ext" "$dest.$ext"
    ls -lh "$dest.$ext"
  done
done
