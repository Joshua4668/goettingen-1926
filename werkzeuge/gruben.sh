#!/usr/bin/env bash
# Sucht Höfe, Lichtschächte und Spalten, in die man vom Dach fallen kann und aus denen man nicht wieder herauskäme (tests/gruben.gd).
# Aufruf: bash werkzeuge/gruben.sh [liste.json]     prüfen
#         bash werkzeuge/gruben.sh leitern          die Leitern neu aufstellen (karte/stadt/leitern.json). Nach jedem Kartenbau, der Häuser verändert
# Zwölf Prozesse nebeneinander, weniger: TEILE=4 bash werkzeuge/gruben.sh
set -u; cd "$(dirname "$0")/.."; . werkzeuge/godot_finden.sh; N="${TEILE:-12}"; W=""; [ "${1:-}" = leitern ] && { W=leitern; shift; }
Z="${1:-$(mktemp -d)/gruben.json}"; case "$Z" in /*|?:*) ;; *) Z="$(pwd)/$Z";; esac; command -v cygpath >/dev/null 2>&1 && Z="$(cygpath -m "$Z")"
P=(); F=0
for i in $(seq 0 $((N - 1))); do timeout 600 "$GODOT" --headless --path . res://tests/gruben.tscn -- "$Z.$i" "$i" "$N" $W >"$Z.$i.log" 2>&1 & P+=($!); done
for i in $(seq 0 $((N - 1))); do wait "${P[$i]}" || F=1; grep -E "Grube|Ecke|SCRIPT ERROR|Parse Error" -A2 "$Z.$i.log" | grep -vE "^--|leaked|cleanup"; grep -q Grubensuche "$Z.$i.log" || F=1; rm -f "$Z.$i.log"; done
[ -z "$W" ] || timeout 60 "$GODOT" --headless --path . res://tests/gruben.tscn -- sammeln "$Z" 2>&1 | grep -E "Leitern:|SCRIPT ERROR|Parse Error" -A2
exit $F
