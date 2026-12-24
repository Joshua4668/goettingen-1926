# Aufbau des Spiels

Was als Nächstes gebaut werden soll (Paintball), steht in `PAINTBALL.md`, schnellere Bewegung und Animationen in `BEWEGUNG.md`.

| Datei | Aufgabe |
|---|---|
| `start.tscn` | Startszene, enthält nur `welt.gd` |
| `welt.gd` | Setzt Karte, Spieler, Passanten und Anzeige zusammen, wertet Tasten aus |
| `spieler.gd` | Laufen, Springen, Kamera, Bewegung der Spielfigur |
| `waffe.gd` | Abzug, Zielen, Trommel mit 50 Schuss und Nachladen (R), Haltung der Waffe, Fadenkreuz. Meldet jeden Schuss mit `geschossen`, Klicken und Ladegeräusche mit `geraeusch` |
| `farbkugel.gd` | Alle fliegenden Kugeln: `schuss(ort, richtung, farbe, start, streuung)`, meldet Treffer mit dem Signal `getroffen` |
| `klecks.gd` | Farbflecken mit kleiner Delle: `klecks(ort, normale, farbe, start)`, höchstens 150, danach verschwindet der älteste |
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
- Die Arme an der Waffe richtet `_in_den_haenden()` aus. Bekommt die Figur ein Skelett, fällt das weg.
- **Test:** `Godot --headless --fixed-fps 60 --path . res://tests/schiessen.tscn`, ohne `--headless` mit echten Mausklicks. Bilder und Bildrate: `tests/schiessen_bilder.gd`, Film mit Ton: `tests/schiessen_film.gd`.
- **Leistung:** Bildrate im Dauerfeuer mit 135 Klecksen im Bild fast unverändert (82 und 80 FPS, Jüdenstraße, 1080p, RTX 4070 Laptop).

## Tasten

WASD laufen, linke Maustaste schießen (halten für Schnellfeuer), rechte Maustaste halten zum Zielen, zweimal schnell W (und halten) rennen, Strg langsam gehen, Leertaste springen, V Ansicht, Mausrad Abstand, T Tageszeit, E am Brunnen und an Haustüren (im Haus gilt immer die Ego-Ansicht), F3 FPS, Esc Maus.
