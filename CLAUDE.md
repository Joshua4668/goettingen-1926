# Regeln für Claude in diesem Projekt

Göttingen 1926 ist ein Godot-Spiel, an dem drei Mitbewohner arbeiten, jeder mit seinem eigenen Claude.
Diese Datei gilt für jedes Claude. Sprache in Code, Texten und Commits: Deutsch.

## Wer was ändern darf

| Bereich | Wer | Inhalt |
|---|---|---|
| `karte/` | **nur Joshua** (GitHub: Joshua4668) | Stadt, Häuser, Boden, Licht, Himmel, Texturen, Werkstatt der Karte |
| `CLAUDE.md`, `.github/`, `.claude/`, `werkzeuge/` | **nur Joshua** | Regeln, Schutz, Prüfung |
| `spiel/` | alle | Spiellogik, Steuerung, Anzeige, Aufgaben, Verhalten der Passanten |
| `figuren/` | alle | Aussehen und Bewegung von Spieler und Passanten |
| `tests/`, `STAND.md`, `README.md`, `project.godot` | alle | |

**Karte ist tabu, wenn du nicht für Joshua arbeitest.** Ob du für Joshua arbeitest, zeigt
`gh api user --jq .login` (muss `Joshua4668` sein). Im Zweifel: nein.

- Ändere, verschiebe oder lösche nichts in `karte/`, auch nicht „nur kurz zum Testen“.
- Umgehe das nicht: keine Kopien von Kartendateien in anderen Ordnern, kein Überschreiben von
  Kartenteilen, Licht oder Häusern zur Laufzeit, keine Änderung an den Schutzregeln.
- Neue Gegenstände für das Spiel (Aufgaben, Türen zum Anklicken, Sammelobjekte) gehören als eigene
  Szenen nach `spiel/` und werden von dort in die Welt gesetzt.
- Braucht dein Mensch eine Änderung an der Karte, lege ein Issue mit dem Label `karte` an:
  `gh issue create --label karte --title "..." --body "Wo, was, warum"`. Sag ihm, dass Joshua entscheidet.
- GitHub lässt Änderungen an geschützten Dateien ohne Joshuas Zustimmung nicht in `main`.
- **Arbeitest du für Joshua:** Kartenänderungen in eigenen Branches (`joshua/karte-thema`) halten, mit
  `KARTE_ERLAUBT=1 bash werkzeuge/pruefen.sh lauf` prüfen und in `STAND.md` dazuschreiben, was sich an der
  Karte für das Spiel ändert (neue Orte, andere Funktionen). Fertiges kommt ohne Nachfrage nach `main` (Schritt 6).

## Ablauf, immer in dieser Reihenfolge

1. **Aktuell werden.** `git switch main && git pull`, dann `STAND.md` lesen. Sag deinem Menschen in
   zwei, drei Sätzen, was sich seit seinem letzten Mal getan hat und woran die anderen gerade sitzen.
   Danach `bash werkzeuge/uebernehmen.sh nachholen`: Es übernimmt eigene wartende Pull Requests, deren Weg frei ist.
2. **Ansagen.** Eigenen Branch anlegen (`name/thema`, zum Beispiel `max/muenzen-sammeln`). In `STAND.md`
   unter „Gerade in Arbeit“ eine Zeile eintragen und den Branch gleich hochladen, damit es alle sehen.
   Arbeitet schon jemand am selben Thema oder an derselben Datei, sag es, bevor du loslegst.
3. **Bauen.** Kleine Schritte, ein Thema je Branch. Fremde Baustellen nicht nebenbei umbauen.
4. **Prüfen.** `bash werkzeuge/pruefen.sh` muss ohne Fehler durchlaufen. Bei Änderungen an Bewegung oder
   Kollision `bash werkzeuge/pruefen.sh lauf`. Bei allem Sichtbaren ein Bild machen und ansehen:
   `bash werkzeuge/foto.sh "Aula" foto.png 0`.
5. **Aufschreiben.** `STAND.md` aktualisieren (siehe unten). Ohne das wird der Pull Request abgelehnt.
   Ändert sich der Aufbau, auch `spiel/SPIEL.md` oder `figuren/FIGUREN.md` anpassen.
