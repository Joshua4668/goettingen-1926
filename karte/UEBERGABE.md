# Übergabe: Wall, Altstadtrand und Umland

Stand 23.12.2026, Branch `joshua/karte-aussenbezirke`. Für die Session, die hier weitermacht. Wie die Karte gebaut wird, steht in
`karte/KARTE.md` (Abschnitt „Wall, Rand und Umland“), die Regeln in `CLAUDE.md`. Diese Datei löschen, sobald alles unten erledigt ist.

## Wo wir stehen

Fertig, geprüft und gepusht. `main` ist bis `d0fa9c6` eingearbeitet (Fassaden, Balken, Wände, Rennen mit zweimal W). **Noch nicht in `main`:**
Das entscheidet Joshua, ein Pull Request ist noch nicht offen.

- Wall als Spazierweg mit Lindenallee, Bänken, Laternen, Mauern, Brücken, Tunnelportalen und Gärten.
- Am äußeren Fuß ist Schluss: Zäune, Hecken, Straßensperren, dahinter eine unsichtbare Wand.
- Dahinter bis 125 m ausgearbeitete Häuser, dann einfache Häuser, Tal und Berge (`karte/umland`).
- Nachts leuchtet das Laub nicht mehr, Sterne sind Punkte statt senkrechter Streifen. Passanten gehen an Karren und Ständen vorbei.

## Letzte Messwerte

| Prüfung | Ergebnis |
|---|---|
| `tests/grenze.tscn` | 43.245 Proben, 0 Lücken, Grenze geschlossen. 11.830 Teile am Boden, 0 falsch |
| `karte/werkstatt/schweben.py` | 726.860 Bauteile, 0 hängen frei |
| `werkzeuge/pruefen.sh lauf` | Spiel startet ohne Fehler, 12 von 12 Wegen |
| `werkzeuge/fassaden.sh` Innenstadt | Löcher 208, Lücken 4, Schilder 26, schwebend 0, steckend 5 |
| `werkzeuge/fassaden.sh` außerhalb | Löcher 13, sonst 0 |
| Bildrate, 1080p, RTX 4070 Laptop | 101 bis 134 FPS an 7 Stellen, gemessen vor dem Einarbeiten der neuen Wandshader |

## Zwischenstand 23.12.2026, abends (halbfertig)

Die Skripte sind geändert, die Karte ist **noch nicht neu gebaut**. `karte/stadt` und `karte/umland` sind also unverändert, die Messwerte oben gelten weiter.

| Thema | Stand |
|---|---|
| Bildrate | **Nicht gemessen**, der Laptop lief auf Akku |
| Löcher 166 → 208 | Geklärt, siehe unten. Alle 332 gemeldeten Stellen sind fotografiert, aber noch **nicht** ausgewertet |
| Schlitz (-307, 42) | Dem südlichen Seitenschiff von St. Marien fehlt die Westwand. Ergänzt in `marken.py`, ungebaut |
| Schlitz (422, -250) | Echt: Unter der Wand von Haus 4290 klafft ein Dreieck über dem Dach des Schuppens 4292. **Noch nicht behoben** |
| Handwagen | Kollision und `HINDER` über `wagen_kol()` in `deko_streuen.py`, ungebaut. Vorher standen 13 von 98 näher als 1 m an einem Gehweg |
| Fass (440, -141) | `gefaelle()` in `deko_streuen.py`: am Hang einsinken, am steilen Hang weglassen, ungebaut. Regentonnen sind davon nicht erfasst |
| Beule im Pflaster | Liegt bei (383, 113), rund 2 m hoch. `einebnen()` in `stadtwall.py`, ungebaut |
| Naht im Himmel | Sonnenrichtung in `himmel.gdshader` neu gerechnet, nach Westen **noch nicht im Bild geprüft** |

**Warum 208 statt 166:** Fast alles Zufall. Die Sehstrahlen waren nach der laufenden Nummer des Standpunkts versetzt. Neue Standpunkte am Wall haben damit
alle Strahlen der Stadt verschoben. `tests/fassaden.gd` richtet sie jetzt nach dem Ort. Damit meldet der Stand von `main` 172 und 174 Löcher, dieser Branch
178, 180 und 177 (`FASSADEN_SAAT` 0, 1, 2). Neue Vergleichswerte mit Saat 0: Innenstadt Löcher 178, Lücken 4, Schilder 26, steckend 5, außerhalb Löcher 15.

**So geht es weiter:** Lochbilder ansehen, (422, -250) schließen, Teilbau und `bauen.sh kacheln probe`, Himmel nach Westen zu allen drei Tageszeiten ansehen,
einmal neu bauen, alle Prüfungen aus der Tabelle oben wiederholen, Bildrate am Netzteil messen.

## Offen, wichtigstes zuerst

1. **Bildrate am Netzteil nachmessen.** Die letzte Messung ergab 21 bis 28 FPS, aber auf Akku (Grafikkarte bei 975 von 3105 MHz, 21 W) und neben
   einem zweiten laufenden Spiel. Alte und neue Wandshader waren dabei gleich schnell. Ein Wert am Netz für den Endstand fehlt noch.
2. **Löcher in der Innenstadt: 166 → 208.** 166 war der Wert nach der Fassadenreparatur. 159 der 208 haben nur einen Treffer. Die 20 stärksten (ab 4 Treffern,
   vorher 15) sind auf Bildern angesehen: Dachkanten niedriger Schuppen und dunkle Tunnelportale, kein offenes Haus. Die übrigen sind **nicht** einzeln
   angesehen, und warum es mehr wurden, ist nicht geklärt. Zwei schmale Schlitze sind echt und alt: (422, -250) und (-307, 42).
3. **Handwagen auf Gehwegen.** 14 Wege führen durch einen `bollerwagen`, z. B. (-172, -51), (111, 124), (219, -299). Er hat keinen Eintrag in `HINDER`
   (`geo_in/deko_streuen.py`). Mit `kasten_kol(...)` an den beiden Stellen, die ihn setzen, wäre es erledigt. Braucht einen Neubau.
4. **Kleinteile ohne Kollision:** Kisten, Bänke, Büsche.
5. **Schönheitsfehler:** Naht im Himmel (senkrechte Kante in den Wolken nach Westen, `shader/himmel.gdshader`), Beule im Pflaster am östlichen Wall,
   ein Fass am Hang bei (440, -141) steht nicht ganz auf.
6. **Geschätzt, nicht belegt:** Belag und Geländer des Walls, Abstand der Linden, Form des Bismarckhäuschens. Fotos von 1900 bis 1930 haben wir nicht
   gefunden, das Stadtarchiv wäre der nächste Versuch. Abbruch des Walls zwischen Geismartor und Nikolaitor 1894 ist unbestätigt.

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
