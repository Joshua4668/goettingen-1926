# Verlauf

Ältere Einträge aus `STAND.md`, neueste oben.

- **26.12.2026, Joshua:** Das Spiel startet per Doppelklick im Projektordner: `Spiel starten.bat` (Windows) oder `Spiel starten.command` (Mac, dort noch nicht ausprobiert).
  Das holt vorher den neuesten Stand, eigene Änderungen bleiben unberührt. (`Spiel starten.*`, `werkzeuge/spiel_starten.ps1`, `README.md`)
- **25.12.2026, Joshua:** Aula, Auditorium, Altes Rathaus, Alte Mensa, Stadttheater und Reitstall haben echte Fenster: Man sieht von draußen hinein und von drinnen die Leute vorbeigehen,
  Scheiben zerbrechen, und mit E springt man hinaus. Kirchen und Synagoge bleiben bunt verglast. (`karte/skripte/grossbau.gd`, `scheiben.gd`, `karte/werkstatt/geo_in/grossfenster.py`, `tests/grossfenster.gd`)
- **25.12.2026, Joshua:** Fässer, Kisten, Holzstapel, Regentonnen, Bänke, Bücherkarren, Auslagen, Kübel und Obst sind jetzt gemalt wie der Rest der Stadt, Obst ist rund und oben zu.
  In St. Albani ragen kein Komposthaufen und kein Strauch mehr aus dem Boden. (`karte/material/kram.webp`, `karte/stadt`, `karte/werkstatt/gen`, `tests/stecken.gd`)
- **25.12.2026, Joshua:** Die großen Gebäude sind aufgeräumt: keine alten Wände mehr in den Räumen, nichts blinkt, keine Lücken an den Türschwellen, und man sieht nirgends mehr durch einen
  fehlenden Raum in den Himmel. Am Alten Rathaus sind die unteren Steine nicht mehr lang gezogen. (`karte/innen/gross`, `karte/stadt`, `karte/skripte/stadt.gd`, `karte/werkstatt/gross`)
- **25.12.2026, Joshua:** Fässer, Kisten, Holzstapel, Regentonnen, Kübel, Auslagetische und Bänke sind fest: Man kann sich dahinter hinhocken, Farbkugeln bleiben darin stecken,
  und man kann hinaufspringen. In engen Gassen bleiben sie durchlässig. (`karte/stadt`, `karte/werkstatt/geo_in/deckung.py`, `tests/stecken.gd`)
- **25.12.2026, Joshua:** Man hört die Schritte der Mitspieler: rennend 45 m weit, laufend 25 m, langsam 8 m, geduckt 3 m, hinter Wänden dumpf und leiser. Mit C hockt man sich hin (0,88 m), zum Zielen
  und Schießen kommt die Figur auf ein Knie hoch, nachgeladen wird unten. Alle brauchen den neuen Stand. (`spiel/koerper.gd`, `klang.gd`, `spieler.gd`, `mitspieler.gd`, `tests/hocken.gd`)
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
