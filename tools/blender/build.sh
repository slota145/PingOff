#!/usr/bin/env bash
# Builds every model from code into assets/models/ (do not edit those by hand). Usage: tools/blender/build.sh [script.py ...]
set -euo pipefail
cd "$(dirname "$0")"
scripts=("$@")
(( ${#scripts[@]} )) || scripts=(penguins.py scenery.py enclosure.py eggs.py)
for script in "${scripts[@]}"; do
    blender --background --python-exit-code 1 --python "$script" 2>&1 | grep -E "^model|Error|File \"|line " || true
done
