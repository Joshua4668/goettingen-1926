# Stand

Das gemeinsame Gedächtnis des Projekts. Regeln zum Pflegen stehen in `CLAUDE.md`.

## Gerade in Arbeit

| Wer | Was | Branch |
|---|---|---|
| Joshua | Fassaden prüfen und reparieren (Session A) | `joshua/fassaden-pruefung` |
| Joshua | Stadtwall, Altstadtrand, Vorstadt und Horizont | `joshua/karte-aussenbezirke` |

## Zuletzt passiert

- **23.12.2026, Joshua:** Fassadenprüfung schaut jetzt mit den Augen des Spielers: nur von Orten, die man zu Fuß erreicht. Neu gefunden: 23 Stellen, an denen man in ein Haus
  hineinlaufen kann, z. B. St. Johannis. Im Spiel ändert sich noch nichts. (`werkzeuge/fassaden.sh`, `tests/fassaden.gd`)
- **23.12.2026, Joshua:** Straßenleben neu verteilt: Karren, Bänke, Schilder, Tiere und stehende Leute sind in der ganzen Stadt woanders, Katzen gibt es jetzt auch im Osten.
  Die Häuser sind gleich geblieben. Künftig ändert ein Umbau an einem Haus nur noch dessen Umgebung. (`karte/stadt`, `karte/werkstatt/geo_in/deko_streuen.py`)
- **23.12.2026, Joshua:** Die Karte lässt sich jetzt auch unter Windows neu bauen und wird dabei dieselbe Stadt. Im Spiel ändert sich dadurch nichts. (`karte/werkstatt/bauen.sh`, `vergleichen.py`)
- **23.12.2026, Joshua:** Neubau der Karte unter Linux ausprobiert: ergibt praktisch dieselbe Stadt. Für Windows ist noch nichts umgebaut, was dafür fehlt, steht unter „Fassaden, Session A“, Schritt 2. (`STAND.md`)
- **23.12.2026, Joshua:** Neues Prüfskript für Fassaden: findet Löcher, Wände ohne Kollision, schwebende Teile und Schilder in Wänden, mit Kamerapunkt je Stelle. Erster Lauf: 3492 Löcher (noch viele Fehlalarme), 126 Lücken, 52 Schilder, 13 schwebend, 8 steckend. (`werkzeuge/fassaden.sh`, `tests/fassaden.gd`)
- **23.12.2026, Joshua:** Regeln um einen Abschnitt für Kartenänderungen ergänzt, automatische Prüfung ausprobiert. (`CLAUDE.md`)
- **23.12.2026, Joshua:** Gemeinsames Repo angelegt. Karte, Spiel und Figuren sind getrennte Ordner, die Karte ist geschützt.
- **23.12.2026, Joshua:** 60 Passanten laufen über die Gehwege, nachts weniger. Mit T wechselt die Tageszeit. (`spiel/passanten.gd`, `figuren/`)
- **23.12.2026, Joshua:** Ganze Innenstadt begehbar, Ego- und Verfolgeransicht mit V. (`karte/`, `spiel/spieler.gd`)

## Als Nächstes

- Spielziel festlegen: Was macht man in der Stadt?
- FPS mit F3 messen und hier eintragen, mit Grafikkarte dazu.
- **Fassaden, Session A** (Werkstatt, braucht Neubau): 1. Erledigt: `bash werkzeuge/fassaden.sh` prüft die Stadt in 2 Minuten, Innenstadt zuerst. Gut zu wissen:
     - Wichtig sind `loch` (vor allem ab 4 Treffern), `luecke`, `schild`, `schwebt` und `steckt`. `dach` und `spalt` sind nur Stichproben, meist offene Dachüberstände und Hausecken.
     - Bild einer Stelle: den Wert `foto` aus der Liste an `foto.sh` geben. Bei „Man kommt ins Haus hinein“ (23 Stellen) und „Man läuft durch ein niedriges Dach“ (19 Stellen, meist Schuppen am Hang) steht unter `weg`, wie man hinkommt.
     - Einzelne Fehler können durchrutschen: Im Test fand die Prüfung 40 von 48 absichtlich entfernten Wandstücken und 43 von 48 Stellen ohne Kollision.
  2. Erledigt: `bash karte/werkstatt/bauen.sh` läuft unter Windows und ergibt dieselbe Stadt, der Neubau dauert 3 bis 4 Minuten, beim ersten Mal kommen die Pakete dazu (1,2 GB in `~/.cache/goettingen-1926`). Gut zu wissen:
     - Erst `bauen.sh kacheln probe`: zeigt, welche Kacheln sich ändern, ohne `karte/stadt` anzufassen. Ohne `probe` werden nur echte Änderungen übernommen, keine Rundung.
     - Der Neubau bleibt örtlich: Ein Haus umgestaltet ändert 4 Dateien, ein Haus abgerissen 5 (vorher rund 200). Damit das so bleibt, in `geo_in/deko_streuen.py`
       keine stadtweiten Zufallsfolgen, Zähler oder Obergrenzen einbauen, sondern `DK=rng(Schlüssel)` je Fassade, Platz oder Gehweg.
     - Unter Linux ist das neue `bauen.sh` noch nicht ausprobiert.
  3. Reparieren, nach jedem Schritt `fassaden.sh`. Ausgangswerte Innenstadt: 860 Löcher (217 davon ab 4 Treffern), 73 Lücken, 86 Schilder, 9 schwebend, 10 steckend, außerhalb 70, 43, 1, 0, 0.
  Zuerst die gemeinsamen Ursachen: Hausecken schließen nicht (man sieht den Himmel durch), Dachüberstände haben keine Unterseite. Dann Kollision für ganze Hauswände statt nur unter 2 m und bis 6 m (`geo_in/fas2.py` Z. 353),
  Rathaus-Laube auf der Rampe schließen (`gen/module.py`, Kollision), Schilder gegen Nachbarwände prüfen, Löcher schließen. Die Wandscheibe bei -470, 262 steht außerhalb des Spielfelds und stört nicht.
- **Aussehen, Session B** (nur `karte/shader`, `karte/material`, `materialien.gd`, kein Neubau): Farbverlauf in Balken, der an jedem Stück neu anfängt
  (vermutlich Vertexfarbe im Modell, im Shader nach Weltposition rechnen). Danach Wände lebendiger: Sockel, Regenstreifen, Textur je Haus versetzen, Putzvarianten.
- Nur Session A baut Kacheln neu, sonst Konflikte in den `.glb`-Dateien.

## Bekannte Fehler

- Passanten laufen durch Karren und Marktstände, wenn der Weg eng ist, und gehen durch den Spieler hindurch, wenn er von hinten kommt.
- Kleinteile wie Kisten und Bänke haben keine Kollision (Karte, nur Joshua).
