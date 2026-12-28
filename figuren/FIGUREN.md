# Figuren

| Datei | Inhalt |
|---|---|
| `spieler/` | Die vier Spielfiguren: `spieler.glb` mit Skelett und allen Bewegungen, dazu je Figur ein Farbbild. Bewegt von `spiel/koerper.gd` |
| `leute_mann`, `leute_alter`, `leute_frau`, `leute_kind` | Die Passanten: je Grundfigur eine `.glb` mit Skelett, Bewegungen und allen Leuten, dazu ein Farbbild und eine Maske zum Einfärben |
| `passant.gdshader` | Bewegt die Passanten und färbt Stoff (`STOFFE`), Hosen und Röcke (`HOSEN`) und Haare (`HAARE`) |
| `werkstatt/gemalt/` | Python-Skripte, aus denen die Passanten entstehen |

## Passanten

21 Leute aus vier Grundfiguren. Die Kleider sind aus einem gemalten Kleiderbild geschneidert, Gesichter und Körper leicht verändert:

| Grundfigur | Leute |
|---|---|
| `mann` | bauer, knecht, student, student_brille, arbeiter, herr, baecker |
| `alter` | professor, professor_hut, altbauer, buerger, wirt |
| `frau` | baeuerin, marktfrau, studentin, dame, buergerin |
| `kind` | junge, lausbub, maedchen, maedchen_rot |

- **Wer wie oft läuft:** `ERWACHSEN` und `KINDER` in `spiel/passanten.gd`. Die Karte nennt für stehende Leute nur grobe Arten, `STEHEND` übersetzt sie.
- **Nur Farben:** Listen in `passant.gdshader`. Ein Eintrag mit Alpha 0 lässt die gemalte Farbe.
- **Neue Person oder andere Kleidung:** eine Zeile in `LEUTE` in `werkstatt/gemalt/leute.py` (Gesicht, Jacke, Rock, Schürze, Hut, Bart, Gepäck).
  Danach einmalig `pip install bpy numpy scipy pillow` und `python3 figuren/werkstatt/gemalt/bauen.py` (dauert unter einer Minute), dann in `spiel/passanten.gd` eintragen.
  Trägt sie einen Korb oder Bücher im Arm (`korb`) oder etwas auf der Schulter (`schulter`), gehört sie dort auch in `TRAGEN`.
- **Neues Kleidungsstück:** Ausschnitt aus `kleider.jpg` in `KLEID` in `schneider.py`.
- **Ansehen:** `tests/passanten_bilder.tscn` stellt alle auf, Aufruf steht oben in der Datei.
- **Technik:** Gezeichnet wird mit MultiMesh, das kein Skelett kennt. `spiel/passanten.gd` schreibt beim Start alle Knochenmatrizen in ein Bild, der Shader liest sie daraus.
  Je Person gibt es eine feine Figur (`_nah`, rund 10 000 Dreiecke) und eine einfache ab 20 m (`_fern`, 2600).
- **Schrittlänge:** Ändert sich der Gang, meldet `bauen.py` neue Werte für `SCHRITT` in `spiel/passanten.gd`, sonst rutschen die Füße.

Maße: Figuren stehen im Ursprung, 1 Einheit = 1 Meter, Blick nach +Z in Godot.

## Spielfiguren (`spieler/`)

- **Eine Datei für alle vier:** gleicher Körper, gleiche Bewegungen, nur das Farbbild wechselt. Der Bart von Figur 2 ist eine Form (`Bart`). Zuordnung zur Spielerfarbe: `Koerper.FIGUR`.
- **Knochen** heißen wie in Godots `SkeletonProfileHumanoid`, dazu `Mantel…` und `Kette…`. Blick nach +Z, Ursprung zwischen den Füßen.
- **Bewegungen:** Stehen, Schultern, Laessig, Gehen, Rennen, Sprint, Hocken, Hockgang, Knien, Zielen, Fenster, Fallen, Abrollen, Umfallen, Aussteigen. `Koerper` überblendet sie mit einem `AnimationTree`.
- **Beim Import muss „Remove Immutable Tracks“ aus sein,** sonst bleibt nach dem Rennen die Schuhspitze oben.
- **Kein Glanz auf dem Stoff** (`metallic_specular = 0`), sonst schimmern Hose und Mantelfutter im Umgebungslicht weißlich.
- **Quelle:** Blender-Dateien und Skripte liegen bei Joshua im Ordner `spielfigur_neu`, nicht im Projekt. Für Änderungen Joshua fragen.
- **Bilder von allen Bewegungen:** `tests/figuren_bilder.tscn`, Aufruf steht oben in der Datei.
