# Aufbau des Spiels

Was als Nächstes gebaut werden soll (Paintball), steht in `PAINTBALL.md`, schnellere Bewegung und Animationen in `BEWEGUNG.md`.

| Datei | Aufgabe |
|---|---|
| `spiel.tscn`, `spiel.gd` | Startszene des Spiels: lädt `start.tscn` und legt das Menü darüber |
| `protokoll.gd` | Schreibt jede Sekunde mit, was los ist, falls das Spiel abstürzt. Läuft nur im richtigen Spiel, nicht in Tests |
| `start.tscn` | Die Welt ohne Menü, enthält nur `welt.gd`. Damit arbeiten auch alle Tests |
| `welt.gd` | Setzt Karte, Spieler, Passanten und Anzeige zusammen, wertet Tasten aus |
| `menue.gd` | Startmenü und Pause mit Esc: allein spielen, Runde eröffnen, beitreten. Merkt sich Name und Farbe |
| `netz.gd` | Mehrspieler: Runde eröffnen, finden, beitreten, Türen und Tageszeit abgleichen |
| `mitspieler.gd` | Eine Figur im Netz: verschickt den eigenen Stand, spielt den der anderen ab |
| `paintball.gd` | Ablauf jeder Runde: Vorlauf, Treffer, drei Leben, Neustart, Schutz, Punkte, Sieg. Zahlen und Startplätze stehen oben, die Spielarten in `arten` |
| `spielart.gd` | Grundlage jeder Spielart und zugleich das gewöhnliche Paintball: Startplätze, was ein Treffer wert ist, wer gewinnt, was auf Schild und Karte steht |
| `gaensejagd.gd` | Die Gänsejagd: wer die Gans hat, Sekunden, Viertel mit Startplätzen, Schnattern |
| `misterx.gd` | Mister X: wer flieht, Vorsprung, Meldungen, wer schon dran war |
| `gans.gd`, `gans.glb`, `werkstatt/gans.py` | Die Gans mit ihren Bewegungen. Das Skript gibt dem gekauften Modell in Blender ein Skelett |
| `spielfeld.gd`, `laterne.glb`, `werkstatt/laterne.py` | Schimmernde Wand an der Grenze des Viertels und Laternen an den offenen Häusern |
| `spielschild.gd` | Emailleschild oben in der Mitte mit dem Zeichen der Spielart. Die Zeichen schneidet `werkstatt/zeichen.py` zu |
| `lebensleiste.gd` | Lebensanzeige unten links, nur während einer Runde. Den eisernen Rahmen schneidet `werkstatt/rahmen.py` zu |
| `minimap.gd`, `werkstatt/plan.py`, `werkstatt/rahmen.py` | Runder Stadtplan oben rechts mit Straßenschild. `marken` nimmt weitere Punkte auf. `plan.py` malt den Plan aus der fertigen Karte: nach jeder Änderung an Häusern oder Straßen neu laufen lassen |
| `fenster.gd` | Zerbrochene Fenster im Mehrspieler abgleichen, nach 90 Sekunden wieder heil machen |
| `kutsche.gd`, `kutsche.glb`, `kutsche.gdshader`, `bilder/kutsche_*`, `werkstatt/kutsche.py`, `pferd.glb`, `pferd.gdshader`, `bilder/pferd.webp`, `werkstatt/pferd.py` | Droschke in Spielerfarbe am Startplatz, Tür geht auf und zu. Davor steht ein Pferd, es bewegt sich nur im Shader. Das Skript schneidet die gemalten Oberflächen zu und baut das Modell in Blender, der Shader färbt nur den Lack und lässt abgeplatztes Holz braun |
| `farbschleier.gd` | Farbspritzer auf dem Bildschirm: kurz bei einem Treffer, bis zum Neustart nach dem dritten |
| `spieler.gd` | Tasten, Laufen, Springen, Kamera des eigenen Spielers |
| `sichtblenden.gd` | Nur auf dem Mac: lässt weg, was ganz hinter Häusern liegt. In begehbaren Häusern aus |
| `befreien.gd` | F gedrückt halten: Wer feststeckt, steht wieder auf seinem eigenen Weg, meist zwei bis drei Meter zurück |
| `koerper.gd` | Die sichtbare Figur: wann welche Bewegung läuft, Hände an der Waffe, welche der vier Figuren. Für eigene Figur und Mitspieler dieselbe |
| `waffe.gd` | Abzug, Zielen, Trommel mit 50 Schuss und Nachladen (R), Haltung der Waffe, Fadenkreuz. Meldet jeden Schuss mit `geschossen`, Klicken und Ladegeräusche mit `geraeusch` |
| `farbkugel.gd` | Alle fliegenden Kugeln: `schuss(ort, richtung, farbe, start, streuung)`, meldet Treffer mit dem Signal `getroffen` |
| `klecks.gd` | Farbflecken mit kleiner Delle: `klecks(ort, normale, farbe, start)`, höchstens 300, danach verschwindet der älteste |
| `kruemel.gd` | Farbtropfen und Sprühnebel beim Treffer |
| `bilder/`, `werkstatt/klecks.py` | Bilder der Kleckse und das Skript, das sie malt |
| `klang.gd`, `klang/`, `werkstatt/klang.py` | Geräusche: `spielen(name)` an der eigenen Waffe, `klecks(ort)` in der Welt. `klirren(ort)` für Scheiben (`werkstatt/glas.py`). `schritt(ort, weit, boden)` für Mitspieler (`werkstatt/schritte.py`). Eigener Tonkanal „Waffe“ mit Zimmerhall und Lautstärkegrenze. Das Skript mischt die Klänge aus `werkstatt/klang_roh/` |
| `passanten.gd` | Wer wo läuft, Anzahl in `GEHER` (Tag) und `FREI` (Nacht), wie oft welche Art in `ERWACHSEN` und `KINDER`. Figuren: `figuren/FIGUREN.md` |

