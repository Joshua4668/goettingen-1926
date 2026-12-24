# Neue Grafik: Was noch zu tun ist (Stand 24.12.2026, 17:45 Uhr)

Für die nächsten Sitzungen. Alle Teile sind gebaut, liegen in `main` und laufen als Testversion (`spielen.cmd`), das normale Spiel nutzt sie noch nicht.
Einzelheiten: `README.md`, `LIESMICH.md`, `NOTIZ_*.md`, `UEBERGABE_GRAFIK.md`. Erledigtes hier abhaken.

## 1. Absturz klären (zuerst, vorher nichts einbauen)
- [ ] Am 24.12.2026 um 17:16 Uhr ist die Testversion beim freien Herumlaufen abgestürzt: Grafikkarte antwortet nicht mehr
      (`Couldn't wait for Vulkan fence, VkResult error -4`, Absturz in `nvoglv64.dll` 32.0.16.1091, letzte Spuren `BLIT_PASS`/`UI_PASS`, RTX 4070 Laptop, Godot 4.8).
      Ursache unbekannt. Wo Joshua gerade stand und was er tat, ist nicht bekannt, ihn fragen.
- [ ] Nachstellen: lange automatisch durch die Stadt laufen lassen, neu gegen `heute`, mit Tageszeitwechsel und Häuser betreten. Mit `--accurate-breadcrumbs` starten.
      Bisher lief der Spielmodus in Tests nur je rund 20 Sekunden.
- [ ] Stürzt nur die neue ab: `HIMMEL`, `FLAECHEN` und die Teile in `ZUSATZ` einzeln weglassen. Stürzt auch `heute` ab: Treiber oder Godot prüfen.
- Dafür die Grafikkarte frei halten: kein zweites Godot, Joshua vorher Bescheid geben, weil Fenster auf- und zugehen.

## 2. Einbauen (erst, wenn Joshua sagt, dass die Karte fertig ist)
- [ ] Schritt für Schritt nach `UEBERGABE_GRAFIK.md`, je Schritt ein Zweig, Vergleichsbilder und Joshuas Zustimmung.
- [ ] Nach jedem Neubau der Kacheln die Zuordnungen neu rechnen (Liste in `LIESMICH.md`, „Alles zusammen“). Die großen Gebäude, die gerade begehbar werden, bauen die Kacheln
      voraussichtlich neu. Bis dahin kann das Neue in der Testversion an falschen Stellen sitzen.
- [ ] `haeuser_ids.py` einmal ganz durchlaufen lassen (rund 14 Minuten), die endgültige Fassung lief noch nie am Stück.
- [ ] `add_task(..., true, ...)` in `wiese.gd` so übernehmen, sonst bleibt das Spiel bei Sprüngen stehen (`LIESMICH.md`).

## 3. Noch prüfen
- [ ] Leistung auf schwächeren Rechnern und auf dem Mac. Gemessen ist nur die RTX 4070 Laptop: langsamster Ort 13,1 ms, Bildspeicher 1.152 statt 808 MB.
- [ ] Wasser an Pumpen und im fernen Umland aus der Nähe ansehen.
- [ ] `innen.gd`, `_exit_tree`: Kann das Spiel beim Beenden hängen, wenn gerade Dachgauben zugeschnitten werden? Nur ein Verdacht.

## 4. Kann, muss nicht
- [ ] Gänseliesel: bärtige Masken an den Stützen fehlen, Gefieder und Korb sind grob, Maße aus Fotos geschätzt.

## Gut zu wissen
- Gültig ist die Fassung hier im Repo. `Goettingen_1926/texturen_neu` auf Joshuas Rechner ist die alte Arbeitskopie. Nur dort liegen die 27 Rohbilder (572 MB), also nicht löschen.
- WaveSpeed: 3,26 $ Guthaben am 24.12.2026 um 16:30 Uhr, seitdem für die großen Gebäude vorgesehen.
