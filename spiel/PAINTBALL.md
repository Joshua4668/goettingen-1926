# Paintball: Plan und fertige Bausteine

Für alle drei und jedes Claude. Stand 24.12.2026. **Gebaut ist ein erster Entwurf von Schritt 1**, Aufbau in `SPIEL.md`, Abschnitt „Schießen“.
„Festgelegt“ kommt von Joshua, „Vorschlag“ ist offen und darf geändert werden.

## Festgelegt

- **Paintball statt Shooter:** Farbe statt Blut, das Spiel bleibt niedlich. Später gegeneinander im Mehrspieler, erst einmal nur im selben WLAN.
- **Zuerst ein offenes Spiel,** jeder schießt auf jeden. Capture the Flag kommt später.
- **Ein Treffer reicht,** dann startet man neu.
- **Start und Neustart an den Eingängen der Stadt:** Groner Tor, Geismartor, Weender Tor. Dort stehen keine Tore, nur die Straßen heißen so.
  Jeder hat dort seine Kutsche stehen. Man trifft sich in der Mitte.
- **Bewegung:** schneller und mit richtig coolen Animationen, Plan dazu in `BEWEGUNG.md`.
- **Waffe:** eine alte Maschinenpistole mit Trommelmagazin im Mafia-Stil der Zwanziger (Vorbild Tommy Gun, gab es ab 1921), mit Schnellfeuer, aber sie verschießt nur Farbe.
- **Passanten kann man nicht treffen.** Sie weichen lässig aus, zum Beispiel weit nach hinten gelehnt wie in Matrix.
- **Fenster:** In allen 131 begehbaren Häusern kann man oben hinausschießen, die Scheibe zerbricht. Man kann auch hinausspringen.
  Weil die Fenster klein sind, quetscht sich die Figur mit einer Animation hindurch.

## Vorschläge, noch nicht entschieden

- Farben der Spieler: Türkis, Sonnengelb, Himbeere, Blauviolett. Die Waffe selbst bleibt schwarz.
- Beim Neustart steigt die Figur aus ihrer Kutsche, die Kutsche ist in der Farbe des Teams lackiert.
- Schnellfeuer und „ein Treffer reicht“ zusammen sind stark. Zum Ausgleich: Streuung bei Dauerfeuer, sichtbar langsame Farbkugeln, Trommel mit 50 Schuss und spürbares Nachladen.
- Kein Fallschaden, stattdessen abrollen. Beim Durchquetschen ist man angreifbar.
- Ein bis zwei Sekunden Schutz nach dem Neustart, damit niemand an der Kutsche abgefangen wird.
- Die Scheibe ist nach einer Weile wieder heil.
- Bei Capture the Flag klaut man sich statt einer Flagge eine Gans vom Gänseliesel.
- **Näher anfangen:** Von den Eingängen rennt man 67 bis 93 Sekunden bis in die Mitte (Tabelle unten). Bei einem Treffer pro Leben ist das viel.
  Besser wären gleich lange Wege von 150 bis 200 m auf denselben Straßen. Das deckt sich mit den begehbaren Häusern, die alle im Umkreis von 200 m liegen.

## Fertige Bausteine

Lizenz und letzte Änderung am 24.12.2026 auf GitHub nachgesehen. **Keiner ist bisher in unserem Projekt mit Godot 4.8 ausprobiert.**

