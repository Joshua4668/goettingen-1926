# Straße, Stand 24.12.2026 (Sitzung strasse), fertig als Test
Test: `ZUSATZ=strasse.gd` (nach `flaechen.gd`). Vergleich: `strasse_vorher_nachher.jpg`. Kosten: 3 Bilder, 0,33 $.

## Was
- Boden-Shader (Textersetzung in `werkzeug/strasse.gd`, jede Stelle mit `assert` geprüft): wärmerer, hellerer Asphalt mit seltenen Flicken, Wagenspuren, abgefahrenes
  Pflaster, Gras und Moos in Fugen, zweite Gehwegplatten, 700 Pfützen mit feuchtem Rand (spiegeln Himmel und Häuser)
- 317.000 Einzelteile, je Kachel drei MultiMesh: Laub (einzeln, Gruppe, Wehe), Stroh, Pferdeäpfel, Kiesel, Moos, Löwenzahn, Papier, Kreide, Späne /
  Kanaldeckel, Gullys, Hydranten, Schieber, Flicken, Löcher, Risse / echte Grasbüschel. Einzelblätter bis 24 m, Deckel bis 75 m, alles blendet weich aus.

## Dateien
- `strasse_blatt1` bis `3`: Originale. `strasse_details.png` (4 x 4), `strasse_deckel.png` (3 x 3), Beläge `strasse_pflaster_gras`, `_pflaster_fahrt`, `_platten`, `_asphalt`:
  liegen Stein auf Stein über `pflaster`, `platten`, `asphalt`; das alte Relief (`_n`) passt weiter. Gebaut mit `werkzeug/strassenbild.py`
- `strasse_karte.png` (0,5 m: r Fugengras, g Fahrspur, b Pfütze), `strasse_spur.png` (r Abstand zur Straßenmitte, g Stärke), `strasse.json` und `strasse.bin` (16 MB, Standorte)
- `werkzeug/strassenkarte.py` baut diese vier. **Nach jedem Neubau der Kacheln neu laufen lassen**, im Spielordner:
  `python -X utf8 -W ignore ../texturen_neu/werkzeug/strassenkarte.py ../texturen_neu` (gut 2 Minuten; `ZWISCHEN=datei.npz` merkt sich die Kacheln, dann gut 1 Minute)
- `werkzeug/strasse.gdshader` (flache Teile), `strasse_halme.gdshader` (Büschel)

## Gemessen (ms je Bild, ohne / mit Straße, 1920 x 991, alle neuen Oberflächen, Pflanzen, Gras und Himmel an)
Markt 9,57 / 9,96, Aula 8,44 / 9,09, Marktstände 9,28 / 10,03, Rote Straße 10,31 / 10,84, Weender Straße 10,63 / 10,88, Wilhelmsplatz 10,71 / 11,36,
Bordstein mit Linde 9,08 / 9,34, Markt am Abend 12,19 / 12,88. Also 0,25 bis 0,75 ms mehr. Bildspeicher 945 / 997 MB. Endstand je ein Lauf.
Gehen 10 s, Weender Straße: Mitte 12,2 / 12,4 ms, 99 % unter 33,7 / 34,1, längster Hänger 149 / 192 ms (je ein Lauf, vor der letzten Sparrunde).
Nacht nur angesehen, nicht gemessen. Mit ranken, haeuser, laeden zusammen noch nicht getestet.

## Stellschrauben
- Mengen: die Zeilen `lege(dichte, feld, größe, reichweite ...)` in `strassenkarte.py`. Pfützen: Abstand `17/D`, Größe `R`
- In `strasse.gd`: Asphaltton `vec3(1.62, 1.42, 1.17)`, Spuren `0.30 * rad`, Fugengras `smoothstep(0.22, 0.46`, Flicken `0.36` (kleiner = mehr)

## Beim Einbauen
- Shader-Änderungen in `boden.gdshader` übernehmen, Bilder und `strasse.*` nach `res://`, `.json` und `.bin` in die Exportliste
- `strasse_spur.png` nicht komprimieren (sonst zittern die Spuren), beide Karten ohne Wiederholung und nicht als sRGB
- `_legen` entpackt eine Kachel im Hauptlauf; falls es beim Gehen ruckelt, in einen Nebenlauf legen wie in `wiese.gd`
- Die Rasenformel ist unverändert, `wiese.gdshader` muss nicht angepasst werden
