# Karte

Dieser Ordner gehört Joshua. Alle anderen benutzen die Karte nur über `karte.gd`.

## Funktionen für das Spiel

| Aufruf | Ergebnis |
|---|---|
| `karte.folgen(figur)` | Um diese Figur wird die Stadt nachgeladen |
| `karte.laden(punkt, umkreis)` | Umgebung sofort laden, vor einem Sprung dorthin |
| `karte.boden(x, z)` | Bodenhöhe, nur wo geladen ist |
| `karte.strasse(punkt)` | Straßenname oder leer |
| `karte.orte()` | Namen der 53 bekannten Orte |
| `karte.platz_vor("Aula")` | Punkt auf der Straße davor |
| `karte.fassade("Aula")` | Punkt an der Hauswand |
| `karte.drinnen(punkt)` | Steht der Punkt in einem begehbaren Haus? |
| `karte.tuer(punkt)` | Haustür in Reichweite: `"auf"`, `"zu"` oder leer |
| `karte.tuer_bewegen(punkt)` | Öffnet oder schließt diese Haustür |
| `karte.tuer_setzen(ort, offen)`, `karte.offene_tueren()` | Bestimmte Haustür stellen, auch wenn ihr Haus nicht geladen ist. Offene Türen bleiben offen, auch wenn man weggeht |
| `karte.haustueren(punkt, umkreis)` | Alle Haustüren der begehbaren kleinen Häuser im Umkreis, mit Ort und Richtung nach draußen |
| Signal `karte.tuer_bewegt(ort, offen)` | nach `tuer_bewegen`, für den Mehrspieler |
| `karte.scheibe_brechen(nr, ort, richtung)`, `karte.scheibe_heilen(nr)`, `karte.kaputte_scheiben()` | Fensterscheiben begehbarer Häuser, jede mit fester Nummer. Ohne Ort fallen keine Splitter |
| `karte.ausstieg(punkt, blick)` | Fenster, aus dem man hier springen kann, sonst leer |
| `karte.zeit_setzen(0..2)` | Vormittag, Abendsonne, Nacht |
| `karte.zeit_name()`, `karte.ist_nacht()` | aktuelle Tageszeit |
| Signal `karte.zeit_gewechselt(name, nacht)` | bei jedem Wechsel |
| `Karte.START`, `Karte.BRUNNEN` | feste Punkte |

## Dateien

- `stadt/kacheln`: 229 Kacheln zu 80 m. `.glb` enthält Wände, Dächer, Boden und Kollision, `.bin` die Lage der Bauteile.
- `stadt/daecher.bin`: feste Dachflächen der ganzen Stadt, `stadt/leitern.json`: Leitern aus abgeschlossenen Höfen, siehe „Feste Dächer“
- `stadt/module.glb`: Bauteile, `stadt/markt.glb`: Rathaus, Brunnen, Marktstände
- `stadt/stadt.json`: Kachelliste, Straßen, Grenze. `stadt/wege.json`: Gehwege. `stadt/orte.json`: bekannte Orte
- `innen/`: begehbare Häuser, je Haus eine `.glb` (Räume, Treppen, Kollision) und eine `.bin` (Lage der Möbel), dazu `haeuser.json`. `module.glb`: Möbel, Türen, Fensterrahmen
- `innen/gross/`: die 13 großen Gebäude von innen: je Haus eine `.glb`, eine `.json` (Räume, Türen, Umriss, Laufweg, Kameras) und je Raumgruppe zwei Lichtbilder
  (`_tag`, `_nacht`). Gemeinsam: `stoffe.json` und `bilder/`, `orte.json` (Lage der Haustüren)
- `umland/`: die Stadt hinter der Grenze, nur zum Ansehen und ohne Kollision. `nah.glb` ist die einfache Fassung jeder Kachel und zu sehen,
  solange die echte nicht geladen ist, `fern.glb` reicht bis zum Horizont. Dazu Bäume in `baum.glb` und `baeume.json`
- `stadt/pflanzen.glb`: Bäume, Sträucher und Blumen, ersetzen beim Start die einfachen Formen aus `module.glb`. `stadt/ranken.*`, `strasse.*`, `wiese.bin`, `wasser.json`:
  Standorte von Ranken, Laub und Gras, Wasserlauf. `stadt/brunnen.*`: Gänseliesel mit Laube und Wasserstrahlen
- `stadt/wagen.glb`: die gemalten Wagen und Karren, gebaut von `werkstatt/gen/wagen.py` (Blender, Aufruf steht oben im Skript, nicht in `bauen.sh`). Sie ersetzen beim Start die einfachen Formen gleichen
  Namens aus `module.glb`, Umrisse und Ladehöhen müssen gleich bleiben. `heu` legt `stadt.gd` auf Leiterwagen ohne Umzugsgut, der Sackkarren am Markt steht in `karte.gd`. Bilder: `material/wagen.webp`
- `stadt/zunft.glb`: die gemalten Zunftzeichen mit Arm, Aushängeschilder (`ausleger`) und Fahnen, gebaut von `werkstatt/gen/zunft.py`, mit demselben Baukasten `gen/wagner.py` wie die Wagen. Auch sie ersetzen die
  einfachen Formen. `shader/zunft.gdshader` lässt sie schaukeln und wehen und sucht für die Tafeln nach dem Standort eins von sieben Motiven aus. Bilder: `material/zunft.webp`
