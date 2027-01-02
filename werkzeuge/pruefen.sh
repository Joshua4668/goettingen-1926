#!/usr/bin/env bash
# Vor jedem Hochladen ausführen: Startet das Spiel ohne Fehler? Ist die Karte unverändert?
# "bash werkzeuge/pruefen.sh lauf" prüft zusätzlich, ob man überall laufen kann.
set -u; cd "$(dirname "$0")/.."; . werkzeuge/godot_finden.sh; F=0
L="$(mktemp)"; "$GODOT" --headless --path . --import >"$L" 2>&1; "$GODOT" --headless --path . --quit-after 240 >>"$L" 2>&1
if grep -E "SCRIPT ERROR|SHADER ERROR|Parse Error|Failed loading|Failed to load" -A3 "$L"; then echo "FEHLER: Spiel hat Fehler, siehe oben."; F=1; else echo "ok: Spiel startet ohne Fehler"; fi
if [ "${1:-}" = lauf ]; then timeout 900 "$GODOT" --headless --path . res://tests/lauf.tscn 2>&1 | grep -E "Lauftest|Hängt|SCRIPT ERROR" ; [ "${PIPESTATUS[0]}" = 0 ] || F=1
  T="${TEILE:-6}"; P=()   # begehbare Häuser: mehrere Teile nebeneinander, bei wenig Arbeitsspeicher TEILE=2 davor schreiben
  for i in $(seq 0 $((T - 1))); do timeout 1500 "$GODOT" --headless --fixed-fps 60 --path . res://tests/innen.tscn -- "$i" "$T" >"$L.$i" 2>&1 & P+=($!); done
  for i in $(seq 0 $((T - 1))); do wait "${P[$i]}" || F=1; grep -E "Haus|Hängt|Ausgewichen|SCRIPT ERROR" "$L.$i"; rm -f "$L.$i"; done
  P=(); for i in $(seq 0 $((T - 1))); do timeout 300 "$GODOT" --headless --fixed-fps 60 --path . res://tests/stecken.tscn -- "$i" "$T" >"$L.$i" 2>&1 & P+=($!); done   # Wagen, Treppen am Wall, Taste F
  for i in $(seq 0 $((T - 1))); do wait "${P[$i]}" || F=1; grep -E "Steck|Hängt|Taste F|SCRIPT ERROR" "$L.$i"; rm -f "$L.$i"; done
  P=(); for i in $(seq 0 $((T - 1))); do timeout 600 "$GODOT" --headless --fixed-fps 60 --path . res://tests/daecher.tscn -- "$i" "$T" >"$L.$i" 2>&1 & P+=($!); done   # tragen die Dächer, auch beim Laufen und Springen?
  for i in $(seq 0 $((T - 1))); do wait "${P[$i]}" || F=1; grep -E "Dachtest|Durchgefallen|Hängt|FEHLER|SCRIPT ERROR" "$L.$i"; rm -f "$L.$i"; done
  P=(); for i in $(seq 0 $((T - 1))); do timeout 300 "$GODOT" --headless --path . res://tests/dachloecher.tscn -- "$i" "$T" >"$L.$i" 2>&1 & P+=($!); done   # jeder halbe Meter Dach: liegt eine feste Fläche darunter?
  for i in $(seq 0 $((T - 1))); do wait "${P[$i]}" || F=1; grep -E "Dachlöcher|Loch im Dach|SCRIPT ERROR" "$L.$i"; rm -f "$L.$i"; done
  P=(); for i in $(seq 0 $((T - 1))); do timeout 300 "$GODOT" --headless --fixed-fps 60 --path . res://tests/leitern.tscn -- "$i" "$T" >"$L.$i" 2>&1 & P+=($!); done   # jede Leiter mit E hinauf
  for i in $(seq 0 $((T - 1))); do wait "${P[$i]}" || F=1; grep -E "Leitertest|FEHLER|SCRIPT ERROR" "$L.$i"; rm -f "$L.$i"; done
  timeout 1500 "$GODOT" --headless --fixed-fps 60 --path . res://tests/gross.tscn 2>&1 | grep -E "Großbautest|Hängt|Durch Tür|Haustür|SCRIPT ERROR"; [ "${PIPESTATUS[0]}" = 0 ] || F=1   # große Gebäude: Aula, Kirchen, Rathaus ...
  timeout 300 "$GODOT" --headless --fixed-fps 60 --path . res://tests/fenster.tscn 2>&1 | grep -E "Fenstertest|FEHLER|SCRIPT ERROR"; [ "${PIPESTATUS[0]}" = 0 ] || F=1   # Scheiben und Sprung hinaus
  P=(); G=("aula mensa" auditorium "theater reitstall rathaus"); for i in 0 1 2; do timeout 300 "$GODOT" --headless --fixed-fps 60 --path . res://tests/grossfenster.tscn -- ${G[$i]} >"$L.$i" 2>&1 & P+=($!); done   # echte Fenster der großen Gebäude
  for i in 0 1 2; do wait "${P[$i]}" || F=1; grep -E "Großfenstertest|FEHLER|SCRIPT ERROR" "$L.$i"; rm -f "$L.$i"; done
  bash werkzeuge/hoefe.sh || F=1   # Innenhöfe, in die man nur durch einen Sprung aus dem Fenster kommt
  bash werkzeuge/gruben.sh || F=1   # Höfe und Spalten, in die man vom Dach fallen kann: überall ein Ausgang?
  bash werkzeuge/waende.sh || F=1   # Wände und Dächer von Nachbarn, die in Zimmern oder dicht vor Fenstern stehen
  for t in schritte hocken leben minimap; do   # Füße und Takt der Schritte, Hocken, Hörweite, drei Leben, Stadtplan
    timeout 120 "$GODOT" --headless --fixed-fps 60 --path . "res://tests/$t.tscn" 2>&1 | grep -E "Schritttest|Hocktest|Lebenstest|Minimaptest|FEHLER|SCRIPT ERROR"; [ "${PIPESTATUS[0]}" = 0 ] || F=1; done
  for t in mehrspieler paintball gaensejagd misterx; do   # mehrere Spiele in einer Runde, nacheinander, weil beide denselben Anschluss brauchen
    timeout 120 "$GODOT" --headless --path . "res://tests/$t.tscn" 2>&1 | grep -E "Mehrspielertest|FEHLER|SCRIPT ERROR"; [ "${PIPESTATUS[0]}" = 0 ] || F=1; done; fi
if git rev-parse -q --verify origin/main >/dev/null 2>&1; then
  B="$(git merge-base HEAD origin/main)"; K="$( (git diff --name-only "$B" -- karte; git ls-files -o --exclude-standard -- karte) | sort -u)"
  if [ -n "$K" ]; then echo "ACHTUNG: Dateien der Karte geändert. Das darf nur Joshua:"; echo "$K" | head -10; [ "${KARTE_ERLAUBT:-}" = 1 ] || F=1; else echo "ok: Karte unverändert"; fi
  A="$( (git diff --name-only "$B"; git ls-files -o --exclude-standard) | sort -u)"
  if [ -n "$A" ] && ! echo "$A" | grep -qx STAND.md; then echo "FEHLT: STAND.md wurde noch nicht aktualisiert."; F=1; fi
fi
exit $F
