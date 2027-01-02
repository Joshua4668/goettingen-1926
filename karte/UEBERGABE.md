# Übergabe: Wall, Altstadtrand und Umland

Stand 24.12.2026, entstanden auf dem Branch `joshua/karte-aussenbezirke`. Für die Session, die hier weitermacht. Wie die Karte gebaut wird, steht in
`karte/KARTE.md` (Abschnitt „Wall, Rand und Umland“), die Regeln in `CLAUDE.md`. Diese Datei löschen, sobald alles unten erledigt ist.

## Wo wir stehen

Fertig, neu gebaut, geprüft und auf Joshuas Wunsch in `main` übernommen.

- Wall als Spazierweg mit Lindenallee, Bänken, Laternen, Mauern, Brücken, Tunnelportalen und Gärten.
- Am äußeren Fuß ist Schluss: Zäune, Hecken, Straßensperren, dahinter eine unsichtbare Wand.
- Dahinter bis 125 m ausgearbeitete Häuser, dann einfache Häuser, Tal und Berge (`karte/umland`).
- Nachts leuchtet das Laub nicht mehr, Sterne sind Punkte statt senkrechter Streifen. Passanten gehen an Karren und Ständen vorbei.

## Letzte Messwerte

Vorher ist der Stand vor den Nacharbeiten, jetzt der Stand nach dem Neubau.

| Prüfung | Vorher | Jetzt |
|---|---|---|
| `tests/grenze.tscn` | 43.245 Proben, 0 Lücken, 11.830 Teile, 0 falsch | 43.245 Proben, 0 Lücken, 11.828 Teile, 0 falsch |
| `karte/werkstatt/schweben.py` | 726.860 Bauteile, 0 hängen frei | 728.274 Bauteile, 0 hängen frei |
| `werkzeuge/pruefen.sh lauf` | 12 von 12 Wegen | Spiel startet ohne Fehler, 12 von 12 Wegen |
| `werkzeuge/fassaden.sh` Innenstadt, Saat 0 | Löcher 178, Lücken 4, Schilder 26, schwebend 0, steckend 5 | Löcher 157, Lücken 4, Schilder 26, schwebend 0, steckend 5 |
| `werkzeuge/fassaden.sh` außerhalb, Saat 0 | Löcher 15, sonst 0 | Löcher 16, sonst 0 |
| Gehwege durch Handwagen | 11 Wege und 4 Anschlüsse | 0 (98 Wagen) |
| Bildrate am Netz, 1080p ohne VSync, RTX 4070 Laptop, 23 Stellen an Wall und Rand | im Mittel 109 bis 214 FPS, langsamste 5 % der Bilder ab 90 FPS | im Mittel 109 bis 207 FPS, langsamste 5 % ab 94 FPS |
| Bildrate wie oben, 6 Plätze in der Innenstadt | nicht gemessen | im Mittel 90 bis 127 FPS, langsamste 5 % ab 76 FPS |

Die 157 Löcher sind fast nur harmlose Dachkanten. Ab 4 Treffern waren es 24, jetzt 17. Zwei Meldungen sind neu, (-268, 18) und (-314, 129), beide auf
Bildern angesehen: Dachkanten, kein Loch. Auch bei (422, -250) meldet der Test noch 4 Treffer, das ist die Dachkante davor, der Schlitz selbst ist zu.

**Warum die Fassadenprüfung 208 statt 166 Löcher meldete:** Fast alles Zufall. Die Sehstrahlen waren nach der laufenden Nummer des Standpunkts versetzt, neue
Standpunkte am Wall haben alle Strahlen der Stadt verschoben. `tests/fassaden.gd` richtet sie jetzt nach dem Ort. Damit meldet `main` 172 und 174, dieser Branch
vor den Nacharbeiten 178, 180 und 177 (`FASSADEN_SAAT` 0, 1, 2). Werte nur mit derselben Saat vergleichen.

**Warum es auf Akku 21 bis 28 FPS waren:** Die Grafikkarte lief gedrosselt (975 statt rund 2300 MHz) und ein zweites Spiel lief mit. Am Netz ist nichts zu tun.

