# Ranken an Gebäuden, Stand 24.12.2026 (Test, nichts davon im Spiel)
Aufruf: `ZUSATZ=ranken.gd` (siehe `AUFTRAG.md`). Der alte flache `efeu` verschwindet dabei überall.

## Dateien
- `ranken.png` (5 x 4 Felder zu 768, aus `ranken_blatt1` bis `5`, gebaut mit `werkzeug/rankenbild.py`)
- `ranken.glb`: 12 Bausteine und 2 Fernformen (`werkzeug/ranken_formen.py`, in Blender in der eigenen Szene „Ranken“)
- `ranken.json` + `ranken.bin`: Standorte und fertige MultiMesh-Puffer je Kachel (`werkzeug/rankenkarte.py`)
- `werkzeug/ranken.gd`, `werkzeug/ranken.gdshader`; Kontrolle `werkzeug/rankenpruefung.py`

## So wächst es
- Keine fertigen Ranken, sondern Wuchs je Wand: Raster 10 cm, gesperrt sind Fenster, Türen, Schilder, Lampen, Rohre, Schaufenster, Dächer und Nachbarhäuser.
  Vom Boden aus sucht die Pflanze Wege durch die freien Felder; darauf Blattballen (24 bis 62 cm Halbmesser), Triebe, Fransen, Stämme, Wurzelstock, Mauerfuß. Jede Stelle ist dadurch anders.
- 388 Stellen bei 3.213 Häusern und Mauern (jede achte): Efeu 114, wilder Wein grün 72 und rot 41, Rosen rosa 57 und creme 34, Weinrebe 41, Blauregen 29.
  Vorrang haben die Häuser mit altem Efeu (321 von 357, an 36 war kein Platz), dazu Gärten (8,5 %), Seitengassen (4 %), Häuser mit Läden (1,2 %).
- Aula: linke Ecke hoch, rechte kleiner. Altes Rathaus: zwei schmale Stellen an Rückseite und Schmalseite, Marktfront frei.
- Dazu 791 Hänger an Blumenkästen und 35 Blumenampeln neben Haustüren.
- Kontrolle: 41.072 Laubteile, 0 über Öffnungen, 0 frei in der Luft, 1 im Boden (jedes siebte Teil geprüft).

## Einbau ins Spiel
1. `rankenkarte.py` nach jedem Neubau der Kacheln laufen lassen (im Spielordner, rund 1,5 Minuten), sonst sitzt Laub vor Fenstern.
2. `ranken.png` als BPTC mit Mipmaps einbinden, `ranken.bin` mit ausliefern (5 MB), Efeu in `fas2.py` abschalten.
3. Reichweiten stehen in `WEITE` in `ranken.gd` (nah bis 42 m, Fernform bis 300 m). Helligkeit: `kraft` im Shader (1,35).
4. Neue Bauteile an Wänden sperren von selbst; Teile ohne Wirkung stehen in `EGAL`.

## Messung (ohne / mit Ranken, ms Mitte, RTX 4070 Laptop)
Aula 8,46 / 8,60 · Aula-Ecke abends 9,27 / 9,62 · Fachwerkhof 8,54 / 8,70 · Rosengasse 7,28 / 7,43 · Rebengarten 8,28 / 8,53. Aufschlag 0,14 bis 0,35 ms, Bildspeicher +21 MB.

## Offen
- Zwei Testläufe blieben beim dritten Ort hängen (`96.0,42.2,100.0,52.6` und `3.5,70.7,-4.7,72.4`), wie in `NOTIZ_haupt.md` bei 90.6,42.5. Ursache nicht geklärt, auch nicht, ob es ohne Ranken ebenso passiert.
- Kosten 0,55 $ von 1,30 $ (nach Preisauskunft 0,11 $ je Bild).
