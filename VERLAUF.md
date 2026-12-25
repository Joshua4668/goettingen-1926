# Verlauf

Ältere Einträge aus `STAND.md`, neueste oben.

- **23.12.2026, Joshua:** Hauswände wirken gealterter: dunklerer Sockel und Spritzwasser unten, Regenstreifen und Altersflecken, Putzstruktur und Textur je Haus verschieden. Ohne Neubau, nur im Shader. (`karte/shader/wand.gdshader`, `karte/skripte/materialien.gd`)
- **23.12.2026, Joshua:** Häuser sind jetzt dicht: fehlende Giebel, Wände und Dachunterseiten ergänzt, Wände stehen am Hang im Boden. Man läuft nicht mehr durch St. Michael,
  Schuppen oder die Rathaus-Laube, auf niedrige Schuppendächer kann man springen. Verdeckte Schilder sind weg. (`karte/stadt`, `karte/werkstatt`, `tests/fassaden.gd`)
- **23.12.2026, Joshua:** Fachwerkbalken sind nicht mehr stückweise dunkel-hell gestreift, Licht und helle Kanten liegen jetzt gleichmäßig auf dem ganzen Balken. Ursache waren falsch gedrehte Normalen bei gestreckten Bauteilen. (`karte/shader/balken.gdshader`, `schnitz.gdshader`)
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
