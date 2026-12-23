# Figuren

| Datei | Inhalt |
|---|---|
| `student.glb` | Spielfigur, Körperteile als einzelne Knoten (Rumpf, Kopf, Arm_L, Ellbogen_L, Bein_L, Knie_L …), bewegt von `spiel/spieler.gd` |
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
