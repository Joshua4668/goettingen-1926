# Wie die Oberflächen entstanden (Stand 24.12.2026)

Beschreibt die Testversion. Eingebaut ist alles seit dem 25.12.2026, wo es jetzt liegt, steht in `README.md`.

Fertig (je 2048 x 2048, nahtlos, `_n` = Relief): pflaster, pflaster_moos, bruchstein, ziegel, putz,
backstein, sandstein, platten, holz, stein, rasen, kies, klinker (aus backstein umgefärbt), schiefer, asphalt, rinde, schnitz,
tapete_blumen, tapete_streifen, stoff, metall. Übersicht der acht Blätter vom 24.12.: `uebersicht_acht_bilder.jpg`.

Bildtafeln (die Originale in voller Größe sind `blatt6` bis `blatt11`):
- `laub.png` 2048, durchsichtig, 2 x 2: Linde, Apfelbaum / Strauch, Efeu (hängt von oben)
- `graeser.png` 2048, durchsichtig, 2 x 2: hohes Gras, Wiese mit Gänseblümchen / Geranien, Wildblumen. Bodenlinie oben bei 551/1400, unten bei 1233/1400 der Höhe
- `wolken.png` 2048, durchsichtig, 2 Spalten x 3 Reihen
- `waren.png` 2048, durchsichtig, 4 x 4: Lebensmittel / Bücher und Papier / Kleidung und Stoff / Haushalt
- `gemaelde.png` 1024, 2 x 2: Landschaft, erfundenes Porträt / Meer, Zifferblatt ohne Zeiger
- `reklame.png` 2048, 6 Spalten x 4 Reihen, ohne Schrift. Den Text setzen wir selbst darauf.

## Bäume und Sträucher (24.12.2026)
Neu gebaut: baum, linde, obstbaum (je nah und `_fern`), baum_weit, strauch, strauch2, flieder, hecke (nah und `_fern`), efeu.
Namen, Ursprung und ungefähre Größe wie in `karte/stadt/module.glb`.
- `pflanzen.glb`: die fertigen Formen. Endung `_laub`/`_blatt` = Blattbild `pflanzen.png`, `_rinde` = `rinde.png` (statt bisher `_holz`)
- `pflanzen.png`: 3 x 2 Felder zu 1024: Linde, ovales Laub, Strauch / Efeu, Blüten und Apfel, dichter Kern. Gebaut mit `werkzeug/pflanzenbild.py`
- `werkzeug/pflanzen.py`: baut alles in Blender neu, `pflanzen.blend` ist der Stand zum Ansehen
- `werkzeug/pflanze.gdshader`: Shader dazu. Er zeichnet nur Vorderseiten; frei stehende Karten haben deshalb eine eigene Rückseite
- `werkzeug/probe_pflanzen.gd`: tauscht die Formen nur in der laufenden Szene, macht Bilder und misst (Aufruf steht oben im Skript)
- Vergleich: `pflanzen_im_spiel.jpg`, `pflanzen_vorher_nachher.jpg`. `linde_probe.blend` und `linde_vorher_nachher.jpg` sind der überholte erste Entwurf.

Gemessen (ms je Bild auf der Grafikkarte, alt / neu, RTX 4070 Laptop, 1920 x 991, das Spiel startet immer maximiert): Garten 7,2 / 7,7, Hecken 7,2 / 7,3, Park 7,5 / 8,1,
Wallallee 8,0 / 8,6, Park am Abend 8,7 / 10,0. Bildspeicher +16 MB. Der erste Ort eines Laufs ist nur zum Aufwärmen.

Beim Einbauen: Formen in die Werkstatt (`karte/werkstatt/gen`) übernehmen, sonst überschreibt der nächste Bau `module.glb`.
In `materialien.gd` "laub", "blatt" und neu "rinde" setzen (Rinde mit `albedo_color` 1.45/1.38/1.28); "blatt" gilt auch für girlande, kompost und laubhaufen,
die noch die alten Formen ohne Bild haben und den alten Shader behalten müssen. Die Bäume in `karte/umland/baum.glb` sind ebenfalls noch alt.

