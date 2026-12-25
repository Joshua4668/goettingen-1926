#!/usr/bin/env bash
# Baut die Karte aus der Werkstatt neu und legt das Ergebnis in karte/stadt, karte/umland und karte/innen ab. Nur für Joshua.
# Läuft unter Windows (Git Bash) und Linux, braucht Python 3.13 mit 64 Bit.
# Aufruf: bash karte/werkstatt/bauen.sh [alles|module|kacheln] [probe]
#   probe: karte/stadt nicht anfassen, nur zeigen, was sich ändern würde
# Übernommen werden nur Dateien, die sich wirklich ändern, nicht die mit bloßen Rundungsunterschieden (vergleichen.py).
# Gebaut wird außerhalb des Projekts, damit OneDrive die Pakete nicht hochlädt und die Pfade unter Windows
# kurz bleiben. Anderer Ort: WERKSTATT_BAU=/pfad, anderes Python: PYTHON=/pfad/zu/python
set -euo pipefail
W="$(cd "$(dirname "$0")" && pwd)"; R="$(cd "$W/../.." && pwd)"; H="${WERKSTATT_BAU:-$HOME/.cache/goettingen-1926}"; WAS="${1:-alles}"; WIE="${2:-}"
case "$WAS" in alles|module|kacheln) ;; *) echo "Unbekannt: $WAS. Möglich: alles, module, kacheln"; exit 2;; esac
case "$WIE" in ''|probe) ;; *) echo "Unbekannt: $WIE. Möglich: probe"; exit 2;; esac
export PYTHONUTF8=1   # sonst liest Python unter Windows Umlaute in Skripten und JSON falsch

# Python 3.13 suchen: "python3" ist unter Windows oft nur der Store-Platzhalter, MSYS2-Python kann die Pakete nicht laden
passt() { "$@" -c "import sys,sysconfig; sys.exit(not(sys.version_info[:2]==(3,13) and sys.maxsize>2**32 and 'mingw' not in sysconfig.get_platform()))" >/dev/null 2>&1; }
V="$H/venv"; PY="$V/bin/python"; case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) PY="$V/Scripts/python.exe";; esac
mkdir -p "$H"
if ! passt "$PY"; then
  if [ -n "${PYTHON:-}" ]; then P=("$PYTHON"); else for P in "py -3.13" python3.13 python3 python; do read -ra P <<<"$P"; passt "${P[@]}" && break; done; fi
  passt "${P[@]}" || { echo "Python 3.13 (64 Bit) nicht gefunden. Pfad angeben: PYTHON=/pfad/zu/python bash $0"; exit 2; }
  "${P[@]}" -m venv "$V"
fi
if ! cmp -s "$W/pakete.txt" "$V/pakete.txt"; then echo "Pakete installieren, einmalig einige Minuten ..."
  "$PY" -m pip install -q --disable-pip-version-check --only-binary :all: -r "$W/pakete.txt"; cp "$W/pakete.txt" "$V/pakete.txt"; fi

mkdir -p "$H/gen/tex" "$H/geo_in" "$H/recherche" "$H/fonts"; rm -f "$H/gen/stadt_module.glb" "$H/gen/stadt_markt.glb"
for o in gen geo_in recherche fonts; do cp "$W/$o"/*.* "$H/$o/"; done; cp "$R"/karte/material/*.png "$W"/gen/tex/*.png "$H/gen/tex/"   # gen/tex: ältere Bilder, die nur noch die Werkstatt braucht
bau() { echo "$3 bauen ..."; (cd "$H/$1" && "$PY" "$2" > bau.log 2>&1) || { tail -20 "$H/$1/bau.log"; echo "FEHLER, ganzes Protokoll: $H/$1/bau.log"; exit 1; }; }
export BAUTEILE="../gen/stadt_module.glb"; if [ "$WAS" = kacheln ]; then BAUTEILE="$R/karte/stadt/module.glb"; fi   # Maße der Bauteile für abstand.py
if [ "$WAS" != kacheln ]; then bau gen module.py "Bauteile und Markt"; fi
bau gen innenmod.py "Möbel und Türen"   # immer: die Kacheln brauchen die Maße der Möbel
export GROSSINNEN="$R/karte/innen/gross"   # Umrisse der begehbaren großen Gebäude: dort entfallen alte Zwischenwände
cd "$R"; export PYTHONDONTWRITEBYTECODE=1
if [ "$WAS" != module ]; then bau geo_in bauen.py "Kacheln"
  "$PY" -W ignore "$W/grafik/ladenkarte.py" "$H/gen/stadt_out" > "$H/gen/laden.log"; fi   # Warenart je Schaufenster
"$PY" "$W/vergleichen.py" "$H/gen" "$R/karte/stadt" "$WAS" $WIE
if [ "$WAS$WIE" = alles ] || [ "$WAS$WIE" = kacheln ]; then echo "Wiese, Straßenkram, Ranken und Wasser verteilen ..."   # liest die fertigen Kacheln
  G="$H/gen/grafik"; mkdir -p "$G"; for k in wiesen strassen ranken wasser; do "$PY" -W ignore "$W/grafik/${k}karte.py" "$G" > "$G/$k.log" 2>&1 & eval "p_$k=$!"; done
  for k in wiesen strassen ranken wasser; do v="p_$k"; wait "${!v}" || { tail -20 "$G/$k.log"; echo "FEHLER in ${k}karte.py"; exit 1; }; done
  cp "$G"/*.bin "$G"/*.json "$R/karte/stadt/"; cp "$G"/*.png "$R/karte/material/"; fi
if [ -z "$WIE" ]; then echo "Fertig. Jetzt: KARTE_ERLAUBT=1 bash werkzeuge/pruefen.sh"; fi
