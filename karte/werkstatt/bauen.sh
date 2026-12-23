#!/usr/bin/env bash
# Baut die Karte aus der Werkstatt neu und legt das Ergebnis in karte/stadt ab. Nur für Joshua.
# Läuft unter Linux (auch im Arbeitsbereich von Claude), Dauer rund 5 Minuten.
# Aufruf: bash karte/werkstatt/bauen.sh [alles|module|kacheln]
set -euo pipefail
W="$(cd "$(dirname "$0")" && pwd)"; R="$(cd "$W/../.." && pwd)"; H=/home/claude; WAS="${1:-alles}"
python3 -c "import bpy, shapely, cv2, mapbox_earcut, tifffile, PIL" 2>/dev/null || pip install -q --break-system-packages bpy shapely opencv-python-headless mapbox-earcut tifffile pillow pyproj scipy numpy
mkdir -p $H/gen/tex $H/geo_in $H/recherche $H/fonts $H/gen/stadt_out/kacheln
cp "$W"/gen/* $H/gen/; cp "$W"/geo_in/* $H/geo_in/; cp "$W"/recherche/* $H/recherche/; cp "$W"/fonts/* $H/fonts/; cp "$R"/karte/material/*.png $H/gen/tex/
if [ "$WAS" != kacheln ]; then (cd $H/gen && python3 module.py > modul.log 2>&1) || { tail -20 $H/gen/modul.log; exit 1; }
  cp $H/gen/stadt_module.glb "$R/karte/stadt/module.glb"; cp $H/gen/stadt_markt.glb "$R/karte/stadt/markt.glb"; fi
if [ "$WAS" != module ]; then (cd $H/geo_in && python3 bauen.py > bau.log 2>&1) || { tail -20 $H/geo_in/bau.log; exit 1; }
  cp $H/gen/stadt_out/kacheln/* "$R/karte/stadt/kacheln/"; cp $H/gen/stadt_out/stadt.json $H/gen/stadt_out/wege.json "$R/karte/stadt/"; fi
echo "Fertig. Jetzt: bash werkzeuge/pruefen.sh"
