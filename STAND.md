# Stand

Das gemeinsame Gedächtnis des Projekts. Regeln zum Pflegen stehen in `CLAUDE.md`.

## Gerade in Arbeit

| Wer | Was | Branch |
|---|---|---|
| Joshua | Schritte der Mitspieler hören, mit C hinhocken, danach feste Deckung in der Karte | `joshua/schritte-hocken` |

## Zuletzt passiert

- **25.12.2026, Joshua:** Die alte Spielfigur und Joshuas Gesicht sind gelöscht, das Spiel benutzt nur noch die vier neuen Figuren. In älteren Ständen auf GitHub gibt es beides weiterhin.
  (`figuren/kopf`, `figuren/student.glb`, `figuren/werkstatt`)
- **25.12.2026, Joshua:** Vier neue Spielfiguren mit Mantel, Schiebermütze und Uhrkette, je Spielerfarbe eine eigene. Sie haben ein Skelett und echte Bewegungen: gehen, rennen, zielen, Fenstersprung,
  abrollen, aussteigen, umfallen. Wer sechs Sekunden steht, wirft sich die Waffe über die Schulter. (`spiel/koerper.gd`, `figuren/spieler`, `tests/figuren_bilder.gd`)
- **25.12.2026, Joshua:** Fenster zerbrechen beim Schießen, man kann aus den oberen Stockwerken hinausschießen und mit E hinausspringen, unten rollt man sich ab. Im Paintball hat jeder
  eine Kutsche in seiner Farbe und steigt dort beim Neustart aus. Neu in der Karte: `scheibe_brechen()`, `ausstieg()`. (`karte/skripte/scheiben.gd`, `spiel/fenster.gd`, `kutsche.gd`)
- **25.12.2026, Joshua:** Man bleibt nicht mehr stecken: Wagen, Karren und Pumpen haben oben eine feste Fläche, die Treppen und Mauern am Wall tragen richtig. Klemmt es doch einmal,
  F gedrückt halten, dann steht man wieder frei, meist zwei bis fünf Meter weiter. (`spiel/befreien.gd`, `karte/stadt`, `karte/werkstatt/geo_in`, `tests/stecken.gd`)
- **25.12.2026, Joshua:** Paintball im Mehrspieler: Man sieht und hört die Schüsse der anderen, ein Treffer reicht, dann Neustart mit kurzem Schutz. Wer zuerst zehn Treffer hat,
  gewinnt. Der Gastgeber startet die Runde mit Esc im Menü. (`spiel/paintball.gd`, `farbschleier.gd`, `netz.gd`, `mitspieler.gd`, `farbkugel.gd`, `karte/skripte/stadt.gd`)
- **25.12.2026, Joshua:** Mehrspieler im WLAN, erster Teil: Startmenü mit Name und Farbe, Runde eröffnen oder beitreten, zu viert durch die Stadt laufen. Türen und Tageszeit sind
  für alle gleich, Schüsse noch nicht. Esc öffnet das Menü, offene Türen bleiben offen. (`spiel/netz.gd`, `mitspieler.gd`, `menue.gd`, `koerper.gd`, `addons`, `karte/karte.gd`)
- **25.12.2026, Joshua:** Die gemalte Grafik ist im normalen Spiel: neue Bäume, Wiesen mit Blumen, Himmel, Pflaster, Efeu, jedes Haus mit eigenem Putz und Dach, passende Waren in den
  Schaufenstern, neues Gänseliesel, bewegtes Wasser, gemalte Tapeten. Gebäude unverändert. (`karte/shader`, `karte/material`, `karte/skripte`, `karte/stadt`)
- **25.12.2026, Joshua:** 13 große Gebäude sind begehbar: Aula, Auditorium, Altes Rathaus, Alte Mensa, Stadttheater, Reitstall, Paulinerkirche (Bibliothek), Synagoge und
  fünf Kirchen mit Empore und Orgel. Haustür mit E. (`karte/innen/gross`, `karte/skripte/grossbau.gd`, `karte/werkstatt/gross`)
- **25.12.2026, Joshua:** Die Waffe hat Ton, draußen mit Nachhall, und eine Trommel mit 50 Schuss. Mit R oder wenn sie leer ist wird die Trommel sichtbar gewechselt,
  rechts unten steht der Vorrat. (`spiel/waffe.gd`, `spiel/klang.gd`, `tests/schiessen_film.gd`)
- **24.12.2026, Joshua:** Beim Treffer spritzen Farbtropfen und feiner Nebel weg statt heller Putzkrümel, passend auf Holz und Glas. Die Waffe ist nachts und im Gegenlicht
  gut zu erkennen. (`spiel/kruemel.gd`, `spiel/waffe.gd`)
