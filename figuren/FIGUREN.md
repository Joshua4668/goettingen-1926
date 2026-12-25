# Figuren

| Datei | Inhalt |
|---|---|
| `spieler/` | Die vier Spielfiguren: `spieler.glb` mit Skelett und allen Bewegungen, dazu je Figur ein Farbbild. Bewegt von `spiel/koerper.gd` |
| `passanten.glb` | Neun Passanten: herr, bart, arbeiter, student, dame, marktfrau, sommer, junge, maedchen |
| `passant.gdshader` | Gehbewegung und Kleiderfarben (`FARBEN`) der Passanten |
| `werkstatt/` | Python-Skripte, aus denen die Figuren entstehen |

## Aussehen ändern

- **Nur Farben der Kleidung:** Liste `FARBEN` in `passant.gdshader`.
- **Hüte, Kleidung, Körperbau:** `werkstatt/passanten.py`, jede Figur ist ein Aufruf von `mensch(...)` am Ende.
  Danach `pip install bpy numpy` (einmalig) und `python3 figuren/werkstatt/passanten.py`.
- **Spielfigur:** siehe unten.
- **Eigene Modelle aus Blender:** gehen auch. Für Passanten muss in der UV-Karte stehen, zu welchem
  Körperteil ein Punkt gehört, siehe Kopf von `passanten.py`.

Neue Passantenart: in `passanten.py` ergänzen und in `spiel/passanten.gd` in `ERWACHSEN` eintragen.
Maße: Figuren stehen im Ursprung, 1 Einheit = 1 Meter, Blick nach +Z in Godot.

## Spielfiguren (`spieler/`)

- **Eine Datei für alle vier:** gleicher Körper, gleiche Bewegungen, nur das Farbbild wechselt. Der Bart von Figur 2 ist eine Form (`Bart`). Zuordnung zur Spielerfarbe: `Koerper.FIGUR`.
- **Knochen** heißen wie in Godots `SkeletonProfileHumanoid`, dazu `Mantel…` und `Kette…`. Blick nach +Z, Ursprung zwischen den Füßen.
- **Bewegungen:** Stehen, Schultern, Laessig, Gehen, Rennen, Sprint, Hocken, Hockgang, Knien, Zielen, Fenster, Fallen, Abrollen, Umfallen, Aussteigen. `Koerper` überblendet sie mit einem `AnimationTree`.
- **Beim Import muss „Remove Immutable Tracks“ aus sein,** sonst bleibt nach dem Rennen die Schuhspitze oben.
- **Kein Glanz auf dem Stoff** (`metallic_specular = 0`), sonst schimmern Hose und Mantelfutter im Umgebungslicht weißlich.
- **Quelle:** Blender-Dateien und Skripte liegen bei Joshua im Ordner `spielfigur_neu`, nicht im Projekt. Für Änderungen Joshua fragen.
- **Bilder von allen Bewegungen:** `tests/figuren_bilder.tscn`, Aufruf steht oben in der Datei.
