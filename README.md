# Göttingen 1926

Begehbare Göttinger Innenstadt um 1926 als Godot-Spiel im gemalten Stil.

**Was zuletzt passiert ist, steht in [STAND.md](STAND.md).**

## Mitmachen

1. Einladung von Joshua annehmen (Mail von GitHub oder https://github.com/notifications).
2. [Godot 4.8](https://godotengine.org/download) laden, die normale Version ohne .NET. Dazu [Git](https://git-scm.com/downloads).
3. Repo holen, am einfachsten mit [GitHub Desktop](https://desktop.github.com) oder:
   `git clone https://github.com/Joshua4668/goettingen-1926.git`
4. Im Projektordner doppelklicken: **`Spiel starten.bat`** (Windows) oder **`Spiel starten.command`** (Mac). Das holt den neuesten Stand von `main` und startet das Spiel.
   Beim ersten Mal dauert es ein paar Minuten. Liegen eigene Änderungen im Ordner oder steht er auf einem anderen Branch, startet dieser Stand, geholt wird dann nichts.
5. Zum Bauen: Godot öffnen, „Importieren“, `project.godot` wählen, dann F5.

## Mit Claude arbeiten

Claude Code im Projektordner starten oder das Repo in Claude auswählen, dann einfach sagen, was du bauen willst.
Claude liest `CLAUDE.md` von selbst: Es holt den neuesten Stand, erzählt dir, was die anderen gemacht haben,
arbeitet auf einem eigenen Branch, prüft das Spiel und trägt deine Änderung in `STAND.md` ein.

## Wer darf was

- **Spiel (`spiel/`) und Figuren (`figuren/`):** alle.
- **Karte (`karte/`):** nur Joshua. Wünsche bitte als Issue mit dem Label `karte`.

## Steuerung

WASD laufen, zweimal schnell W (und halten) rennen, Leertaste springen, F gedrückt halten befreit dich, wenn du feststeckst, V Ansicht wechseln, Mausrad Kameraabstand, T Tageszeit,
E am Brunnen, F3 FPS, Esc Menü.

**Auf dem Mac:** Shift geht langsam (Strg und Klick wäre dort ein Rechtsklick), zwei Finger auf dem Trackpad ändern den Kameraabstand, für F3 meist fn dazu drücken. Gleichzeitig
zielen und schießen geht am besten mit einer Maus.

## Zusammen spielen

Alle brauchen denselben Stand (mit `Spiel starten` oder `git pull`) und dasselbe WLAN. Einer klickt „Runde im WLAN eröffnen“, bei den anderen erscheint sie im Menü unter „Offene Runden“.
Sind alle da, startet der Gastgeber mit Esc im Menü das Paintball: Ein Treffer reicht, wer zuerst zehn hat, gewinnt.

Taucht sie nicht auf oder antwortet der Gastgeber nicht:

- **Firewall beim Gastgeber (Windows):** Windows-Sicherheit > Firewall und Netzwerkschutz > Zugriff von App durch Firewall zulassen > Einstellungen ändern. Bei allen Einträgen zu
  Godot „Privat“ und „Öffentlich“ anhaken. Beim Mac fragt das System beim ersten Mal, dort „Erlauben“.
- **Adresse eintippen:** Der Gastgeber sieht seine Adresse mit Esc im Menü.
- **Gastnetz:** Dort dürfen sich Geräte oft nicht sehen. Normales WLAN oder einen Handy-Hotspot nehmen.

## Quellen, müssen im Spiel genannt werden
- Gebäude und Gelände: LGLN (Gebäude CC BY 4.0, https://creativecommons.org/licenses/by/4.0/), bearbeitet
- Straßen und Bäume: © OpenStreetMap-Mitwirkende, ODbL
- Schriften auf den Schildern: UnifrakturMaguntia, Federo, League Gothic, Old Standard (SIL OFL)
