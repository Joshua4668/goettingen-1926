#!/usr/bin/env bash
# Sucht Innenhöfe, in die man nur durch einen Sprung aus dem Fenster kommt (tests/hoefe.gd). Dauert etwa eine Minute.
# Aufruf: bash werkzeuge/hoefe.sh [liste.json]   Vier Prozesse nebeneinander, weniger: TEILE=2 bash werkzeuge/hoefe.sh
set -u; cd "$(dirname "$0")/.."; . werkzeuge/godot_finden.sh; N="${TEILE:-4}"; Z="${1:-$(mktemp -d)/hoefe.json}"
case "$Z" in /*|?:*) ;; *) Z="$(pwd)/$Z";; esac; command -v cygpath >/dev/null 2>&1 && Z="$(cygpath -m "$Z")"
P=(); F=0
for i in $(seq 0 $((N - 1))); do timeout 300 "$GODOT" --headless --path . res://tests/hoefe.tscn -- "$Z.$i" "$i" "$N" >"$Z.$i.log" 2>&1 & P+=($!); done
for i in $(seq 0 $((N - 1))); do wait "${P[$i]}" || F=1; grep -E "Hof|SCRIPT ERROR|Parse Error" -A2 "$Z.$i.log" | grep -vE "^--|leaked|cleanup"; grep -q Hofsuche "$Z.$i.log" || F=1; rm -f "$Z.$i.log"; done
exit $F
