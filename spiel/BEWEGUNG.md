# Bewegung und Animation der Spielfigur: Plan und fertige Bausteine

Für alle drei und jedes Claude. Stand 25.12.2026. **Die Schritte 1 bis 3 und 5 sind gebaut,** mit eigenen Bewegungen statt der Bibliothek. Gehört zum Plan in `PAINTBALL.md`.

**Wunsch von Joshua:** schneller, und eine richtig coole Animation. Vorher fühlte es sich sehr langsam und unecht an.

## Woran es lag

- **Normal war Gehen:** Mit W ging die Figur 2,6 m/s, schneller nur mit zweimal W.
- **Die Füße rutschten beim Gehen,** gemessen 24 % des Tempos, beim Rennen nur 7 %. Eine frühere Fassung dieser Datei nannte 42 und 33 %, das war falsch gerechnet.
- **Es gibt keine echte Animation:** Zehn Körperteile schwingen nach einer Formel, ohne Skelett. Seit 25.12.2026 hat die Figur eins.

## Schritt 1, gebaut in `spieler.gd`

Gemessen mit `tests/schritte.gd`:

| | vorher | jetzt | Fuß rutscht jetzt |
|---|---|---|---|
| Langsam gehen, Strg halten | – | 2,0 m/s | 6 % |
| Laufen mit W | 2,6 m/s | 5,0 m/s | 2 % |
| Rennen, zweimal W | 6,0 m/s | 7,5 m/s | 2 % |
| Im Haus höchstens | 6,0 m/s | 3,5 m/s | 5 % |

- Die Beine schwingen so schnell, wie es das Tempo verlangt. Neues Tempo: nur die Zahlen oben in `spieler.gd` und `koerper.gd` ändern. Wie weit ein Doppelschritt reicht, steht in `Koerper.WEITE`.
- Dazu Vorlage beim Rennen, Neigen in Kurven, eigene Haltung in der Luft, Einfedern beim Landen. Rückwärts laufen auch die Beine rückwärts.
- Beim Rennen weitet sich der Blick von 68 auf 76 Grad und die Kamera fällt etwas zurück. Für das Zielen setzt die Waffe `spieler.visier` auf ihren Blickwinkel, 0 heißt kein Zielen.

## Fertige Bausteine

Lizenz und Pflege am 24.12.2026 nachgesehen, **noch keiner in unserem Projekt ausprobiert.**

| Baustein | Lizenz | Urteil |
|---|---|---|
| [Universal Animation Library 1](https://quaternius.itch.io/universal-animation-library) und [2](https://quaternius.itch.io/universal-animation-library-2) von Quaternius | CC0 | **Nehmen.** Fertige Bewegungen für ein menschliches Skelett, auch für Godot. Teil 1: Laufen in acht Richtungen, Joggen, Sprinten, Waffen, Sterben. Teil 2 gratis unter anderem Rutschen, Hochklettern (1 m), Rückstoß. Je ein Teil ist kostenlos (45 und 42 Stück), alles kostet je 14,99 Dollar |
| In Godot 4.8 eingebaut: `AnimationTree`, `RetargetModifier3D`, `TwoBoneIK3D`, `LookAtModifier3D`, `SpringBoneSimulator3D` | Godot | **Nehmen.** Übergänge zwischen Bewegungen, Füße auf Stufen und Bordstein, Zielen mit dem Oberkörper, wippende Kleidung |
| [3D Player Controller](https://github.com/kirbycope/godot-3d-player-controller-addon) für Godot 4.8 | MIT | **Lesen, nicht einbauen.** Sehr nah an unserem Bedarf, bringt aber Inventar, Zauber und Steam mit. Seine Bewegungen stammen von Mixamo und fallen nicht unter MIT |
| [Third-Person Controller von GDQuest](https://github.com/gdquest-demos/godot-4-3d-third-person-controller) | Code MIT, Figuren CC-BY-NC-SA | **Lesen.** Gute Vorlage für Zielen und Schießen über die Schulter. Figuren nicht übernehmen |
| [Motion Matching](https://github.com/GuilhermeGSousa/godot-motion-matching) | MIT | **Jetzt nicht.** Sieht am echtesten aus, braucht aber sehr viele Aufnahmen und ist noch in Entwicklung |
| [Port von Unreals Beispiel](https://github.com/mrqasuka/godot-motion-matching) | Code MIT | **Nicht nehmen.** Die Bewegungen muss man aus Unreal holen, für sie gelten die Bedingungen von Epic |
| [Expresso Character Controller](https://github.com/expressobits/character-controller) | MIT | **Nicht nötig.** Steuert nur das Laufen, das kann `spieler.gd` schon |

Offen: Welche Waffenbewegungen im kostenlosen Teil stecken, steht nicht auf der Seite. Vor dem Kauf erst den kostenlosen Teil ausprobieren.

## Was dafür umgebaut werden musste

Erledigt am 25.12.2026, Aufbau der neuen Figur in `figuren/FIGUREN.md`. So war es geplant:

- **Die Figur braucht ein Skelett.** Alle fertigen Bewegungen setzen eins voraus. In `figuren/werkstatt/figur.py` bekommt jedes Körperteil einen Knochen mit den Namen aus
  Godots `SkeletonProfileHumanoid`. Hände, Füße, Hals und ein geteilter Rumpf kommen dazu, sonst wirkt es steif.
- **Der Kopf bleibt:** `Gesicht` hängt danach am Kopfknochen statt am Gelenk `Kopf`.
- **Selbst machen:** durchs Fenster quetschen. Klettern und Rutschen aus Teil 2 sind ein guter Anfang.
- **Passanten** behalten ihren Shader. Das Ausweichen wird dort gebaut, siehe `PAINTBALL.md`.
- **Mehrspieler:** Übers Netz gehen nur Ort, Blickrichtung und Zustand (läuft, zielt, klettert). Jeder Rechner spielt die Bewegung selbst ab.

## Reihenfolge

| Schritt | Inhalt | Größe |
|---|---|---|
| 1 | Tempo, Blickwinkel und passende Schrittlänge mit der heutigen Figur | erledigt |
| 2 | Skelett für die Figur, Gehen, Rennen, Sprinten | erledigt, eigene Bewegungen |
| 3 | Zielen und Schießen im Laufen, Landen, Abrollen | erledigt, ein eigener Absprung fehlt |
| 4 | Füße auf Stufen, seitwärts laufen | offen. Neigen in Kurven und wehender Mantel sind da |
| 5 | Durchs Fenster quetschen | erledigt |