## So baut man etwas dazu

- Neue Funktion: eigene Datei in `spiel/`, in `welt.gd` in `_ready()` anhängen.
- Text für den Spieler: `zeigen("Text", sekunden)` in `welt.gd`.
- Etwas an einen Ort setzen:

```gdscript
var p := karte.platz_vor("Junkernschänke")
karte.laden(p)
await get_tree().physics_frame
p.y = karte.boden(p.x, p.z)
```

- Auf Tag und Nacht reagieren: Signal `karte.zeit_gewechselt(name, nacht)`.

## Schießen

- Waffe, Kugeln und Kleckse kennen sich nicht, `welt.gd` verbindet sie: `waffe.geschossen` → `kugeln.schuss()` → `kugeln.getroffen` → `welt.treffer()`.
  Es gehen nur Ort, Richtung, Farbe und eine Startzahl hindurch. Mit derselben Startzahl fliegt die Kugel gleich und der Klecks sieht gleich aus.
  Im Mehrspieler lassen sich deshalb genau diese Funktionen übers Netz aufrufen.
- Neue Figuren und Gegenstände, auf denen keine Farbe haften soll: `Kleckse.schuetzen(knoten)`. Neue Spieler auch in `kugeln.ausgenommen` eintragen.
- `spieler.visier` (Blickwinkel, 0 = zielt nicht) und `spieler.anschlag` (Körper zum Ziel gedreht) setzt nur `waffe.gd`.
- **Waffe:** `waffe.glb` mit Händen baut `werkstatt/waffe.py` in Blender (Aufruf steht oben in der Datei). Ändern sich dabei Maße, die Werte oben in `waffe.gd` anpassen.
  Die Hände im Modell gehören nur zur Ego-Ansicht. Ein schwaches Licht an der Kamera (`EBENE_EGO`) trifft nur diese Waffe, sonst wäre sie im Gegenlicht schwarz.
- **Kleckse:** malt `werkstatt/klecks.py`, die Farbe kommt erst im Spiel dazu. Die Delle ist nur dunklere Farbe, damit sie auf Putz, Holz und Glas passt.
- `Koerper.waffe_halten()` dreht beim Zielen Rücken und Arme zum Ziel. Sonst liegt die Waffe so in der Hand, wie die Bewegung es vorgibt. Ärmel und Haut in der Ego-Ansicht: `Waffe.HAENDE`.
- `Koerper.unterm_arm()` klemmt danach die Gans unter den linken Arm: `GANS` ist ihr Ort an der Brust, `HAND_GANS` der Griff der Hand, der freie Arm schwingt gegen das Bein.
- **Test:** `Godot --headless --fixed-fps 60 --path . res://tests/schiessen.tscn`, ohne `--headless` mit echten Mausklicks. Bilder und Bildrate: `tests/schiessen_bilder.gd`, Film mit Ton: `tests/schiessen_film.gd`.
- **Leistung:** Bildrate im Dauerfeuer mit 135 Klecksen im Bild fast unverändert (82 und 80 FPS, Jüdenstraße, 1080p, RTX 4070 Laptop).