- **24.12.2026, Joshua:** Die Waffe ist jetzt ein richtiges Modell aus schwarzem, zerkratztem Stahl und dunklem Holz, mit echten Händen in der Ego-Ansicht. Farbkleckse sind
  flach mit Spritzern und dünnen Nasen, die Delle passt auch auf Balken und Glas. (`spiel/waffe.glb`, `spiel/klecks.gd`, `spiel/werkstatt`)
- **24.12.2026, Joshua:** Man kann schießen: links Schnellfeuer, rechts gehalten schaut man durchs Visier. An Wänden und Boden bleiben Farbkleckse mit kleiner Delle,
  höchstens 150. (`spiel/waffe.gd`, `farbkugel.gd`, `klecks.gd`, `kruemel.gd`, `tests/schiessen.gd`)
- **24.12.2026, Joshua:** Die Figur ist fast doppelt so schnell: W läuft, zweimal W rennt, Strg geht langsam, im Haus ist man gebremst. Schritte passen zum Tempo,
  sie lehnt sich beim Rennen vor und federt beim Landen ein. (`spiel/spieler.gd`, `tests/schritte.gd`)
- **24.12.2026, Joshua:** Plan für schnellere Bewegung und richtige Animationen, mit fertigen Bausteinen und dem Grund, warum die Figur heute rutscht. Mehrspieler erst
  einmal nur im selben WLAN. Im Spiel ändert sich noch nichts. (`spiel/BEWEGUNG.md`, `spiel/PAINTBALL.md`)
- **24.12.2026, Joshua:** Der Plan für das Spiel steht: Paintball in der Stadt, ein Treffer reicht, Passanten weichen aus, Scheiben gehen zu Bruch. Dazu eine Liste fertiger
  Bausteine für Godot. Im Spiel ändert sich noch nichts. (`spiel/PAINTBALL.md`)
- **24.12.2026, Joshua:** Die neue Grafik (Himmel, Pflanzen, Häuser, Straßen, Ranken, Läden, Gänseliesel, Wasser) liegt als Testversion bereit, das normale Spiel ist unverändert.
  Anspielen mit `spielen.cmd`. Sie ist einmal abgestürzt, die Ursache ist offen. (`karte/werkstatt/grafik_neu`)
- **24.12.2026, Joshua:** Haustüren reichen jetzt bis zur Schwelle. Bei rund 2.500 Türen lag vorher der Steinsockel oder ein Balken quer davor.
  Die Häuser sind sonst unverändert. (`karte/stadt`, `karte/werkstatt/geo_in/abstand.py`)
- **24.12.2026, Joshua:** Ladenschilder hängen jetzt lesbar vor dem Balken statt darin zu verschwinden, und in den Fenstern schaut keine Hauswand mehr durchs Glas.
  Eine Regel misst das bei jedem Kartenbau nach. Häuser und Türen sind unverändert. (`karte/stadt`, `karte/werkstatt/geo_in/abstand.py`, `abstaende.py`)
- **24.12.2026, Joshua:** Die Aufgabe für die Mac-Version ist aufgeschrieben, mit Anleitung für den Mitbewohner mit MacBook und sein Claude. Im Spiel ändert sich noch nichts. (`AUFGABE_MAC.md`)
- **24.12.2026, Joshua:** Fertige Arbeit kommt jetzt ohne Nachfrage nach `main`. Stört sie eine andere laufende Arbeit, wartet sie als Pull Request mit dem Label `wartet`
  und wird danach nachgeholt. Im Spiel ändert sich nichts. (`werkzeuge/uebernehmen.sh`, `CLAUDE.md`)
- **24.12.2026, Joshua:** Breitere Straßen haben jetzt echte Bürgersteige mit Bordsteinkante, die Fahrbahn liegt 11 cm tiefer. Markt und Wilhelmsplatz haben eine erhöhte Mitte,
  enge Gassen bleiben flach. Häuser und Türen sind unverändert. (`karte/stadt`, `karte/werkstatt/geo_in/bordstein.py`, `deko_streuen.py`)
- **24.12.2026, Joshua:** Die Spielfigur hat jetzt Joshuas Gesicht: Sie blinzelt, schaut umher und bewegt beim Stehen die Miene. Am besten zu sehen, wenn man stehen bleibt und die
  Kamera herumdreht. (`figuren/kopf`, `figuren/student.glb`, `spiel/spieler.gd`, `tests/spielfigur.gd`)
- **24.12.2026, Joshua:** 131 Häuser rund um den Marktplatz sind begehbar, vom Laden bis unters Dach, schlicht möbliert, mit wechselnden Tapeten. Haustür mit E.
  Durch klare Fenster sieht man von der Straße in die Zimmer, nachts brennt dort Licht. (`karte/innen`, `karte/stadt`, `karte/skripte/innen.gd`, `tests/innen.gd`)