**Ausreißer bei der Bildrate:** Direkt nach den Messungen am Wall lagen Weender Straße und Kornmarkt einmal nur bei 65 bis 68 FPS, in einem zweiten Lauf fielen die langsamsten
5 % in der Weender Straße auf 54 FPS. Beim ersten Mal wurden 14 statt 10 Mio. Dreiecke gezeichnet, vermutlich waren nach dem Sprung noch Kacheln des vorigen Orts geladen.
Für sich gemessen trat es in vier Durchgängen nicht mehr auf. Die Ursache ist nicht untersucht.

## Nacharbeiten vom 23.12.2026

- **Löcher:** Alle 332 gemeldeten Stellen sind auf Bildern angesehen. 45 Meldungen an rund 35 Stellen waren echt, der Rest harmlose Dachkanten. Rund 25 Stellen sind zu, die übrigen stehen unten bei „Offen“. Zwei Ursachen: Giebel über einem
  Nachbardach waren zu schmal gezeichnet (`luecken()` in `geo_in/fas2.py`), und Ziegel verdrehter Dächer lagen bis 0,5 m neben dem Dach (`verwunden()` in `geo_in/bauen.py`).
- **Einzelfälle:** St. Marien neben dem Turm auf beiden Seiten (`marken.py`), Hardenberger Hof und Auditorium (`gross.py`), Tor bei (82, -544) und Brücke bei
  (-167, 331) (`walldeko.py`), Firste der Schuppen (`bauen.py`).
- **Handwagen:** `wagen_kol()` in `deko_streuen.py`, samt Deckel, damit man beim Hinaufspringen nicht hineinfällt.
- **Große Gebäude:** `frei()` in `walldeko.py` hält ihre Räume frei (`GROSSRAUM`). In St. Albani ragte bei (466, -88) ein Komposthaufen aus dem Boden.
- **Fässer und Kisten am Hang:** `einsinken()` in `deko_streuen.py`. Das Fass bei (440, -141) hing an der Talseite 0,79 m in der Luft.
- **Beule im Pflaster:** lag bei (383, 113). `HUEGEL` und `einebnen()` in `stadtwall.py`.
- **Naht im Himmel:** Sonnenrichtung in `shader/himmel.gdshader` neu gerechnet.

## Innenhöfe ohne Ausgang (02.01.2027)

Die Suche `bash werkzeuge/hoefe.sh` fand 44 Höfe mit 4.150 m², in die 211 zerbrechliche Fenster führten. Aus keinem kam man zu Fuß wieder hinaus. Höfe mit Durchgang, Tor oder eigener Tür hat sie nicht gemeldet, sie sind unverändert.
42 sind mit Hinterhäusern gefüllt, am Theater und am Auditorium bleiben stattdessen die Fenster gemalt (dort ist kein Platz für ein Haus). Technik in `karte/KARTE.md`, „Innenhöfe und Hinterhäuser“.

Ort in Spielkoordinaten (x, z), Fläche, Zahl der Fenster:
(-119, 46) 693 m², 14 · (173, 57) 628 m², 5 · (48, 192) 338 m², 6 · (241, 18) 326 m², 8 · (136, -131) 276 m², 5 · (220, 28) 272 m², 16 · (40, 162) 192 m², 20 · (124, -2)
168 m², 4 · (-35, 135) 165 m², 15 · (175, -24) 132 m², 1 · (145, -113) 110 m², 4 · (191, 41) 95 m², 10 · (-47, -123) 81 m², 2 · (238, -41) 70 m², 1 · (54, 72) 50 m², 3 ·
(134, -174) 48 m², 1 · (191, -143) 44 m², 2 · (113, -77) 43 m², 9 · (-8, 133) 39 m², 2 · (-7, 73) 35 m², 2 · (101, -72) 32 m², 4 · (-22, 74) 24 m², 3 · (96, -133) 23 m²,
4 · (96, -162) 23 m², 5 · (-12, 63) 22 m², 1 · (189, -109) 22 m², 5 · (-20, 129) 20 m², 5 · (-31, 75) 19 m², 2 · (111, 165) 16 m², 1 · (200, 57) 15 m², 3 · (97, -37) 13
m², 3 · (130, 8) 13 m², 12 · (130, 8) 13 m², 4 · (82, -196) 12 m², 1 · (211, 92) 11 m², 2 · (158, -97) 11 m², 3 · (30, 153) 10 m², 3 · (397, -402) 10 m², 1 · (62, 90) 9
m², 2 · (129, 113) 8 m², 3 · (203, -72) 8 m², 3 · (-120, 24) 4 m², 8 · (421, -405) 4 m², 2 · (35, -589) 2 m², 1

