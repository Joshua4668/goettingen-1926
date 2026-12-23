# Sea of Thieves, Teil C: Set Dressing, Bewegung, Licht - übertragen auf Göttingen um 1926

Kennzeichen: **[B]** steht in der genannten Quelle, **[F]** auf einem Bild gesehen, **[M]** aus dem Bild gemessen, **[S]** geschätzt.
Übernommen werden nur Prinzipien, keine Assets, Piratenmotive, Figuren oder Logos.
Alle Teile mit Farben, Bauform und Koordinaten stehen in `deko.json` (97 Teile, 8 Gruppenvorlagen, 10 Vignetten).

## Kurzfassung
1. Dichte entsteht durch **Gruppen mit leeren Flächen dazwischen**, nicht durch gleichmäßige Streuung.
2. Jede Gruppe hat Anker, Mittelteile und Kleinteile und erzählt, was hier eben jemand getan hat.
3. Fast alles steht leicht schief, aber jedes Teil berührt etwas: Boden, Wand oder Nachbar.
4. Nachts sind warme, kleine Lichtinseln in Blau der Wegweiser.
5. Höchstens ein Drittel der aufgestellten Teile bewegt sich, aber in jedem Blick mindestens eines.

## Was belegt ist
- [B] Dom Shaw, Level-Art-Team bei Rare: Die Außenposten setzte er aus einer gemeinsamen Asset-Bibliothek zusammen. Er formte das Gelände, malte Bewuchs und achtete beim Dekorieren auf spannende Bildaufteilung nach Konzeptvorlage. https://domshaw.artstation.com/projects/4nPrk
- [B] Art Director Ryan Stevenson beschreibt eine Welt, in der Gegenstände Geschichten tragen und dauernd etwas in Bewegung ist. https://magazine.artstation.com/2018/04/rare-sea-thieves-art-blast/
- [B] Rare zeigt Abnutzung als Mittel, Gegenständen Vergangenheit zu geben. https://www.seaofthieves.com/news/a-closer-look-at-the-art-of-adventure
- [B] Seile werden nicht physikalisch simuliert: Die CPU löst die Kettenlinie zwischen festen Punkten, ein Vertex-Shader biegt einen Schlauch danach. Wolkenmeshes wandern mit dem Wind. https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf
- [B] Johannes Böhm (anderes Projekt, Stadtszenen): dem Auge ruhige Flächen lassen, jeder Ecke ein Thema geben, Geschichten über Spuren statt über Schrift erzählen, harte Kanten mit Angewehtem brechen. https://80.lv/articles/johannes-bohm-urban-environments/
- [B] Kostia Perry (anderes Projekt, Hafenszene): Seile und Schilder schwingen über Shaderwerte, Fahnen über Sinuswellen, Möwen wechseln zwischen Sitzen und Fliegen über Texturanimation. https://80.lv/articles/creating-hand-painted-3d-harbor-scene-designed-around-gameplay/