- **23.12.2026, Joshua:** Erstes begehbares Haus: Kornmarkt Ecke Rote Straße, mit E durch die Haustür. Laden, Wohnungen, Treppen bis unters Dach, alles möbliert, Fenster zum Hinaus-
  und Hineinschauen. Drinnen gilt die Ego-Ansicht. (`karte/innen`, `karte/skripte/innen.gd`, `spiel/welt.gd`, `spiel/spieler.gd`)
- **23.12.2026, Joshua:** Rund 25 Löcher in Giebeln, Dächern und Kirchenwänden sind zu, z. B. an St. Marien. Um Handwagen laufen alle herum, statt hindurch. Der Himmel hat keine Naht mehr,
  der Pflasterbuckel am östlichen Wall ist weg, Fässer stehen am Hang auf dem Boden. (`karte/stadt`, `karte/werkstatt`, `karte/shader/himmel.gdshader`, `tests/fassaden.gd`)
- **23.12.2026, Joshua:** Der Wall ist jetzt ein richtiger Spazierweg mit Lindenallee, Bänken, Mauern, Brücken und Gärten. Am äußeren Fuß ist Schluss (Zäune, Hecken,
  Straßensperren), dahinter sieht man die weitere Stadt bis zu den Bergen. Plätze am Altstadtrand sind belebter. (`karte/`, `spiel/spieler.gd`, `spiel/passanten.gd`, `tests/grenze.gd`)
- **23.12.2026, Joshua:** Rennen geht jetzt mit zweimal schnell W, beim zweiten Mal gedrückt halten. Shift hat keine Funktion mehr. (`spiel/spieler.gd`, `tests/lauf.gd`)

## Als Nächstes

- **Mehrspieler, erster Test zu zweit:** Bisher nur mit zwei Spielen auf einem Rechner geprüft, noch nie mit zwei Rechnern im WLAN und nie mit dem Mac. Anleitung in `README.md`.
- **Paintball:** Startplätze bleiben nah an der Mitte (entschieden). Kutschen und zerbrechende Fenster sind fertig, als Nächstes eigene Köpfe. Die Kutschen haben noch kein Pferd. Regeln in `spiel/PAINTBALL.md`.
- **Neue Grafik:** auf schwächeren Rechnern und dem Mac messen. Auf der RTX 4070 Laptop kostet sie 1 bis 2 ms je Bild (höchstens 12 ms) und rund 270 MB mehr Bildspeicher.
- **Mac-Version:** auf dem MacBook testen, Bildrate anpassen, fertige App bauen. Alles Nötige steht in `AUFGABE_MAC.md`.
- **Begehbare Häuser:** 51 weitere Häuser im selben Umkreis gehen noch nicht sauber auf (Hang, Nachbarteile, zu niedrige Geschosse) und sind zu. Gründe in `karte/KARTE.md`,
  Abschnitt „Begehbare Häuser“.
- **Bewegung:** Das Tempo ist fertig, als Nächstes Skelett und echte Animationen, Plan in `spiel/BEWEGUNG.md`. Am besten vor Paintball, noch hat niemand angefangen.
- **Paintball:** Schritt 1 (Waffe mit Ton und Nachladen, Kugeln, Kleckse) ist fertig. Als Nächstes Schritt 2: Passanten weichen aus, wenn man schießt oder auf sie
  zurennt. Joshua hat das auf später verschoben, noch hat niemand angefangen. Plan in `spiel/PAINTBALL.md`, Schritt 2 und 3 gehen ohne Änderung an der Karte.
- FPS mit F3 messen und hier eintragen, mit Grafikkarte dazu. Bisher: Startplatz in 1080p ohne VSync 104 bis 106 FPS (RTX 4070 Laptop, Joshua).
  Mit Wall und Umland am Netzteil: Innenstadt 90 bis 127 FPS, Wall und Rand 109 bis 207. Auf Akku nur 21 bis 28, also immer am Netzteil messen.