**Aufgefallen, nicht geändert:**

- `werkzeuge/fassaden.sh` meldet vorher und nachher dasselbe (Innenstadt Löcher 258, Lücken 14, schwebend 10, steckend 7), dazu ein Schild mehr (22 statt 21): Bei (166, 78) steckt ein altes Hofschild unsichtbar im Hinterhaus.
- Die Kacheln in `main` stammen teils von einem anderen Rechner. Ein unveränderter Neubau hier verschiebt Möbel in 84 Häusern. Deshalb mit `BASIS` vergleichen, und bei geänderten Fenstern nur die Öffnungen in die vorhandenen Innenräume übertragen.

## Doppelte Wände (02.01.2027)

`bash werkzeuge/waende.sh` fand in den begehbaren Häusern 181 Stellen in 52 Häusern, jetzt keine mehr. Alle Arten sind auf Bildern angesehen. Technik in `karte/KARTE.md`, „Doppelte Wände“.

- **155 sichtbare Reste der Stadt im Zimmer:** Balken 41, Ziegel 34, Gauben 23, Schiefer 15, Putzwände 13, Zwerchhäuser 11, Regenrinnen 10, gemalte Fenster 6, Holzwände 2. Fast immer vom Nachbarhaus, meist im Dachgeschoss. An der Zimmerwand abgeschnitten.
- **18 klare Fenster dicht vor einer fremden Wand oder einem Dach:** Zusammen mit knapperen Fällen haben 24 Fenster in 11 Häusern innen geschlossene Holzläden. Kein Zimmer ist dafür zugemauert.
- **8 flackernde Flächen:** Balken und Putz in derselben Ebene, entfernt.
- **Gauben, die beim Betreten stehen blieben:** in 4 Häusern (neun Dachteile, z. B. (240, -3)), weil das Spiel sie in der falschen Kachel suchte. Das fand erst das Ansehen der Bilder, `waende.sh` meldet jetzt, wenn ein Dachteil fehlt.
- **Große Gebäude:** keine doppelten Wände in allen 13.

Ort der Häuser in Spielkoordinaten (x, z) und Zahl der Funde:
(-35, -58) 26 · (180, -140) 14 · (26, 50) 14 · (-32, 118) 10 · (84, -133) 9 · (101, -7) 6 · (252, 55) 6 · (-109, 72) 5 · (-31, -125) 5 · (101, 43) 5 · (158,
29) 5 · (46, 120) 5 · (-30, -87) 4 · (183, -6) 4 · (188, 19) 4 · (-10, 87) 3 · (-7, -101) 3 · (-92, -41) 3 · (69, 97) 3 · (91, -16) 3 · (-11, 118) 2 · (-130,
-7) 2 · (-20, 118) 2 · (-58, 157) 2 · (1, 62) 2 · (117, 40) 2 · (177, 21) 2 · (208, -16) 2 · (240, -3) 2 · (244, -32) 2 · (30, -187) 2 · (47, 49) 2 · (-10,
-145) 1 · (-104, -1) 1 · (-127, 20) 1 · (-34, 144) 1 · (-4, 28) 1 · (-79, 143) 1 · (-98, 70) 1 · (114, 116) 1 · (137, -74) 1 · (183, -108) 1 · (222, 47) 1 ·
(25, 150) 1 · (29, 163) 1 · (36, 94) 1 · (55, -114) 1 · (65, 61) 1 · (68, 87) 1 · (81, -154) 1 · (89, -72) 1 · (93, 195) 1

