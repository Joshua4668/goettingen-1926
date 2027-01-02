#!/usr/bin/env bash
# Schreibt karte/innen/kein_sprung.json neu: alle zerbrechlichen Fenster, aus denen man durch ein Nachbardach in ein geschlossenes Haus fiele.
# Nach jedem Kartenbau laufen lassen, der Häuser oder Fenster verändert. Dauert etwa eine Minute. Danach prüfen: bash werkzeuge/hoefe.sh
set -eu; cd "$(dirname "$0")/.."; . werkzeuge/godot_finden.sh; Z="$(mktemp -d)/alle.json"; command -v cygpath >/dev/null 2>&1 && Z="$(cygpath -m "$Z")"
ALLE_FENSTER=1 bash werkzeuge/hoefe.sh "$Z" || true   # Höfe meldet hoefe.sh selbst
timeout 60 "$GODOT" --headless --path . res://tests/hoefe.tscn -- kein_sprung "$Z" 2>&1 | grep -E "Kein Sprung|SCRIPT ERROR|Parse Error" -A2
