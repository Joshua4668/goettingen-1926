# Große Gebäude von innen: gemeinsamer Auftrag

Joshuas Wunsch: Die großen Gebäude der Stadt sind begehbar und innen schön ausgestaltet, um 1926, gemalt, warm, gemütlich, leicht filmisch
(`karte/werkstatt/grafik_neu/BILDREZEPT.md`). **Weniger ist mehr:** wenige große, gut proportionierte Räume, nicht vollstellen.
Außen bleibt alles, wie es ist.

## Wer macht was

| Sitzung | Branch (genauer Name kommt von der App) | Gebäude (`<name>`) |
|---|---|---|
| Haupt | `joshua/karte-grosse-innenraeume` | Unterbau, Türen, Stadtbau, Zusammenführen, `main` |
| Hauptsitzung | `joshua/karte-grosse-innenraeume` | `aula` |
| Hauptsitzung | `joshua/karte-grosse-innenraeume` | `auditorium` |
| Kirchen | `joshua/karte-gross-kirchen` | `johannis`, `jacobi`, `albani`, `marien`, `michael`, `synagoge` |
| Säle | `joshua/karte-gross-saele` | `rathaus`, `mensa`, `theater`, `reitstall`, `pauliner` |

Jede Sitzung schreibt nur ihre eigenen Dateien: `karte/werkstatt/gross/bau_<name>.py`, `karte/innen/gross/stoffe_<name>.json`,
`karte/innen/gross/bilder/<name>_*.webp`, das Gebaute `karte/innen/gross/<name>*` und eine Notiz `karte/werkstatt/gross/notiz_<sitzung>.md`.
Gemeinsames (`halle.py`, `bau.py`, `licht.py`, `stoffe.json`, `gross.json`, `grossbau.gd`, Shader, Tests, `STAND.md`, `KARTE.md`, `AUSGABEN.md`) ändert nur
die Hauptsitzung. Fehlt dort etwas, eine eigene Hilfsfunktion in `bau_<name>.py` schreiben oder der Hauptsitzung eine kurze Nachricht schicken.
Kein Stadtbau, nichts nach `main`, nur auf dem eigenen Branch committen und pushen. Käufe stehen in der eigenen Notiz, die Hauptsitzung trägt sie ein.

## Ein Gebäude bauen

`bau_<name>.py` wird in Blender ausgeführt und bekommt `H` (Klasse `Halle` in `halle.py`, dort steht jede Funktion erklärt).
Koordinaten in Metern: `a` nach rechts, `b` ins Haus hinein, `z` nach oben. Nullpunkt: Haupttür an der Außenwand, Boden davor.
Umrisse, Wandhöhen und Fensterplätze: `grundriss/<name>.txt` und `.png`. Türmaße: `karte/innen/gross/orte.json`.

    bash karte/werkstatt/gross/bauen.sh <name> bild [kamera ...] [nacht|beide]   # Vorschaubilder nach gross/tmp
    bash karte/werkstatt/gross/bauen.sh <name> schnell                           # ins Spiel, grobes Licht
    bash karte/werkstatt/gross/bauen.sh <name> fertig                            # ins Spiel, volles Licht, erst am Schluss
    . werkzeuge/godot_finden.sh; "$GODOT" --headless --fixed-fps 60 --path . res://tests/gross.tscn -- <name>                 # Laufprobe: Tür, Weg, Treppen, wieder hinaus
    ART=aussen bash werkzeuge/grossbilder.sh <ordner> <name>                     # die Haustür von draußen
    bash werkzeuge/grossbilder.sh <ordner> <name>                                # Bilder aus dem Spiel, drei Tageszeiten, mit Messwerten

Pflicht in jedem Gebäude:

- `H.umriss(ring, z0, z1)`: Innenraum als Vieleck, **innerhalb** der Außenwände (0,35 m Luft), sonst schaut das Innere durch die Fassade.
- `H.gruppe(...)`: ein bis fünf Raumgruppen mit Zonen, die lückenlos aneinanderstoßen, und `sieht` für alles, was man von dort sehen kann. Erste Gruppe = Raum hinter der Haustür.
- `H.haustuer(nr)` je Tür aus `orte.json`. Die Öffnung in der Innenwand hat dieselben Maße (`tuer=True`, `tiefe` bis kurz vor die Außenwand). Türboden `z` = Innenboden:
  Freitreppen draußen sind begehbar. Bei Bogentüren reicht die echte Tür bis zum Bogenansatz, das Bogenfeld außen bleibt gemalt. Die Schwelle bis `b = bis` legt `haustuer` selbst.
- Der Innenboden liegt überall über dem Gelände (Zeile „Gelände unter dem Haus“ in `grundriss/<name>.txt`).
- `H.weg(...)`: Punkte (a, b, z) eines Rundgangs durch alle Räume und alle Stockwerke, zurück bis kurz hinter die Haustür. Die Laufprobe geht ihn ab.
- `H.kamera(...)`: je Raum ein bis zwei Blicke in Augenhöhe (1,65 m über dem Boden).
- Fensteröffnungen dort, wo außen Fenster sind (`glas='scheibe'`), damit Innen und Außen zusammenpassen. Die Scheibe ist hell und undurchsichtig.
  Aula, Auditorium, Altes Rathaus, Alte Mensa, Stadttheater und Reitstall bekommen daraus beim Kartenbau echte Fenster (`geo_in/grossfenster.py`): Wer dort Scheiben
  verschiebt, baut danach die Kacheln neu.

