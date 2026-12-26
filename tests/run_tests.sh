#!/usr/bin/env bash
# Runs every headless test (tests/test_*.gd) at the same time and sums up. Used by CI and on Linux.
# A test fails on a non-zero exit code, a FAIL line, or a script error printed by Godot.
# Usage: tests/run_tests.sh [path to godot]   (default: $GODOT or "godot")
set -uo pipefail

project="$(cd "$(dirname "$0")/.." && pwd)"
godot="${1:-${GODOT:-godot}}"
out="$(mktemp -d)"
trap 'rm -rf "$out"' EXIT

echo "Importing resources..."
"$godot" --headless --path "$project" --import >"$out/import.txt" 2>&1 || true

# all at once: every test has its own files in user://
pids=()
names=()
for test in "$project"/tests/test_*.gd; do
    name="$(basename "$test")"
    [[ "$name" == "test_base.gd" ]] && continue
    args=()
    fps=(--fixed-fps 30)  # game time runs as fast as the computer can
    [[ "$name" == "test_updater.gd" ]] && args=(-- --with-updates) && fps=()
    timeout 180 "$godot" --headless "${fps[@]}" --path "$project" -s "res://tests/$name" "${args[@]}" >"$out/$name.txt" 2>&1 &
    pids+=($!)
    names+=("$name")
done
failed=0
for i in "${!pids[@]}"; do
    name="${names[$i]}"
    wait "${pids[$i]}"
    code=$?
    errors="$(grep -E "SCRIPT ERROR|Parse Error|Failed to load script|Attempted to|Error calling" "$out/$name.txt" | head -5)"
    if [[ $code -ne 0 || -n "$errors" ]] || grep -q "^FAIL" "$out/$name.txt"; then
        failed=$((failed + 1))
        echo "[FAIL] $name (exit $code)"
        grep -E "^FAIL" "$out/$name.txt" | sed 's/^/    /'
        [[ -n "$errors" ]] && echo "$errors" | sed 's/^/    /'
        [[ $code -ne 0 && $code -ne 1 ]] && tail -20 "$out/$name.txt" | sed 's/^/    /'
    else
        echo "[OK]   $name ($(grep -c "^OK" "$out/$name.txt") checks)"
    fi
done
echo
if [[ $failed -eq 0 ]]; then echo "All tests passed."; else echo "Failed: $failed"; fi
exit $failed