**Kleiner als die Meldegrenze:** schwarzer Splitter in der Giebelwand bei (174, -142), Dachgeschoss.

**Geprüft:** Außen sind 99 der auffälligsten Stellen aus `aussen.sh` vorher und nachher fotografiert, kein Loch. `fassaden.sh` meldet vorher und nachher dasselbe (Innenstadt Löcher 260, Lücken 14, Schilder 22, schwebend 10, steckend 7).

**Vergleichsbau auf Joshuas Rechner:** `~/.cache/goettingen-waende/gen`, unveränderter Bau der Quellen in `main`. Als `BASIS` nehmen. Der ältere in `~/.cache/goettingen-hoefe/gen` passt nicht mehr.

**Aufgefallen, nicht geändert:** Im Haus bei (252, 55) sieht man im hinteren Dachboden durch einen schmalen Spalt den Himmel. Dort und bei (-89, 109) läuft zwischen zwei Fenstern eine dünne gestrichelte Linie über die Wand.

## Feste Dächer (02.01.2027)

Man steht und läuft auf allen Dächern. Technik in `karte/KARTE.md`, „Feste Dächer“. Die Kacheln selbst sind unverändert, dazugekommen sind nur `stadt/daecher.bin` und `stadt/leitern.json`.

| Prüfung | Ergebnis |
|---|---|
| `tests/dachloecher.tscn` | 1,45 Mio. Messstellen auf Dächern, 0 Löcher ab 2 m² |
| `tests/daecher.tscn` | 3.188 von 3.209 Stellen tragen, 387 Läufe, kein Durchfallen |
| `tests/daecher.tscn -- 0 1 spruenge` | 237 Fenstersprünge auf Dächer, überall kommt man weiter |
| `tests/leitern.tscn` | 347 von 347 Leitern führen hinauf |
| `werkzeuge/gruben.sh`, `hoefe.sh`, `waende.sh` | keine Grube, kein Hof ohne Ausgang, keine doppelte Wand |
| `werkzeuge/fassaden.sh` Innenstadt | wie vorher: Löcher 260, Lücken 14, Schilder 22, schwebend 10, steckend 7 |
| Gesperrte Sprungfenster | 51 statt 287 |
| Bildrate an sechs Orten, 1080p, RTX 4070 Laptop | 111 bis 128 FPS, ohne Dächer 112 bis 129 |
| Einbau einer Kachel, Speicher, Dateigröße | 6 statt 4,6 ms, 25 MB mehr, 4 MB mehr |

- **Nicht fest:** Die 21 Stellen, die nicht tragen, sind schmale Kanten und Ritzen an Dachrändern. Man rutscht dort ab, fällt aber nicht ins Haus.
- **Mit F:** In engen Winkeln unter 2 m² steht nicht immer eine Leiter. F bringt dort zurück aufs Dach und setzt niemanden mehr auf die andere Seite der Stadtgrenze.

## Offen, wichtigstes zuerst

1. **Schmale Schlitze an Dachkanten.** Echt, aber klein, auf Joshuas Wunsch vorerst gelassen: Giebelkanten bei (6, 354) und (90, 251), Traufen bei (63, -256), (222, -554),
   (-266, -411), (-94, 108) und (-90, 109), Haarrisse bei (67, -418), (-268, -406) und (422, -242). Bei (407, -96) steht ein Stück Zwerchhauswand frei vor dem Dach,
   bei (180, -537) schaut ein kleines rotes Dach durch ein blaues. An den Türmen der Synagoge (-205, -389) fehlt dem Gesims die Unterseite,
   von unten sieht man dort einen schmalen Streifen Himmel (`syn_rest()` in `geo_in/gross.py`, Ring bei Höhe 13,0).
2. **Kleinteile ohne Kollision:** Säcke, Körbe, Stühle, Büsche. Fässer, Kisten und Bänke sind seit dem 25.12.2026 fest (`deckung.py`).
3. **Himmel nach einer Stunde Spielzeit:** Godot setzt `TIME` nach 3600 s zurück, die Wolken könnten dann einmal springen. Nur aus dem Code hergeleitet, nicht beobachtet.
4. **Schräg am Hang:** Bank bei (-102, -427) mit einem Ende rund 1,2 m über dem Boden, Holzstapel bei (412, 177) und (-188, 279), Bank bei (154, 345).
   Nur gerechnet, nicht angesehen. Sie kommen vermutlich aus `gaerten.py` oder `walldeko.py`.
