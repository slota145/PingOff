#!/usr/bin/env bash
# Screenshots of the game (tools/screenshot.gd) on Linux without a monitor (Xvfb + software Vulkan).
# Usage: tools/screenshot.sh [output folder] [language pl|en] [size, e.g. 1600x720] [parts: "menu enclosure care album slide egg_common egg_rare egg_epic egg_legendary egg_cosmic"]
set -euo pipefail
project="$(cd "$(dirname "$0")/.." && pwd)"
out="$(realpath -m "${1:-$project/build/screenshots}")"
size="${3:-1280x720}"
mkdir -p "$out"
[[ -f /opt/lavapipe/lvp_icd.json ]] && export VK_ICD_FILENAMES=/opt/lavapipe/lvp_icd.json
for part in ${4:-menu enclosure care}; do
    { timeout ${LIMIT:-200} xvfb-run -a -s "-screen 0 ${size}x24" "${GODOT:-godot}" --path "$project" --resolution "$size" --fixed-fps 30 \
        -s res://tools/screenshot.gd -- "$out" "${2:-pl}" "$part" 2>&1 | grep -E "saved|SCRIPT ERROR|at: .*\.gd" || true; } &
done
wait
