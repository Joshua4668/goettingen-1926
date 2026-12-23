#!/usr/bin/env bash
# Prüft die Fassaden: Löcher, begehbare Lücken, schwebende Bauteile, Schilder in Wänden.
# Aufruf: bash werkzeuge/fassaden.sh [liste.json] [x z umkreis]   (ohne x z: ganze Stadt, dauert einige Minuten)
set -u; cd "$(dirname "$0")/.."; . werkzeuge/godot_finden.sh
Z="${1:-fassaden.json}"; shift || true
case "$Z" in /*|?:*) ;; *) Z="$(pwd)/$Z";; esac; command -v cygpath >/dev/null 2>&1 && Z="$(cygpath -m "$Z")"
"$GODOT" --headless --path . res://tests/fassaden.tscn -- "$Z" "$@" 2>&1 | grep -vE "^WARNING: .*leaked|^   at: cleanup"