- `stadt/kleinkram.glb`: 31 Sorten gemalter Kleinkram (Eimer, Körbe, Fahrräder, Koffer, Säcke, Stühle, Pumpen ...), gebaut von `werkstatt/gen/kleinkram.py`, ebenfalls mit `gen/wagner.py`. Er ersetzt die einfachen
  Formen, Blumen und Wasser bleiben. Höhen von Schemel, Stuhl und Truhe nicht ändern, darauf stehen andere Dinge. Neue Sorten brauchen auch eine Form in `gen/deko.py`. Bilder: `material/kleinkram.webp`
- `stadt/tiere.glb`: je ein Huhn, eine Katze und eine Taube, aus gekauften 3D-Modellen vereinfacht von `werkstatt/gen/tiere.py`. `stadt.gd` stellt an jedem Platz von `huehner`, `tauben`, `katze_rot` und `katze_grau` einzelne Tiere auf (`TIERE`), jedes mit
  eigener Zeit. `shader/tiere.gdshader` lässt sie trippeln, picken und sich umschauen, Katzen drehen den Kopf und bewegen den Schwanz. Das ist nur Bild, Kollision haben sie keine. Farben: `material/tiere.webp`
- `stadt/hausrat.glb`: Stände, Schirme, Litfaßsäule, Markisen, Aushang, Schranke, Lauben, Kompost, Wäsche, Gräber und Möbel, 38 Sorten, gebaut von `werkstatt/gen/hausrat.py`. `stadt/standbilder.glb`: Denkmäler, Steinfiguren, Obelisk, Palmette und
  Königswappen, aus gekauften 3D-Modellen vereinfacht von `werkstatt/gen/standbilder.py`. Bilder für beide: `material/hausrat.webp` aus `gen/hausrat_bilder.py`. Obst auf den Ständen, Licht in Lampen und Blumen bleiben von den alten Formen (`BLEIBT` in
  `stadt.gd`). Markisen haben Breite 1 und werden gestreckt, Streifen, Bögen und Arme rechnet `shader/markise.gdshader` aus der echten Breite. Was auf dem Markt fest in `markt.glb` steckte (Stände, Säule, Rad, Schild, Tauben), stellt
  `markt_einrichten()` nach der Liste `MARKT` auf.
- `skripte/wiese.gd`, `strassenkram.gd`, `ranken.gd`, `brunnen.gd`: setzen das um die Figur herum in die Stadt
- `skripte/stadt.gd`: Nachladen, Sichtweiten in `WEITE`. `skripte/umland.gd`: Umland. `karte.gd`: Licht und Himmel in `ZEITEN`
- `werkstatt/`: Python-Skripte und Daten, aus denen die Stadt entsteht. Neu bauen: `bash karte/werkstatt/bauen.sh`,
  nur ansehen, was sich ändern würde: `bash karte/werkstatt/bauen.sh alles probe`. Ein anderer Rechner rechnet die letzten Stellen anders, dann stehen Möbel woanders, obwohl niemand etwas geändert hat: erst einen unveränderten Stand bauen und mit `BASIS=<dessen gen-Ordner>` davor vergleichen. Braucht Python 3.13, den Rest holt das Skript selbst.
  Nur einen Ausschnitt bauen (zum Testen, landet nicht in `stadt`): `AUSSCHNITT=x0,y0,x1,y1` vor `python bauen.py` in `geo_in`, y zählt nach Norden

## Begehbare Häuser

129 Häuser im Umkreis von 200 m um das Gänseliesel. Die Liste steht in `werkstatt/geo_in/begehbar.json`, danach die Kacheln neu bauen. Hat ein
Gebäude mehrere Teile, hängt die Nummer des Teils am Namen. Weitere 51 Häuser mit einfachem Grundriss gehen nicht sauber auf und bleiben zu: Teil des
Nachbarhauses ragt hinein (21), zu steil am Hang (19), Geschoss zu niedrig (5) oder zu hoch (2), kein Platz für Flur und Treppe (2), Haustür nicht frei (2).

- **Werkstatt:** `innen.py` sucht je Haus einen Grundriss: entweder Flur mit Treppe hinter der Haustür oder vorn Laden und Stuben über die ganze Breite,
  dahinter Treppe und Zimmer. Danach schneidet es Haustüren und Fenster in Wand und Kollision, stellt Möbel auf und rechnet einen Laufweg durch alle Räume aus.
  Passt etwas nicht, versucht es bis zu drei andere Grundrisse. Hilft das nicht, bleibt das Haus zu und im Protokoll steht „UNGEEIGNET“ mit dem Grund.
  Fenster, hinter denen eine Innenwand liegt, bleiben gemalt.
- **Möbel:** wenige und schlichte, viel freier Boden (`gen/innenmod.py`): Bett (zwei nebeneinander sind ein Doppelbett), Schrank, Kommode, Tisch, Stuhl, Sofa, Herd,
  Wanduhr, drei Bilder, Lampe und Vorhang. Tapete, Stoff- und Holzfarbe und die Anordnung wechseln je Haus.
- **Spiel:** `skripte/innen.gd` lädt ein Haus ab 30 m Abstand unsichtbar, einen Raum je Bild. Gezeichnet wird nur, was man sehen kann: von der Straße Räume, in die
  man durch ein Fenster schaut, das näher als 18 m ist, im Haus das eigene Stockwerk und die Treppe. Genau dort beginnt die gemalte Scheibe klar zu werden
  (`KLAR` in `innen.gd` und `gemalt_ab` in `shader/scheibe.gdshader` müssen gleich sein), deshalb springt nichts ins Bild. Schaufenster gehen genauso.
  Gauben und Schornsteine schneidet das Spiel erst unter dem Dach ab, wenn man das Haus betritt. Zimmerlampen leuchten nur auf Render-Ebene 2, sonst schienen
  sie durch die Wand auf die Straße. Möbel werfen keine Schatten.