## Fenster und Kunststücke

- **Scheiben** gehören zur Karte (`karte/skripte/scheiben.gd`), jede hat eine feste Nummer. Trifft eine Kugel Glas, meldet `farbkugel.gd` `scheibe_getroffen` und fliegt weiter.
  Kaputt sind nur Fenster der begehbaren Häuser, die anderen sind gemalt.
- **Ablauf:** `netz.fenster.treffen(nr, ort, richtung)` zerbricht sofort beim Schützen, der Gastgeber sagt es allen. Heil wird eine Scheibe nur, wenn niemand näher als 6 m ist.
- **Springen:** Mit E am Fenster (`spieler.hinausspringen`). Während der Bewegung ist die Kollision aus, die Figur wird geführt. Danach fällt sie, ab dem ersten Stock rollt sie sich ab.
- **Kunststücke** heißen `fenster`, `fallen`, `abrollen`, `klettern` und `aussteigen`. Dauer in `Koerper.DAUER`, `Koerper.kunststueck(name, anteil)` spielt die Bewegung, `spieler.kunst` sagt, was gerade läuft.
  Solange kann man nicht schießen. Am Fenster steckt das Hochziehen in der Bewegung, `spieler.gd` gleicht nur andere Höhen der Fensterbank aus (`BANKHOEHE`).
- **Test:** `Godot --headless --fixed-fps 60 --path . res://tests/fenster.tscn`: Von 344 Fenstern fliegen durch 343 Kugeln, aus 339 kann man springen. Bilder: `--windowed` und Zielordner hinter `--`.

## Dächer und Leitern

- **Laufen:** `spieler.auf_dach` sagt, ob unter den Füßen ein Dach ist. Nur dann gelten 62 statt 48 Grad und gleiches Tempo bergauf und bergab. Woher die Flächen kommen, steht in `karte/KARTE.md`, „Feste Dächer“.
- **Ebenen:** Dächer liegen auf Kollisionsebene 5. Figur, Kamera und `befreien.gd` beachten sie (`Daecher.FEST`), `karte.boden()`, Passanten, Kutsche, Startplätze und die Gans nicht.
- **Leitern:** In jedem Hof ohne Ausgang lehnt eine Leiter, E klettert hinauf (`spieler.hochklettern`, Kunststück `klettern`). Übers Netz geht dafür das Bit `KLETTERT`.
- **Kleben an der Wand:** Kommt die Figur trotz Tempo gar nicht vom Fleck, schiebt `spieler.gd` sie 3 mm von der Wand weg. Ohne das hing sie nach manchem Fenstersprung in der Luft fest.
- **Tests:** `tests/daecher.tscn` (fallen, laufen, aus Fenstern auf Dächer springen, mit `-- 0 1 spruenge` alle Fenster), `werkzeuge/gruben.sh` (Ausgänge), Bilder: `tests/daecher_bilder.tscn` mit Zielordner hinter `--`.

## Hocken und Schritte

- **Hocken:** Shift halten, `spieler.hockt`. Springen, Fenstersprung und Neustart richten auf. Höhen von Scheitel und Augen stehen in `Koerper.KLEIN`: ganz klein im Stand, etwas höher im Hockgang,
  kniend beim Zielen und Schießen. Nachgeladen wird unten. Die Kollision mit der Welt bleibt gleich groß, deshalb klemmt beim Aufstehen nichts.
- **Mitspieler:** Es geht nur das Bit `HOCKT` übers Netz. Die Form für Treffer schrumpft mit (`_trefferform`), und der Name über dem Kopf verschwindet, sonst verriete er jeden hinter seiner Deckung.
- **Kamera:** In der Ego-Ansicht sind die Augen wirklich unten. Die Verfolgerkamera bleibt auf 1,25 m, damit man draußen über die Deckung schauen kann.
- **Schritte:** `Koerper.aufgetreten(weit)` kommt in dem Bild, in dem ein Fuß aufsetzt. Bei Mitspielern rechnet das jeder Rechner selbst, übers Netz geht nichts dazu.
  `weit` ist die Hörweite in Metern (`Koerper.HOERWEITE`), auch das Landen macht Lärm. Passanten bleiben stumm: Jeder Schritt, den man hört, ist ein Mitspieler oder man selbst.
