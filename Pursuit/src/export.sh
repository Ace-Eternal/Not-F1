#!/bin/zsh
set -e
export NODE_PATH=${NODE_PATH:-/tmp/x01work/node_modules:/tmp/mp421work/node_modules}
export W11_CHROMIUM=$HOME/Library/Caches/ms-playwright/chromium_headless_shell-1248/chrome-headless-shell-mac-arm64/chrome-headless-shell
for car in serra veloce f97; do node Pursuit/src/export.cjs $car; done