## Beete, Kübel und Blumen (24.12.2026)
Neu gebaut: beet (nah und `_fern`), blumen (Fensterkasten), kuebel, blumentoepfe, blumen_dahlie, blumen_aster, blumen_sonne, tisch (Strauß in der Vase), grab_platte.
Sie liegen mit in `pflanzen.glb`, Endung `_blume` = Bild `blumen.png` (4 x 4 Felder zu 512, gebaut mit `werkzeug/blumenbild.py` aus den vorhandenen Bögen, ohne WaveSpeed).
- Ersetzt wird nur, was wächst: `_blatt`, bei blumen_dahlie/aster/sonne auch `_stoff`. Kasten, Kübel, Töpfe, Eimer, Tisch und Grabplatte bleiben. Nur beet und beet_fern werden ganz ersetzt.
- Shader ist derselbe (`pflanze.gdshader`) mit `kraft` 2.2, `sorten` 3, `eigen` 0.45, `wind` 0.3, `flattern` 0.2
- Die Deckkraft der Eckenfarbe ist ein Kennzeichen: 1 = Blattkarte, 0.6 = feste Fläche, 0.3 = Geranie, deren Farbe (rot, rosa, weiß) je Standort wechselt. Beim Einbau darf sie nicht verloren gehen.
- Vergleich: `blumen_im_spiel.jpg`, `blumen_vorher_nachher.jpg`

Gemessen mit allen neuen Pflanzen und Blumen zusammen (alt / neu, Mittel aus drei Läufen, 1920 x 991): Hausfront mit Fensterkästen 8,4 / 8,5, Café mit Töpfen 8,4 / 8,4,
Beete am Wall 7,2 / 7,6, Beete im Hof 8,4 / 8,3 ms. Bildspeicher +22 MB gegenüber dem alten Stand. Abend und Nacht nur angesehen, nicht gemessen.

## Gras und Wildblumen (24.12.2026)
Echte Halme bis 34 m und gemalte Blumen- und Graskarten bis 46 m um die Kamera, ohne WaveSpeed gebaut. Kurz auf dem Rasen, höher an Hängen und um Baumstämme.
Kein Gras in Häusern, Beeten, Hecken, auf Wegen und Gräbern.
- `wiese.bin`: Karte aller Wiesen (Höhe, Rasen, Wildwuchs, Blumen je halben Meter, 229 Kacheln). Gebaut mit `werkzeug/wiesenkarte.py`, Aufruf im Spielordner:
  `python -X utf8 -W ignore ../texturen_neu/werkzeug/wiesenkarte.py "$T"` (etwa 9 s). **Nach jedem Neubau der Kacheln neu laufen lassen**, sonst steht Gras auf neuen Wegen.
- `wiese.png`: vier Karten (Mohn und Kornblumen, Gänseblümchen / hohes Gras, gelbe Wildblumen), gebaut mit `werkzeug/wiesenbild.py` aus `blatt7_graeser.png`
- `werkzeug/wiese.gd`: setzt die Felder um die Kamera und lädt die nächsten Kacheln in einem Nebenlauf vor. Stellschrauben: `weit` (Reichweite), `haufen` (Dichte)
- `werkzeug/wiese.gdshader`: stellt jeden Halm auf den Boden, rechnet die Bodenfarbe nach, Wind, Halme weichen der Figur aus. Blumenmenge: `menge`
- Test: `probe_pflanzen.gd` mit `gras`. `RASEN=1` davor = Boden mit `rasen.png`, `FIGUR=1` = Figur steht am Zielpunkt, `WIESE=weit,haufen` = andere Dichte, `;lauf` am Ort = 10 s gehen
- Vergleich: `wiese_im_spiel.jpg` (nachher mit neuem Boden, Bäumen, Sträuchern und Gras)

