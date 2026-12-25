# Figuren

| Datei | Inhalt |
|---|---|
| `student.glb` | Körper der Spielfigur, Körperteile als einzelne Knoten (Rumpf, Arm_L, Ellbogen_L, Bein_L, Knie_L …), bewegt von `spiel/koerper.gd`. Das Hemd (`decaa4`) bekommt im Mehrspieler die Farbe des Spielers. `Kopf` ist nur noch ein leeres Gelenk |
| `kopf/` | Kopf der Spielfigur mit Joshuas Gesicht, Mimik und Haaren. `gesicht.gd` (Klasse `Gesicht`) lädt alles und hängt am Gelenk `Kopf` |
| `passanten.glb` | Neun Passanten: herr, bart, arbeiter, student, dame, marktfrau, sommer, junge, maedchen |
| `passant.gdshader` | Gehbewegung und Kleiderfarben (`FARBEN`) der Passanten |
| `werkstatt/` | Python-Skripte, aus denen die Figuren entstehen |

## Aussehen ändern

- **Nur Farben der Kleidung:** Liste `FARBEN` in `passant.gdshader`.
- **Hüte, Kleidung, Körperbau:** `werkstatt/passanten.py`, jede Figur ist ein Aufruf von `mensch(...)` am Ende.
  Danach `pip install bpy numpy` (einmalig) und `python3 figuren/werkstatt/passanten.py`.
- **Spielfigur:** `werkstatt/figur.py`, danach `python3 figuren/werkstatt/figur.py`.
- **Eigene Modelle aus Blender:** gehen auch. Für Passanten muss in der UV-Karte stehen, zu welchem
  Körperteil ein Punkt gehört, siehe Kopf von `passanten.py`.

Neue Passantenart: in `passanten.py` ergänzen und in `spiel/passanten.gd` in `ERWACHSEN` eintragen.
Maße: Figuren stehen im Ursprung, 1 Einheit = 1 Meter, Blick nach +Z in Godot.

## Kopf der Spielfigur (`kopf/`)

- `Gesicht.new()` als Kind des Knotens `Kopf` reicht. Ursprung ist das Kopfgelenk, Blick nach +Z.
- Von allein: blinzeln, kleine Blicke. Mit `steht = true` läuft ab und zu die Aufnahme „Ruhe und Blick“.
- `spielen("2 Lachen")` spielt eine Aufnahme aus `mimik.json`: `1 Ruhe und Blick`, `2 Lachen`,
  `3 Starke Gefuehle`, `4 Sprechen`. Mit `true` als zweitem Wert läuft sie in Schleife.
- `form("JawOpen", 0.4)` setzt eine einzelne Form, Namen wie bei Apples ARKit. Ohne laufende Aufnahme
  klingt der Wert von selbst ab, zum Halten also jedes Bild neu setzen.
- Falten und Lidbogen rechnet `gesicht.gd` aus den Formen aus. Haare und Wimpern werfen absichtlich keinen
  Schatten, sonst liegen harte Striche auf der Stirn.
- Das Modell entsteht außerhalb dieses Projekts. Nicht von Hand ändern, sondern Joshua fragen.
- Es ist ein echtes Gesicht: nicht an fremde Dienste geben, nicht für andere Figuren oder Zwecke benutzen. Einzige Ausnahme: Im Mehrspieler tragen es vorerst alle Spieler, bis es eigene Köpfe gibt.