- **Prüfung:** `tests/innen.gd` geht in jedem Haus durch jede Haustür, alle Räume und alle Treppen, läuft auch bei `pruefen.sh lauf` mit (dort in sechs Teilen
  nebeneinander). Ein einzelnes Haus: `Godot --headless --fixed-fps 60 --path . res://tests/innen.tscn -- DENILD5500003DjQn10`.
  Neue Ausgangswerte von `werkzeuge/fassaden.sh` in der Innenstadt: Löcher 176, Lücken 4, Schilder 26, schwebend 7, steckend 5. An zehn
  nachgesehenen neuen Meldungen fehlt keine Wand: Die Prüfung stört sich an Rahmen und Blicken durch die klaren Fenster begehbarer Häuser.
- **Leistung:** die Innenräume kosten auf der Straße 0 bis 3 FPS (RTX 4070 Laptop, 1080p, ohne VSync). Tag und Nacht: Markt 107 und 99, Weender Straße 98 und 93,
  Rote Straße 91 und 85, Nikolaistraße 89. Drinnen: Laden 104, Stube 97, unterm Dach 103. Vergleichen: `tests/rundgang.gd` mit `fps`, `"innen": false` blendet die Räume aus.

## Innenhöfe und Hinterhäuser

Bis Januar 2027 gab es 44 Innenhöfe, in die man nur durch einen Sprung aus dem Fenster kam und aus denen kein Weg herausführte. Dort stehen jetzt 100 Hinterhäuser, alle geschlossen.

- **Werkstatt:** `geo_in/hoefe.json` nennt die Umrisse. `geo_in/hoefe.py` setzt Häuser mit eigenem Dach hinein (Teile heißen `HOF…`), Höhe und Dachform richten sich nach den Nachbarn. Türen, Fenster und Schmuck der Nachbarwände,
  die dahinter verschwänden, entfallen. Fenster begehbarer Häuser vor einem Hinterhaus werden zugemauert, innen läuft die Wand durch. Höhere Fenster bleiben, wenn man darüber hinwegschaut, und sind gemalt, wenn ein Sprung auf dem Dach enden würde.
- **Zu schmal für ein Haus:** Einträge mit `"zu": true` bekommen kein Hinterhaus, dort bleiben nur die Fenster gemalt: am Theater der Streifen vor der unsichtbaren Stadtgrenze (421, -405) und eine Nische am Auditorium (35, -589).
- **Suche:** `bash werkzeuge/hoefe.sh` springt aus jedem zerbrechlichen Fenster und sucht von dort zu Fuß eine Straße, läuft auch bei `pruefen.sh lauf` mit und dauert gut eine Minute. Sie meldet getrennt, wenn ein Fenster in ein geschlossenes Nachbarhaus führt.
  Neue Höfe eintragen: `hoefe.sh liste.json`, dann `karte/werkstatt/hoefe_umrisse.py liste.json`, dann die Kacheln neu bauen.

## Doppelte Wände

Bis Januar 2027 ragten Wände, Balken, Traufen und Gauben der Nachbarn in manche Zimmer, und einige klare Fenster saßen direkt vor einer fremden Wand.

- **Werkstatt:** `geo_in/freiraum.py` läuft am Ende von `bauen.py`, vor dem Verzug. Es kennt den Luftraum jedes begehbaren Hauses, Geschoss für Geschoss, im Dachboden bis unter die Dachhaut. Was von der Stadt hineinragt, schneidet es an der
  Zimmerwand ab: Wandflächen, Kollision, Balken, Steine, Rinnen und Firste. Außen bleibt alles stehen. Außen sichtbares Fachwerk bleibt, unter windschiefen Dächern hört der Schnitt am tiefsten Eckpunkt auf. Geschlossene gemalte Fenster und Türen, die auf einer klaren Scheibe lagen, entfallen.
- **Fenster vor einer Nachbarwand:** Steht auf weniger als einem Meter eine fremde Wand oder ein fremdes Dach davor, bekommt das Fenster innen geschlossene Holzläden und geht nicht kaputt (`_verdeckt()` in `freiraum.py`, `innenlaeden()` in `innen.py`).
- **Loch im Dachboden:** Wo das Dach des Nachbarn eine Ecke des eigenen ersetzt, schließt `dach_schliessen()` in `innen.py` die Schalung von innen.
- **Fenster, aus denen man in einem leeren Haus landen würde:** `innen/kein_sprung.json`. Die Scheibe zerbricht wie jede andere, nur hindurchspringen kann man nicht (`skripte/scheiben.gd`). Seit die Dächer fest sind, landet man auf ihnen, deshalb stehen dort nur noch 51 Fenster in 17 Häusern.
  Nach jedem Neubau der Kacheln: `bash werkzeuge/kein_sprung.sh` schreibt die Liste neu.
- **Gauben, Zwerchhäuser, Schornsteine:** `skripte/innen.gd` schneidet sie beim Betreten unter dem Dach ab, auch die der Nachbarn. Die Ebene dafür rechnet `dachschnitt()` in `innen.py` nach dem Verzug aus, 3 cm über der Schalung.
- **Suche:** `bash werkzeuge/waende.sh` schaut in jedem Raum rundum und meldet sichtbare Stadtteile vor der Zimmerwand, unsichtbare Kollision, flackernde Flächen und Fenster vor einer Wand. Sie läuft bei `pruefen.sh lauf` mit und dauert knapp eine Minute.
- **Nach jedem Neubau:** `bash werkzeuge/aussen.sh alt neu` vergleicht zwei Ordner mit Kacheln und meldet Flächen, die außen fehlen und vorher von weitem zu sehen waren. Dauert ein bis zwei Minuten. Kleine Meldungen an Dachkanten sind meist harmlos, auf Bildern nachsehen.

