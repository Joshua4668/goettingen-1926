#!/usr/bin/env bash
# Ein großes Gebäude innen bauen:  bash karte/werkstatt/gross/bauen.sh <name> [bild|schnell|fertig] [kamera ...] [nacht|beide]
#   bild     Vorschaubilder aus Blender nach karte/werkstatt/gross/tmp (nicht im Repo), rund 10 s je Bild
#   schnell  ins Spiel mit halber Auflösung und wenig Lichtproben,   fertig: volle Güte, zum Schluss
# Blender läuft ohne Fenster. Es rechnet immer nur einer zur Zeit (gemeinsame Sperre), ein offenes Blender bleibt unberührt.
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"; N="$1"; A="${2:-bild}"; shift; shift || true
B="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.3/blender.exe}"; [ -x "$B" ] || { echo "Blender nicht gefunden: BLENDER=/pfad"; exit 2; }
S="$HOME/.cache/goettingen-1926/blender.sperre"; mkdir -p "$(dirname "$S")"; n=0
until mkdir "$S" 2>/dev/null; do [ -n "$(find "$S" -maxdepth 0 -mmin +60 2>/dev/null)" ] && { rmdir "$S"; continue; }; n=$((n+1)); [ $n -gt 1800 ] && { echo "Warteschlange zu lang"; exit 1; }; sleep 2; done
trap 'rmdir "$S" 2>/dev/null' EXIT
M() { command -v cygpath >/dev/null && cygpath -m "$1" || echo "$1"; }
mkdir -p "$D/tmp"; L="$D/tmp/$N.log"; export PYTHONUTF8=1
"$B" -b --factory-startup -noaudio --python-exit-code 1 -P "$(M "$D/bau.py")" -- "$N" "$A" "$@" >"$L" 2>&1 </dev/null || { grep -vE "^(Fra:|$)" "$L" | tail -25; echo "FEHLER, ganzes Protokoll: $L"; exit 1; }
grep -E "Flächen|entflackert|  .*: |fertig|Bilder in|bereinigt" "$L" | grep -v "^Fra" || true
[ "$A" = bild ] || "$HOME/.cache/goettingen-1926/venv/Scripts/python.exe" "$(M "$D/licht.py")" "$(M "$D/tmp")" "$(M "$D/../../innen/gross")" "$N"
