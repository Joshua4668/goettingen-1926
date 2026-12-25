# Gemalte Grafik: Vorlagen und Erzeuger

Seit dem 25.12.2026 steckt die gemalte Grafik im normalen Spiel. Hier liegen nur noch Vorlagen, Notizen und die Skripte, mit denen Bilder und Formen entstanden sind.
Das Spiel selbst liest nichts aus diesem Ordner.

| Was | Wo im Spiel |
|---|---|
| Bilder, fertig zugeschnitten | `karte/material` (`haus_*.webp`: mehrere Bilder übereinander, je Haus ein anderes) |
| Bäume, Ranken, Brunnen, Standorte von Gras und Straßenkram | `karte/stadt` (`pflanzen.glb`, `ranken.*`, `brunnen.*`, `strasse.*`, `wiese.bin`, `wasser.json`) |
| Shader | `karte/shader` |
| Was davon lebt | `karte/skripte` (`wiese.gd`, `strassenkram.gd`, `ranken.gd`, `brunnen.gd`, Stoffe in `materialien.gd`), Himmel und Licht in `ZEITEN` in `karte/karte.gd` |
| Verteilung auf die Stadt | `karte/werkstatt/grafik/*karte.py` und `geo_in/hausart.py`, laufen bei jedem `bauen.sh` von selbst mit |

- Bilder, Messwerte, Dauerlauf: `karte/werkstatt/grafik/probe.sh` (Aufruf steht oben im Skript)
- `LIESMICH.md`, `NOTIZ_*.md`: wie die Teile entstanden sind und was dabei auffiel. Sie beschreiben die Testversion vom 24.12.2026, Testskripte darin gibt es nicht mehr.
- `BILDREZEPT.md`: Stil und WaveSpeed, `AUSGABEN.md`: Kosten
- **Gegenstände auf der Straße** (Fässer, Kisten, Holzstapel, Regentonnen, Bänke, Bücherkarren, Auslagen, Kübel, Obst): ein einziges Blatt mit 4 x 4 Feldern, `kram.webp`, Stoff `kram`.
  Zugeschnitten von `gen/krambild.py`, verteilt in `gen/geo.py`: Was in `with G.kram('kiste'):` gebaut wird, bekommt dieses Feld. Danach reicht `bauen.sh module` (Sekunden).
- In den Notizen heißt dieser Ordner `texturen_neu`. Die 28 Rohbilder von WaveSpeed (572 MB, `*blatt*.png`) liegen nur dort auf Joshuas Rechner,
  gebraucht werden sie nur, um Bilder neu zuzuschneiden. Also dort nicht löschen.
- Ändert sich die Rasenformel in `boden.gdshader`, muss `bodenfarbe` in `wiese.gdshaderinc` mitgeändert werden.

**Offen:** Am 24.12.2026 um 17:16 Uhr hat die Grafikkarte (RTX 4070 Laptop, Treiber 610.91) in der Testversion einmal nicht mehr geantwortet (`VkResult error -4`, `nvoglv64.dll`).
Seitdem nicht wieder, auch nicht in den Dauerläufen. Passiert es noch einmal: notieren, wo und wobei, dann mit `--accurate-breadcrumbs` starten.