## Große Gebäude

13 Stück: Aula am Wilhelmsplatz, Auditorium, Altes Rathaus, Alte Mensa, Stadttheater, Reitstall, St. Johannis, St. Jacobi, St. Albani, St. Marien, St. Michael,
Paulinerkirche (Bibliothek) und Synagoge. Jedes betritt man durch die Haustür (E), Treppen und Emporen sind begehbar.

- **Vorbild:** Nur die Aula ist nach Beschreibungen und Fotos gebaut. Quellen und alles Geschätzte stehen in `werkstatt/gross/notiz_aula.md`. Die anderen Räume sind frei
  erfunden, passend zu Umriss, Fenstern und Baustil (`notiz_auditorium.md`, `notiz_kirchen.md`, `notiz_saele.md`).
- **Werkstatt:** `werkstatt/gross/bau_<name>.py` baut ein Haus in Blender ohne Fenster und rechnet das Licht für Tag und Nacht in Bilder. Aufruf:
  `bash karte/werkstatt/gross/bauen.sh <name> bild|schnell|fertig`, alles Weitere in `werkstatt/gross/ANLEITUNG.md`. Die gemalten Stoffe sind gekaufte Bilder (`AUSGABEN.md`).
- **Stadt:** `geo_in/gross.json` nennt Haus und Tür. `geo_in/grosstuer.py` schneidet beim Kartenbau die Haustür frei und nimmt alte Zwischenwände aus der Kollision, so weit der
  Umriss des Hauses reicht. Nach einem neuen Umriss also die Kacheln neu bauen. Alles Sichtbare von außen (Wände, Dach, Fensterrahmen) liegt in einer eigenen Kachel `h_<name>`.
  `stadt.gd` blendet sie aus, solange man in dem Haus ist, sonst stünden bei offener Haustür alte Wände der Stadt im Raum. Nichts davon wegschneiden, das reißt außen Löcher.
  Scheiben und Türen kleiner Häuser können dadurch in `haeuser.json` auf eine Kachel `h_<name>` zeigen, `innen_umnummern()` rechnet das um.
- **Spiel:** `skripte/grossbau.gd` lädt ein Haus erst in der Nähe und zeichnet nur die Raumgruppen, die man vom eigenen Platz aus sehen kann. Das Licht steckt in den Bildern,
  es leuchten keine echten Lampen. Tag, Abend und Nacht werden daraus gemischt.
- **Prüfung:** `tests/gross.gd` geht in jedes Haus durch die Haustür, über alle Treppen und wieder hinaus, auch bei `pruefen.sh lauf`. Bilder aus jedem Raum:
  `bash werkzeuge/grossbilder.sh <ordner> [name]`, mit `ART=aussen` davor die Haustüren und die Dächer von draußen.
  `ART=reste` sucht Wände der Stadt, die in Räume ragen, `ART=flackern` Flächen, die aufeinander liegen und blinken. An echten Fenstern zählen beide auch, was draußen zu sehen ist (Stadt, bewegtes Laub): Bilder ansehen.
- **Echte Fenster:** Aula, Auditorium, Altes Rathaus, Alte Mensa, Stadttheater und Reitstall haben klare, zerbrechliche Fenster wie die kleinen Häuser: Man sieht hinein und hinaus und kann
  hinausspringen. Kirchen, Paulinerkirche und Synagoge behalten ihre bunten Fenster. `werkstatt/geo_in/grossfenster.py` nimmt beim Kartenbau jede Scheibe (`scheibe`) des fertigen
  Innenraums, sucht das gemalte Fenster davor, tauscht es gegen Rahmen und Scheibe, schneidet die Wand auf und verkleidet den Spalt dazwischen. An der Mensa passten außen und innen
  nicht zusammen, dort setzt es neue Fenster. Am Rathaus ist die Wand in `gen/stadt.py` schon offen. Ergebnis: `innen/gross/fenster.json`. Rahmen und Scheiben liegen in der
  gewöhnlichen Kachel, nicht in `h_<name>`, sonst verschwänden sie von innen. Die 14 oberen Saalfenster der Aula und die drei Oberlichter am Auditorium gibt es außen nicht, sie bleiben hell.
- **Im Spiel:** `scheiben.gd` zählt die großen Gebäude nach den kleinen Häusern durch. `grossbau.gd` nimmt die hellen Scheiben des Innenraums heraus und zeichnet Räume, in die man durch ein
  Fenster schaut, das näher als 18 m ist. Von innen wird dadurch die Stadt mitgezeichnet: 6 bis 9 ms je Bild statt 2, draußen unverändert 8 bis 12 (1920 mal 1080). Am Auditorium und am Theater liegen viele Fenster direkt am Kartenrand: hinausschauen ja, hinausspringen nein. Prüfung: `tests/grossfenster.tscn`.

## Fassaden der Altstadt

Regeln in `werkstatt/geo_in/fas2.py`, sie gelten bei jedem Bau:

- **Wände zuerst zusammenfügen:** Der Laserscan teilt ebene Giebelwände oft am First. `zusammen()` verbindet die Hälften (rund 4.500 in der ganzen Stadt), sonst ist
  jede zu schmal für eine Straßenfront und bekommt eigene Eckpfeiler und kaum Fenster.
