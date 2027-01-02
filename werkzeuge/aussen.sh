#!/usr/bin/env bash
# Fehlt nach einem Neubau der Kacheln außen etwas? Vergleicht rund um jedes begehbare Haus zwei Ordner mit stadt.json und kacheln/ (tests/aussen.gd).
# Aufruf: bash werkzeuge/aussen.sh alt neu     z. B. beide Male .../gen/stadt_out aus bauen.sh kacheln probe
set -u; cd "$(dirname "$0")/.."; . werkzeuge/godot_finden.sh; N="${TEILE:-8}"; L="$(mktemp)"; A="$1"; B="$2"; command -v cygpath >/dev/null 2>&1 && { A="$(cygpath -m "$A")"; B="$(cygpath -m "$B")"; }
P=(); F=0
for i in $(seq 0 $((N - 1))); do timeout 900 "$GODOT" --headless --path . res://tests/aussen.tscn -- "$A" "$B" "$i" "$N" >"$L.$i" 2>&1 & P+=($!); done
for i in $(seq 0 $((N - 1))); do wait "${P[$i]}" || F=1; grep -E "Fehlt|Außenvergleich|SCRIPT ERROR|Parse Error" -A2 "$L.$i" | grep -vE "^--|leaked|cleanup"; rm -f "$L.$i"; done
exit $F