| Wofür | Baustein | Lizenz | Urteil |
|---|---|---|---|
| Mehrspieler | In Godot eingebaut: `MultiplayerSpawner`, `MultiplayerSynchronizer`, ENet | Godot | **Nehmen.** Reicht für eine Runde im selben WLAN, mehr braucht es dafür nicht |
| Verbinden übers Internet | [netfox.noray](https://github.com/foxssake/netfox) mit [noray](https://github.com/foxssake/noray) | MIT | **Erst fürs Spielen übers Internet.** Verbindet ohne Portfreigabe am Router. Der öffentliche Server ist nur zum Testen, für länger einen eigenen betreiben |
| Schüsse bei schlechter Leitung | [netfox und netfox.extras](https://github.com/foxssake/netfox) | MIT | **Später, falls nötig.** Hat `NetworkWeapon3D` für Geschosse und ein FPS-Beispiel, gut gepflegt. Umbau ist größer, siehe „Mehrspieler“ |
| Vorlage zum Abschauen | [curlyphries/paintball](https://github.com/curlyphries/paintball), Godot 4.6 | MIT | **Lesen.** Paintball mit Farbklecksen, einem Treffer, Neustart und Capture the Flag. Klein: `projectile.gd`, `paint_splat.gd`, `game_state.gd` |
| Vorlage für Lobby | [godot-multiplayer-starter](https://github.com/CodingQuests/godot-multiplayer-starter), Godot 4.7 | MIT | **Lesen.** Lobby, Runden, Beitreten, Testspieler, ohne Add-ons |
| Capture the Flag | [Fatal Contact](https://github.com/zees-games/game-fatal-contact), Godot 4.7 | MIT | **Später lesen.** Sieben Spielarten, hängt aber an vielen eigenen Add-ons |
| Farbkleckse | In Godot eingebaut: `Decal` | Godot | **Nehmen.** Haftet an Wand und Boden, ohne die Karte zu ändern. Lampen und Kleckse im Bild zusammen höchstens 512, bei Schnellfeuer also die ältesten wieder löschen |
| Spur der Kugel | In Godot 4.8 eingebaut: `Trail3D` | Godot | **Nehmen** |
| Glassplitter | [VoronoiShatter](https://github.com/robertvaradan/voronoishatter) | MIT | **Nehmen, nur im Editor.** Einmal eine Scheibe in Splitter zerlegen, das Ergebnis speichern und für alle Fenster benutzen. Nennt sich selbst sehr experimentell |
| Waffe als Modell | Selbst gebaut: `spiel/werkstatt/waffe.py` | eigen | **Fertig.** Schwarzer Stahl, dunkles Holz. Im Spiel keinen Markennamen verwenden |

Nicht nehmen:

- [Simple FPS Weapon System](https://github.com/Jeh3no/Godot-simple-FPS-weapon-system) (MIT, bis Godot 4.7): ordentlich, bringt aber eigene Spielersteuerung, Kamera und
  Waffenwechsel mit. Unsere Figur hat das schon. Für eine einzige Waffe ist eigener Code kürzer als der Umbau.
- [Breakable Glass Custom](https://github.com/Stand43/godot_breakable_glass_custom) (MIT): braucht je Fenster einen eigenen Knoten, unsere Scheiben sind gesammelte MultiMesh-Teile. Laut Autor kaum getestet.
- [GPU Texture Painter](https://github.com/maantho/gpu-texture-painter) (MIT): malt wie in Splatoon, braucht aber eine zweite UV-Karte auf allen Flächen, also einen Umbau der ganzen Stadt.
- GodotSteam: liegt jetzt auf [Codeberg](https://codeberg.org/godotsteam/godotsteam). Erst interessant, wenn das Spiel über Steam laufen soll.

Übernimmst du Code, kommt die Lizenzdatei mit ins Projekt. Add-ons mit fester Version ablegen und einzeln mit `pruefen.sh` testen.

## Was im Projekt schon da ist, und was fehlt

**Kollision.** Godot erledigt das selbst, dafür braucht es kein Add-on. Stadt, Häuser und Spieler haben Kollision, Passanten nicht.

**Fenster (gemessen, 131 Häuser, 3.754 Fenster).**

- Keins davon ist offen: Bei allen steht unsichtbare Kollision in der Öffnung, meist zwei Schichten (Fassade und Innenwand). `karte/werkstatt/geo_in/innen.py` schneidet sie nur bei Türen aus.
- Ein Neubau der Karte ist trotzdem nicht nötig. **Kugel:** Trifft sie innerhalb einer zerbrochenen Scheibe, fliegt sie dahinter weiter.
  **Figur:** Während der Animation ist ihre Kollision aus, sie wird von innen nach außen geführt.
- Normale Fenster (3.548): Scheibe meist 77 bis 97 cm breit und 1,02 bis 1,54 m hoch. Der stehende Spieler ist 1,80 m hoch und 64 cm breit, muss sich also ducken.
  Schaufenster (206): meist 1,8 bis 2,6 m breit und knapp 2 m hoch.
- Fall bis zur Straße, Mitte aller Fenster: 1. Stock 4,2 m, 2. Stock 7,0 m, 3. Stock 9,8 m, 4. Stock 12,4 m.
- **Sicht:** Scheiben sind ab 18 m Abstand gemalt, Räume dahinter werden dann nicht gezeichnet. Einen Schützen am Fenster sähe man von weiter weg also nicht.
  Für zerbrochene Scheiben muss diese Grenze weg, sonst ist es unfair.
- **Dafür braucht es Joshua,** weil es in `karte/` liegt: neue Funktionen in `karte.gd`, etwa `scheibe_bei(p)`, `scheibe_brechen(nr)` und `scheibe_heilen(nr)`, dazu die Sicht.

**Passanten.** 60 Leute, jeder nur ein Eintrag in `passanten.gd`, gezeichnet als MultiMesh.

- Ausweichen braucht deshalb keine Kollision: Beim Schuss den Abstand der Flugbahn zu jedem Passanten ausrechnen und bei wem es knapp wird, das Ausweichen starten.
- Auch wer auf sie zurennt, bringt sie zum Ausweichen: Abstand und Laufrichtung des Spielers reichen, `passanten.gd` kennt ihn schon als `spieler`.
- Die Bewegung gehört in `figuren/passant.gdshader`. Die vier Werte in `INSTANCE_CUSTOM` sind belegt, frei ist der Alphawert der Instanzfarbe.
- Aus nächster Nähe ist die Kugel schneller als die Bewegung. Sie fliegt immer durch, auch wenn das Ausweichen noch läuft.

**Figur.** Hat kein Skelett, `spieler.gd` dreht die Körperteile. Durchquetschen, Abrollen und Zielen werden also auch dort gebaut, fertige Animationen passen nicht.
Alle sähen gleich aus: Mitspieler brauchen eigene Köpfe oder Kleider. Der Kopf ist Joshuas echtes Gesicht und darf nicht in eine öffentliche Fassung.

**Eingänge.** Weg über die Straßen bis zum Gänseliesel, gerannt mit 7,5 m/s. Die Orte fehlen noch in `karte.orte()`. Ein Kutschenmodell gibt es noch nicht, nur Karren, Leiter- und Pritschenwagen.

| Eingang | Straße | Punkt (x, z) | Weg | Rennen |
|---|---|---|---|---|
| Geismartor | Kurze-Geismar-Straße | 307, 341 | 523 m | 70 s |
| Groner Tor | Groner-Tor-Straße | -472, 5 | 600 m | 80 s |
| Weender Tor | Weender Landstraße | -22, -573 | 701 m | 93 s |
| möglicher vierter | Albaniplatz | 515, -83 | 503 m | 67 s |

## Mehrspieler: worauf es ankommt

- **Im WLAN:** Einer öffnet das Spiel, die anderen treten bei. Damit niemand eine Adresse tippen muss, ruft der Gastgeber ins Netz und die anderen zeigen ihn als Liste an
  (`PacketPeerUDP`, in Godot eingebaut). Alle brauchen denselben Spielstand. Windows und Mac fragen beim ersten Mal, ob das Spiel ins Netz darf, in manchen WLANs (Gastnetz) sehen sich Geräte nicht.
- **Jeder steuert seine Figur selbst,** der Gastgeber führt Treffer, Punkte und Neustarts. Unter Freunden reicht das, gegen Schummeln schützt es nicht.
- Der Grund: Die Karte lädt nur rund um eine Figur (`karte.folgen`). Beim Gastgeber fehlen Boden und Wände, wo weit entfernte Mitspieler stehen. Er kann ihre
  Bewegung also nicht nachrechnen, wie netfox es vorsieht. Dafür müsste die Karte um mehrere Figuren laden.
- Der Schütze meldet Treffer mit Ort und Zeit, der Gastgeber bestätigt. Eine zerbrochene Scheibe ist nur eine Nummer, die an alle geht.
- **Kugeln:** `farbkugel.gd` hat Platz für 48 gleichzeitig. Ein Schütze allein hat im Dauerfeuer bis zu 31 in der Luft, im Mehrspieler braucht also jeder seinen eigenen Vorrat.
- Bei Schnellfeuer nicht jede Kugel einzeln schicken, sondern „schießt ab jetzt“ und „hört auf“ mit Richtung und Startzahl für die Streuung. Treffer einzeln.
- Passanten bleiben bei jedem eigene. Weil man sie nicht treffen kann, müssen sie nicht übereinstimmen.
- Schuss, Treffer und Neustart von Anfang an als eigene Funktionen bauen, die später auch übers Netz aufgerufen werden können.

## Reihenfolge

| Schritt | Inhalt | Größe | Wo |
|---|---|---|---|
| 1 | **Fertig:** Waffe mit Schnellfeuer und Visier, Kugel mit Flugbahn, Kleckse, richtiges Modell, Geräusche, Trommel mit 50 Schuss und Nachladen | klein | `spiel/` |
| 2 | **Als Nächstes, auf später verschoben:** Passanten weichen aus, wenn man schießt oder auf sie zurennt | mittel, vor allem die Bewegung | `spiel/`, `figuren/` |
| 3 | Treffer, Neustart an der Kutsche, Schutzzeit, Punkte | klein | `spiel/` |
| 4 | Scheiben brechen und hinausschießen | mittel | `karte/` (Joshua), `spiel/` |
| 5 | Durchs Fenster quetschen, springen, abrollen | mittel | `spiel/`, `figuren/` |
| 6 | Mehrspieler im WLAN. **Zusammen herumlaufen ist fertig** (Aufbau in `SPIEL.md`). Als Nächstes Schüsse und Kleckse übers Netz, dann Schritt 3 gleich für alle. Kommt jetzt vor Schritt 4 und 5 | groß | `spiel/` |
| 7 | Capture the Flag | klein, wenn 6 steht | `spiel/` |

Vor dem Feinschliff an der Waffe kommt am besten das Skelett aus `BEWEGUNG.md`, weil die Haltung darauf aufbaut. Schritt 1 bis 3 gehen ohne Änderung an der Karte. Wer anfängt, trägt sich wie immer in `STAND.md` ein.
