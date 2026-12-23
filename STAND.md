# Stand

Das gemeinsame Gedächtnis des Projekts. Regeln zum Pflegen stehen in `CLAUDE.md`.

## Gerade in Arbeit

| Wer | Was | Branch |
|---|---|---|
| Joshua | Aussehen (Session B): Balkenverlauf, danach lebendigere Wände | `joshua/balken-verlauf` |

## Zuletzt passiert

- **23.12.2026, Joshua:** Fachwerkbalken sind nicht mehr stückweise dunkel-hell gestreift, Licht und helle Kanten liegen jetzt gleichmäßig auf dem ganzen Balken. Ursache waren falsch gedrehte Normalen bei gestreckten Bauteilen. (`karte/shader/balken.gdshader`, `schnitz.gdshader`)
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
