#!/usr/bin/env bash
# Sucht doppelte Wände in den begehbaren Häusern (tests/waende.gd): Stadtwände im Zimmer, unsichtbare Wände, aufeinanderliegende Flächen, Fenster vor Nachbarwänden.
# Aufruf: bash werkzeuge/waende.sh [liste.json]   Acht Prozesse nebeneinander, weniger: TEILE=2 bash werkzeuge/waende.sh
set -u; cd "$(dirname "$0")/.."; . werkzeuge/godot_finden.sh; N="${TEILE:-8}"; Z="${1:-$(mktemp -d)/waende.json}"
case "$Z" in /*|?:*) ;; *) Z="$(pwd)/$Z";; esac; command -v cygpath >/dev/null 2>&1 && Z="$(cygpath -m "$Z")"
P=(); F=0
for i in $(seq 0 $((N - 1))); do timeout 300 "$GODOT" --headless --path . res://tests/waende.tscn -- "$Z.$i" "$i" "$N" >"$Z.$i.log" 2>&1 & P+=($!); done
for i in $(seq 0 $((N - 1))); do wait "${P[$i]}" || F=1; grep -E "Wand|SCRIPT ERROR|Parse Error" -A2 "$Z.$i.log" | grep -vE "^--|leaked|cleanup"; grep -q Wandsuche "$Z.$i.log" || F=1; rm -f "$Z.$i.log"; done
exit $F
