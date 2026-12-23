#!/usr/bin/env bash
# Bild aus dem Spiel: bash werkzeuge/foto.sh "Aula" [bild.png] [0 Vormittag | 1 Abendsonne | 2 Nacht]
# Statt eines Ortes gehen auch Koordinaten: "x,z,zielx,zielz" oder genauer mit Ziel- und Standhöhe "x,z,zielx,zielz,zielhöhe,standhöhe", so wie sie fassaden.sh als "foto" ausgibt. Ortsnamen stehen in karte/stadt/orte.json.
set -eu; cd "$(dirname "$0")/.."; . werkzeuge/godot_finden.sh; Z="${2:-foto.png}"; case "$Z" in /*|?:*) ;; *) Z="$(pwd)/$Z";; esac
command -v cygpath >/dev/null 2>&1 && Z="$(cygpath -m "$Z")"
V=(); [ "$(uname -s)" = Linux ] && [ -z "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ] && V=(xvfb-run -a -s "-screen 0 1280x720x24") && set -- "$1" "$Z" "${3:-0}" && exec "${V[@]}" "$GODOT" --path . --rendering-method gl_compatibility --rendering-driver opengl3 --windowed --resolution 1280x720 res://tests/foto.tscn -- "$Z" "$1" "${3:-0}"
exec "$GODOT" --path . --windowed --resolution 1280x720 res://tests/foto.tscn -- "$Z" "$1" "${3:-0}"
