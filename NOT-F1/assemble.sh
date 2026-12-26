#!/bin/bash
set -eu
cd "$(dirname "$0")"
until test -s rough/a0096.jpg && test -s rough/m0057.jpg; do
 if grep -q 'Traceback' overhead2.log extra.log; then exit 1; fi
 sleep 3
done
../Pursuit/.venv/bin/python cut.py >cut.log
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P edit.py >edit.log
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration,r_frame_rate -of compact NOT-F1-Rough-Cut.mp4
ffmpeg -v error -i NOT-F1-Rough-Cut.mp4 -f null -
zip -q -0 NOT-F1-Edit.zip NOT-F1-Edit.blend rough.wav edit/*.jpg 拍摄脚本.md 粗剪说明.md