Maße: Augenhöhe 1,65 m, Durchgänge mindestens 1,2 m breit und 2,2 m hoch, Treppen mit `H.treppe` höchstens 33 Grad steil, mindestens 1,6 m breit, Kopffreiheit 2,2 m.
Wo Treppe und Decke zusammentreffen, ein Loch in Boden und Decke lassen (`loecher=`). Geländer überall, wo man fallen könnte.

Grenzen je Gebäude: höchstens 250.000 Dreiecke, je Raumgruppe ein Lichtbild bis 2048 px (großer Saal bis 4096), zusammen höchstens 25 MB.
Im Spiel unter 8 ms GPU je Bild auf der RTX 4070 Laptop, damit eine Mittelklasse-Karte unter 16,7 ms bleibt. Keine Lampen, keine Schatten, keine Skripte im Spiel.

Fallstricke: Flächen sind einseitig. Erscheint in der Vorschau etwas **rosa**, liegt die Rückseite vorn (im Spiel unsichtbar) – Reihenfolge der Punkte umdrehen oder `unten=True`.
Der Weg darf keine Möbel streifen (Figur: 0,32 m Halbmesser).
Der obere Boden beginnt genau dort, wo der Treppenlauf endet (Rückgabe von `H.treppe`), nicht darüber, sonst bleibt die Figur an der Kante hängen.
Zu dunkle Ecken am Tag: `H.fuelllicht` sparsam. Zwischen zwei Räumen den Boden im Durchgang nicht vergessen. Die Treppe braucht am Fuß 0,8 m freien Platz. Vorbild: `bau_aula.py`, `bau_auditorium.py`. Rahmen, Türen, Lampen, Stühle, Regale, Steinböden: `hilfen.py` (`exec(open(HIER + '/hilfen.py', encoding='utf8').read())`).
`H.strahl` zeigt einen Sonnenstrahl hinter einem Fenster, sparsam.
Der Unterbau wird unterwegs noch besser: ab und zu `git fetch && git merge origin/joshua/karte-grosse-innenraeume`.

## Regeln

- Joshuas Gesicht, E-Mail und private Daten an keinen Dienst. Fremde Fotos nur ansehen: nicht speichern, nicht als Textur.
- WaveSpeed: Budget je Sitzung in `AUSGABEN.md`, nichts darüber. Ein Blatt mit vier Feldern in 4K kostet rund 0,11 $ (`google/nano-banana-3/edit`). Erst schauen, ob ein
  vorhandener Stoff mit anderer Farbe reicht. Hochgeladen wird nichts Privates.
- Zwei Flächen nie genau aufeinander legen, sonst blinken sie im Spiel. `entflackern.py` rückt sie beim Bauen von selbst 2,5 mm auseinander, `ART=flackern bash werkzeuge/grossbilder.sh <ordner> <name>` prüft es im Spiel.
- Lücken in Boden und Wänden findet `blender -b --factory-startup -P karte/werkstatt/gross/durchblick.py -- <name>`. Türschwellen müssen bis zum Fußboden reichen (`bis=` bei `haustuer`), der Umriss bis an die Tür.
- Von einem Raum aus muss jede Gruppe, die man sehen kann, in `sieht` stehen, sonst ist dort ein Loch zum Himmel: `sichtlinien.py -- <name>` prüft das.
- Nach einem geänderten Umriss die Kacheln neu bauen. `ragt_hinein.py -- <name>` nennt alte Stadtteile, die im Raum stehen (soll fast 0 sein), mit `--aussen <alter Ordner stadt>` Löcher in Fassade und Dach.
  Beide laufen in Blender ohne Fenster, wie `durchblick.py`, und brauchen etwa 15 Sekunden je Haus.
- Offenes Blender nicht anfassen, nur `bauen.sh` benutzen (hat eine Warteschlange). Nur ein Godot mit Fenster zugleich (`grossbilder.sh` wartet von selbst).
  Fremde Programme nicht beenden. Joshua spielt vielleicht nebenher.
- Langes im Hintergrund laufen lassen, Bilder selbst ansehen und nachbessern, bevor etwas fertig heißt.
- 5-Stunden-Konto: vor großen Schritten `get_usage`. Ab rund 90 % committen, pushen, Stand in die Notiz, mit `CronCreate` kurz nach dem Auffüllen selbst wecken, Zug beenden.
- Geschätztes und Erfundenes in der Notiz offen so nennen, Quellen dazu.

## Fertig ist ein Gebäude, wenn

Laufprobe ohne Fehler, Bilder jedes Raums bei Tag und Nacht angesehen und gut, Messwerte notiert, mit `fertig` gebaut, committet, gepusht, Notiz geschrieben.