- **Straßenfront** ist eine Wand bis 11 m neben der Straßenachse, an Plätzen und breiten Straßen bis 18 m, wenn sie frei auf die Straße schaut (`blick()`).
- **Lange Wände teilen:** ab 15,5 m in Abschnitte mit eigenem Stil (`abschnitte()`). Wohnzeilen mit gemeinsamer Nummer bekommen je Teil einen Stil (`stilschluessel()` in `bauen.py`).
- **Zu hohe Häuser** stauchen, flache Deckel werden Walmdächer, dünne Splitter und heutige Garagen fallen weg (alles in `bauen.py`). `hoehen.py` senkt danach
  jedes nicht belegte Haus auf eine eigene Traufhöhe: Hauptstraßen rund 10,5 bis 12,5 m, Nebenstraßen 8 bis 11 m. Belegte, öffentliche und begehbare behalten ihre. Die Nummern der Teile bleiben dabei gleich,
  daran hängen die begehbaren Häuser.
- **Belegte Häuser** am Markt stehen in `bekannt2.py` (`markt(...)`), Quellen in `recherche/markt_1926.md`. Die Alte Mensa hat eine eigene Front in `gross.py`: Fensterachsen nach den
  Sälen dahinter, Aussehen erfunden.
- **Licht am Abend:** `LAMPEN` in `skripte/stadt.gd` nennt je Lampenart Höhe, Kraft und Reichweite. Die Bogenlampe und der Kandelaber stehen am Markt, Schaufenster werfen einen warmen
  Schein auf den Gehweg. Es leuchten höchstens die 22 nächsten (`LICHTER`), am Rand blenden sie weich ein und aus.
- **Gauben** haben eine leichte Fernstufe (`gaube_fern`, Umschaltung ab 70 m in `WEITE`).
- **Flache Anbauten** und Treppentürme von heute bekommen ein Zwerchgiebel-, Schlepp-, Pult- oder Satteldach (`anbau.py`), begehbare und öffentliche Häuser nicht.
- **Verputzte Giebel** haben Fenster in jedem Dachgeschoss und einen Ortgang (`giebelfenster()` in `gross.py`). Balken, die neben der eigenen Wand lägen, setzt `Fas.balken()` nicht.
- **Kerben** am Fuß einer Wand schließt `kerben_zu()`, dünne Scan-Splitter fallen nur weg, wenn dahinter eigene Wand steht (`wand_dahinter()` in `bauen.py`).
- **Gehwege bleiben frei:** Stände, Kisten, Laternen und Zäune halten Abstand zum nächsten Gehweg (`weg_ab()` in `deko_streuen.py`). Bäume an der Fahrbahn stehen in einer Baumscheibe.
- **Ladennamen** wiederholen sich frühestens nach 170 m (`laden_neu()`). Hat eine Ladenachse keinen Platz für ein Schaufenster, hängt dort ein Emailleschild.
- **Schaufenster** haben hinter der Ware eine gemalte Rückwand und eine Messingstange, darüber ist der Laden dunkel (`shader/auslage.gdshaderinc`). Markisen (`markise`)
  hängen in Geschäftsstraßen an 72 % der Schaufenster, sonst an 38 %, nie dort, wo etwas im Weg ist.
- **Gemalte Fenster:** `fenster.gdshader` misst jede Scheibe selbst (`meter()`), damit Gardinen und Blumen nie verzogen sind. Mehrere Scheiben in einem Bauteil tragen eine Nummer
  in u (`scheibe()` in `gen/geo.py`) oder teilen sich ein Bild (Rathaus, Erker). Die Synagoge hat Bleiglas, runde Giebelfenster und Türoberlichter bleiben leer.
- **Nachts** brennt in gut einem Drittel der gemalten Fenster Licht (`stube.gdshaderinc`). Laternen brennen erst ab der Dämmerung (`laternen_an()`).
- **Laternen** sind kantig geschmiedet mit Messing, innen steht eine echte Kerze mit flackernder Flamme hinter dünnem Glas (`laterne.gdshader`, `laternenscheibe.gdshader`,
  Bild `material/laternenglas.png`), alle aus einem Baukasten: `gen/laternen.py` (Straße, Markt, Mauer, Wand, Bogenlampe).
  Die Türlaternen der Gänsejagd (`spiel/werkstatt/laterne.py`) benutzen ihn auch. Die Wandlampe steht auf ihrem Arm, die Türlaterne hängt, so verwechselt man sie nicht.
- **Nur Bauteile geändert?** Dann genügt `bauen.sh module`. Ein ganzer Bau auf einem anderen Rechner verschiebt über 300 Kacheln und Zimmer um Haaresbreite, das gehört nicht in dieselbe Änderung.
- **Türrahmen innen** sind starr, die Wände krumm gezogen. Die Öffnung ist deshalb 3,5 cm höher und 2 cm breiter als der Rahmen, sonst schaut Tapete unter dem Sturz heraus.

## Abstand von Fenstern, Schildern und Haustüren

`werkstatt/geo_in/abstand.py` läuft bei jedem Bau ganz am Ende, wenn Wände und Balken schon krumm gezogen sind. Es misst an der fertigen Wand nach, statt
sich auf feste Abstände zu verlassen. Damit klebt nichts ineinander, auch wenn sich Balken oder Hausformen später ändern.

- **Fenster und Türen** werden an die Wand gelegt, die wirklich hinter ihnen steht, und dafür leicht gekippt. Der Rahmen sitzt 2 mm (`LUFT`) vor der Wand und reicht
  10 cm in sie hinein (`IW` in `gen/module.py`). So schaut keine Wand durchs Glas und hinter dem Rahmen bleibt keine Lücke. Läden und Blumenkästen gehen mit.
