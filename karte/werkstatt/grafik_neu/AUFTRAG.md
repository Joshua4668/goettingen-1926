# Auftrag: Göttingen 1926 schöner machen (24.12.2026)
Joshua am 24.12.: 5 $ WaveSpeed sind freigegeben, „tob dich richtig aus für viel Abwechslung und schicke Grafik, dass das am Ende richtig gut aussieht“.
Wichtig ist ihm die **schöne, warme Grafik der bisherigen WaveSpeed-Bilder**: warm und bequem, „als wärst du wirklich in 1926, wie man sich das vorstellt“.
Vorbild: `../zielbilder/runde2/aula_vormittag.png`, `aula_abendsonne.png`, `markt_abendsonne.png` (Efeu an den Gebäudeecken, Gras in Pflasterfugen, Pfützen, honigfarbenes Licht).

## Regeln
- Form der Gebäude nie ändern. Keine sichtbaren Wiederholungen, keine Grafikfehler. Stimmig für 1926, Göttingen, Spätsommer. Abwechslung, aber nicht überladen.
- **Nichts kommt ins Spiel.** Alles nur in `texturen_neu/`, gezeigt über Testskripte in der laufenden Szene. `git status` in `goettingen-1926` muss leer bleiben.
  `goettingen-1926-abstand`, `-innen`, `-aussehen` nicht anfassen (dort arbeiten andere).
- Jede Sitzung ändert nur ihre eigenen Dateien. `flaechen.gd`, `probe_pflanzen.gd`, `probe.sh`, `LIESMICH.md`, `UEBERGABE_GRAFIK.md` gehören der Hauptsitzung.
  Eigene Notizen in `NOTIZ_<name>.md` (was, Werte, Messung, Einbauhinweise, höchstens 40 Zeilen); die Hauptsitzung führt sie zusammen.
- Keine privaten Daten und kein Bild von Joshuas Gesicht an WaveSpeed. Keine anderen Bilddienste.
- Antworten an Joshua: Deutsch, kurz, einfach, mit Vorher-nachher-Bild (`SendUserFile`).

## Geld
| Sitzung | Dateien | höchstens |
|---|---|---|
| ranken | `ranken*`, `werkzeug/ranken*` | 1,30 $ |
| haeuser | `haeuser*`, `werkzeug/haeuser*` | 2,00 $ |
| strasse | `strasse*`, `werkzeug/strasse*` | 1,20 $ |
| brunnen (Gänseliesel, Wasser) | `brunnen*`, `wasser*`, `werkzeug/brunnen*`, `werkzeug/wasser*` | 0,22 $ |
| Hauptsitzung (Läden, Schilder, Innenräume) | `flaechen.gd`, `laeden*`, `schilder2*`, `innen*` | 0,28 $ |

Innerhalb dieser Grenze ohne Nachfrage. Jede Ausgabe mit einer Zeile in `AUSGABEN.md` anhängen (Sitzung, Bild, Preis). Rezept und gute Beispiele: `BILDREZEPT.md`.

## Testen
Im Ordner `goettingen-1926` (Git Bash), Aufrufzeile erklärt in `werkzeug/probe.sh`:
`HIMMEL=1 FLAECHEN=1 ZUSATZ=<deins>.gd bash ../texturen_neu/werkzeug/probe.sh 110 "<Scratchpad>/test" gras 0 "aula;Aula;0" "markt;84,52,52,-12,7;0"`
- Vergleich ohne deins: `ZUSATZ` weglassen. Ganz alt: ohne alles und Modus `alt`. Tageszeit 0 Vormittag, 1 Abendsonne, 2 Nacht.
- `ZUSATZ`-Skript: `static func anwenden(welt: Node3D, karte, stadt: Node, ordner: String) -> void`, läuft nach `flaechen.gd`. Teile stehen in `stadt.teile`, Materialien in `load("res://karte/skripte/materialien.gd").hol(name)`.
  Bilder laden wie `flaechen.gd` (`_bild`, komprimiert). Kacheln kommen beim Gehen nach: neue Kacheln in `stadt.aktiv` beobachten.
- Das Skript stellt sich an, es läuft immer nur ein Test. Laden dauert rund 40 s, bis zu 4 Orte je Aufruf.
- Bilder zum Prüfen verkleinert zu einem Bogen zusammensetzen und einmal ansehen, das spart Tokens.
- Messen mit `1` statt `0`: alles Neue zusammen muss unter 16,7 ms bleiben (heute 8 bis 12), Zusatz je Sitzung höchstens 1 ms. Erster Ort zählt nicht (Aufwärmen).
- Kacheln lesen (Instanzen, Netze, Farben): `werkzeug/wiesenkarte.py` (`lies`, `acc`, `laden`) und `werkzeug/ladenkarte.py` als Vorlage.
- Bilder schneiden und nahtlos machen: `werkzeug/kachel.py`, durchsichtige Blätter: `werkzeug/ausschnitt.py`, Pflanzen in Blender: `werkzeug/pflanzen.py`, Shader `werkzeug/pflanze.gdshader`.
- Mehr Hintergrund steht in `LIESMICH.md`, bitte nur die passenden Abschnitte lesen.

## Tokens sparen und Konto leer
- Wenige, große Schritte; keine großen Dateien ganz lesen; keine Unteragenten.
- Das 5-Stunden-Konto füllt sich am 24.12. um **14:20 Uhr** wieder auf. Vor dem Start und vor großen Schritten `get_usage` (ccd_session_mgmt) ansehen.
  Ab 90 %: Stand in `NOTIZ_<name>.md` festhalten, mit `CronCreate` (einmalig, `recurring: false`) auf wenige Minuten nach dem Auffüllen den Auftrag „Weitermachen, Stand in NOTIZ_<name>.md“ setzen und die Runde beenden.
  Danach weitermachen, ohne Joshua zu fragen. Keinen Lauf bei WaveSpeed anfangen, wenn das Konto fast leer ist.
