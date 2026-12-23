# Stand

Das gemeinsame Gedächtnis des Projekts. Regeln zum Pflegen stehen in `CLAUDE.md`.

## Gerade in Arbeit

| Wer | Was | Branch |
|---|---|---|
| Joshua | Aussehen (Session B): lebendigere Wände | `joshua/waende-lebendig` |

## Zuletzt passiert

- **23.12.2026, Joshua:** Hauswände wirken gealterter: dunklerer Sockel und Spritzwasser unten, Regenstreifen und Altersflecken, Putzstruktur und Textur je Haus verschieden. Ohne Neubau, nur im Shader. (`karte/shader/wand.gdshader`, `karte/skripte/materialien.gd`)
- **23.12.2026, Joshua:** Regeln um einen Abschnitt für Kartenänderungen ergänzt, automatische Prüfung ausprobiert. (`CLAUDE.md`)
- **23.12.2026, Joshua:** Gemeinsames Repo angelegt. Karte, Spiel und Figuren sind getrennte Ordner, die Karte ist geschützt.
- **23.12.2026, Joshua:** 60 Passanten laufen über die Gehwege, nachts weniger. Mit T wechselt die Tageszeit. (`spiel/passanten.gd`, `figuren/`)
- **23.12.2026, Joshua:** Ganze Innenstadt begehbar, Ego- und Verfolgeransicht mit V. (`karte/`, `spiel/spieler.gd`)

## Als Nächstes

- Spielziel festlegen: Was macht man in der Stadt?
- FPS mit F3 messen und hier eintragen, mit Grafikkarte dazu.

## Bekannte Fehler

- Passanten laufen durch Karren und Marktstände, wenn der Weg eng ist, und gehen durch den Spieler hindurch, wenn er von hinten kommt.
- Kleinteile wie Kisten und Bänke haben keine Kollision (Karte, nur Joshua).
