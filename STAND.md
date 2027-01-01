# Stand

Das gemeinsame Gedächtnis des Projekts. Regeln zum Pflegen stehen in `CLAUDE.md`.

## Gerade in Arbeit

| Wer | Was | Branch |
|---|---|---|
| Joshua | Doppelte Wände in begehbaren Häusern, Fenster vor Nachbarwänden | `joshua/karte-doppelwaende` |

## Zuletzt passiert

- **02.01.2027, Joshua:** Springt man aus einem Fenster, landet man nicht mehr in einem Hof, aus dem kein Weg hinausführt: 42 solche Höfe sind mit Hinterhäusern zugebaut, zwei Nischen am Theater und am Auditorium haben geschlossene Fenster.
  Fenster, die dort hinausgingen, sind zugemauert, die Karte oben rechts stimmt wieder. (`karte/stadt`, `karte/innen`, `spiel/bilder/plan.webp`, `werkzeuge/hoefe.sh`)
- **01.01.2027, Joshua:** Gänsejagd: Wer rausfliegt, behält die Gans nicht mehr, sie bleibt liegen, bis jemand sie holt. Außerhalb des Viertels zählt das Schild herunter, bis man zurück an den Start muss.
  Alle brauchen den neuen Stand. (`spiel/gaensejagd.gd`, `paintball.gd`, `tests/gaensejagd.gd`)
- **01.01.2027, Joshua:** Bei Mister X kann man nicht mehr aus dem Kreis fliehen: Draußen läuft ein Countdown von 8 Sekunden, dann steht man wieder am letzten Ort im Kreis, und die Jäger erfahren, wo Mister X ist.
  Das gilt auch für die Jäger, kurz hinein und wieder hinaus hilft nicht. Alle brauchen den neuen Stand. (`spiel/misterx.gd`, `netz.gd`, `tests/misterx.gd`)
- **01.01.2027, aemuna:** Auf dem Mac läuft das Spiel flüssiger, beim Laufen durch die Stadt 30 statt 23 FPS (MacBook Air M2). Dort zielt man auch mit Q und ändert den Kameraabstand mit zwei Fingern auf dem Trackpad.
  Auf allen Rechnern braucht es rund 100 MB weniger Bildspeicher, aussehen soll es wie vorher. (`project.godot`, `spiel/sichtblenden.gd`, `passanten.gd`, `waffe.gd`, `figuren/spieler`, `export_presets.cfg`)
- **29.12.2026, Joshua:** Vor jeder Kutsche steht jetzt ein Pferd mit Geschirr und Zügeln. Es atmet, nickt und schlägt mit dem Schweif, Passanten und Spieler laufen darum herum.
  (`spiel/pferd.*`, `spiel/kutsche.*`, `spiel/werkstatt/pferd.py`)
- **29.12.2026, Joshua:** Der Rest der Stadt ist neu gebaut und gemalt: Denkmäler aus Bronze, Steinfiguren, Litfaßsäule mit Plakaten, Marktstände, Schirme, Markisen, Lauben, Wäsche, Gräber und alle Möbel in den Stuben.
  Alles steht, wo es stand, nur drei Aushänge vor Haustüren sind weg. (`karte/stadt/hausrat.glb`, `standbilder.glb`, `karte/werkstatt/gen`)
- **28.12.2026, Joshua:** Auch die Katzen sind neu: rote und graue mit Streifen und grünen Augen. Sie schauen sich um, der Schwanz zuckt, und sie sitzen jetzt vor statt in den Kisten.
  (`karte/stadt/tiere.glb`, `karte/shader/tiere.gdshader`, `karte/skripte/stadt.gd`)
- **28.12.2026, Joshua:** Hühner und Tauben sind neu, mit gemalten Federn, und sie leben: Sie laufen ein paar Schritte, picken und schauen sich um, jedes Tier für sich.
  (`karte/stadt/tiere.glb`, `karte/shader/tiere.gdshader`, `karte/werkstatt/gen/tiere.py`)
- **28.12.2026, Joshua:** Der Kleinkram der Stadt ist neu gebaut und gemalt: verbeulte Eimer und Milchkannen, geflochtene Körbe mit Äpfeln und Broten, Fahrräder, Koffer, Truhen, Bücher, Kreidetafeln, Säcke, Pumpen,
  Stühle, Hühnerställe und mehr, 31 Sorten. Alles steht am selben Platz und ist gleich groß. (`karte/stadt/kleinkram.glb`, `karte/werkstatt/gen/kleinkram.py`)
- **28.12.2026, Joshua:** Zunftzeichen, Ladentafeln und Fahnen sind neu gebaut und gemalt: goldene Brezel, Stiefel, Schlüssel, Uhr und mehr an geschmiedeten Armen, sieben Tafelmotive, Fahnen aus Stoff in Farben von 1926.
  Sie schaukeln im Wind und stecken nicht mehr in Markisen oder ineinander, einige hängen deshalb höher. (`karte/stadt/zunft.glb`, `karte/werkstatt/gen/zunft.py`, `karte/stadt/kacheln`)
