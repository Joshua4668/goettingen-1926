# Aufbau des Spiels

Was als Nächstes gebaut werden soll (Paintball), steht in `PAINTBALL.md`, schnellere Bewegung und Animationen in `BEWEGUNG.md`.

| Datei | Aufgabe |
|---|---|
| `spiel.tscn`, `spiel.gd` | Startszene des Spiels: lädt `start.tscn` und legt das Menü darüber |
| `start.tscn` | Die Welt ohne Menü, enthält nur `welt.gd`. Damit arbeiten auch alle Tests |
| `welt.gd` | Setzt Karte, Spieler, Passanten und Anzeige zusammen, wertet Tasten aus |
| `menue.gd` | Startmenü und Pause mit Esc: allein spielen, Runde eröffnen, beitreten. Merkt sich Name und Farbe |
| `netz.gd` | Mehrspieler: Runde eröffnen, finden, beitreten, Türen und Tageszeit abgleichen |
| `mitspieler.gd` | Eine Figur im Netz: verschickt den eigenen Stand, spielt den der anderen ab |
| `paintball.gd` | Regeln der Runde: Vorlauf, Treffer, Neustart, Schutz, Punkte, Sieg. Zahlen und Startplätze stehen oben |
| `farbschleier.gd` | Farbspritzer auf dem Bildschirm, wenn man getroffen ist |
| `spieler.gd` | Tasten, Laufen, Springen, Kamera des eigenen Spielers |
| `befreien.gd` | F gedrückt halten: Wer feststeckt, steht wieder auf seinem eigenen Weg, meist zwei bis drei Meter zurück |
| `koerper.gd` | Die sichtbare Figur: Schritte, Haltung der Waffe, Hemdfarbe. Für eigene Figur und Mitspieler dieselbe |
| `waffe.gd` | Abzug, Zielen, Trommel mit 50 Schuss und Nachladen (R), Haltung der Waffe, Fadenkreuz. Meldet jeden Schuss mit `geschossen`, Klicken und Ladegeräusche mit `geraeusch` |
| `farbkugel.gd` | Alle fliegenden Kugeln: `schuss(ort, richtung, farbe, start, streuung)`, meldet Treffer mit dem Signal `getroffen` |
| `klecks.gd` | Farbflecken mit kleiner Delle: `klecks(ort, normale, farbe, start)`, höchstens 300, danach verschwindet der älteste |
| `kruemel.gd` | Farbtropfen und Sprühnebel beim Treffer |
| `bilder/`, `werkstatt/klecks.py` | Bilder der Kleckse und das Skript, das sie malt |
| `klang.gd`, `klang/`, `werkstatt/klang.py` | Geräusche: `spielen(name)` an der eigenen Waffe, `klecks(ort)` in der Welt. Eigener Tonkanal „Waffe“ mit Zimmerhall und Lautstärkegrenze. Das Skript mischt die Klänge aus `werkstatt/klang_roh/` |
| `passanten.gd` | Wer wo läuft, Anzahl in `GEHER` (Tag) und `FREI` (Nacht) |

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
- Die Arme an der Waffe richtet `Koerper.waffe_halten()` aus. Bekommt die Figur ein Skelett, fällt das weg.
- **Test:** `Godot --headless --fixed-fps 60 --path . res://tests/schiessen.tscn`, ohne `--headless` mit echten Mausklicks. Bilder und Bildrate: `tests/schiessen_bilder.gd`, Film mit Ton: `tests/schiessen_film.gd`.
- **Leistung:** Bildrate im Dauerfeuer mit 135 Klecksen im Bild fast unverändert (82 und 80 FPS, Jüdenstraße, 1080p, RTX 4070 Laptop).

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
- **Regeln:** Ein Treffer reicht, 3 Sekunden liegen, Neustart weit weg von den anderen, 2 Sekunden Schutz (endet beim ersten eigenen Schuss). Wer zuerst 10 Treffer hat, gewinnt,
  nach 12 Sekunden beginnt die nächste Runde. Ohne gestartetes Paintball gibt ein Treffer nur Flecken.
- **Startplätze:** acht Stellen, je 163 bis 178 m Weg bis zum Gänseliesel, in `Paintball.PLAETZE`.
- **Neues übers Netz:** Funktion mit `@rpc` in `netz.gd` oder `paintball.gd`. Danach `Netz.FASSUNG` um eins erhöhen, dann lehnt das Spiel ungleiche Fassungen mit einem Hinweis ab.
- Haben zwei nicht denselben Stand aus Git, kommt beim Beitreten ein Hinweis, gespielt werden kann trotzdem.
- **Anschlüsse:** UDP 19260 für die Runde, UDP 4576 für die Suche. Die Firewall des Gastgebers muss Godot hereinlassen, siehe `README.md`.
- **Tests:** `Godot --headless --path . res://tests/mehrspieler.tscn` (zwei Spiele, Verbindung) und `res://tests/paintball.tscn` (drei Spiele, eine ganze Runde), je unter einer Minute.
  Nacheinander starten, und es darf keine andere Runde auf dem Rechner laufen. Bilder und Bildrate zu viert: `tests/paintball_bilder.gd`.
- **Leistung:** zu viert 77 FPS in Ruhe und 77, wenn alle dauernd schießen, mit 300 Klecksen (1080p, RTX 4070 Laptop, die drei anderen nachgestellt).

## Tasten

WASD laufen, linke Maustaste schießen (halten für Schnellfeuer), rechte Maustaste halten zum Zielen, zweimal schnell W (und halten) rennen, Strg langsam gehen, Leertaste springen, F halten zum Befreien, wenn man feststeckt, V Ansicht, Mausrad Abstand, T Tageszeit, E am Brunnen und an Haustüren (im Haus gilt immer die Ego-Ansicht), F3 FPS, Esc Menü.
