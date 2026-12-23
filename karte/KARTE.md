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

- `stadt/kacheln`: 229 Kacheln zu 80 m. `.glb` enthält Wände, Dächer, Boden und Kollision, `.bin` die Lage der Bauteile.
- `stadt/module.glb`: Bauteile, `stadt/markt.glb`: Rathaus, Brunnen, Marktstände
- `stadt/stadt.json`: Kachelliste, Straßen, Grenze. `stadt/wege.json`: Gehwege. `stadt/orte.json`: bekannte Orte
- `umland/`: die Stadt hinter der Grenze, nur zum Ansehen und ohne Kollision. `nah.glb` ist die einfache Fassung jeder Kachel und zu sehen,
  solange die echte nicht geladen ist, `fern.glb` reicht bis zum Horizont. Dazu Bäume in `baum.glb` und `baeume.json`
- `skripte/stadt.gd`: Nachladen, Sichtweiten in `WEITE`. `skripte/umland.gd`: Umland. `karte.gd`: Licht und Himmel in `ZEITEN`
- `werkstatt/`: Python-Skripte und Daten, aus denen die Stadt entsteht. Neu bauen: `bash karte/werkstatt/bauen.sh`,
  nur ansehen, was sich ändern würde: `bash karte/werkstatt/bauen.sh alles probe`. Braucht Python 3.13, den Rest holt das Skript selbst.
  Nur einen Ausschnitt bauen (zum Testen, landet nicht in `stadt`): `AUSSCHNITT=x0,y0,x1,y1` vor `python bauen.py` in `geo_in`, y zählt nach Norden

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
| `bash werkzeuge/rundgang.sh ordner` | Bilder von festen Blickpunkten am Wall und am Stadtrand, mit eigener Liste auch von anderen Orten |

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
- Wall: Verlauf, Höhe, Stützmauern und Treppen kommen aus dem heutigen Geländemodell. Belegt sind die Lindenallee in zwei Reihen (ab 1765, über
  400 Bäume), der Durchbruch der Gartenstraße mit eiserner Fußgängerbrücke (1890), die Bögen über dem Leinekanal, die Tunnel zum Botanischen
  Garten und das Bismarckhäuschen. Dessen Form, der Belag, die Abstände der Bäume, Bänke, Laternen und Geländer sind geschätzt.
- Gärten, Zäune, Lauben und Straßensperren sind erfunden. Die Vorstadt nutzt heutige Umrisse, moderne Blöcke sind durch
  erfundene Altbauten ersetzt. Weiter draußen sind Häuser, Felder und Bäume erfunden, Leinetal und Hainberg nur grob nachgeformt.
- Asphalt liegt dort, wo er für 1925/26 belegt ist (Weender, Groner, Nikolaistraße, Markt,
  Kornmarkt, Theaterplatz), dazu geschätzt in Theater- und Kurze-Geismar-Straße. Der Markt
  selbst ist gepflastert dargestellt. Die übrigen Beläge sind geschätzt.
- 11 Gedenktafeln hängen an ihren heutigen Stellen. Inschriften sind teils echt, teils aus der Region.
- Alle anderen Häuser: 10 Haustypen mit zeittypischen Farben und Details, zufällig verteilt.
- Ladenschilder, Reklame, Zunftzeichen und Fahnen sind erfunden.
- Passanten, Karren, Marktstände, Wäscheleinen, Tiere und übrige Kleinteile stehen nach
  allgemeinem Wissen über die Zeit da, nicht nach Belegen für diese Stellen.