- **Schilder** werden mit `schild_vormerken()` nur angemeldet. `schilder_haengen()` misst dann, was hinter und vor der Stelle steht (Balken, Balkenköpfe, Gesims,
  Glas, Markise, Nachbarwand), und sucht den besten Platz in der Nähe. Passt es nicht, wird das Schild kleiner. Es hängt 6 mm (Tafel) oder 10 mm (Brett) vor
  der höchsten Stelle dahinter, das Brett reicht bis an Balken oder Wand zurück.
- **Haustüren:** Sockel und untere Balken werden über die ganze Hausbreite gebaut. `tueren_freilegen()` schneidet sie am Türrahmen ab (halbe Breite in `TUER`),
  unter der Schwelle bleibt der Sockel. Neue Türarten dort eintragen. Begehbare Häuser haben eigene Türen, dort macht das `um_tueren()` in `innen.py`.
- **Neue Schilder** immer so anmelden, mit einer Art aus `ARTEN`. Dort steht je Art, wie weit es rücken und wie klein es werden darf. Wo gar kein Platz ist, bleibt das Schild weg.
- **Kein Fehler:** Rund 1.460 Fenster stecken ganz oder zum Teil hinter der Wand eines anderen Hauses, weil sich die Grundrisse in den Daten überschneiden.
- **Prüfung:** `python karte/werkstatt/abstaende.py` (17 Sekunden) misst jedes Fenster, jedes Schild und jede Haustür. Vorher und jetzt: Wand vor der Scheibe 20.209 → 177,
  Luft hinter dem Rahmen 26.327 → 24, verdeckte Schilder 1.280 → 1,
  verdeckte Haustüren 2.575 → 82. Der Rest sind fast nur Ecken, in die ein anderes Haus oder ein Eckpfosten hineinragt.
  `werkzeuge/fassaden.sh` in der Innenstadt: Löcher 184, Lücken 4, Schilder 18, schwebend 7, steckend 7. An den nachgesehenen neuen Löchern fehlt keine Wand,
  und die drei neuen „steckenden“ Markisen liegen nur dicht unter einem Ladenschild. Bildrate unverändert (höchstens 1 FPS Unterschied).

## Bürgersteige

`werkstatt/geo_in/bordstein.py` läuft vor dem Boden und legt fest, wo Fahrbahn, Gehweg und erhöhte Platzmitte sind.

- **Fahrbahn tiefer statt Gehweg höher:** Gehwege, Häuser, Türen und alles an den Wänden bleiben auf ihrer Höhe. Nur die Fahrbahn liegt 11 cm (`TIEF`) tiefer.
  Das Bodennetz wird genau an der Kante geschnitten, an der Kante liegen einzelne Steine von 0,7 bis 1,2 m (Bauteil `stein`), davor eine dunkle Gosse.
- **Wo:** in der Altstadt überall, wo die Häuser mehr als 7,4 m (`ENG`) auseinander stehen. Engere Gassen bleiben flach, an ihrer Einmündung läuft die Kante sanft aus.
  Der Gehweg reicht 1,75 m (`GEH`) vor die Hauswand. Am Wall und in der Vorstadt gibt es keine Bordsteine.
- **Plätze:** Bleiben ringsum 6,4 m (`RING`) Fahrbahn frei, bekommt ein Platz von selbst eine erhöhte Mitte, zurzeit nur der Wilhelmsplatz. Der Markt ist in
  `bord_plaetze()` von Hand eingetragen, dort stehen Rathaus, Gänseliesel und Stände darauf. Um breite Freitreppen führt der Gehweg herum (`bord_treppen()`).
  Lücken zwischen Häusern bis 14 m überbrückt die Kante gerade.
- **Höhen:** `hz_strasse(x, y)` ist die Bodenhöhe samt tiefer Fahrbahn und gilt für alles, was nach dem Boden aufgestellt wird. `hz_gelaende` ist das Gelände ohne Stufe.
  Im Spiel liefert `karte.boden(x, z)` wie immer die richtige Höhe.
- **Kollision:** An jeder Kante liegt eine unsichtbare Schräge von 26 cm, damit niemand an der Stufe hängen bleibt.
- **Leistung:** alte und neue Karte im Wechsel gemessen (RTX 4070 Laptop, 1080p, ohne VSync, am Netz): meist 0 bis 3 FPS weniger. Jetzt Tag und Nacht: Markt 97 und 93,
  Weender Straße 84 und 76 bis 82, Rote Straße 89 und 86, Wilhelmsplatz 96 und 93.

## Kollision

Flächen halten nur von ihrer Vorderseite. Liegt eine verkehrt herum, sinkt die Figur ein und klemmt.

- **Kästen** (Wagen, Pumpen, Stände) immer mit `kasten_kol()` oder `kasten_k()` anlegen: rundum und oben zu, Seiten nach außen.
- **Deckung:** `deckung.py` läuft zuletzt und macht Fässer, Kisten, Holzstapel, Bücherkarren, Auslagetische, Regentonnen, Kübel und Bänke fest, mit den Maßen des Bauteils.
  Frei bleibt, was schon einen Kasten hat, auf einem Wagen liegt oder den Durchgang auf unter 1,20 m verengen würde (`GASSE`). In zugebauten Schlitzen zwischen
  Häusern, aus denen man nicht hinauskäme, steht gar nichts (`zugebaut()`). Neue Arten kommen in die Liste `DECKUNG`.