- **28.12.2026, Joshua:** Alle Wagen und Karren der Stadt sind neu gebaut und gemalt: Leiterwagen mit Heu, rote Pritschenwagen, Bollerwagen, Bäckerkarren mit Broten, Bücherkarren und der Sackkarren am Markt.
  Sie stehen, wo sie standen, und sind gleich groß. In den Laternen der Kutsche brennen echte Kerzen. (`karte/stadt/wagen.glb`, `karte/werkstatt/gen/wagen.py`, `spiel/kutsche.*`)
- **28.12.2026, Joshua:** In allen Laternen steht jetzt eine echte Kerze mit flackernder Flamme hinter Glas. In Fenstern von Rathaus, Erkern und Giebeln sind Blumen und Gardinen nicht mehr verzogen,
  die Synagoge hat Bleiglas, und in Rundbögen über Fenstern und Portalen ist wieder Glas. Für das Spiel ändert sich nichts. (`karte/stadt`, `karte/shader`, `spiel/laterne.glb`)
- **28.12.2026, Joshua:** Die Kutsche am Startplatz ist neu gebaut und gemalt: dicke krumme Räder, geschwungener Kasten in Spielerfarbe, Lederdach, Laternen mit Flamme, gepolsterte Bank.
  Ein- und Aussteigen geht wie vorher. (`spiel/kutsche.*`, `spiel/bilder/kutsche_*`, `spiel/werkstatt/kutsche.py`)
- **28.12.2026, Joshua:** Neue Spielart Mister X, am besten ab drei: Einer flieht mit 20 Sekunden Vorsprung, die anderen jagen ihn vier Minuten lang. Alle 20 Sekunden und bei jedem Schuss zeigt die Karte,
  wo er ist, drei Treffer fangen ihn. Jeder ist einmal dran. Alle brauchen den neuen Stand. (`spiel/misterx.gd`, `spielfeld.gd`, `tests/misterx.gd`)
- **28.12.2026, Joshua:** In der Stadt laufen neue gemalte Leute: viele Bauern, Marktfrauen, Studenten mit Mütze, Professoren mit Bart und Aktentasche, Damen, Handwerker und Kinder, 80 statt 60.
  Sie haben ein Skelett, tragen Körbe, Bücher oder Mistgabel, und Kleider- und Haarfarben wechseln. (`figuren/leute_*`, `figuren/werkstatt/gemalt`, `spiel/passanten.gd`, `tests/passanten_bilder.gd`)
- **28.12.2026, Joshua:** Alle Laternen der Stadt sind neu: geschmiedete Pfosten mit Messing und gemalter Flamme, dazu Wand- und Bogenlampen im selben Stil. Ab der Dämmerung glühen sie warm.
  Sie stehen, wo sie standen, für das Spiel ändert sich nichts. (`karte/stadt`, `karte/werkstatt/gen/laternen.py`)
- **28.12.2026, Joshua:** Wer die Gans hat, klemmt sie sich unter den linken Arm und hält sie mit der Hand fest, der rechte Arm schwingt beim Laufen mit.
  Vorher hielt man sie steif vor dem Bauch. (`spiel/koerper.gd`, `gans.gd`)
- **28.12.2026, Joshua:** Neue Spielart Gänsejagd für zwei bis vier: Wer die Gans zusammen 60 Sekunden trägt, gewinnt, der Gastgeber wählt sie im Menü. Jede Runde spielt in einem anderen Viertel,
  an offenen Häusern hängen Laternen. Alle brauchen den neuen Stand. (`spiel/gaensejagd.gd`, `spielart.gd`, `gans.gd`, `spielfeld.gd`, `tests/gaensejagd.gd`)
- **28.12.2026, Joshua:** Die Karte nennt dem Spiel jetzt alle Haustüren begehbarer Häuser in einem Umkreis, gebraucht für Laternen an offenen Häusern. Im Spiel sieht man davon noch nichts.
  (`karte.haustueren()` in `karte/karte.gd`, `karte/KARTE.md`)
- **28.12.2026, Joshua:** Oben rechts gibt es einen runden, gemalten Stadtplan im schmiedeeisernen Rahmen, der sich mitdreht, darunter hängt das Straßenschild. Offene Häuser sind ziegelrot, große Gebäude dunkelrot, Gegner zeigt er nicht.
  Die Leben stehen unten links auf einer Leiste statt auf der Taschenuhr und laden sich erst nach 30 Sekunden ohne Treffer auf. (`spiel/minimap.gd`, `lebensleiste.gd`, `spiel/werkstatt/plan.py`, `tests/minimap.gd`)
