#!/bin/bash
# Startet probe_pflanzen.gd, immer nur einer zur Zeit (mehrere Sitzungen teilen sich die Grafikkarte). Aufruf im Spielordner goettingen-1926:
#   HIMMEL=1 FLAECHEN=1 ZUSATZ=ranken.gd bash ../texturen_neu/werkzeug/probe.sh <sekunden> <zielordner> <alt|neu|gras> <messen 0|1> "Name;Ort oder x,z,zielx,zielz,zielhöhe[,kamerahöhe[,fußbodenhöhe]];Tageszeit" ...
W="$(cd "$(dirname "$0")" && pwd -W)"; T="$(dirname "$W")"; L="$W/.sperre"; n=0
until mkdir "$L" 2>/dev/null; do
	[ -n "$(find "$L" -maxdepth 0 -mmin +4 2>/dev/null)" ] && { rmdir "$L"; continue; }   # liegen geblieben
	n=$((n+1)); [ $n -gt 280 ] && { echo "Warteschlange zu lang"; exit 1; }; sleep 2
done
trap 'rmdir "$L" 2>/dev/null' EXIT
. werkzeuge/godot_finden.sh; s=$1; z=$2; m=$3; g=$4; shift 4; mkdir -p "$z"
a=$(tasklist 2>/dev/null | grep -ic godot); [ "$a" -gt 0 ] && echo "Achtung: $a anderes Godot läuft, Messwerte sind dann ungenau"
timeout "$s" "$GODOT" --path . --windowed --script "$W/probe_pflanzen.gd" -- "$z/" "$m" "$T" "$g" "$@" 2>&1 | tee "$z/log.txt" | grep -iE "messung|lauf:|SCRIPT ERROR|SHADER ERROR|Parse Error|at: .*\.gd|^ *E .*\.gd|ZUSATZ"
[ "${PIPESTATUS[0]}" = 124 ] && echo "ABGEBROCHEN nach $s s, letzte Bilder fehlen"
ls -la --time-style=+%H:%M:%S "$z"/*.jpg | awk '{print $6,$7}' | sort | tail -n $#
