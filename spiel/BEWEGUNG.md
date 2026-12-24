# Bewegung und Animation der Spielfigur: Plan und fertige Bausteine

Für alle drei und jedes Claude. Stand 24.12.2026. **Es ist noch nichts davon gebaut.** Gehört zum Plan in `PAINTBALL.md`.

**Wunsch von Joshua:** schneller, und eine richtig coole Animation. Heute fühlt es sich sehr langsam und unecht an.

## Woran es liegt

- **Normal ist Gehen:** Mit W geht die Figur 2,6 m/s. Die 6 m/s gibt es nur mit zweimal schnell W.
- **Die Füße rutschen:** Beine und Tempo passen nicht zusammen, nachgerechnet aus `spieler.gd`:

| | Weg je Schrittzyklus | so weit reichen die Beine | rutscht | passendes Tempo |
|---|---|---|---|---|
| Gehen | 2,92 m | 1,69 m | 42 % | 1,5 m/s |
| Rennen | 3,93 m | 2,64 m | 33 %, ein Teil davon ist beim Rennen normal, weil man kurz in der Luft ist | 4,0 m/s |

- **Es gibt keine Animation:** Zehn Körperteile schwingen nach einer Sinuskurve, ohne Skelett. Rückwärts und seitwärts sehen in der Ego-Ansicht aus wie vorwärts.
  Anlaufen, Bremsen, Landen und Neigen in Kurven fehlen.

## Vorschlag für das Tempo

Zum Ausprobieren, die Zahlen sind geschätzt und müssen sich im Spiel gut anfühlen.

| | heute | Vorschlag |
|---|---|---|
| Laufen mit W | 2,6 m/s | 5,0 m/s |
| Rennen | 6,0 m/s | 7,5 m/s |
| Langsam gehen, neue Taste | – | 2,0 m/s |
| Im Haus | wie draußen | höchstens 3,5 m/s |

- Beim Rennen den Blickwinkel leicht weiten und die Kamera etwas nachziehen lassen. Das macht viel vom Gefühl aus.
- Der Weg vom Geismartor zur Mitte dauert mit 7,5 m/s rund 70 statt 87 Sekunden.
- Danach `bash werkzeuge/pruefen.sh lauf`: Schneller heißt, dass man eher an Ecken, Treppen und Türen hängen bleibt.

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

## Was dafür umgebaut werden muss

- **Die Figur braucht ein Skelett.** Alle fertigen Bewegungen setzen eins voraus. In `figuren/werkstatt/figur.py` bekommt jedes Körperteil einen Knochen mit den Namen aus
  Godots `SkeletonProfileHumanoid`. Hände, Füße, Hals und ein geteilter Rumpf kommen dazu, sonst wirkt es steif.
- **Der Kopf bleibt:** `Gesicht` hängt danach am Kopfknochen statt am Gelenk `Kopf`.
- **Selbst machen:** durchs Fenster quetschen. Klettern und Rutschen aus Teil 2 sind ein guter Anfang.
- **Passanten** behalten ihren Shader. Das Ausweichen wird dort gebaut, siehe `PAINTBALL.md`.
- **Mehrspieler:** Übers Netz gehen nur Ort, Blickrichtung und Zustand (läuft, zielt, klettert). Jeder Rechner spielt die Bewegung selbst ab.

## Reihenfolge

| Schritt | Inhalt | Größe |
|---|---|---|
| 1 | Tempo, Blickwinkel und passende Schrittlänge mit der heutigen Figur | klein, sofort spürbar |
| 2 | Skelett für die Figur, Laufen und Rennen aus der Bibliothek | mittel |
| 3 | Zielen und Schießen im Laufen, Springen, Landen, Abrollen | mittel |
| 4 | Füße auf Stufen, Neigen in Kurven, wippende Kleidung | klein |
| 5 | Durchs Fenster quetschen | mittel |

Schritt 1 und 2 sollten vor der Waffe kommen, weil Zielen und Schießen auf dem Skelett aufbauen.