- **Laufflächen** mit `nach_oben()` anlegen, das dreht sie richtig herum.
- **Treppen am Wall:** eine glatte Rampe über den Stufen samt Wangen, an beiden Enden 70 cm Anlauf ins Gelände.
- **Prüfung:** `tests/stecken.gd` lässt die Figur auf Wagen fallen und über alle Walltreppen laufen, auch bei `pruefen.sh lauf`. Mit `-- 0 1 umher x z` läuft sie
  rund um einen Punkt kreuz und quer und meldet jede Stelle, an der sie klemmt.

## Feste Dächer

Seit Januar 2027 kann man auf allen Dächern stehen und laufen, auch auf Hinterhäusern, großen Gebäuden, Gauben, Zwerchhäusern und Schornsteinen.

- **Eigene Datei, eigene Ebene:** Die Flächen stehen nicht in den Kacheln, sondern in `stadt/daecher.bin`. `skripte/daecher.gd` stellt sie mit jeder Kachel auf, auf Kollisionsebene 5 (`Daecher.EBENE`).
  `karte.boden()`, Passanten, Kutsche und Startplätze fragen nur Ebene 1 und landen deshalb nie auf einem Dach. Wer Dächer mitmeint, nimmt `Daecher.FEST`. Farbkugeln treffen von selbst beides.
- **Werkstatt:** `geo_in/dachfest.py` merkt sich beim Bauen die glatte Dachfläche 6,5 cm über der Dachhaut, denn an echten Ziegelkanten bliebe man hängen, dazu Hauben, Vordächer und einfache Körper für die Aufbauten. `freiraum.py` schneidet sie aus den Zimmern.
  Nur von oben fest: Von unten kommt man immer hindurch, damit niemand in einem Dach eingesperrt ist.
- **Laufen:** `spiel/spieler.gd` erlaubt auf Dächern 62 statt 48 Grad und gleiches Tempo bergauf und bergab (`floor_max_angle`, `floor_constant_speed`). Auf der Straße ändert sich nichts.
- **Drinnen oder draußen:** `karte.drinnen()` schaut zusätzlich, ob das Nächste unter den Füßen ein Dach ist. Neben dem First steht man tiefer als er und trotzdem draußen.
- **Leitern:** Wer vom Dach in einen Hof oder auf ein niedriges Dach zwischen hohen Wänden fällt und nicht mehr wegkäme, findet dort eine Leiter, 347 insgesamt (`skripte/leitern.gd`, im Spiel E). `bash werkzeuge/gruben.sh leitern` sucht alle solchen Höfe und stellt sie neu auf, nach jedem Kartenbau, der Häuser verändert.
  `bash werkzeuge/gruben.sh` prüft, ob es überall hinausgeht, `tests/leitern.tscn` klettert jede hinauf. Winkel unter 2 m² am Stadtrand haben keine Leiter, dort hilft F.
- **Prüfung:** `tests/daecher.tscn` lässt die Figur in jeder Kachel auf sichtbare Dächer fallen, laufen und springen. `tests/dachloecher.tscn` vergleicht jeden halben Meter sichtbares Dach mit der festen Fläche (ganze Stadt in etwa 15 Sekunden). Alles läuft bei `pruefen.sh lauf` mit.

## Wall, Rand und Umland

Reihenfolge in `werkstatt/geo_in`: `stadtwall.py` (Verlauf, Mauern, Treppen und Grenze aus dem Geländemodell), `vorstadt.py` (Häuser und Straßen draußen),
`wallboden.py` (Kiesweg, Böschungen, Wasser), `walldeko.py` (Linden, Bänke, Brücken, Portale), `gaerten.py` (Gärten, Zäune, Straßensperren, Plätze),
`umland.py` (einfache Häuser, Tal und Berge). Die Bauteile dazu stehen in `gen/wallmod.py`.

Die Grenze des Spielfelds liegt am äußeren Fuß des Walls. Dort stehen Zäune, Hecken und Straßensperren und dahinter eine unsichtbare Wand.
Bis 125 m vor dem Wall sind die Häuser ausgearbeitet, danach einfach.

| Prüfung | Was sie macht |
|---|---|
| `Godot --headless --path . res://tests/grenze.tscn` | Sucht Lücken in der Grenze und Dinge, die über oder tief im Boden stehen |
| `python karte/werkstatt/schweben.py` | Sucht Bauteile, die frei in der Luft hängen. Mit `probe`: Selbsttest |
| `python karte/werkstatt/abstaende.py` | Misst, ob Wand durch Fenster schaut, hinter Rahmen Luft ist, Schilder in Balken stecken oder Haustüren verdeckt sind |
| `bash werkzeuge/rundgang.sh ordner` | Bilder von festen Blickpunkten am Wall und am Stadtrand, mit eigener Liste auch von anderen Orten |

## Gemalte Grafik
Alle Oberflächen sind gemalte Bilder, nur `figuren/` nicht. Vorlagen und Entstehung: `werkstatt/grafik_neu/README.md`.

- **Je Haus anders:** `werkstatt/geo_in/hausart.py` gibt jedem Haus eine Wand-, Dach- und Holzart, möglichst anders als bei den Nachbarn. Sie steht als Deckkraft in der Eckenfarbe
  (Holz * 64 + Wand * 8 + Dach, 255 = kein Haus), `shader/hauswand.gdshader` und `hausbalken.gdshader` lesen sie. Bilder: `material/haus_*.webp`.
