#!/usr/bin/env bash
# Viele Bilder in einem Start: bash werkzeuge/rundgang.sh ordner [liste.json]   (Aufbau der Liste: tests/rundgang.gd)
# Ohne Liste: die festen Blickpunkte am Wall und am Stadtrand aus tests/rundgang_wall.json
set -eu; cd "$(dirname "$0")/.."; . werkzeuge/godot_finden.sh; mkdir -p "$1"; O="$(cd "$1" && pwd)"; L="${2:-tests/rundgang_wall.json}"; L="$(cd "$(dirname "$L")" && pwd)/$(basename "$L")"
command -v cygpath >/dev/null 2>&1 && O="$(cygpath -m "$O")" && L="$(cygpath -m "$L")"
exec "$GODOT" --path . --windowed --resolution 1280x720 res://tests/rundgang.tscn -- "$O" "$L"