- **28.12.2026, Joshua:** Im Paintball hat jeder drei Leben. Eine Leiste unten links zeigt sie, wer flüchtet, erholt sich langsam. Shift halten heißt
  jetzt geduckt schleichen (statt Strg und C), und nach dem Zielen rennt man gleich weiter. Alle brauchen den neuen Stand. (`spiel/paintball.gd`, `spieler.gd`, `tests/leben.gd`)
- **26.12.2026, aemuna:** Die Altstadt ist gründlich überarbeitet: Marktplatz und Häuser näher am Vorbild von 1926, eigene Schaufenster und Markisen, Steinpflaster statt Asphalt, wärmeres Licht am Abend,
  verschieden hohe Häuser. Dächer und Balken schweben nicht mehr, Gehwege sind frei, und es läuft etwas flüssiger. (`karte/stadt`, `karte/shader`, `karte/werkstatt/geo_in`, `karte/KARTE.md`)
- **26.12.2026, Joshua:** Das Spiel schreibt mit, wo man ist und was die Grafikkarte macht. Stürzt es ab, liegt danach ein Bericht im Ordner `absturz`, man merkt beim Spielen nichts davon.
  Dafür über `Spiel starten` starten. (`spiel/protokoll.gd`, `werkzeuge/waechter.ps1`, `werkzeuge/spiel_starten.ps1`, Anleitung in `spiel/SPIEL.md`)
- **26.12.2026, Joshua:** Das Spiel startet per Doppelklick im Projektordner: `Spiel starten.bat` (Windows) oder `Spiel starten.command` (Mac, dort noch nicht ausprobiert).
  Das holt vorher den neuesten Stand, eigene Änderungen bleiben unberührt. (`Spiel starten.*`, `werkzeuge/spiel_starten.ps1`, `README.md`)
- **25.12.2026, Joshua:** Aula, Auditorium, Altes Rathaus, Alte Mensa, Stadttheater und Reitstall haben echte Fenster: Man sieht von draußen hinein und von drinnen die Leute vorbeigehen,
  Scheiben zerbrechen, und mit E springt man hinaus. Kirchen und Synagoge bleiben bunt verglast. (`karte/skripte/grossbau.gd`, `scheiben.gd`, `karte/werkstatt/geo_in/grossfenster.py`, `tests/grossfenster.gd`)

## Als Nächstes

- **Mehrspieler:** Am 29.12. lief auf dem Mac eine Runde zu dritt 19 Minuten lang, dann blieb dort das Bild stehen (siehe „Bildspeicher“). Anleitung in `README.md`.
- **Bildspeicher läuft voll (Karte, für Joshua):** `karte/skripte/grossbau.gd` lädt große Gebäude mit `load_threaded_request()` vor, holt sie aber mit `load()` statt `load_threaded_get()`. Godot behält sie deshalb bis zum Spielende.
  Gemessen: nach einem Besuch aller 13 Gebäude 2.281 statt 1.130 MB Texturen, nach dem Abholen 1.438. Auf einem Mac mit 8 GB ist das vermutlich der Grund für Hänger nach langem Spielen.
- **Paintball:** Startplätze bleiben nah an der Mitte (entschieden). Kutschen und zerbrechende Fenster sind fertig, als Nächstes eigene Köpfe. Regeln in `spiel/PAINTBALL.md`.
- **Neue Grafik:** auf schwächeren Windows-Rechnern messen. Auf der RTX 4070 Laptop kostet sie 1 bis 2 ms je Bild (höchstens 12 ms) und rund 270 MB mehr Bildspeicher.
- **Mac-Version:** läuft aus Godot und als App (`AUFGABE_MAC.md`, Werte in `spiel/SPIEL.md`). Für deutlich mehr als 30 FPS müssten Schatten und indirektes Licht der Karte sparsamer werden, das entscheidet Joshua.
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
- Öffnet man eine getroffene Haustür, bleibt der Farbklecks nicht am Türblatt hängen. Auch Scheiben und Holz verlieren beim Treffer Putzkrümel.
- Die Grafikkarte ist zweimal mitten im Spiel hängen geblieben, beide Male gleich: 24.12. um 17:16 Uhr (Testversion, nach 5 Minuten) und 26.12. um 12:39 Uhr (nach 47 Minuten),
  RTX 4070 Laptop, Treiber 610.91, Ursache offen. Seit dem 26.12. entsteht dabei ein Bericht, siehe `spiel/SPIEL.md`, Abschnitt „Absturzprotokoll“.
- An vier Stellen streift der Weg der Passanten eine Hausecke oder einen Stand: (101, 127), (-103, -422), (269, -88), (59, -10). (Karte, nur Joshua)
- Passanten gehen durch den Spieler hindurch, wenn er von hinten kommt.
- An einigen Dachkanten sind noch schmale Schlitze zu sehen, z. B. bei (6, 354) und (90, 251). Liste in `karte/UEBERGABE.md`. (Karte, nur Joshua)
- Kleinteile wie Säcke, Körbe und Büsche haben keine Kollision (Karte, nur Joshua).