Gemessen (ms je Bild auf der Grafikkarte, heute / neue Pflanzen / neue Pflanzen und Gras, 1920 x 991): Park 7,4 / 8,0 / 9,1, Blumenwiese 7,7 / 8,3 / 9,6,
Beete am Wall 7,2 / 7,6 / 8,4, Hang am Wall 6,3 / 6,7 / 7,6, Blumenwiese am Abend 7,9 bis 9,2 / 10,0 / 11,5. Das Gras allein kostet also 0,8 bis 1,5 ms. Mit `rasen.png` als Boden höchstens 0,1 ms mehr.
Bildspeicher +3 MB. Beim Gehen (zwei Strecken, je 10 s) nicht mehr Ruckler als heute: 99 % der Bilder unter 22,7 und 23,7 ms, heute 21,8 und 23,4. Die einzelnen Hänger von rund 150 ms gibt es heute schon.
Nacht nur angesehen. Dass Halme der Figur ausweichen, ist eingebaut, aber im Standbild kaum zu sehen. Andere Figuren drücken kein Gras nieder.

Beim Einbauen: `ordner` und das Laden von Shader und Bildern auf `res://` umstellen, `wiese.bin` in die Exportliste aufnehmen, `folgt` = Spielfigur, `mit_rasen` = true, sobald der Boden `rasen.png` nutzt.
Ändert sich die Rasenformel in `boden.gdshader`, muss `bodenfarbe` in `wiese.gdshader` mitgeändert werden.

## Himmel und Licht (24.12.2026)
Gemalte Wolken statt der gerechneten, dazu neue Farben für Himmel, Sonne, Schatten und Dunst je Tageszeit. Ohne WaveSpeed gebaut.
- `himmel_wolken.png`: sechs Wolken in 2 x 3 Feldern, Rot = Helligkeit, Deckkraft = Wolke. Gebaut mit `werkzeug/wolkenbild.py` aus `blatt9_wolken.png`
- `werkzeug/himmel.gdshader`: ersetzt `karte/shader/himmel.gdshader`. Drei Reihen (Schleier, ferne kleine, große Wolken), langsamer Zug wie bisher,
  Lichtseite immer zur Sonne, runde Sterne statt Quadrate. Der Horizont hat zur Sonne hin eine andere Farbe (`dunst`) als gegenüber (`dunst_gegen`)
- `werkzeug/himmel.gd`: alle neuen Werte je Tageszeit. Was dort nicht steht, bleibt wie in `ZEITEN` in `karte/karte.gd`. Nachts ändern sich nur Wolken, Horizont und Sterne.
- `werkzeug/flaechen.gd`: die neuen Oberflächen, aus `probe.gd` herausgelöst, damit beide Testskripte sie nutzen
- Test: `probe_pflanzen.gd` mit `HIMMEL=1`, mit `FLAECHEN=1` kommen die Oberflächen dazu, Modus `gras` = Pflanzen und Gras dazu. Orte gehen jetzt auch mit Namen (`aula;Aula;0`).
  `OHNE=sdfgi,ssao,glow,fog,schatten,fuellung` schaltet Lichteffekte zum Messen ab.
- **Achtung bei Bildern:** Das indirekte Licht (SDFGI) braucht nach einem Wechsel der Tageszeit rund 200 Bilder, bis es stimmt. Das Testskript wartet jetzt so lange.
  Ältere Abend- und Nachtbilder (Pflanzen, Blumen, Wiese) entstanden vorher und zeigen zu viel Restlicht vom Vormittag.
- Vergleich: `himmel_vorher_nachher.jpg` (nur Himmel und Licht), `alles_zusammen.jpg` (alles Neue)

Gemessen am 24.12. im aktuellen `main` (ms je Bild auf der Grafikkarte, heute / nur Himmel und Licht neu / alles Neue zusammen, 1920 x 991, Mittel aus zwei Läufen):
Marktbrunnen 8,6 / 8,7 / 8,3, Weender Straße am Abend 12,4 / 12,5 / 11,6, Park am Abend 9,3 / 9,3 / 11,6, Weender Straße nachts 10,5 / 10,6 / 10,1.
Nur Vormittag, heute / Himmel neu: Weender Straße 10,5 / 10,5, Aula 8,8 / 8,9. Bildspeicher 808 / 813 / 913 MB.
Was die heutigen Effekte am Marktbrunnen kosten (je ein Lauf): Sonnenschatten 4,2 ms, indirektes Licht (SDFGI) 1,0 ms und 340 MB, Glühen 0,2 ms, SSAO 0,1 ms, Dunst und Fülllicht fast nichts.
Wer Rechenzeit sparen will, fängt also bei den Schatten an. Die älteren 17 ms am Marktbrunnen ließen sich nicht mehr nachmessen.