- **Fassaden, Session A** (Werkstatt, braucht Neubau): 1. Erledigt: `bash werkzeuge/fassaden.sh` prüft die Stadt in 2 Minuten, Innenstadt zuerst. Gut zu wissen:
     - Wichtig sind `loch` (vor allem ab 4 Treffern), `luecke`, `schild`, `schwebt` und `steckt`. `dach` und `spalt` sind nur Stichproben, meist Dachkanten, die man kaum sieht.
     - Bild einer Stelle: den Wert `foto` aus der Liste an `foto.sh` geben. Bei „Man kommt ins Haus hinein“ und „Man läuft durch ein niedriges Dach“ steht unter `weg`, wie man hinkommt.
     - Einzelne Fehler können durchrutschen: Im Test fand die Prüfung 40 von 48 absichtlich entfernten Wandstücken und 43 von 48 Stellen ohne Kollision.
  2. Erledigt: `bash karte/werkstatt/bauen.sh` läuft unter Windows und ergibt dieselbe Stadt, der Neubau dauert 3 bis 4 Minuten, beim ersten Mal kommen die Pakete dazu (1,2 GB in `~/.cache/goettingen-1926`). Gut zu wissen:
     - Erst `bauen.sh kacheln probe`: zeigt, welche Kacheln sich ändern, ohne `karte/stadt` anzufassen. Ohne `probe` werden nur echte Änderungen übernommen, keine Rundung.
     - Der Neubau bleibt örtlich: Ein Haus umgestaltet ändert 4 Dateien, ein Haus abgerissen 5 (vorher rund 200). Damit das so bleibt, in `geo_in/deko_streuen.py`
       keine stadtweiten Zufallsfolgen, Zähler oder Obergrenzen einbauen, sondern `DK=rng(Schlüssel)` je Fassade, Platz oder Gehweg.
     - Unter Linux ist das neue `bauen.sh` noch nicht ausprobiert.
  3. Erledigt: Fassaden repariert. Innenstadt vorher und jetzt, mit demselben Test gemessen: Löcher 840 → 166 (ab 4 Treffern 220 → 15), Lücken 53 → 4, Schilder 86 → 27,
  schwebend 9 → 0, steckend 10 → 5. Außerhalb: Löcher 64 → 13, Lücken 41 → 0, Schilder 1 → 0. Neue Ausgangswerte nach dem Wall stehen in `karte/UEBERGABE.md`. Gut zu wissen:
     - Die 4 Lücken sind Fehlalarme: Man steht unter dem Portal von St. Johannis (-56, -8) und zwischen Strebepfeilern (462, -80), nicht im Haus.
     - Die 15 Löcher ab 4 Treffern sind fast nur Dachkanten eng stehender Schuppen, z. B. (88, -522). Die beiden Schlitze bei (422, -250) und an St. Marien (-307, 42) sind inzwischen zu.
     - Von den 27 Schildern hängen 19 frei, man sieht sie nur von keinem erreichbaren Platz aus. 8 sitzen dicht hinter einer anderen Wand, z. B. (170, -83).
     - Wände, die in den Daten fehlen, ergänzt `fehlende()` in `geo_in/fas2.py`. Neue Vorbauten in `geo_in/marken.py` brauchen eine eigene Kollision (`sockel()`), sonst läuft man hindurch.
     - Der Durchhang der Firste (`DHG`) ist entfernt: Er bog nur die Firstziegel und riss Walmdächer auf. Wer ihn zurückwill, muss ihn für alle Flächen eines Dachs gemeinsam rechnen.
- **Aussehen, Session B** (nur `karte/shader`, `karte/material`, `materialien.gd`, kein Neubau): Farbverlauf in Balken, der an jedem Stück neu anfängt
  (vermutlich Vertexfarbe im Modell, im Shader nach Weltposition rechnen). Danach Wände lebendiger: Sockel, Regenstreifen, Textur je Haus versetzen, Putzvarianten.
- Kacheln baut immer nur ein Branch zur Zeit neu, sonst gibt es Konflikte in den `.glb`-Dateien. Kommt es doch dazu: eine Seite nehmen und danach einmal `bash karte/werkstatt/bauen.sh` laufen lassen.

## Bekannte Fehler

- In schmalen Spalten kann man beim Springen selten noch klemmen, z. B. zwischen Kompost und Hauswand bei (-343, 220) oder oben auf den Mauern am Wall. F halten hilft. (Karte, nur Joshua)
- Die Alte Mensa hat außen noch gemalte Ladenfronten („Spielwaren“), innen ist sie Speisesaal und Festsaal. Vor der Tür von St. Marien schwebt ein einzelnes Fenster. (Karte, nur Joshua)
- Öffnet man eine getroffene Haustür, bleibt der Farbklecks nicht am Türblatt hängen. Auch Scheiben und Holz verlieren beim Treffer Putzkrümel.
- Die neue Grafik ist als Testversion am 24.12. einmal mit Grafiktreiber-Fehler abgestürzt, danach nie wieder, Ursache offen. Passiert es dir, bitte Ort und Zeit notieren:
  `karte/werkstatt/grafik_neu/README.md`. (Karte, nur Joshua)
- Passanten gehen durch den Spieler hindurch, wenn er von hinten kommt.
- An einigen Dachkanten sind noch schmale Schlitze zu sehen, z. B. bei (6, 354) und (90, 251). Liste in `karte/UEBERGABE.md`. (Karte, nur Joshua)
- Kleinteile wie Kisten und Bänke haben keine Kollision (Karte, nur Joshua).
