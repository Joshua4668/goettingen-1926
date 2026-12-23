# Stand

Das gemeinsame Gedächtnis des Projekts. Regeln zum Pflegen stehen in `CLAUDE.md`.

## Gerade in Arbeit

| Wer | Was | Branch |
|---|---|---|
| Joshua | Fassaden prüfen und reparieren (Session A) | `joshua/fassaden-pruefung` |

## Zuletzt passiert

- **23.12.2026, Joshua:** Neubau der Karte unter Linux ausprobiert: ergibt praktisch dieselbe Stadt. Für Windows ist noch nichts umgebaut, was dafür fehlt, steht unter „Fassaden, Session A“, Schritt 2. (`STAND.md`)
- **23.12.2026, Joshua:** Neues Prüfskript für Fassaden: findet Löcher, Wände ohne Kollision, schwebende Teile und Schilder in Wänden, mit Kamerapunkt je Stelle. Erster Lauf: 3492 Löcher (viele am Stadtrand, noch Fehlalarme), 126 Lücken, 52 Schilder, 13 schwebend, 8 steckend. (`werkzeuge/fassaden.sh`, `tests/fassaden.gd`)
- **23.12.2026, Joshua:** Regeln um einen Abschnitt für Kartenänderungen ergänzt, automatische Prüfung ausprobiert. (`CLAUDE.md`)
- **23.12.2026, Joshua:** Gemeinsames Repo angelegt. Karte, Spiel und Figuren sind getrennte Ordner, die Karte ist geschützt.
- **23.12.2026, Joshua:** 60 Passanten laufen über die Gehwege, nachts weniger. Mit T wechselt die Tageszeit. (`spiel/passanten.gd`, `figuren/`)
- **23.12.2026, Joshua:** Ganze Innenstadt begehbar, Ego- und Verfolgeransicht mit V. (`karte/`, `spiel/spieler.gd`)

## Als Nächstes

- Spielziel festlegen: Was macht man in der Stadt?
- FPS mit F3 messen und hier eintragen, mit Grafikkarte dazu.
- **Fassaden, Session A** (Werkstatt, braucht Neubau): 1. `fassaden.sh` schärfen (Innenstadt zuerst, Türnischen keine Lücke).
  2. `karte/werkstatt/bauen.sh` unter Windows lauffähig machen, dort einen Neubau ohne Änderung machen und mit `karte/stadt` vergleichen. Noch nichts umgebaut, Befunde:
     - Unter Linux ergibt der Neubau praktisch dieselbe Stadt: `stadt.json`, `wege.json`, `markt.glb` gleich, 160 Kacheldateien und `module.glb` minimal anders.
       Bauteile weichen nur durch Rundung ab, in 45 Kacheln sind einige Dreiecke anders geteilt und sortiert (Anzahl und Fläche gleich), `rundfenster_holz` hat 2 Eckpunkte weniger.
       Also nicht Byte für Byte vergleichen, sondern Bauteile, Dreieckszahl und Fläche, und solche Unterschiede nicht committen.
     - `imagecodecs` fehlt in der pip-Zeile, ohne das Paket bricht der Kachelbau beim Lesen der Gelände-TIFs ab, auch unter Linux.
     - `/home/claude` steht in `bauen.sh`, `gen/geo.py`, `gen/module.py`, `gen/schilder.py`, `geo_in/bauen.py`, `geo_in/fas2.py`. Die Skripte laufen in `gen` und `geo_in`,
       relative Pfade reichen also (`../gen/`, `../recherche/`, `../fonts/`), für Blender mit `os.path.abspath`. `du -sh` in `geo_in/bauen.py` durch Python ersetzen.
     - `bpy` 5.3.1 läuft nur mit Python 3.13 (64 Bit), `python3` ist unter Windows oft nur der Store-Platzhalter: gezielt suchen (`py -3.13`), eigenes venv anlegen, in `.gitignore`.
     - `PYTHONUTF8=1` setzen, sonst liest Python unter Windows Umlaute in Skripten und JSON falsch.
     - Versionen festschreiben, so lief es, Windows-Pakete gibt es für alle: bpy 5.3.1, numpy 2.5.5, scipy 1.18.1, shapely 2.2.0, opencv-python-headless 5.1.0.95,
       mapbox-earcut 2.1.0, tifffile 2026.12.12, imagecodecs 2026.11.11, pillow 13.0.0, pyproj 3.8.0.
  3. Reparieren, nach jedem Schritt `fassaden.sh`: Kollision für ganze Hauswände statt nur unter 2 m und bis 6 m (`geo_in/fas2.py` Z. 353),
  Rathaus-Laube auf der Rampe schließen (`gen/module.py`, Kollision), Schilder gegen Nachbarwände prüfen, dünne Wandscheiben am Stadtrand weglassen (z. B. bei -470, 262), Löcher schließen.
- **Aussehen, Session B** (nur `karte/shader`, `karte/material`, `materialien.gd`, kein Neubau): Farbverlauf in Balken, der an jedem Stück neu anfängt
  (vermutlich Vertexfarbe im Modell, im Shader nach Weltposition rechnen). Danach Wände lebendiger: Sockel, Regenstreifen, Textur je Haus versetzen, Putzvarianten.
- Nur Session A baut Kacheln neu, sonst Konflikte in den `.glb`-Dateien.

## Bekannte Fehler

- Passanten laufen durch Karren und Marktstände, wenn der Weg eng ist, und gehen durch den Spieler hindurch, wenn er von hinten kommt.
- Kleinteile wie Kisten und Bänke haben keine Kollision (Karte, nur Joshua).
