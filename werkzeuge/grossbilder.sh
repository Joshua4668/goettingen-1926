#!/usr/bin/env bash
# Bilder aus dem Spiel von großen Innenräumen (Tag, Abend, Nacht) samt Rechenzeit: bash werkzeuge/grossbilder.sh ordner name [name ...]
# ART=aussen davor: jede Haustür von draußen, auch ohne fertiges Innere.
# ART=reste davor: sucht Wände der Stadt, die im Inneren zu sehen sind, und speichert diese Blicke (mit und ohne Stadt).
# ART=flackern davor: zählt Bildpunkte, die beim kleinsten Schritt umspringen, weil zwei Flächen aufeinander liegen.
# Stellt sich an, wenn schon ein Bilderlauf läuft (Arbeitsordner teilen sich die Grafikkarte).
set -eu; cd "$(dirname "$0")/.."; . werkzeuge/godot_finden.sh; mkdir -p "$1"; O="$(cd "$1" && pwd)"; shift; command -v cygpath >/dev/null && O="$(cygpath -m "$O")"
S="$HOME/.cache/goettingen-1926/godot.sperre"; mkdir -p "$(dirname "$S")"; n=0
until mkdir "$S" 2>/dev/null; do [ -n "$(find "$S" -maxdepth 0 -mmin +5 2>/dev/null)" ] && { rmdir "$S"; continue; }; n=$((n+1)); [ $n -gt 300 ] && { echo "Warteschlange zu lang"; exit 1; }; sleep 2; done
trap 'rmdir "$S" 2>/dev/null' EXIT
timeout 240 "$GODOT" --headless --path . --import >/dev/null 2>&1 || true
timeout ${FRIST:-240} "$GODOT" --path . --windowed --resolution 1280x720 res://tests/gross.tscn -- "${ART:-bilder}" "$O" "$@" 2>&1 | grep -E "Bild|Rest|ERROR|Error|at:" | head -${ZEILEN:-60}