Beim Einbauen: Shader und Bild nach `karte/` übernehmen, die Werte aus `himmel.gd` in `ZEITEN` eintragen, in `zeit_setzen` zusätzlich `dunst_gegen` und `wolke_mitte` setzen
und in `_licht` das Bild `tafel` statt `ballen` laden.

## Läden, Reklame, Innenräume, Schnitzerei (24.12.2026)
Test mit `ZUSATZ=laeden.gd` und `FLAECHEN=1`, Aufruf am besten über `werkzeug/probe.sh` (stellt sich an, wenn schon ein Test läuft).
- `flaechen.gd` setzt jetzt auch asphalt (3,4 m und 2,9 m gemischt), klinker, schiefer, platten (auch Brunnenstufen), stoff, metall und das neue Holz in Dielen und Täfelung.
- `laeden.json`: Warenart je Schaufenster, abgelesen am Ladenschild (`werkzeug/ladenkarte.py`, 1.550 von 1.598 haben ein Schild). **Nach jedem Neubau der Kacheln neu laufen lassen**, wie `wiesenkarte.py`.
- `waren_alle.png` 4096 x 2048: links `waren.png`, rechts das zweite Blatt (Fleisch, Wein, Milch, Fisch / Tabak, Spielzeug, Musik / Werkzeug, Geschirr, Leder, Radio / Seife, Kamera, Kleiderpuppe, Lampe). Zuordnung: `WAREN` in `laeden.gd`.
- `schilder2.png`: Schildertafel mit gemalter Reklame, gebaut mit `werkzeug/schilderbild.py`. Einfach gegen die alte austauschbar.
- `gemaelde_alle.png` 2048 x 1024: sieben Gemälde und das Zifferblatt. Welches Bild hängt, entscheidet der Standort.
- Schnitzbalken: Gold nur auf Tau, Fächer und Zahnleiste (Höhe im Band), nicht mehr nach Helligkeit.
- Vergleich: `laeden_vorher_nachher.jpg`, `innen_und_reklame.jpg`

Gemessen (ms je Bild, heute / alles Neue ohne Läden / mit Läden, 1920 x 991, ein Lauf): Markt 10,2 / 9,9 / 9,8, Samenhandlung 9,3 / 9,1 / 9,0, Spielwaren 9,3 / 9,0 / 8,9, Fleischerei am Abend 10,7 / 10,2 / 10,3. Bildspeicher 808 / 945 / 985 MB.
Beim Einbauen: Die Warenart kommt als Deckkraft der Instanzfarbe (Nummer / 32) in den Kachelbau (`auslage`, `schauscheibe`). `innen.gd`, `_scheiben` muss `use_colors` setzen und die Farbe mitnehmen.

## Alles zusammen (24.12.2026, 16:30 Uhr)
Aufruf: `HIMMEL=1 FLAECHEN=1 ZUSATZ=haeuser.gd,strasse.gd,ranken.gd,laeden.gd,wasser.gd bash ../texturen_neu/werkzeug/probe.sh 120 <ordner> gras 1 ...` (`strasse` und `wasser` brauchen `FLAECHEN=1`, `wasser` zuletzt).
Einzelheiten je Teil: `NOTIZ_haeuser.md`, `NOTIZ_strasse.md`, `NOTIZ_ranken.md`, `NOTIZ_brunnen.md`. Vergleich: `gesamt_vorher_nachher.jpg`.

| Ort (ms je Bild, zwei Runden, 1920 x 991, RTX 4070 Laptop) | heute | alles neu |
|---|---|---|
| Marktbrunnen | 8,6 / 8,7 | 9,4 / 9,4 |
| Markt | 10,3 / 10,4 | 11,1 / 11,2 |
| Aula | 8,8 / 8,8 | 10,0 / 10,0 |
| Spielwaren | 9,3 / 9,3 | 10,0 / 10,1 |
| Markt, Abend | 12,5 / 12,6 | 13,0 / 13,1 |
| Markt, Nacht | 10,7 / 10,7 | 11,5 / 11,5 |

