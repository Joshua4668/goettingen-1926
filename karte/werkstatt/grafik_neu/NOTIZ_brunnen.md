# Notiz brunnen: Gänseliesel, Marktbrunnen, Wasser (24.12.2026)
Test: `HIMMEL=1 FLAECHEN=1 ZUSATZ=wasser.gd bash ../texturen_neu/werkzeug/probe.sh ...`, mit anderen zusammen `ZUSATZ=strasse.gd,wasser.gd` (wasser zuletzt).
`NUR=wasser` / `NUR=brunnen` schaltet je einen Teil ab. Film: `ZUSATZ=wasser.gd,wasser_film.gd FILM=<ordner> BILDER=900`, danach `wasserfilm.py`. WaveSpeed: 0 $.

## Dateien
- `werkzeug/brunnen_figur.py` (Figur als Volumenform), `werkzeug/brunnen.py` (Rest, schreibt `brunnen.glb` und `brunnen.json`, rund 1 min, Blender ohne Fenster).
  Fußpunkt, Größe, Wasserstände oben in `brunnen.py`: `H` 1,40 m, Schale 2,80 m, Becken 1,61 m.
- `werkzeug/wasserkarte.py` macht `wasser_wellen.png`, `wasser_fluss.png` (Strömung, Uferabstand), `wasser.json` aus den Kacheln. **Nach jedem Neubau der Kacheln neu laufen lassen.**
- Shader: `brunnen_bronze` (Bronze, Eisen, Stein der Schale), `brunnen_strahl`, `brunnen_spiegel`, `brunnen_tropfen`, `wasser_klein` (Pumpen, Tonnen, Tröge). Alles zusammengesetzt in `werkzeug/wasser.gd`.

## Vorbild (Fotos auf Wikimedia Commons, nur angesehen, nicht im Projekt)
Original im Museum von drei Seiten, Kopie am Markt vorn/seitlich/hinten, Ansichtskarte um 1910. Übernommen: gesenkter, geneigter Kopf, Mittelscheitel, geflochtener Knoten,
schulterfreies Mieder mit umgeschlagenem Rand und Bündchen, vorn geschlossen, Faltenrock bis zur Wade, barfuß, achteckige Bronzeplatte; große Gans hängt an den Flügeln in der rechten Hand,
kleine Gans im linken Arm, Henkelkorb mit zweiter kleiner Gans und halb offenem Deckel. Alle drei Gänse speien Wasser. Laube: vier Stützen auf Steinsäulchen, Voluten, vergoldete Beeren, Fialen, Wetterfahne.
Schale: Ring mit Rohr zwischen zwei Drachenköpfen, viermal.
Vereinfacht oder geschätzt: Gesicht ähnlich, kein Porträt; Gefieder und Flechtwerk grob; Bartmasken an den Stützen fehlen; Rankenmuster frei nach Vorbild;
Maße aus Fotos geschätzt (nicht vermessen); Rückseite der Schale wie vorn angenommen. Stufen, Becken, Pfeiler und Kollision unverändert.

## Einbau (Werkstatt)
1. `stadt.py`: in `brunnen()` alles Metall, Blatt, Bronze, Wasser und `liesel()` weglassen, Stein behalten. Kollision danach vergleichen. `brunnen.glb` als eigene Szene an (-2, 0, 16.24) unter den Markt-Knoten.
2. Sichtweiten: `figur`/`eisen` bis 26 m ohne Schatten, `*_fern` ab 26 m, davor nur als Schattenwerfer. Wasser bis 140 m, Spritzer (ein GPUParticles3D, 170 Tropfen) bis 40 m.
3. Boden-Shader: Ersetzungen aus `_boden()` fest in `boden.gdshader` übernehmen. Trockener Boden rechnet nichts davon (Abfrage auf `fw`).
4. `Materialien.hol("wasser")` = `wasser_klein`; die Uniforms des Umlands aus `_umland()`.
5. Eisen mit `shadows_disabled`, sonst körnige Halbschatten.
6. Spiegelung kommt nur vom Himmel, Häuser spiegeln sich nicht (wäre deutlich teurer).

## Messung (Median Grafikkarte, ms, mit HIMMEL und FLAECHEN)
| Ort | ohne | mit | mehr |
|---|---|---|---|
| Brunnenbecken | 8,55 | 8,75 | 0,20 |
| Gänseliesel nah | 8,07 | 8,11 | 0,04 |
| Markt | 8,33 | 8,45 | 0,12 |
| Leinekanal (halbes Bild Wasser) | 8,35 | 8,84 | 0,49 |

Bildspeicher 8 MB mehr. Mit `strasse.gd` zusammen geprüft, mit `ranken.gd` und `haeuser.gd` noch nicht.
