# Figuren

| Datei | Inhalt |
|---|---|
| `spieler/` | Die vier Spielfiguren: `spieler.glb` mit Skelett und allen Bewegungen, dazu je Figur ein Farbbild. Bewegt von `spiel/koerper.gd` |
| `student.glb` | **Unbenutzt seit 25.12.2026**, die frühere Spielfigur: Körper der Spielfigur, Körperteile als einzelne Knoten (Rumpf, Arm_L, Ellbogen_L, Bein_L, Knie_L …), bewegt von `spiel/koerper.gd`. Das Hemd (`decaa4`) bekommt im Mehrspieler die Farbe des Spielers. `Kopf` ist nur noch ein leeres Gelenk |
| `kopf/` | **Unbenutzt seit 25.12.2026.** Kopf der früheren Spielfigur mit Joshuas Gesicht, Mimik und Haaren. `gesicht.gd` (Klasse `Gesicht`) lädt alles und hängt am Gelenk `Kopf` |
| `passanten.glb` | Neun Passanten: herr, bart, arbeiter, student, dame, marktfrau, sommer, junge, maedchen |
| `passant.gdshader` | Gehbewegung und Kleiderfarben (`FARBEN`) der Passanten |
| `werkstatt/` | Python-Skripte, aus denen die Figuren entstehen |

## Aussehen ändern

- **Nur Farben der Kleidung:** Liste `FARBEN` in `passant.gdshader`.
- **Hüte, Kleidung, Körperbau:** `werkstatt/passanten.py`, jede Figur ist ein Aufruf von `mensch(...)` am Ende.
  Danach `pip install bpy numpy` (einmalig) und `python3 figuren/werkstatt/passanten.py`.
- **Spielfigur:** siehe unten. `werkstatt/figur.py` baut nur noch die frühere.
- **Eigene Modelle aus Blender:** gehen auch. Für Passanten muss in der UV-Karte stehen, zu welchem
  Körperteil ein Punkt gehört, siehe Kopf von `passanten.py`.

Neue Passantenart: in `passanten.py` ergänzen und in `spiel/passanten.gd` in `ERWACHSEN` eintragen.
Maße: Figuren stehen im Ursprung, 1 Einheit = 1 Meter, Blick nach +Z in Godot.

## Spielfiguren (`spieler/`)

- **Eine Datei für alle vier:** gleicher Körper, gleiche Bewegungen, nur das Farbbild wechselt. Der Bart von Figur 2 ist eine Form (`Bart`). Zuordnung zur Spielerfarbe: `Koerper.FIGUR`.
- **Knochen** heißen wie in Godots `SkeletonProfileHumanoid`, dazu `Mantel…` und `Kette…`. Blick nach +Z, Ursprung zwischen den Füßen.
- **Bewegungen:** Stehen, Schultern, Laessig, Gehen, Rennen, Sprint, Zielen, Fenster, Fallen, Abrollen, Umfallen, Aussteigen. `Koerper` überblendet sie mit einem `AnimationTree`.
- **Beim Import muss „Remove Immutable Tracks“ aus sein,** sonst bleibt nach dem Rennen die Schuhspitze oben.
- **Kein Glanz auf dem Stoff** (`metallic_specular = 0`), sonst schimmern Hose und Mantelfutter im Umgebungslicht weißlich.
- **Quelle:** Blender-Dateien und Skripte liegen bei Joshua im Ordner `spielfigur_neu`, nicht im Projekt. Für Änderungen Joshua fragen.
- **Bilder von allen Bewegungen:** `tests/figuren_bilder.tscn`, Aufruf steht oben in der Datei.

## Kopf der früheren Spielfigur (`kopf/`)

- `Gesicht.new()` als Kind des Knotens `Kopf` reicht. Ursprung ist das Kopfgelenk, Blick nach +Z.
- Von allein: blinzeln, kleine Blicke. Mit `steht = true` läuft ab und zu die Aufnahme „Ruhe und Blick“.
- `spielen("2 Lachen")` spielt eine Aufnahme aus `mimik.json`: `1 Ruhe und Blick`, `2 Lachen`,
  `3 Starke Gefuehle`, `4 Sprechen`. Mit `true` als zweitem Wert läuft sie in Schleife.
- `form("JawOpen", 0.4)` setzt eine einzelne Form, Namen wie bei Apples ARKit. Ohne laufende Aufnahme
  klingt der Wert von selbst ab, zum Halten also jedes Bild neu setzen.
- Falten und Lidbogen rechnet `gesicht.gd` aus den Formen aus. Haare und Wimpern werfen absichtlich keinen
  Schatten, sonst liegen harte Striche auf der Stirn.
- Das Modell entsteht außerhalb dieses Projekts. Nicht von Hand ändern, sondern Joshua fragen.
- Es ist ein echtes Gesicht: nicht an fremde Dienste geben, nicht für andere Figuren oder Zwecke benutzen.
