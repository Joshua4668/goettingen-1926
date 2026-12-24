# Übergabe: Neue Grafik in Göttingen 1926 einbauen

Stand 23.12.2026, abends. Für die nächste Session. Bitte ganz lesen, bevor etwas geändert wird.
Alle Pfade gelten ab `C:\Users\joshu\OneDrive\Desktop\ClaudesZauberküche\Goettingen_1926\`.

## Ziel
Das Spiel soll gemalt und leicht cinematisch aussehen, Richtung Sea of Thieves. Nicht realistisch, nicht viel rechenintensiver.
Vorbild sind die vier Zielbilder in `zielbilder/runde2/` (Aula und Markt, Vormittag und Abendsonne). Joshua gefallen sie „schon sehr gut“.

## Vorgaben von Joshua
- Die **Form der Gebäude bleibt gleich**, „das ist ganz wichtig“. Nur Oberflächen dürfen sich ändern.
- Keine sichtbar wiederholten Muster, keine Grafikfehler.
- Figuren müssen nicht mit aufgewertet werden.
- **WaveSpeed:** Am 24.12.2026 hat Joshua 5 $ aufgeladen und zum Austoben freigegeben, die alte Grenze von 6 $ gilt nicht mehr. Rund 1,71 $ davon sind verbraucht (davor 1,61 $). Liste: `texturen_neu/AUSGABEN.md`. Über die 5 $ hinaus vorher fragen.
- Er möchte einfache, kurze Antworten auf Deutsch und Vergleichsbilder (vorher/nachher).
- Eingebaut wird erst, wenn die Karte fertig ist.

## Stand der Zweige (23.12., nach 22:25 Uhr)
- `goettingen-1926/`: `main`. Die PRs #1 bis #4 sind zusammengeführt.
- `goettingen-1926-aussehen/`: `joshua/karte-aussenbezirke`, 438 Einträge in `git status` noch nicht committet und kein PR. Hier arbeitet
  die Session „Innenstadt Außenregionen und Wall“. **Dort nichts ändern.**
- Vor dem Einbau muss dieser Zweig committet und in `main` sein. Das zuerst prüfen; wenn nicht, Joshua fragen.

## Was fertig ist
Zwölf nahtlose Oberflächen in `texturen_neu/`, je 2048 x 2048, dazu je ein Relief (`_n.png`):
pflaster, pflaster_moos, bruchstein, ziegel, putz, backstein, sandstein, platten, holz, stein, rasen, kies.

Seit 24.12. dazu: schiefer, klinker, asphalt, rinde, schnitz, zwei Tapeten, stoff, metall, Tafeln mit Laub, Gräsern, Wolken,
Schaufensterwaren, Gemälden und Reklame, und alle Bäume, Sträucher, Hecken und der Efeu neu in Blender gebaut (im Spiel getestet und gemessen, nicht eingebaut). Alles steht in `texturen_neu/LIESMICH.md`.

Im Spiel ist davon **nichts**. Getestet wurde nur mit Skripten, die die laufende Szene ändern.
Vergleichsbilder: `texturen_neu/probe2_*.jpg` und `probe3_*.jpg`. Technische Hinweise: `texturen_neu/LIESMICH.md`.

## Was beim Einbauen wichtig ist
- `rasen` nicht über `gras.png` speichern: `gras` steuert auch Farbverläufe an Wänden, Boden und Fenstern. `rasen` kommt zusätzlich.
- Die Durchschnittsfarben der meisten neuen Bilder sind an die alten angepasst, weil das Spiel sie je Haus einfärbt.
  Nicht angepasst: pflaster, pflaster_moos, bruchstein, ziegel, platten.
- Die Weichzeichnung (`ruhe` in `karte/skripte/materialien.gd`, `ru` in `karte/shader/boden.gdshader`) muss fast auf null.
- Das Spiel hat drei Pflasterarten (`pflaster`, `reihen`, `bogen`). Der Test ersetzt alle drei durch das neue Pflaster.
- Alle genauen Werte stehen in `texturen_neu/werkzeug/probe.gd`.
- **Achtung:** PR #3 hat `wand.gdshader` und `materialien.gd` geändert (Sockel, Regenstreifen, Putz je Haus). Ob die Tests schon
  mit diesem Stand liefen, ist nicht geprüft. Zuerst neue Testbilder machen.
- Risse im Putz sind am Fachwerk zu kräftig: Relief dort abmildern.
- Klinker und Schiefer sind fertig und an die alten Durchschnittsfarben angepasst (Klinker 206/185/138, Schiefer 107/116/131).
- Bilder beim Import komprimieren. Im Test stieg der Bildspeicher unkomprimiert von 800 auf 1292 MB.

## Testbilder und Messung
In Git Bash, aus dem Ordner `goettingen-1926`:
```bash
. werkzeuge/godot_finden.sh
T="$(cd ../texturen_neu && pwd -W)"; mkdir -p ../texturen_neu/test
"$GODOT" --path . --windowed --resolution 1280x720 --script "$T/werkzeug/probe.gd" -- "$T/test/" neu "$T" "brunnen;Gänseliesel;0" "aula;Aula;0"
```
- `alt` statt `neu` zeigt den jetzigen Stand. Mehrere Orte gehen in einem Aufruf: `Name;Ort;Tageszeit` (0 Vormittag, 1 Abendsonne).
- Statt eines Ortsnamens geht auch `x,z,zielx,zielz,zielhöhe`. Ortsnamen stehen in `karte/stadt/orte.json`.
- `messen.gd` nimmt dieselben Angaben und misst die Zeit der Grafikkarte. Messungen nacheinander laufen lassen.
- Nach dem Einbau ist `probe.gd` überholt, dann reicht `alt`.

Gemessen (Mitte, je Bild): Marktbrunnen 17,5 ms alt, 17,0 ms neu. Auditorium 15,1 ms alt, 14,7 ms neu.
Neu gemessen am 24.12.: Marktbrunnen nur noch 8,6 ms, mit allem Neuen zusammen 8,3 ms. Die alten Werte ließen sich nicht bestätigen, es ist also Luft (Einzelheiten in `texturen_neu/LIESMICH.md`, Abschnitt „Himmel und Licht“).

## Vorgeschlagene Reihenfolge
Je Schritt ein eigener Zweig, Vergleichsbilder und Joshuas Zustimmung, bevor der nächste kommt. Fertige Schritte kommen ohne weitere Nachfrage nach `main` (`CLAUDE.md`, Schritt 6).
1. **Erledigt, seit 24.12.2026 in `main`** (Pull Request 9, Beschreibung in `karte/KARTE.md`, Abschnitt „Bürgersteige“): **Bordsteine** als echte Stufe.
2. **Oberflächen** einbauen, wie oben beschrieben.
3. **Himmel und Licht:** Fertig als Test (`himmel.gdshader`, `himmel.gd`, `himmel_wolken.png`), kostet keine messbare Rechenzeit. Die senkrechte Kante war in `main` schon behoben.
4. **Bäume und Gras:** Die neuen Bäume, Sträucher, Beete, Kübel und Blumen sind fertig (`texturen_neu/pflanzen.glb`). Echte Halme und Wildblumen in der Nähe der Figur sind ebenfalls fertig (`wiese.gd`, `wiese.gdshader`, `wiese.bin`, `wiese.png`). Gras kostet 0,8 bis 1,5 ms je Bild. Nach jedem Neubau der Kacheln `wiesenkarte.py` neu laufen lassen.
5. **Asphalt, Brunnenstufen, Schnitzereien, Stoffe, Metall, Schaufenster, Reklame, Tapeten, Gemälde:** Fertig als Test (`flaechen.gd`, `laeden.gd`).
6. **Häuser** (eigene Mischung aus Putz, Ziegeln und Holz, Gardinen, `haeuser.gd`), **Straßen** (`strasse.gd`), **Ranken** (`ranken.gd`), **Gänseliesel und Wasser** (`wasser.gd`): Fertig als Test, Einbauhinweise in `texturen_neu/NOTIZ_*.md`. Zusammenspiel, Messwerte und ein wichtiger Hinweis zu Hängern: `texturen_neu/LIESMICH.md`, Abschnitt „Alles zusammen“.
7. Eingebaut wird erst, wenn Joshua sagt, dass die Karte fertig ist.

Falls Rechenzeit gespart werden muss: Die Sonnenschatten sind mit Abstand am teuersten (4,2 ms am Marktbrunnen).

## Regeln im Projekt
- `CLAUDE.md` und `STAND.md` in `goettingen-1926/` zuerst lesen. `karte/` darf nur für Joshua geändert werden.
- Zweige `joshua/karte-<thema>`, prüfen mit `KARTE_ERLAUBT=1 bash werkzeuge/pruefen.sh lauf`, danach `STAND.md` ergänzen.
- OneDrive ist wegen der langsamen Leitung pausiert. Joshua daran erinnern, es wieder einzuschalten.
