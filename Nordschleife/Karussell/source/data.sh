#!/bin/bash
set -e
cd "$(dirname "$0")"/..
P="${P:-python3}"
for stage in section terrain verge_data reference mapcheck paint; do
 "$P" "source/$stage.py"
done
