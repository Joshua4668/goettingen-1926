# Der Markt um 1926: Belege und Erfundenes

Grundlage für die Einträge `markt(...)` und `MARKTSTIL` in `geo_in/bekannt2.py`. [F] = auf einem Foto zu sehen, [V] = Annahme.
Die Zuordnung der heutigen Gebäude (Endung der Gebäudenummer) zu den Hausnummern ist aus der Reihenfolge abgelesen, nicht amtlich geprüft.

## Quellen

| Kürzel | Bild |
|---|---|
| Q1 | Marktplatz mit Gänseliesel, 1928: goettingen-tourismus.de, `gaenseliesel-archiv.webp` |
| Q2 | Ansichtskarte 1918 bis 1928: oldthing.de, LKR-0023288297 |
| Q3 | Ansichtskarte 1930: heimatsammlung.de, `goettingen-markt-526.jpg` |
| Q4 | Gänseliesel-Brunnen um 1910: Wikimedia Commons |
| Q6, Q7 | Rathaus 1916 (oldthing.de, LKR-0023281209) und 1913 (Commons, Zeno) |
| Q8 | Johanniskirche 1932: heimatsammlung.de, `goettingen-johanniskirche-540.jpg` |
| Q9 | Kornmarkt: Commons, NBY 419737 |
| Q11 | Ansichtskarte: oldthing.de, 0060072029 |

## Häuser

| Haus | Belegt | Erfunden |
|---|---|---|
| Markt 1 | [F] glatter heller Putz, drei Geschosse, Eckbalkon, Ziegeldach mit Gauben, Markise (nicht das heutige rote Fachwerk) | Laden: Conditorei |
| Markt 2 | [F] Traufhaus, dunkle Hölzer, Fensterreihen, Friseur, helle Markise | Farbton der Balken |
| Markt 3 | [F] Putzbau, drei Geschosse | Farbe, Laden: Spielwaren |
| Markt 30, Ratsapotheke | [F] Fachwerk, dunkle Balken, starker Überstand, niedriger als die Nachbarn | |
| Markt 28 | [F] Putz, vier Geschosse, zwei große Giebelgauben | Farbe Ocker, ein Zwerchhaus statt zwei Gauben |
| Markt 26 | [F] schmal, weiß, vier Achsen, vier Geschosse | Laden: Papierwaren |
| Markt 24 | [F] hell, fünf Achsen | Grünton, Laden: Uhren |
| Weender Straße 22 | [F] graubraune Sandsteinfront mit Erker und Bogenfenstern, Farbe nach `haeuser.json` | Laden: Musikalien, Maße des Erkers |
| Weender Straße 20 | [F] drei Achsen, cremefarben, halbrunder Giebelaufsatz mit ovalem Fenster (`haeuser.json`) | hier gerader statt runder Giebel, Laden: Cigarren |
| Markt 18, Ecke Rote Straße | [F] dunkler Bau mit hohen Bogenfenstern | Backstein, heutige Länge an der Roten Straße |
| Markt 8 | [F] sieben Achsen, drei Geschosse, breiter Mittelgiebel, glatter Putz | Farbe, Laden: Buchbinderei |
| Kornmarkt 9 | [F] breiter Putzbau, abgeschrägte Ecke, rotes Dach mit Gauben | Ockerton, Laden: Schuhwaren |

- [F] Fast jeder Laden am Markt und an der Weender Straße hat eine Markise. Deshalb ist sie dort viel häufiger als in den Nebenstraßen.
- [F] Ein hoher schlanker Mast mit Querarm und hängender Lampe steht vor dem Rathaus. Der genaue Platz ist geschätzt. Ob die Lampe elektrisch war, ist nicht belegt.
- [V] Kandelaber am Rand des Platzes: Laternen auf Pfosten sind belegt, die Standorte nicht.
- **Fahrbahn, Widerspruch zu den Akten:** `boden.json` nennt eine Bauakte „Asphaltarbeiten“ 1925 bis 1926 für Markt, Weender, Groner, Nikolaistraße, Kornmarkt,
  Friedrichstraße und Theaterplatz. Umfang und Aussehen stehen nicht im Findbuch. Auf dem Foto von 1928 ist die Fahrbahn glatt, das passt zu Asphalt.
  Gezeigt wird trotzdem kleines Reihenpflaster, also der Zustand vor Abschluss der Arbeiten. Das ist eine gestalterische Entscheidung, kein Beleg.
  Zurück zum Asphalt: in `karte/shader/boden.gdshader` und `karte/skripte/materialien.gd` die Änderung aus Commit 437f489 zurücknehmen. Die Flächen sind weiter mit UV.x > 0 markiert.
- Keine echten Firmennamen, nur neutrale Gewerbe.
- Nicht gefunden: Bilder von Markt 4 und 5, von der Roten Straße um 1926 und vom Wochenmarkt 1926. Hausfarben sind kaum belegt.

## Lange Fassaden

Viele heutige Blöcke sind 20 bis 50 m lang. 1926 standen dort schmale Einzelhäuser. `abschnitte()` in `geo_in/fas2.py` teilt lange Wände ohne
bekannten Namen in Häuser von 7 bis 11 m mit eigenem Stil. Breite, Farbe und Läden dieser Häuser sind erfunden.
Heutige Flachdächer sind durch steile Ziegeldächer ersetzt (`mansarde`, `walm_frei`, `sattel_frei` in `geo_in/bauen.py`), ihre Traufe liegt höchstens 13 m hoch.
