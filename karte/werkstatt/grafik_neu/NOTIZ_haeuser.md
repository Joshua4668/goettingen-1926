# Häuser (Sitzung haeuser, Stand 24.12.2026)
Test: `ZUSATZ=haeuser.gd` (läuft nach `flaechen.gd`, verträgt sich mit `laeden.gd`). Vergleich: `haeuser_vorher_nachher.jpg`. Kosten 0,66 $ (6 Bilder).

## Was neu ist
- 2.338 Häuser haben je einen eigenen Satz aus Wand, Dach und Holz, mit Nachbarn verglichen, damit sich nebeneinander möglichst nichts gleicht.
  Putz: 0 bisheriger, 1 glatter Kalkputz, 2 Kellenputz, 3 alter Putz mit freien Ziegeln, 4 gemalte Quader, 5 Rauputz. Zwischen Fachwerk nur 1, 5 und zwei gemilderte Arten (6, 7), dort waren die Risse zu kräftig.
  Backstein und Klinker: 0 bisheriger, 1 Kreuzverband, 2 dunkel, 3 geschlämmt, 4 bunt. Dach: 0 bisheriges, 1 Biberschwanz, 2 Hohlpfanne, 3 bemoost, 4 geflickt. Holz: gebeilt, verwittert, gestrichen, glatt. Bruchstein: zwei Arten.
- Moos und Flechten vor allem auf Nordseiten, jedes Dach leicht heller oder dunkler. Dachreihen liegen jetzt genau auf den gebauten Stufen.
- Kirchen, Aula, Auditorium, Theater, Accouchierhaus, Reitstall und Synagoge: bisheriges Dach und glatter Putz. Bekannte und große Häuser (über 330 m²) ohne Schlämme und abgefallenen Putz.
- Fenster (Art 0, auch `scheibe` ohne `schau`): acht Gardinenarten, je Haus eine Hauptart, dazu Geranien, Grünpflanzen, Katze, Bücher, abends Hänge- und Tischlampen, Leserin und Standuhr als Schattenriss.
- Türen und Fensterläden mit gestrichenen Brettern (`haeuser_tuer.png`, `haeuser_brett.png`).

## Wie es geht
Die Hausfarbe allein reichte nicht: In der ganzen Stadt gibt es nur rund acht Dachfarben. Deshalb steht in der Deckkraft der Eckenfarbe ein Byte: Holz * 64 + Wand * 8 + Dach, 255 = kein Haus.
Die Bilder liegen in Texturreihen (`sampler2DArray`), es kommen keine Zeichenaufrufe dazu.
- `werkzeug/haeuser_wand.gdshader` ersetzt `wand.gdshader` für putz, backstein, klinker, bruchstein, ziegel. sandstein und schiefer behalten den alten.
- `werkzeug/haeuser.gd` schreibt das Byte beim Laden in die Kacheln (nur im Test nötig), `haeuser.bin` und `haeuser.json` sind die Zuordnung.
- `werkzeug/haeuserbild.py` baut `haeuser_<stoff>_<nr>.png` aus den mit `kachel.py` geschnittenen Blättern `haeuser_blatt_*.png`.

## Messung (ms je Bild auf der Grafikkarte, ohne / mit, je ein Lauf, 1920 x 991, alles Neue an außer Ranken, Straße, Läden)
Weender Straße 9,91 / 10,20, Fachwerkgasse 10,82 / 11,28, Dächer 8,58 / 9,30, Weender Straße Abend 11,64 / 11,96, Fenster nah Abend 9,68 / 10,19: also +0,3 bis +0,7 ms.
Bildspeicher 945 / 1.033 MB: +88 MB. Der erste Ort je Lauf (Markt 9,54 / 9,90) ist Aufwärmen und zählt nicht.
Zusammen mit `laeden.gd` angesehen (ohne Fehler), aber nicht gemessen. Mit `ranken.gd` und `strasse.gd` nicht geprüft.
`haeuser_ids.py` ist in dieser Fassung noch nicht durchgelaufen, nur der gleiche Umbau von Hand.

## Einbau
1. In `bauen.py` das Byte direkt schreiben: Die Auswahl aus `haeuserkarte.py` nach `STI` übernehmen, in `tri` als vierte Farbspalte mitgeben (`glb.schreibe` kann vier Spalten), beim Schreiben der `.bin` statt `b[:,15]=1`.
   Vorsicht: `teilen` in `verzug.py` erwartet drei Farbspalten. `haeuser_ids.py` zeigt einen Weg, der ohne diese Änderung auskommt.
2. Dann entfallen `haeuser.bin`, `haeuser.json` und `_process` in `haeuser.gd`. Bilder als Texture2DArray importieren, Farbe BPTC, Relief S3TC.
3. Bis dahin nach jedem Neubau der Kacheln: `haeuser_ids.py` (rund 14 Minuten), `haeuser_ecken.gd`, `haeuserkarte.py`. Passt die Eckenzahl nicht, meldet das Testskript es, und die Kachel behält die alten Bilder.
