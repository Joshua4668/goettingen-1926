#!/usr/bin/env bash
# Bilder und Messwerte (Grafikkarte, ms je Bild) von mehreren Orten in einem Lauf. Im Spielordner aufrufen, für Vorher-Bilder in einem Ordner mit altem Stand:
#   bash karte/werkstatt/grafik/probe.sh <zielordner> <messen 0|1> "Name;Ort oder x,z,zielx,zielz,zielhöhe[,kamerahöhe[,fußbodenhöhe]];Tageszeit" ...
# Dauerlauf gegen Abstürze: DAUER=480 [HAEUSER=1] [ZUFALL=n] bash karte/werkstatt/grafik/probe.sh <zielordner> 0
W="$(cd "$(dirname "$0")" && pwd)"; z="$1"; m="$2"; shift 2; mkdir -p "$z"; L="$HOME/.cache/goettingen-1926/godot.sperre"
. werkzeuge/godot_finden.sh; until mkdir "$L" 2>/dev/null; do sleep 1; done; trap 'rmdir "$L"' EXIT   # immer nur ein Godot mit Fenster
timeout "${SEK:-$((${DAUER:-120}+60))}" "$GODOT" --path . --windowed --script "$(cygpath -m "$W/probe.gd" 2>/dev/null || echo "$W/probe.gd")" -- "$(cygpath -m "$z" 2>/dev/null || echo "$z")/" "$m" "$@" > "$z/log.txt" 2>&1; echo "Rückgabe $?"
grep -iE "messung|start ms|SCRIPT ERROR|SHADER ERROR|Parse Error|Dauerlauf: fertig|crash|^ *at: .*\.gd" "$z/log.txt"; [ -z "${DAUER:-}" ] || grep Dauerlauf "$z/log.txt" | tail -2