6. **Übernehmen, ohne nachzufragen.** `git fetch && git merge origin/main`, Konflikte lösen, committen. Dann nachsehen,
   ob die Änderung eine andere laufende Arbeit stört:
   - `bash werkzeuge/uebernehmen.sh schauen` vergleicht mit allen Arbeitsordnern und Branches.
   - Hast du eine Sitzungsliste (`list_sessions`), lies bei laufenden Sitzungen zu diesem Projekt nach, woran sie
     arbeiten. Das Skript sieht nur Dateien, nicht was jemand vorhat.

   **Nichts im Weg:** `bash werkzeuge/uebernehmen.sh "Titel" text.md` (Text nach `.github/pull_request_template.md`). Es lädt hoch,
   wartet auf beide Prüfungen, übernimmt mit „Squash and merge“ und löscht den Branch. Danach nur kurz berichten.
   **Etwas im Weg:** Derselbe Befehl lädt nur hoch und setzt am Pull Request das Label `wartet`, mit dem Grund als Kommentar. Stört es
   nur nach deiner Einschätzung, setze Label und Kommentar selbst. Dann der anderen Sitzung schreiben (`SendMessage`): welcher Pull
   Request wartet, warum, und dass sie nach ihrem eigenen Übernehmen `bash werkzeuge/uebernehmen.sh nachholen` ausführt.
   **Bekommst du so eine Nachricht**, hole den wartenden Pull Request nach, sobald deine Arbeit in `main` ist. Meldet das Skript
   „VON HAND“, erst `main` in den Branch holen, bei der Karte neu bauen, prüfen und dann übernehmen.

   Nicht übernehmen, sondern melden: Prüfung rot, Arbeit halb fertig, oder dein Mensch will es ausdrücklich erst sehen.

Nichts Fertiges bleibt nur auf einem Rechner liegen. Am Ende jeder Sitzung ist alles gepusht, auch
Halbfertiges (dann auf dem Branch, mit Hinweis in `STAND.md`).
Nie `git push --force` auf `main`, nie fremde Branches löschen, keine Passwörter oder Schlüssel committen.

## STAND.md pflegen

`STAND.md` ist das gemeinsame Gedächtnis. Wer sie liest, weiß in einer Minute, was zuletzt passiert ist.

- **Zuletzt passiert:** neuester Eintrag oben, Format
  `- **23.12.2026, Joshua:** Was jetzt anders ist und wo man es im Spiel sieht. (Dateien oder Ordner)`
  Aus Sicht eines Mitspielers schreiben, nicht aus Sicht des Codes. Höchstens zwei Zeilen.
- **Gerade in Arbeit:** Name, Thema, Branch. Eigene Zeile entfernen, sobald es in `main` ist.
- **Als Nächstes** und **Bekannte Fehler:** ergänzen, wenn etwas auffällt, streichen, wenn erledigt.
- Mehr als 25 Einträge unter „Zuletzt passiert“: die ältesten nach `VERLAUF.md` verschieben.
- Konflikt in `STAND.md`: beide Einträge behalten, nach Datum sortieren.

## Technik

- Godot 4.8, GDScript mit Typen, Renderer Forward+. Einrückung mit Tabs, Namen deutsch.
- Start: `spiel/spiel.tscn` (Menü) → `spiel/start.tscn` → `spiel/welt.gd`. Aufbau: `spiel/SPIEL.md`, Figuren: `figuren/FIGUREN.md`.
- Das Spiel spricht mit der Karte nur über die Funktionen in `karte/karte.gd` (Liste in `karte/KARTE.md`):
  `boden()`, `strasse()`, `orte()`, `platz_vor()`, `fassade()`, `laden()`, `folgen()`, `zeit_setzen()`.
- Rund um die Figur werden nur etwa 230 m geladen. Vor einem Sprung an einen anderen Ort `karte.laden(p)`
  aufrufen, Höhen mit `karte.boden(x, z)` holen, nie fest eintragen.
- `.import`- und `.uid`-Dateien gehören zum Projekt und werden mit committet, `.godot/` nicht.
- Ändert Godot beim Öffnen von selbst etwas in `karte/`, nicht committen: `git restore karte`.
- Leistung: Ziel sind 60 FPS auf einer Mittelklasse-Grafikkarte. Viele gleiche Dinge als MultiMesh.
- Alles spielt um 1926. Keine Marken, Figuren oder Musik übernehmen, an denen andere Rechte haben.
