#!/bin/sh
# Encode the stills for browsing. PNG masters and comparison pairs stay untouched.
set -eu
cd "$(dirname "$0")/.."
for group in '' open/ steer/; do
  mkdir -p "previews/frames/$group" "previews/thumbs/$group"
  for input in previews/"$group"*.png; do
    name=$(basename "$input" .png)
    case "$name" in Before*|After*) continue;; esac
    output="previews/frames/$group$name.webp"
    thumb="previews/thumbs/$group$name.webp"
    limit=2160
    if [ "$name" = Hero ]; then limit=3072; fi
    ffmpeg -nostdin -v error -y -i "$input" -filter_complex "[0:v]split=2[large][small];[large]scale=$limit:-2:flags=lanczos[display];[small]scale=320:-2:flags=lanczos[preview]" \
     -map '[display]' -c:v libwebp -quality 94 -frames:v 1 "$output" \
     -map '[preview]' -c:v libwebp -quality 89 -frames:v 1 "$thumb"
  done
done
