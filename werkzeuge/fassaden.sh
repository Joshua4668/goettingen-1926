#!/usr/bin/env bash
# Prüft die Fassaden aus Sicht des Spielers: fehlende Wände, Wände zum Durchlaufen, schwebende Bauteile, verdeckte Schilder.
# Aufruf: bash werkzeuge/fassaden.sh [liste.json] [x z umkreis]   (ohne x z: ganze Stadt, etwa 2 Minuten; Ausschnitt mit 120 m: unter 30 s)
# Eine Stelle ansehen: den Wert "foto" aus der Liste an foto.sh geben, z. B. bash werkzeuge/foto.sh "308.0,-8.0,315.6,-9.4,6.9,5.6" bild.png
# Die ganze Stadt läuft in 4 Prozessen (je 1,6 GB Speicher). Weniger: TEILE=1 bash werkzeuge/fassaden.sh
set -u; cd "$(dirname "$0")/.."; . werkzeuge/godot_finden.sh
Z="${1:-fassaden.json}"; shift || true
case "$Z" in /*|?:*) ;; *) Z="$(pwd)/$Z";; esac; command -v cygpath >/dev/null 2>&1 && Z="$(cygpath -m "$Z")"
N="${TEILE:-4}"; [ $# -gt 0 ] && N=1
rm -f "${Z:?}".teil[0-9]*
for i in $(seq 1 $((N - 1))); do FASSADEN_TEIL="$i/$N" "$GODOT" --headless --path . res://tests/fassaden.tscn -- "$Z" "$@" >/dev/null 2>&1 & done
FASSADEN_TEIL="0/$N" "$GODOT" --headless --path . res://tests/fassaden.tscn -- "$Z" "$@" 2>&1 | grep -vE "^WARNING: .*leaked|^   at: cleanup"
C="${PIPESTATUS[0]}"; wait; exit "$C"
