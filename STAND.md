# Stand

Das gemeinsame Gedächtnis des Projekts. Regeln zum Pflegen stehen in `CLAUDE.md`.

## Gerade in Arbeit

| Wer | Was | Branch |
|---|---|---|
| Joshua | Fassaden prüfen und reparieren (Session A) | `joshua/fassaden-pruefung` |

## Zuletzt passiert

- **23.12.2026, Joshua:** Neues Prüfskript für Fassaden: findet Löcher, Wände ohne Kollision, schwebende Teile und Schilder in Wänden, mit Kamerapunkt je Stelle. Erster Lauf: 3492 Löcher (viele am Stadtrand, noch Fehlalarme), 126 Lücken, 52 Schilder, 13 schwebend, 8 steckend. (`werkzeuge/fassaden.sh`, `tests/fassaden.gd`)
- **23.12.2026, Joshua:** Regeln um einen Abschnitt für Kartenänderungen ergänzt, automatische Prüfung ausprobiert. (`CLAUDE.md`)
- **23.12.2026, Joshua:** Gemeinsames Repo angelegt. Karte, Spiel und Figuren sind getrennte Ordner, die Karte ist geschützt.
- **23.12.2026, Joshua:** 60 Passanten laufen über die Gehwege, nachts weniger. Mit T wechselt die Tageszeit. (`spiel/passanten.gd`, `figuren/`)
- **23.12.2026, Joshua:** Ganze Innenstadt begehbar, Ego- und Verfolgeransicht mit V. (`karte/`, `spiel/spieler.gd`)

## Als Nächstes

- Spielziel festlegen: Was macht man in der Stadt?
- FPS mit F3 messen und hier eintragen, mit Grafikkarte dazu.
- **Fassaden, Session A** (Werkstatt, braucht Neubau): 1. `fassaden.sh` schärfen (Innenstadt zuerst, Türnischen keine Lücke).
  2. `karte/werkstatt/bauen.sh` unter Windows lauffähig machen (pip `bpy`, Pfade statt `/home/claude`), prüfen, dass ein Neubau ohne Änderung dieselbe Stadt ergibt.
  3. Reparieren, nach jedem Schritt `fassaden.sh`: Kollision für ganze Hauswände statt nur unter 2 m und bis 6 m (`geo_in/fas2.py` Z. 353),
  Rathaus-Laube auf der Rampe schließen (`gen/module.py`, Kollision), Schilder gegen Nachbarwände prüfen, dünne Wandscheiben am Stadtrand weglassen (z. B. bei -470, 262), Löcher schließen.
- **Aussehen, Session B** (nur `karte/shader`, `karte/material`, `materialien.gd`, kein Neubau): Farbverlauf in Balken, der an jedem Stück neu anfängt
  (vermutlich Vertexfarbe im Modell, im Shader nach Weltposition rechnen). Danach Wände lebendiger: Sockel, Regenstreifen, Textur je Haus versetzen, Putzvarianten.
- Nur Session A baut Kacheln neu, sonst Konflikte in den `.glb`-Dateien.

## Bekannte Fehler

- Passanten laufen durch Karren und Marktstände, wenn der Weg eng ist, und gehen durch den Spieler hindurch, wenn er von hinten kommt.
- Kleinteile wie Kisten und Bänke haben keine Kollision (Karte, nur Joshua).
