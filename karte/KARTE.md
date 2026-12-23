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
| `karte.zeit_setzen(0..2)` | Vormittag, Abendsonne, Nacht |
| `karte.zeit_name()`, `karte.ist_nacht()` | aktuelle Tageszeit |
| Signal `karte.zeit_gewechselt(name, nacht)` | bei jedem Wechsel |
| `Karte.START`, `Karte.BRUNNEN` | feste Punkte |

## Dateien

- `stadt/kacheln`: 251 Kacheln zu 80 m. `.glb` enthält Wände, Dächer, Boden und Kollision, `.bin` die Lage der Bauteile.
- `stadt/module.glb`: Bauteile, `stadt/markt.glb`: Rathaus, Brunnen, Marktstände
- `stadt/stadt.json`: Kachelliste, Straßen, Grenze. `stadt/wege.json`: Gehwege. `stadt/orte.json`: bekannte Orte
- `skripte/stadt.gd`: Nachladen, Sichtweiten in `WEITE`. `karte.gd`: Licht und Himmel in `ZEITEN`
- `werkstatt/`: Python-Skripte und Daten, aus denen die Stadt entsteht. Neu bauen: `bash karte/werkstatt/bauen.sh`,
  nur ansehen, was sich ändern würde: `bash karte/werkstatt/bauen.sh alles probe`. Braucht Python 3.13, den Rest holt das Skript selbst

## Malstil
Abgeleitet aus Bildern und Vorträgen zu Sea of Thieves, nichts daraus übernommen: krumme,
von Hand gehauene Balken mit hellen Kanten, breite Farbbahnen statt feiner Maserung, violettbraune
statt schwarze Schatten, ruhige Flächen und dafür Kleinteile in Gruppen, gemalte Haufenwolken,
warme Fenster gegen blaue Nacht.

## Was echt ist und was nicht
- Umrisse, Höhen, Dächer, Gelände, Straßen und Bäume sind heutige Daten. 36 große moderne
  Blöcke wurden durch erfundene Altbauzeilen ersetzt, viele Flachdächer durch Satteldächer.
- 38 bekannte Häuser (z. B. Junkernschänke, Bornemannsches Haus, Ratsapotheke, Schrödersches
  Haus, Schwarzer Bär) haben recherchierte Bauart, Farben und Merkmale. Vorlage sind meist
  heutige Fotos, die Farben sind nach Augenmaß bestimmt. Einzelne Schnitzfiguren sind vereinfacht.
- 16 davon haben Fassaden mit der gezählten Zahl an Fensterachsen und Geschossen.
- Eigene Fronten nach Fotos: Aula, Auditorium, Deutsches Theater, Accouchierhaus, Michaelishaus,
  Hardenberger Hof, Altes Rathaus und Gänseliesel-Brunnen (Stand Postkarte um 1910).
  Achsen und Aufbau sind an Bildern abgelesen, viele Einzelmaße und Farben geschätzt.
- Türme von St. Johannis, St. Jacobi, St. Albani, St. Marien und St. Michael sind nachgebaut.
  Belegt sind die Höhen von Johannis, Jacobi und Michael, die Gliederung ist an Fotos abgelesen.
- Heute verschwunden, hier wieder da: Universitäts-Reitstall (Abriss 1968) und Synagoge
  in der Oberen Masch (1938 zerstört). Beide vereinfacht nach alten Bildern,
  die genaue Lage der Synagoge ist geschätzt.
- Asphalt liegt dort, wo er für 1925/26 belegt ist (Weender, Groner, Nikolaistraße, Markt,
  Kornmarkt, Theaterplatz), dazu geschätzt in Theater- und Kurze-Geismar-Straße. Der Markt
  selbst ist gepflastert dargestellt. Die übrigen Beläge sind geschätzt.
- 11 Gedenktafeln hängen an ihren heutigen Stellen. Inschriften sind teils echt, teils aus der Region.
- Alle anderen Häuser: 10 Haustypen mit zeittypischen Farben und Details, zufällig verteilt.
- Ladenschilder, Reklame, Zunftzeichen und Fahnen sind erfunden.
- Passanten, Karren, Marktstände, Wäscheleinen, Tiere und übrige Kleinteile stehen nach
  allgemeinem Wissen über die Zeit da, nicht nach Belegen für diese Stellen.
