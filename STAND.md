# Stand

Das gemeinsame Gedächtnis des Projekts. Regeln zum Pflegen stehen in `CLAUDE.md`.

## Gerade in Arbeit

| Wer | Was | Branch |
|---|---|---|
| Joshua | Fassaden prüfen und reparieren (Session A) | `joshua/fassaden-pruefung` |

## Zuletzt passiert

- **23.12.2026, Joshua:** Die Karte lässt sich jetzt auch unter Windows neu bauen und wird dabei dieselbe Stadt. Im Spiel ändert sich dadurch nichts. (`karte/werkstatt/bauen.sh`, `vergleichen.py`)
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
  2. Erledigt: `bash karte/werkstatt/bauen.sh` läuft unter Windows und ergibt dieselbe Stadt, der Neubau dauert 3 bis 4 Minuten, beim ersten Mal kommen die Pakete dazu (1,2 GB in `~/.cache/goettingen-1926`). Gut zu wissen:
     - Erst `bauen.sh kacheln probe`: zeigt, welche Kacheln sich ändern, ohne `karte/stadt` anzufassen. Ohne `probe` werden nur echte Änderungen übernommen, keine Rundung.
     - `module.glb` gilt unter Windows immer als geändert: Bei `rundfenster_holz` und `saeule_kor_stein` sitzt die Textur an einigen Stellen etwas anders (UV bis 0,08), Form und Lage sind gleich.
       Beim ersten echten Umbau einfach mit committen, danach ist auf diesem PC Ruhe.
     - Das Straßenleben hängt an einer einzigen Zufallsfolge (`DK` in `geo_in/deko_streuen.py`): Ändert Schritt 3 etwas an den Häusern, können Bänke, Kisten und Laub
       in der ganzen Stadt woanders stehen (im Versuch reichten vier Häuserzeilen für 217 geänderte Dateien). Vorher auf eine Zufallsfolge je Kachel umstellen, dann bleiben Änderungen örtlich.
     - Unter Linux ist das neue `bauen.sh` noch nicht ausprobiert.
  3. Reparieren, nach jedem Schritt `fassaden.sh`: Kollision für ganze Hauswände statt nur unter 2 m und bis 6 m (`geo_in/fas2.py` Z. 353),
  Rathaus-Laube auf der Rampe schließen (`gen/module.py`, Kollision), Schilder gegen Nachbarwände prüfen, dünne Wandscheiben am Stadtrand weglassen (z. B. bei -470, 262), Löcher schließen.
- **Aussehen, Session B** (nur `karte/shader`, `karte/material`, `materialien.gd`, kein Neubau): Farbverlauf in Balken, der an jedem Stück neu anfängt
  (vermutlich Vertexfarbe im Modell, im Shader nach Weltposition rechnen). Danach Wände lebendiger: Sockel, Regenstreifen, Textur je Haus versetzen, Putzvarianten.
- Nur Session A baut Kacheln neu, sonst Konflikte in den `.glb`-Dateien.

## Bekannte Fehler

- Passanten laufen durch Karren und Marktstände, wenn der Weg eng ist, und gehen durch den Spieler hindurch, wenn er von hinten kommt.
- Kleinteile wie Kisten und Bänke haben keine Kollision (Karte, nur Joshua).
