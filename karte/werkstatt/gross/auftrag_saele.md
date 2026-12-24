# Auftrag: Rathaus, Mensa, Theater und weitere Säle bauen

Joshua möchte die großen Gebäude der Stadt innen begehbar und schön gestaltet. Die Hauptsitzung hat den Unterbau gebaut: Räume entstehen aus Python-Skripten in Blender ohne Fenster, das Licht wird fest ausgerechnet, das Spiel zeigt sie fast kostenlos an (Reithalle: 1,8 ms je Bild). Mehrere Sitzungen bauen parallel (Aula, Kirchen, Säle, Auditorium macht die Hauptsitzung). Jede schreibt nur eigene Dateien, die Hauptsitzung führt zusammen. Sparsam eingerichtet ("weniger ist mehr"), gemalt, warm, um 1926, alles auf Deutsch. Python immer mit ~/.cache/goettingen-1926/venv/Scripts/python.exe und PYTHONUTF8=1, das normale python hängt. Das 5-Stunden-Konto ist geteilt und wird um 0:20 Uhr aufgefüllt; ab rund 90 % sichern, committen und mit CronCreate selbst wecken.

Baue das Innere weiterer großer Gebäude in Göttingen für das Godot-Spiel "Göttingen 1926", in dieser Reihenfolge: `rathaus` (Altes Rathaus), `mensa` (Alte Mensa am Wilhelmsplatz), `theater` (Stadttheater), `pauliner` (Paulinerkirche), `reitstall` (als Probe schon gebaut, nur noch fein machen).

Dein Arbeitsordner ist `goettingen-1926-gross-saele` (Branch `joshua/karte-gross-saele`, schon angelegt). Zuerst dort `git fetch && git merge origin/joshua/karte-grosse-innenraeume`, dann `karte/werkstatt/gross/ANLEITUNG.md` lesen (gemeinsamer Auftrag mit allen Regeln, Dateizuständigkeiten, Befehlen, Fertig-Kriterien), dann dort `halle.py`, `bau_reitstall.py` (Vorbild) und `grundriss/<name>.txt` und `.png`.

Je Gebäude wenige große, passende Räume, begehbar, Stockwerke über Treppen:
- `rathaus`: unten die große Rathaushalle mit Holzbalkendecke, farbiger Wandmalerei und Wappen (Original um 1885 von Hermann Schaper ausgemalt, kurz im Netz nachsehen), oben die Ratsstube. Türboden z 2,58 auf der Laube.
- `mensa`: unten Speisesaal mit langen Tischen, oben der klassizistische Festsaal (Saalbau von 1825, seit 1922 Mensa auf zwei Geschossen; https://www.uni-goettingen.de/de/document/download/37ae823da9f22c62bb4b994929ee425e.pdf/Broschuere_Alte_Mensa_2E_V5.pdf). Die Tür ist klein und liegt in einer Ladenzeile.
- `theater`: Foyer mit Treppe, Zuschauerraum mit Rang und Logen, Bühne mit Vorhang und Portal.
- `pauliner`: 1926 ein Saal der Universitätsbibliothek: hohe gotische Halle mit Bücherregalen, Galerie, Lesetischen.
- `reitstall`: Bilder ansehen, Kleinigkeiten verbessern, `fertig` rechnen.

Grafik: Budget 0,66 $ bei WaveSpeed für alle zusammen (`google/nano-banana-3/edit`, Stil: `karte/werkstatt/grafik_neu/BILDREZEPT.md`), nur wo vorhandene Stoffe nicht reichen (Wandmalerei und Wappen, Theatervorhang, Bücherwand), als `bilder/saele_*.webp`. Jeden Kauf mit Preis in `karte/werkstatt/gross/notiz_saele.md`. Fremde Fotos nur ansehen, nicht kopieren. Private Daten an keinen Dienst.

Erst das Rathaus fertig bis zur Laufprobe im Spiel, dann die anderen. Mit `bild` (Tag und Nacht) ansehen und verbessern, dann `schnell`, Laufprobe, Bilder aus dem Spiel, zuletzt `fertig`.

Fertig, wenn für alle fünf die Punkte unter "Fertig ist ein Gebäude, wenn" in der Anleitung erfüllt sind. Alles auf deinem Branch committen und pushen, nichts nach `main`, `STAND.md` nicht anfassen, keinen Stadtbau starten. Kommt man an eine Haustür von außen nicht heran, das im Bericht nennen. Bericht kurz: Branch, Räume, Messwerte, Kosten, Quellen, was erfunden ist, was am Unterbau fehlt.