- **Wände:** `Klang.schritt()` schaut je Schritt mit einem Strahl nach. Steht etwas dazwischen, klingt es dumpf und nur noch 60 % so weit (`DURCH_WAND`). Heile Scheiben dämpfen, zerbrochene nicht.
- **Test:** `Godot --headless --fixed-fps 60 --path . res://tests/hocken.tscn`, Bilder mit `--windowed` und Zielordner hinter `--`. Takt und Hörweite je Tempo: `tests/schritte.tscn`.

## Mehrspieler

Bis zu vier im selben WLAN. Man läuft zusammen durch die Stadt, der Gastgeber startet im Menü das Paintball.

- **Fertig übernommen:** Verbindung (`ENetMultiplayerPeer`), Figuren (`MultiplayerSpawner`), Abgleich (`MultiplayerSynchronizer`) und Anmeldung (`SceneMultiplayer.auth_callback`)
  bringt Godot mit. Offene Runden findet das Add-on [LAN Discovery](https://github.com/Cobo-Makes-Games/godot-lan-discovery) 1.0.0 (MIT, `addons/lan_discovery`).
- **Selbst gebaut:** das ruhige Abspielen der Mitspieler in `mitspieler.gd`. In Godot gibt es das nicht, netfox bringt es nur zusammen mit eigener Zeitrechnung mit.
- **Jeder steuert seine Figur selbst.** 30-mal je Sekunde gehen Zeit, Ort, Blick, Drehung und Zustand hinaus. Die anderen zeigen das 120 ms später, das gleicht verspätete Pakete aus.
- **Türen und Tageszeit** laufen über den Gastgeber. Nur er stellt die Tageszeit. Passanten sind bei jedem andere, und Spieler laufen durcheinander hindurch.
- **Schüsse** gehen einzeln hinaus (`netz.gd`), mit Startzahl für die Streuung. So fliegt jede Kugel überall gleich und macht dieselben Kleckse. Jede Figur hat ihren eigenen Vorrat an Kugeln.
- **Treffer** prüft der Rechner des Schützen, denn er sieht, worauf er zielt. Der Gastgeber zählt sie (`paintball.gd`, `_werten`) und sagt allen Bescheid. Figuren liegen dafür auf
  der Ebene `Mitspieler.EBENE_TREFFER`, die nur Kugeln und Zielstrahl beachten.
- **Regeln:** Drei Leben, der dritte Treffer wirft raus. 3 Sekunden liegen, Neustart weit weg von den anderen, 3 Sekunden Schutz (endet beim ersten eigenen Schuss). Wer zuerst 10 Treffer hat, gewinnt,
  nach 12 Sekunden beginnt die nächste Runde. Ohne gestartetes Paintball gibt ein Treffer nur Flecken.
- **Startplätze:** acht Stellen, je 163 bis 178 m Weg bis zum Gänseliesel, in `Paintball.PLAETZE`.
- **Kutschen:** Jeder hat eine, sie steht 2 m neben seinem Startplatz und zieht beim Neustart mit um. Passanten laufen um sie herum (`passanten.gd`, `umgehen`).
  Neue Startplätze prüft `tests/paintball.gd`, auch auf Platz für die Kutsche. Bilder von allen acht: `tests/kutsche_bilder.gd`.
- **Neues übers Netz:** Funktion mit `@rpc` in `netz.gd` oder `paintball.gd`. Danach `Netz.FASSUNG` um eins erhöhen, dann lehnt das Spiel ungleiche Fassungen mit einem Hinweis ab.
- Haben zwei nicht denselben Stand aus Git, kommt beim Beitreten ein Hinweis, gespielt werden kann trotzdem.
- **Anschlüsse:** UDP 19260 für die Runde, UDP 4576 für die Suche. Die Firewall des Gastgebers muss Godot hereinlassen, siehe `README.md`.
- **Tests:** `Godot --headless --path . res://tests/mehrspieler.tscn` (zwei Spiele, Verbindung) und `res://tests/paintball.tscn` (drei Spiele, eine ganze Runde), je unter einer Minute.
  Nacheinander starten, und es darf keine andere Runde auf dem Rechner laufen. Bilder und Bildrate zu viert: `tests/paintball_bilder.gd`.
- **Leistung:** zu viert mit Kutschen 75 FPS in Ruhe, 70, wenn alle dauernd schießen, mit 300 Klecksen, und 55 bis 64 mit rund 500 zerbrochenen Scheiben (1080p, RTX 4070 Laptop, die drei anderen nachgestellt).

## Spielarten

- Der Gastgeber wählt im Menü. `Paintball.arten` ist die Liste, `Paintball.art` die laufende. `paintball.gd` führt Vorlauf, Leben, Neustart und Sieg, die Spielart nur das, was bei ihr anders ist.
- **Neue Spielart:** Datei mit `extends Spielart`, Eintrag in `arten`, Zeichen in `bilder/`, danach `Netz.FASSUNG` erhöhen. Welche Funktionen man überschreiben kann, steht in `spielart.gd`.
- **Gänsejagd, 2 bis 4 Spieler:** Wer die Gans zusammen 60 Sekunden trägt, gewinnt. Mit Gans kann man nicht schießen und rennt langsamer, beim dritten Treffer entwischt sie.
  Nach 20 Sekunden im selben Haus zählt nichts mehr, bis man 2 Sekunden draußen war. Sie schnattert alle paar Sekunden, und alle 10 Sekunden zeigt die Karte, wo sie ist.
  Wer rausfliegt, lässt sie liegen: Bis er aus seiner Kutsche steigt (`Paintball.unterwegs`), kann er sie nicht greifen, denn beim Gastgeber steht er so lange noch am alten Ort.
  Außerhalb des Viertels zählt das Schild herunter: nach 4 Sekunden entwischt die Gans, nach 10 muss man zurück an den Start.
- **Mister X, am besten ab 3 Spielern** (`misterx.gd`): Einer flieht, die anderen warten 20 Sekunden und jagen dann bis zu 4 Minuten. Drei Treffer, und er ist gefangen. Alle 20 Sekunden
  erfahren die Jäger Straße und Ort, ein Schuss verrät ihn sofort, und über dem Kopf steht kein Name. Jeder ist einmal dran, wer am längsten durchhält, gewinnt.
  Gespielt wird 235 m um das Gänseliesel. Jäger steigen nah an der letzten Meldung neu ein, aber mindestens 70 m von ihm.
- **Kreisregel bei Mister X**, für alle gleich: Wer den Kreis verlässt, sieht sofort einen Countdown von 8 Sekunden (`HINAUS`). Danach steht er wieder an seinem letzten sicheren Ort im Kreis, Leben, Zeit und Rolle bleiben, ohne Schutz.
  Drinnen läuft die Uhr nur halb so schnell zurück (`ABKLINGEN`). Mister X wird ab 3 Sekunden jede Sekunde gemeldet, und beim Zurücksetzen erfahren die Jäger seinen Ort. Im Vorsprung, in der Pause und solange man liegt, läuft keine Uhr.
  Der Gastgeber zählt und merkt sich von jedem die letzten Orte (`_kreisregel()`, `_merken()`), der Rechner des Spielers zeigt an und sucht den neuesten Ort, an dem noch Platz ist (`_hinstellen()`).
- **Laternen an offenen Häusern** hängt `spielfeld.gd` erst auf, wenn man näher als 100 m kommt, vorher sind die Wände nicht geladen.
- **Viertel der Gänsejagd:** Jede Runde spielt in einem von acht (`Gaensejagd.VIERTEL`), 75 m um die Mitte. Neue sucht `tests/viertel_suchen.tscn`.
- **Tests:** `Godot --headless --path . res://tests/gaensejagd.tscn` und `res://tests/misterx.tscn` (je drei Spiele, nie zugleich mit den anderen Netztests). Bilder: `tests/gaensejagd_bilder.tscn`, `tests/misterx_bilder.tscn` mit Zielordner hinter `--`.

## Absturzprotokoll

- **Wo:** Windows `%APPDATA%\Godot\app_userdata\Göttingen 1926\absturz`, Mac `~/Library/Application Support/Godot/app_userdata/Göttingen 1926/absturz`. Je Spiel ein Ordner mit Datum und Uhrzeit.
- **`spiel.txt`** (`protokoll.gd`): jede Sekunde Bildrate, Ort, Straße, Blick, Tageszeit, Bildspeicher, neu gebaute Shader, Schüsse. Zeilen mit `*` sind Ereignisse wie Tür, Haus oder Menü.
  Endet die Datei nicht mit „Ende: normal beendet“, ist das Spiel abgestürzt. Die letzte Zeile ist höchstens rund eine Sekunde älter als der Absturz.
- **Nur Windows, nur über `Spiel starten.bat`:** `werkzeuge/waechter.ps1` läuft unsichtbar mit und schreibt `grafikkarte.csv` (Temperatur, Watt, Takt, Speicher, nur NVIDIA) und `strom.txt`.
  Nach einem Absturz sammelt er alles samt Windows-Meldungen und Godots Protokoll in **`bericht.txt`**, das dauert rund 30 Sekunden.
- Das Spiel startet dort mit `--accurate-breadcrumbs`: Hängt die Grafikkarte, nennt Godot genauer, was sie zuletzt gezeichnet hat. Das ändert den Ablauf in der Grafikkarte ein wenig.
  Bleiben die Abstürze damit aus, kann auch das ein Hinweis sein.
- Alles bleibt auf dem eigenen Rechner. Die letzten 12 Spiele bleiben liegen, Ordner mit Bericht immer.
- **Leistung:** kein messbarer Unterschied (Aula und Altes Rathaus, 1080p, RTX 4070 Laptop).

## Auf dem Mac

- **Einstellungen** stehen in `project.godot` mit der Endung `.macos`, Windows liest sie nicht. Das 3D-Bild wird in 0,4-facher Größe gerechnet und mit Apples MetalFX über mehrere Bilder hinweg hochgerechnet,
  dazu eine kleinere Schattenkarte und das indirekte Licht in halber Auflösung, seltener nachgerechnet. Mehr Kantenglättung verträgt MetalFX nicht.
- **Sichtblenden** (`sichtblenden.gd`): Die Grafikeinheit ist voll ausgelastet, der Prozessor kaum. Er sortiert deshalb vorher aus, was hinter Häusern liegt.
  Die Blenden stehen 0,5 m hinter der Wand, sonst verschwinden Fensterrahmen, die flach darauf sitzen. Im Haus sind sie aus.
  Gewinn: Jüdenstraße und Weender Straße 4 bis 6 ms je Bild, Markt kaum etwas.
- **Passanten** außerhalb des Blickfelds und weiter als 15 m weg werden nicht gezeichnet (`RUECKEN` in `passanten.gd`, auf allen Systemen). Spart rund 1,5 ms.
- **Gemessen am 01.01.2027** (MacBook Air M2 mit 8 Grafikkernen, 8 GB, macOS 15.8, 2940 mal 1782, am Netzteil, ohne VSync, stehende Kamera): Markt 34 FPS, Weender Straße 34, Rote Straße 31, Jüdenstraße 31 (nachts 30), Aula 36.
  Mit den Einstellungen vom 26.12. waren es am selben Tag 27 am Markt und 23 in der Jüdenstraße, ganz ohne Mac-Einstellungen 10 bis 12.
- **Wohin die Zeit geht** (Markt, 36 ms vor der Anpassung): 13 ms auch ohne Stadt, davon 5 bis 6 das Hochrechnen auf volle Bildschirmauflösung, 2,4 das Glühen und 3 das indirekte Licht. Die Sonnenschatten kosten 6 ms.
- **Verworfen:** MetalFX räumlich (5 ms schneller, flimmert aber doppelt so stark und malt Streifen auf Dächer), Ausgabe in 1920 statt 2940 (3 bis 4 FPS mehr, aber sichtbar weicher),
  Schattenkarte 2048, 4-facher Texturfilter, Lambert statt Burley und echtes Vollbild (kein nennenswerter Unterschied).
- **Schneller, aber flacher:** Mit `--rendering-method mobile` und `scaling_3d/mode.macos=3` waren es am 26.12. 45 bis 52 FPS (Skala 0,65 bis 0,5). Dafür fehlt das indirekte Licht, vor allem nachts und in Häusern.

## Tasten

WASD laufen, E am Fuß einer Leiter hinaufklettern, linke Maustaste schießen (halten für Schnellfeuer), rechte Maustaste (auf dem Mac auch Q) halten zum Zielen, zweimal schnell W (und halten) rennen, Shift halten zum Schleichen (geduckt und fast lautlos), Leertaste springen, F halten zum Befreien, wenn man feststeckt, V Ansicht, Mausrad oder zwei Finger auf dem Trackpad Abstand, T Tageszeit, E am Brunnen, an Haustüren und zum Hinausspringen am Fenster (im Haus gilt immer die Ego-Ansicht), F3 FPS, Esc Menü.