5. **Geschätzt, nicht belegt:** Belag und Geländer des Walls, Abstand der Linden, Form des Bismarckhäuschens. Fotos von 1900 bis 1930 haben wir nicht
   gefunden, das Stadtarchiv wäre der nächste Versuch. Abbruch des Walls zwischen Geismartor und Nikolaitor 1894 ist unbestätigt.

## Nach dem Neubau nicht geprüft

- Die 332 gemeldeten Stellen sind nicht noch einmal alle fotografiert, nur die echten Löcher, die Einzelfälle und die zwei neuen Meldungen.
- Fassadenprüfung nur mit Saat 0. Sie findet nicht alles, im Test waren es 40 von 48 absichtlich entfernten Wandstücken.
- Handwagen: Der Abstand zu den Wegen ist für alle 98 gerechnet. Dagegenlaufen und Hinaufspringen ist nur an zweien im Spiel getestet, (111, 124) und (382, 36).
- Himmel nur auf Standbildern zu drei Tageszeiten und nur auf der RTX 4070 Laptop.
- `bauen.sh kacheln probe` lief nicht, stattdessen Probebauten der ganzen Stadt ohne Umland in einem Ordner außerhalb des Projekts.

## Gut zu wissen

- **Neubau:** `bash karte/werkstatt/bauen.sh`, vorher `bauen.sh kacheln probe`. Mit Umland dauert er rund 6 Minuten. Nur ein Branch baut zur Zeit Kacheln.
  Kacheln erst am Ende einmal committen, das sind rund 230 MB.
- **Teilbau:** Umgebungsvariablen `AUSSCHNITT=x0,y0,x1,y1` (y zeigt nach Norden, also `-z`) und `AUSGABE=ordner` für `geo_in/bauen.py`. Dauert Sekunden.
- **Grenze der Zufälle:** keine stadtweiten Zufallsfolgen, Zähler oder Obergrenzen, sondern `rng(Schlüssel)` je Ort. Sonst ändern sich 200 Dateien statt 4.
- **Bilder:** `bash werkzeuge/rundgang.sh ordner liste.json`. Aufbau der Liste steht oben in `tests/rundgang.gd`, Beispiel `tests/rundgang_wall.json`.
- **Bildrate:** `Godot --path . --resolution 1920x1080 --disable-vsync res://tests/rundgang.tscn -- ordner liste.json fps`. Vorher Netzteil anschließen und
  andere Spiele schließen.
- **Zusammenführen mit `main`:** Der letzte Stand ging bis auf `STAND.md` ohne Konflikte. Bei Konflikten in `karte/stadt` oder `karte/umland`: eine Seite
  nehmen, danach einmal neu bauen.
- **Portale und Vorbauten** brauchen eine eigene Kollision, sonst läuft man hinein oder die Fassadenprüfung meldet eine Lücke.

## Quellen zum Wall

- [Baudenkmale in der Innenstadt](https://de.wikipedia.org/wiki/Liste_der_Baudenkmale_in_G%C3%B6ttingen_(Innenstadt))
- [Geschichtsverein: Göttinger Wall (PDF)](https://www.geschichtsverein-goettingen.de/fileadmin/pdf/verschiedenes/20150410__GT_wall.pdf)
- [Göttingen Tourismus: Wall](https://www.goettingen-tourismus.de/magazin/wall-goettingen-infos/)
- [Wallanlage, online-destination.de](https://www.online-destination.de/deutschland/goettingen/wallanlage.html)
- [Denkmalatlas Niedersachsen](https://denkmalatlas.niedersachsen.de/viewer/metadata/850f2b8a-64a5-4638-8b03-eb01461fb208/) (nur als Suchtreffer gesehen, die Seite ließ sich nicht öffnen)
