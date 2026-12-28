# Stand

Das gemeinsame Gedächtnis des Projekts. Regeln zum Pflegen stehen in `CLAUDE.md`.

## Gerade in Arbeit

| Wer | Was | Branch |
|---|---|---|
| Joshua | Zunftzeichen, Aushängeschilder und Fahnen neu gebaut und gemalt | `joshua/karte-schilder` |

## Zuletzt passiert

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
- Öffnet man eine getroffene Haustür, bleibt der Farbklecks nicht am Türblatt hängen. Auch Scheiben und Holz verlieren beim Treffer Putzkrümel.
- Die Grafikkarte ist zweimal mitten im Spiel hängen geblieben, beide Male gleich: 24.12. um 17:16 Uhr (Testversion, nach 5 Minuten) und 26.12. um 12:39 Uhr (nach 47 Minuten),
  RTX 4070 Laptop, Treiber 610.91, Ursache offen. Seit dem 26.12. entsteht dabei ein Bericht, siehe `spiel/SPIEL.md`, Abschnitt „Absturzprotokoll“.
- An vier Stellen streift der Weg der Passanten eine Hausecke oder einen Stand: (101, 127), (-103, -422), (269, -88), (59, -10). (Karte, nur Joshua)
- Passanten gehen durch den Spieler hindurch, wenn er von hinten kommt.
- An einigen Dachkanten sind noch schmale Schlitze zu sehen, z. B. bei (6, 354) und (90, 251). Liste in `karte/UEBERGABE.md`. (Karte, nur Joshua)
- Kleinteile wie Säcke, Körbe und Büsche haben keine Kollision (Karte, nur Joshua).