Bildspeicher 808 gegen 1152 MB. Zehn Sekunden Gehen auf der Weender Straße: Mitte 11,4 gegen 12,3 ms, längster Hänger 156 bis 164 gegen 157 bis 166 ms. Gemessen vor der letzten Änderung am Pfützenrand (nur drei Zahlen im Shader).

**Hänger behoben, beim Einbauen unbedingt so übernehmen:** `wiese.gd` wartete beim Sprung an einen anderen Ort auf eine nachrangige Nebenaufgabe. Die Zuschnitte der Dachgauben in `innen.gd` (`_schneiden`) belegen dieselben wenigen Plätze und warten selbst auf den Hauptfaden, dann steht das Spiel. Jetzt läuft die Wiese vorrangig (`add_task(..., true, ...)`): 24 von 24 Sprüngen, vorher Stillstand nach 1 bis 8. Allgemein: im Hauptfaden nie auf eine unfertige nachrangige Aufgabe warten. `innen.gd`, `_exit_tree` tut das beim Beenden auch (nicht geprüft, ob es dort je hängt).
Zur Suche solcher Fälle: `werkzeug/wachhund.gd` als letzten Zusatz anhängen, es meldet den Stillstand und beendet den Testlauf.

**Nach jedem Neubau der Kacheln** neu laufen lassen, sonst sitzt das Neue falsch: `wiesenkarte.py`, `ladenkarte.py`, `rankenkarte.py` (rund 2 Minuten), `strassenkarte.py` (gut 2 Minuten), `haeuser_ids.py` (rund 14 Minuten), `haeuser_ecken.gd`, `haeuserkarte.py`. Am besten beim Einbauen in den Kachelbau der Werkstatt aufnehmen.

## Beim Einbauen beachten
- `rasen` **nicht** als `gras.png` speichern: Das alte `gras` steuert auch die Farbverläufe an Wänden und Boden.
  Es bleibt, `rasen` kommt als zusätzliches Bild in `boden.gdshader`.
- `pflaster` und `pflaster_moos` liegen Stein auf Stein übereinander, deshalb kann der Boden stellenweise Moos einblenden.
- Pflaster, Rasen und Kies werden an manchen Stellen gedreht eingesetzt, damit man die Wiederholung nicht sieht.
- Größen im Test: Pflaster 2,4 m, Kies 1,05 m, Rasen 3,1 m und 2,7 m je Kachel.
- Die Weichzeichnung (`ruhe` in `materialien.gd`, `ru` in `boden.gdshader`) muss fast auf null, sonst sieht man die neuen Bilder kaum.
- Alle genauen Änderungen stehen in `werkzeug/probe.gd`; das Skript ändert nur die laufende Szene, keine Spieldateien.
- `werkzeug/holz.py` entfernt die Brettfugen, `werkzeug/kachel.py` schneidet und berechnet das Relief.
  Neue Schalter: `GENAU=1 RAND=0` für Felder, die schon nahtlos sind (schiefer, schnitz), `AB` = kleinste Überlappung in 4 Pixeln (tapete_streifen).
- `werkzeug/ausschnitt.py` verkleinert durchsichtige Blätter und füllt die Farbe unter dem Rand auf, damit keine Säume entstehen.
- Die Tapeten sind neutral, `innenwand.gdshader` färbt sie weiter ein. `schnitz.gdshader` nutzt nur eine halbe Bildhöhe; das passt zum neuen Bild,
  der Goldgrund hängt aber an der Helligkeit (0,62 bis 0,86) und muss beim Einbau geprüft werden.
- Bilder beim Import komprimieren (VRAM), im Test lagen sie unkomprimiert im Speicher.

## Selbst anspielen
`texturen_neu\spielen.cmd` startet die Stadt mit allem Neuen zum Herumlaufen, `spielen.cmd heute` den heutigen Stand zum Vergleich. Ändert nichts im Spiel. Dahinter steckt `SPIELEN=1` in `probe_pflanzen.gd`.