- **Schaufenster:** Die Warenart steht als Deckkraft an der Auslage und richtet sich nach dem Ladenschild (`werkstatt/grafik/ladenkarte.py`).
- **Nach jedem Kachelbau** verteilt `bauen.sh` Wiese, Straßenkram, Ranken und Wasser von selbst neu.
- `gras.png` steuert auch Farbverläufe an Wänden und Boden, das Bild für die Wiese ist `rasen.png`.
- Bilder für das Spiel mit S3TC komprimieren (Importmodus 2, ohne „High Quality“), sonst dauert die Prüfung auf GitHub zu lang.
- **Bilder und Messwerte** von mehreren Orten, Dauerlauf: `bash werkstatt/grafik/probe.sh` (Aufruf im Skript). Gemessen am 25.12.2026, RTX 4070 Laptop, alt und neu in ms je Bild:
  Markt 9,2 / 10,1, Weender Straße 10,9 / 11,8, Wall 8,5 / 9,9, Garten 7,6 / 9,5, Markt am Abend 10,3 / 11,4. Bildspeicher rund 270 MB mehr.

## Malstil
Abgeleitet aus Bildern und Vorträgen zu Sea of Thieves, nichts daraus übernommen: krumme,
von Hand gehauene Balken mit hellen Kanten, breite Farbbahnen statt feiner Maserung, violettbraune
statt schwarze Schatten, ruhige Flächen und dafür Kleinteile in Gruppen, gemalte Haufenwolken,
warme Fenster gegen blaue Nacht.

## Was echt ist und was nicht
- Umrisse, Dachformen, Gelände, Straßen und Bäume sind heutige Daten, die Höhen auch, außer bei
  nicht belegten Wohnhäusern mit mehr als zwei bis drei Obergeschossen (erfunden, `hoehen.py`). 36 große moderne
  Blöcke wurden durch erfundene Altbauzeilen ersetzt, viele Flachdächer durch Satteldächer.
- 38 bekannte Häuser (z. B. Junkernschänke, Bornemannsches Haus, Ratsapotheke, Schrödersches
  Haus, Schwarzer Bär) haben recherchierte Bauart, Farben und Merkmale. Vorlage sind meist
  heutige Fotos, die Farben sind nach Augenmaß bestimmt. Einzelne Schnitzfiguren sind vereinfacht.
- 25 Häuser haben Fassaden mit der gezählten Zahl an Fensterachsen und Geschossen.
- Eigene Fronten nach Fotos: Aula, Auditorium, Deutsches Theater, Accouchierhaus, Michaelishaus,
  Hardenberger Hof, Altes Rathaus und Gänseliesel-Brunnen (Stand Postkarte um 1910).
  Achsen und Aufbau sind an Bildern abgelesen, viele Einzelmaße und Farben geschätzt.
- Türme von St. Johannis, St. Jacobi, St. Albani, St. Marien und St. Michael sind nachgebaut.
  Belegt sind die Höhen von Johannis, Jacobi und Michael, die Gliederung ist an Fotos abgelesen.
- Heute verschwunden, hier wieder da: Universitäts-Reitstall (Abriss 1968) und Synagoge
  in der Oberen Masch (1938 zerstört). Beide vereinfacht nach alten Bildern,
  die genaue Lage der Synagoge ist geschätzt.
- Wall: Verlauf, Höhe, Stützmauern und Treppen kommen aus dem heutigen Geländemodell. Belegt sind die Lindenallee in zwei Reihen (ab 1765, über
  400 Bäume), der Durchbruch der Gartenstraße mit eiserner Fußgängerbrücke (1890), die Bögen über dem Leinekanal, die Tunnel zum Botanischen
  Garten und das Bismarckhäuschen. Dessen Form, der Belag, die Abstände der Bäume, Bänke, Laternen und Geländer sind geschätzt.
- Gärten, Zäune, Lauben und Straßensperren sind erfunden. Die Vorstadt nutzt heutige Umrisse, moderne Blöcke sind durch
  erfundene Altbauten ersetzt. Weiter draußen sind Häuser, Felder und Bäume erfunden, Leinetal und Hainberg nur grob nachgeformt.
- Weender, Groner, Nikolaistraße, Markt, Kornmarkt, Theaterplatz, Theater- und Kurze-Geismar-Straße haben kleines Reihenpflaster. Eine Bauakte belegt dort
  Asphaltarbeiten für 1925/26, ohne Umfang und Aussehen. Das Pflaster zeigt den Zustand davor und ist eine gestalterische Entscheidung, siehe
  `werkstatt/recherche/markt_1926.md`. Die übrigen Beläge sind geschätzt.
- Zwölf Häuser am Markt und am Anfang der Weender Straße folgen Fotos von 1910 bis 1932 (Achsen, Geschosse, Giebel, Läden). Farben und Gewerbe sind erfunden.
- Häuser aus dem heutigen Stadtmodell, die für 1926 zu hoch wären, sind gestaucht: belegte und begehbare auf 12,6 bis etwa 14 m Traufhöhe,
  alle anderen auf 8 bis 12,5 m, je Haus ausgelost. Kirchen und die großen Gebäude behalten ihre Höhe.
- Lange heutige Fassaden sind in erfundene Einzelhäuser von 7 bis 11 m geteilt, Wohnzeilen mit einer gemeinsamen Nummer bekommen je Teil einen eigenen Stil.
- 11 Gedenktafeln hängen an ihren heutigen Stellen. Inschriften sind teils echt, teils aus der Region.
- Alle anderen Häuser: 10 Haustypen mit zeittypischen Farben und Details, zufällig verteilt.
- Ladenschilder, Reklame, Zunftzeichen und die Plätze der Fahnen sind erfunden. Die Farben der Fahnen gab es 1926: Schwarz-Rot-Gold, Preußen, Provinz Hannover, Göttingen.
- Passanten, Karren, Marktstände, Wäscheleinen, Tiere und übrige Kleinteile stehen nach
  allgemeinem Wissen über die Zeit da, nicht nach Belegen für diese Stellen.