**Lücken:** Zu Stückzahlen, Amplituden oder Lichtabständen in Sea of Thieves habe ich keine Angaben gefunden. Der GDC-Vortrag 2018 (https://80.lv/articles/gdc18-visual-adventures-on-sea-of-thieves) steckt im Video, das ich nicht auswerten kann. Tavernen-Innenraum und Läden habe ich nicht gesehen: Die Bildersuche lieferte nur Titel, drei weitere ArtStation-Seiten (Taverne, Laden, Inselbeleuchtung) durfte ich nicht öffnen (Freigabe verweigert).
Die Webtexte habe ich über Zusammenfassungen des Abruf-Werkzeugs gelesen, nicht im Wortlaut. Ausnahme: Shaws Seite.

## Was auf Shaws sieben Außenposten-Bildern zu sehen ist
- [F] **Steg am Tag:** Fässer, Kisten und zwei Flaggengalgen drängen sich am Stegende. Der Strand daneben ist bis auf Boote und ein einzelnes Ruder fast leer.
- [F] **Taverne in der Dämmerung:** Das Schild hängt an zwei Seilen von einer schrägen Stange weit über dem Giebel. Davor stehen Tischgruppen in ungleichem Abstand, auf einzelnen genau eine Lichtquelle.
- [F] **Rastplatz bei Nacht:** durchhängendes Tuch mit Löchern an verschieden hohen Pfosten, darunter Bank, kleiner Tisch, Laterne, Fass. Eine Handvoll Teile auf rund 3 x 2 m (geschätzt), ringsum nur Gras und Fels.
- [F] **Steg bei Nacht:** Jede Bohle liegt anders, Kanten stehen über, Pfosten sind ungleich hoch, Verbindungen sichtbar mit Seil umwickelt.
- [F] **Fackel am Weg:** Das Licht sitzt an der Biegung und trifft die einzige rote Pflanze. Dahinter markieren mehrere kleinere Lichter den weiteren Weg.
- [F] **Himmel:** wenige kleine Vögel, einzeln oder in lockeren Paaren.
- [M] Licht auf Sand (0,55 0,33 0,11), auf Holz (0,46 0,24 0,19), Holz im Dunkeln (0,04 0,06 0,16), Nachthimmel (0,01 0,14 0,32). Helligkeit Licht zu Dunkel rund 5 : 1. In vier Dämmer- und Nachtbildern sind nur 0,2-6,5 Prozent der Fläche warm und hell. Pixelmittel, durch Belichtung verfälscht.

## 1. Kleinteile: Dichte und Gruppierung [S]
Ist-Stand: Unser Generator (`geo_in/fas2.py`) würfelt je Fenster- oder Ladenposition ein Einzelteil. Das ergibt rechnerisch rund 0,4 Teile je 10 m, ohne Gruppen.

| Ort (je 10 m Fassade) | Gruppen | Teile je Gruppe | Wandteile | über Kopf | leer zwischen Gruppen |
|---|---|---|---|---|---|
| Hauptstraße, Läden | 1,0 | 4-7 | 4-6 | 1,3 | 3,5 m |
| Hauptstraße, Wohnhäuser | 0,45 | 2-4 | 3-4 | 0,5 | 5,0 m |
| Gasse | 0,7 | 3-6 | 3-5 | 1,0 | 2,5 m |
| Marktrand | 1,2 | 5-9 | 4-6 | 1,5 | 3,0 m |
| Hof | 2,0 | 4-8 | 2-3 | 0,8 | 1,5 m |
| Wallweg | 0,15 | 3-5 | 0-0 | 0 | 30,0 m |

- **Aufbau:** ein Anker (0,9-1,8 m), zwei Mittelteile (0,3-0,8 m), ein bis drei Kleinteile (unter 0,35 m). Höhen etwa 1 : 0,6 : 0,3, Grundriss als Dreieck, Anker an der Wand.
- **Überlappung:** Von der Straße gesehen verdeckt das vordere Teil 20-35 Prozent des hinteren. Am Boden entweder Kontakt (0-0,06 m) oder klarer Abstand ab 0,4 m, nichts dazwischen.
- **Schräglage:** Anker bis 4 Grad gegen die Fassade, Mittelteile 8-25 Grad, Kleinteile frei. Dazu 1-3 Grad Kippung, jedes fünfte Teil 4-8 Grad. Leiter 75, Besen 72-78, Fahrrad 9 Grad zur Wand.
- **Stapel:** höchstens drei Lagen, je Lage 5-12 Grad und 2-6 cm versetzt, das Hellste oben. Alles 1,5 cm in den Boden einsinken lassen.
- **Farbe:** eine Akzentfarbe je Gruppe, Rest Holz, Zink, Jute.
- **Ausreißer:** Bei jeder zweiten Gruppe liegt ein Teil 0,6-1,2 m daneben.
- **Orte:** neben Türen 27 Prozent, Hausecke mit Fallrohr 24, unter Fenstern 18, Kellerluke und Treppe 13, Gehwegkante 12, frei 6.
- **Freihalten:** Tür 0,55 m seitlich und 1 m tief, Torweg 1,6 m, Gehweg 1,2 m, Gasse 1,6 m. Vor Schaufenstern nichts über 0,95 m.
- **Wiederholung:** dieselbe Vorlage nicht zweimal in 40 m.

## 2. Über Kopf [S]
- Straße in Abschnitte von 8-12 m teilen, höchstens zwei Arten je Abschnitt, jeder vierte bleibt frei für den Himmel.
- Höhen staffeln: Ausleger 2,6-3,6 m, Laternen 3-4 m, Wäsche 4,2-6,5 m, Leitungen über dem First. Mindestens 2,4 m über Gehweg, 4,2 m über Fahrbahn.
- **Hauptstraßen:** Ausleger, Markisen, Telefonleitungen, sehr wenige Fahnen. Keine Wäsche.
- **Kleine Gassen (bis 5 m breit) und Höfe:** Wäscheleinen, Bettzeug in oberen Fenstern, Wandlaternen, Kletterrosen.
- **Markt:** Schirme, einzelne Girlanden. Couleurfahnen an höchstens acht Häusern, nur erfundene Farben, keine politischen Symbole.
- Leinen, Drähte und Girlanden als Kettenlinie: Durchhang 2 Prozent bei Draht, 6-7 Prozent bei Wäsche und Girlanden.

## 3. Bewegung [S]
- **Wind:** eine Richtung für die ganze Stadt, Böe alle 6-9 s für 1,8 s mit doppelter Stärke. Phase aus der Weltposition, damit Nachbarn nie im Takt schwingen.
- **Shader:** `amplitude * (0,35 + 0,65 * boe) * sin(2 pi t / periode + phase) * gewicht`. Gewicht 0 am Aufhängepunkt, 1 am freien Ende, als Vertexfarbe gespeichert.
- **Pendelzeiten** folgen der Länge: 0,3 m = 1,1 s, 0,6 m = 1,6 s, 2,5 m = 3,2 s.
- **Stoffe:** Wäsche 0,12-0,18 m bei 2,0-2,4 s, Fahnen 0,15-0,18 m bei 1,7-2,0 s, Volants 0,025-0,03 m bei 1,5-1,7 s.
- **Metall:** Ausleger 4 Grad (Böe 8), Wetterfahne 14 Grad träge um die Windrichtung.
- **Rauch:** steigt 0,7 m/s, driftet 0,4 m/s, vergeht nach 7 s. Nur 12 Prozent der Häuser.
- **Tiere:** Tauben fliegen unter 2,5 m Abstand auf, Schwarm kreist mit 9 m/s um Markt und St. Johannis, Katze bewegt nur Schwanzspitze und Kopf.
- **Still:** alles aus Holz, Stein und Eisen am Boden.

## 4. Licht als Wegweiser [S, Farben angelehnt an Messung]
- Gaslaterne (1,00 0,85 0,55), 8 m Reichweite, alle 25-35 m. Wandlaterne (1,00 0,80 0,48), 5 m, alle 14-22 m dazwischen. Fenster (1,00 0,72 0,38), 3 m. Kerze und Petroleum (1,00 0,62 0,28), 2,5 m.
- Umgebung nachts (0,05 0,09 0,21). Lichtinsel 4-5 m Radius, dann 5-9 m dunkel, nächste Insel höchstens 15 m entfernt.
- Licht gehört an Entscheidungen: Gassenmündung, Treppe, Tür, Durchfahrt, Brücke. Am Ende jeder Gasse ein warmer Punkt.
- Unter jedem Licht liegt etwas Sehenswertes: Gruppe, Schild oder Tier.
- Abends 30 Prozent der Wohnfenster und 70 Prozent der Schaufenster hell, in Zweiergruppen.
- Ob Göttingens Laternen 1926 Gas oder Strom hatten, ist ungeklärt (`strassenleben.md`).

## 5. Übertragungsliste, Teile mit hoher Wirkung [S]
33 von 97 Teilen, 39 insgesamt bewegt. Farben, Bauform und Platzierungsregel je Teil in `deko.json`. "ja" = gleiches oder ähnliches Modul existiert schon.

| Teil | Gruppe | b x t x h (m) | Häufigkeit | Bewegung | Modul |
|---|---|---|---|---|---|
| Handkarren | Anker | 1,9 x 1,3 x 1,3 | 0,06 je Haus | - | ja |
| Bäckerkarren | Anker | 1,7 x 0,85 x 1,35 | 3 Stadt gesamt | - | neu |
| Leiterwagen | Anker | 3,2 x 1,5 x 1,5 | 6 Stadt gesamt | - | neu |
| Kohlen-/Pritschenwagen | Anker | 3,6 x 1,6 x 1,25 | 4 Stadt gesamt | - | neu |
| Kistenstapel | Anker | 1,3 x 0,6 x 1,1 | 0,25 je Laden | - | ja |
| Brennholzstapel | Anker | 1,8 x 0,45 x 1,2 | 0,35 je Hof | - | neu |
| Fahrrad | Anker | 1,8 x 0,56 x 1,05 | 0,1 je Haus | - | ja |
| Bücherkarren | Anker | 1,6 x 0,7 x 0,95 | 4 Stadt gesamt | flattern 12 grad, 1,8 s | neu |
| Marktschirm | Anker | 2,6 x 2,6 x 2,5 | 9 je Platz | flattern 0,03 m, 1,6 s | neu |
| Marktstand mit Stoffdach | Anker | 3,2 x 2,2 x 2,62 | 7 je Platz | flattern 0,03 m, 1,7 s | ja |
| Litfaßsäule | Anker | 1,72 x 1,72 x 4,0 | 5 Stadt gesamt | flattern 15 grad, 1,4 s | ja |
| Handschwengelpumpe mit Trog | Anker | 0,75 x 1,6 x 1,9 | 5 Stadt gesamt | tropfen 0,35 m, 1,9 s | neu |
| Flache Obstkiste | Mittel | 0,5 x 0,35 x 0,2 | 0,45 je Laden | - | neu |
| Blumentopfgruppe | Mittel | 0,55 x 0,35 x 0,45 | 0,18 je Haus | neigen 3 grad, 3,2 s | neu |
| Schnittblumen im Eimer | Mittel | 0,36 x 0,36 x 0,7 | 8 je Platz | neigen 3 grad, 2,6 s | neu |
| Klapptafel (Gehwegaufsteller) | Mittel | 0,6 x 0,5 x 1,0 | 0,2 je Laden | - | neu |
| Dachrinne mit Fallrohr | Wand | 8,0 x 0,16 x 0,16 | 0,85 je Haus | - | neu |
| Kellerluke | Wand | 1,2 x 0,8 x 0,35 | 0,22 je Haus | - | neu |
| Fensterkasten | Wand | 0,9 x 0,22 x 0,4 | 0,22 der Fenster | neigen 3 grad, 2,8 s | ja |
| Kletterrose | Wand | 1,6 x 0,25 x 3,2 | 0,05 je Haus | neigen 0,02 m, 3,4 s | ja |
| Ausleger mit Handwerkszeichen | Wand | 0,08 x 1,05 x 1,0 | 0,4 je Laden | pendeln 4 grad, 1,6 s | ja |
| Wandlaterne | Wand | 0,35 x 0,8 x 0,8 | 0,14 je Haus | pendeln 2 grad, 1,8 s | ja |
| Wäscheleine über kleine Gasse | Über Kopf | 4,0 x 0,05 x 1,0 | 2,5 je 100 m | flattern 0,12 m, 2,0 s | neu |
| Wäscheleine im Hof | Über Kopf | 5,0 x 0,05 x 1,4 | 0,7 je Hof | flattern 0,18 m, 2,4 s | neu |
| Fahne einer erfundenen Verbindung | Über Kopf | 1,0 x 2,0 x 2,6 | 8 Stadt gesamt | flattern 0,15 m, 1,7 s | neu |
| Telefonleitungen mit Dachständer | Über Kopf | 18,0 x 0,6 x 2,5 | 1,2 je 100 m | pendeln 1 grad, 3,5 s | neu |
| Stoffmarkise | Über Kopf | 3,0 x 1,4 x 0,6 | 0,3 je Laden | flattern 0,03 m, 1,5 s | ja |
| Schornstein mit Rauch | Dach | 0,6 x 0,6 x 1,6 | 0,9 je Haus | rauch 0,7 m/s, 7,0 s | ja |
| Taube am Boden | Tier | 0,3 x 0,14 x 0,22 | 14 je Platz | picken 35 grad, 0,9 s | neu |
| Taubenschwarm | Tier | 8,0 x 8,0 x 3,0 | 2 Stadt gesamt | fliegen 9 m/s, 14,0 s | neu |
| Katze | Tier | 0,5 x 0,2 x 0,32 | 12 Stadt gesamt | schwanz 18 grad, 2,6 s | neu |
| Blätter im Wind | Effekt | 4,0 x 4,0 x 2,5 | 0,5 je Baum | fallen 0,6 m/s, 5,0 s | neu |
| Bewohntes Fenster am Abend | Effekt | 0,95 x 0,05 x 1,45 | 0,3 der Fenster | flackern 6 prozent, 3,0 s | neu |

**Reihenfolge zum Bauen:** 1. Dachrinne mit Fallrohr, Kellerluke, Handwerkszeichen am Ausleger (trennen und gliedern jede Fassade). 2. Die acht Gruppenvorlagen statt Einzelwürfen. 3. Rauch, Wäsche, Tauben, Fensterlicht. 4. Vignetten.

## 6. Vignetten [S]
Fassade bei y=0, Straße bei +y, x=0 in der Mitte. Koordinaten, Drehung, Laufweg, Licht in `deko.json`. Geprüft: nichts überlappt, Türen und Laufwege sind frei.

| Szene | Fläche (m) | Teile | Anzahl | Geschichte |
|---|---|---|---|---|
| v01 Bäckerkarren vor dem Laden | 5,2 x 2,7 | 14 | 3 | Der Bäcker belädt den Karren für die Morgenrunde und ist kurz hineingegangen. |
| v02 Umzug mit Leiterwagen | 7,0 x 4,1 | 15 | 2 | Semesterbeginn: Ein Student zieht ein, die halbe Bude steht noch auf dem Gehweg. |
| v03 Studentenräder am Auditorium | 10,2 x 2,9 | 15 | 1 | Die Vorlesung läuft, einer kam zu spät: Sein Rad ist umgefallen, die Bücher liegen daneben. |
| v04 Kohlenlieferung am Kellerloch | 6,6 x 4,3 | 15 | 2 | Die Hälfte der Säcke ist schon unten, der Rest wartet; schwarze Spuren führen zur Luke. |
| v05 Waschtag im Hof | 5,8 x 5,0 | 18 | 6 | Die große Wäsche hängt, das Wasser dampft noch, die Hühner haben den Hof übernommen. |
| v06 Büchertisch vor dem Antiquariat | 4,8 x 2,7 | 13 | 2 | Der Händler hat bis eben gelesen: Das Buch liegt offen auf dem Stuhl. |
| v07 Vergessenes Buch auf der Wallbank | 5,6 x 2,6 | 11 | 4 | Jemand saß hier im Schatten und kommt gleich wieder. |
| v08 Gemüsestand am Gänseliesel | 7,4 x 5,0 | 19 | 3 | Hochbetrieb am Morgen: volle Kisten vorn, Nachschub und Chaos hinten. |
| v09 Schildermaler bei der Arbeit | 6,0 x 2,8 | 12 | 2 | Neuer Ladenbesitzer: Das halbe Schild ist vergoldet, das alte noch als Schatten auf dem Putz. |
| v10 Pumpe, Milchkannen, Katze | 5,4 x 3,2 | 16 | 3 | Die Milchkannen werden gespült, die Katze war schneller. |

## Hinweise für den Einbau
- Module in `module.py` zeigen mit der Vorderseite nach -y, `deko.json` nach +y. Beim Einsetzen y umkehren.
- Jahreszeit festlegen. Vorschlag: Morgen Anfang September, dann passen Geranien, erste gelbe Blätter, Schwalben und Kohlenlieferung zusammen.
- Nicht für Göttingen 1926 belegt: Markttage, Hängeleuchten, Litfaßsäulen-Standorte, einzelne Läden. Die Vermerke in den Quelldateien gelten weiter.
