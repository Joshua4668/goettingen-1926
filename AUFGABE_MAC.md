# Aufgabe: Göttingen 1926 auf dem Mac

Ziel: Das Spiel läuft auf einem MacBook Air von 2024 flüssig, erst direkt aus Godot, dann als fertige App. Unter Windows ändert sich dabei nichts.
Getestet wird auf dem echten Mac. Bis jetzt hat das Spiel noch niemand auf einem Mac gestartet.

## Für dich (einmalig, etwa eine halbe Stunde)

1. Einladung ins Repo annehmen: https://github.com/Joshua4668/goettingen-1926/invitations
2. [Godot 4.8 für macOS](https://godotengine.org/download/macos/) laden, die normale Version ohne .NET, und `Godot.app` in den Ordner „Programme“ ziehen. Einmal öffnen und bestätigen.
3. Im Terminal `xcode-select --install` ausführen (bringt Git mit) und [GitHub CLI](https://cli.github.com) installieren. Dann `gh auth login`, dort meldest du dich selbst an.
4. Repo holen, am besten nicht in einen Ordner, den iCloud abgleicht: `gh repo clone Joshua4668/goettingen-1926 ~/goettingen-1926`
5. Claude Code im Ordner `~/goettingen-1926` starten und schreiben: **„Lies AUFGABE_MAC.md und arbeite sie ab.“**

Ein kostenpflichtiges Apple-Konto brauchst du nicht. Netzteil anschließen, bevor gemessen wird.

---

## Für Claude

Lies zuerst `CLAUDE.md` und `STAND.md` und halte dich an den Ablauf dort. Eigener Branch: `name/mac-version`.
Dein Mensch ist nicht Joshua, also sind `karte/`, `werkzeuge/`, `.github/`, `.claude/`, `.gitignore` und `CLAUDE.md` tabu.
Ändern darfst du hier `project.godot`, `export_presets.cfg` (neu), `spiel/`, `README.md` und `STAND.md`.

Was unten „geprüft“ heißt, wurde am 24.12.2026 unter Windows mit Godot 4.8 ausprobiert. Alles andere ist eine Vermutung, die du auf dem Mac prüfst.

**Stand 26.12.2026 (MacBook Air M2):** Schritt 1 bis 3 sind erledigt, Ergebnisse in `spiel/SPIEL.md`, Abschnitt „Auf dem Mac“. Die 40 FPS am Markt sind mit dem schönen Bild nicht erreicht (28).
Offen sind die fertige App (Schritt 4), Cmd+Tab und Ton von Hand prüfen und der Mehrspieler mit Windows.

### 1. Starten und anschauen

- Gerät notieren: `sysctl -n machdep.cpu.brand_string hw.memsize; sw_vers -productVersion`. Vermutlich ist es ein M3. Keine Seriennummern ins Repo.
- `bash werkzeuge/pruefen.sh`. Der erste Import dauert ein paar Minuten. Godot wird unter `/Applications/Godot.app` von selbst gefunden.
- Spiel starten: `/Applications/Godot.app/Contents/MacOS/Godot --path .`. In der Ausgabe muss Metal mit Forward+ stehen. Shaderfehler und Warnungen notieren.
- Bilder machen und ansehen: `bash werkzeuge/foto.sh "Aula" foto.png 0`, dazu „Gänseliesel“ und „Rote Straße 25“, auch abends (1) und nachts (2).
  Auf fehlende Texturen, schwarze Flächen, Flackern, falsche Farben und fehlende Schatten achten.
- Dein Mensch läuft fünf Minuten selbst: Markt, ein Haus betreten, Wall, alle Tageszeiten mit T.

**Texturformat (auf einem M2 geprüft, 26.12.2026):** Godot 4.8 bleibt auf dem Mac beim selben Format wie unter Windows. Der Import ändert keine einzige `.import`-Datei,
`git status` bleibt sauber. Einen Filter oder ein `git restore` braucht es nicht.

### 2. Steuerung

- **Kameraabstand am Trackpad:** `spiel/spieler.gd` kennt nur das Mausrad. Zwei Finger auf dem Trackpad kommen auf dem Mac vermutlich als `InputEventPanGesture` an. Dann ergänzen, mit demselben Bereich (1,8 bis 6,0).
- F3 geht auf dem MacBook meist nur mit fn. Prüfen und im README erwähnen.
- Prüfen: Maus wird gefangen und mit Esc frei, zweimal schnell W rennt, Cmd+Tab und Vollbild funktionieren.

### 3. Bildrate

Messen, erst ohne jede Änderung:

```bash
mkdir -p /tmp/fps && cat > /tmp/fps/liste.json <<'JSON'
[
{"name": "markt", "von": [80, 10], "nach": [63.5, 7.2]},
{"name": "markt_nacht", "von": [80, 10], "nach": [63.5, 7.2], "zeit": 2},
{"name": "weender", "von": [68, -122], "nach": [76, -93]},
{"name": "rote_strasse", "von": [144.5, 21.2], "nach": [170, 11]},
{"name": "aula", "von": [267.9, -96.3], "nach": [258.3, -118.3]}
]
JSON
/Applications/Godot.app/Contents/MacOS/Godot --path . --windowed --resolution 1920x1080 --disable-vsync res://tests/rundgang.tscn -- /tmp/fps /tmp/fps/liste.json fps
```

- Stehen alle Werte bei genau 60, bremst die Bildschirmsynchronisation. Dann zählt nur, ob 60 gehalten werden.
- Im Spiel selbst wird in der vollen Auflösung des Displays gezeichnet, das kostet mehr als die Messung in 1080p. Deshalb zusätzlich im normalen Spiel mit F3 ablesen.
- Das Air hat keinen Lüfter und wird mit der Zeit langsamer. Am Ende nach zehn Minuten Spielen noch einmal messen, das ist der ehrliche Wert.
- **Ziel: 60 FPS, mindestens 40 am Markt im warmen Zustand.** Zum Vergleich: Eine RTX 4070 Laptop schafft in der Innenstadt 90 bis 127.

Reicht es nicht, Einstellungen in `project.godot` nur für den Mac setzen. Mit der Endung `.macos` gelten sie auf anderen Systemen nicht (Verfahren geprüft mit `.windows`).
Einzeln ausprobieren, jedes Mal messen und nur behalten, was wirklich hilft. Startwerte:

```ini
[rendering]
scaling_3d/mode.macos=3                                   ; MetalFX Spatial
scaling_3d/scale.macos=0.6                                ; 3D-Bild kleiner rechnen, Schrift bleibt scharf
anti_aliasing/quality/msaa_3d.macos=1                     ; 2x statt 4x
lights_and_shadows/directional_shadow/size.macos=4096     ; statt 8192
lights_and_shadows/directional_shadow/soft_shadow_filter_quality.macos=2
global_illumination/gi/use_half_resolution.macos=true
```

Der gemalte Stil muss erhalten bleiben: vorher und nachher ein Bild vom selben Ort vergleichen.
Das indirekte Licht (SDFGI) ist vermutlich der teuerste Posten, steht aber in `karte/karte.gd` und gehört Joshua. Reicht es ohne Eingriff dort nicht,
ein Issue mit dem Label `karte` anlegen, mit allen Messwerten und dem Wunsch nach einem Schalter dafür. Nicht zur Laufzeit umgehen.

### 4. Fertige App

- Exportvorlagen für 4.8 über „Editor > Exportvorlagen verwalten“ laden. Das ist ein großer Download, vorher deinen Menschen fragen.
- `export_presets.cfg` anlegen und mit einem Export testen:

```ini
[preset.0]

name="macOS"
platform="macOS"
runnable=true
export_filter="all_resources"
include_filter="*.bin"
exclude_filter="tests/*"
export_path="export/Goettingen 1926.app"

[preset.0.options]

application/bundle_identifier="de.goettingen1926.spiel"
codesign/codesign=1
notarization/notarization=0
```

```bash
mkdir -p export
/Applications/Godot.app/Contents/MacOS/Godot --headless --path . --export-release macOS "export/Goettingen 1926.app"
open "export/Goettingen 1926.app"
```

- **`include_filter="*.bin"` ist Pflicht (geprüft):** Ohne den Filter fehlen die Kacheldaten, und das Spiel startet mit „Cannot call method 'get_buffer' on a null value“ und einer fast leeren Stadt.
- `codesign=1` soll die eingebaute Ad-hoc-Signatur sein, im Editor „Built-in (ad-hoc only)“. Kurz dort nachsehen.
- Verlangt der Export ETC2/ASTC, `textures/vram_compression/import_etc2_astc=true` nur lokal unter `[rendering]` setzen und **nicht committen**.
  Die Zeile darf nur zusammen mit den `.import`-Dateien der Karte ins Repo, und die kann nur Joshua hochladen. Sag es ihm im Issue.
- Selbst gebaut startet die App auf diesem Mac ohne Weiteres. Heruntergeladen auf einem anderen Mac muss man sie einmal unter „Systemeinstellungen > Datenschutz & Sicherheit“ mit „Dennoch öffnen“ freigeben.
- Die App bleibt im Ordner `export/` (steht in `.gitignore`). **Nicht weitergeben oder irgendwo hochladen**, ohne Joshua zu fragen.

### 5. Abschließen

Fertig ist es, wenn alle Punkte stimmen:

- [ ] Spiel startet auf dem Mac aus Godot und als App ohne Fehler, die Stadt ist vollständig
- [ ] Trackpad, Maus und Tasten funktionieren
- [ ] FPS vorher und nachher, kalt und nach zehn Minuten, mit Gerät und macOS-Version in `STAND.md`
- [ ] Im Pull Request keine Dateien aus `karte/`, und in `project.godot` nur Zeilen mit `.macos`
- [ ] README: kurzer Absatz „Auf dem Mac“ (Installation, fn+F3)
- [ ] Eintrag in `STAND.md`, und `AUFGABE_MAC.md` ist gelöscht

Danach übernehmen, wie in `CLAUDE.md` Schritt 6 beschrieben. `bash werkzeuge/pruefen.sh lauf` ist hier nicht nötig, außer du änderst Bewegung oder Kollision. Es braucht den Befehl `timeout`, den macOS nicht mitbringt.

**Nicht Teil der Aufgabe:** der Mehrspieler. Fällt dir dafür etwas auf, unter „Als Nächstes“ in `STAND.md` notieren.
