# Sea of Thieves, Teil A: Formen, Farben, gemalte Texturen (Stand 2026-12-23)
Nur Stil übertragen, keine Assets, Figuren, Logos. **Kennzeichen:** [B] belegt durch Quelle · [M] selbst gemessen oder am Bild abgelesen, an Browser-Ansichten von Bildern der Rare-Künstler · [S] Schätzung.
**Grenzen:** [M] sind Endpixel mit Licht und Tonemapping, keine Albedo-Werte. Perspektive verzerrt Maße um grob ±20 %.
Der GDC-Vortrag des Art Directors liegt nur als Video vor; Artikel darüber nennen "ein paar einfache Regeln", aber nicht welche (Q2, Q3). Offizielle Zahlen zu Fasen, Roughness oder Texturauflösung habe ich nicht gefunden.

## 0. Das Wichtigste: wir gegen Sea of Thieves
Bildstatistik [M], unsere Werte aus `gen/Goettingen-1926_Strassen-in-Godot.jpg` (11:16 Uhr, also vor `verzug.py`). Motive sind verschieden (Strand gegen Straße), die Richtung ist trotzdem klar.

| Wert (Tag) | Sea of Thieves | Unsere Straßen | Ziel [S] |
|---|---|---|---|
| Mittlere Sättigung | 0,35-0,53 | 0,21-0,26 | 0,33-0,38 |
| Dunkelste 5 % (Helligkeit) | 0,25-0,40 | 0,10-0,20 | 0,22+ |
| Anteil fast schwarz (V < 0,18) | 0-1 % | 4-18 % | unter 3 % |
| Feindetail (Abweichung vom Weichbild) | 2,6-4,2 | 5,6-7,8 | 4-4,5 |
| Holz, Feinkontrast | 0,02-0,09 | 0,114 | 0,06 |

**Kurz: zu viel Feinrauschen, zu schwarz, zu grau.** Schieflage und Firstdurchhang sind in `verzug.py`/`bauen.py` schon im richtigen Bereich und müssen nicht stärker werden.

## 1. Formensprache
**Belegt:** Komplexe Szenen aus einfachen Körpern bauen, Dinge abgenutzt und geflickt zeigen, glaubwürdig krumm bleiben (Q4). Rare will eine gezeichnet wirkende Welt mit sichtbarem Pinsel, in der man Gegenständen ihre Vorgeschichte ansieht (Q1). Outposts werden aus einer gemeinsamen Teilebibliothek zusammengesetzt (Q5), also Module wie bei uns.

**Gemessen an der Taverne von Golden Sands (Q5). Sie ist selbst ein Fachwerkbau: helle Gefache, braune Balken, rotbraunes Dach.**

| Maß | Sea of Thieves | Bei uns heute | Empfehlung |
|---|---|---|---|
| Zwischenständer / Geschosshöhe | 7-8 % [M] | 0,18 m = 6,5 % (mit Verzug ca. 8 %) | bleibt |
| Eckständer / Geschosshöhe | ca. 15 % [M] | wie Zwischenständer | 0,32-0,36 m |
| Schwelle, Giebelriegel / Geschosshöhe | 13-14 % [M] | 0,22 m = 8 % | 0,30-0,34 m |
| Durchhang Giebelriegel | ca. 3 % der Länge [M] | über Verzug | 1,5-3 % |
| Durchhang First | 1-1,5 % [M] | keiner (`DHG` bog nur die Firstziegel und riss Walmdächer auf, entfernt) | 1-1,5 %, dann für alle Flächen eines Dachs gemeinsam rechnen |
| Abweichung der Ständer vom Lot | meist unter 2° [M] | bis ca. 1,2° | bleibt |
| Kleinteile (Läden, Schilder, Stege) | 2-5° [S] | gering | 2-5° |
| Fase / Balkenbreite | 8-15 % [M] | 9-13 % | bleibt, Highlight fehlt |
| Kerben je Balken | 1-3, 10-40 % tief [M] | keine | siehe Maßnahme 8 |
| Konik Kleinteile (Krug, Eimer) | 1:1,2 bis 1:1,4 [M] | kaum | 1:1,15 |

- **Hierarchie statt Schiefe.** Tragende Hölzer sind rund doppelt so dick wie Füllhölzer. Unser Fachwerk wirkt technisch, weil alle Balken fast gleich stark sind.
- **Linien sind gebogen, das Haus steht aber gerade.** Biegung hat meist einen Bogen je Bauteil, keine Wellen [M].
- Konturen sind facettiert: Rundes hat 8-12 deutliche Flächen [M, Q6]. Schornsteine sind gedrungen, oben breiter, aus groben Quadern [M].
- Balkenenden stehen 3-6 cm über, Stirnflächen sind heller [S]. Traufkante ist ausgefranst, Reihen springen etwa ±5-10 cm [M].
- Bretter sind nie identisch: Breite ±25 %, Länge ±8 %, Winkel ±1,5° [S].
- Für Göttingen dosieren: Bekannte Häuser und Kirchen nur 30-50 % der Übertreibung, Requisiten 100 %.

## 2. Texturen
**Gemessen an Requisiten von George O'Keeffe (Q6), dort auch die unbemalten Sculpts:**
- **Form liegt in der Geometrie.** Die Sculpts haben fast leere Flächen; Detail sitzt an Kanten, Kerben und Rissen.
- **Strichbreite Holz:** Längsbahnen von 1/8 bis 1/3 der Bauteilbreite, beim 19-cm-Balken also 2,5-6 cm. Unsere Maserung ist mit 0,7-1,8 cm drei- bis viermal zu fein.
- **Sprung zwischen Bahnen:** 6-16 % Helligkeit plus Farbwechsel von etwa 10° (rötlich gegen gelblich). Innerhalb einer Bahn fast Ruhe, Streuung 2-3 %.
- **Kanten-Highlight Holz:** neutral beleuchtet +10-30 %. In der Sonne wird die Kante golden, (130,90,63) zu (201,157,81), auch an Unterkanten. Breite ca. 8-12 % des Balkens, stellenweise unterbrochen. Bei Eisen +45-60 %, schmaler.
- **Fugen und Kontakte:** warmes Violettbraun, z. B. (61,48,58), nie Schwarz.
- **Verlauf:** Balkenmitte etwa 10 % heller als die Ränder [M]. Nach unten 15-25 % dunkler und wärmer, unterste 60-80 cm der Wand [S].
- **Detailinseln:** Mauerfugen an der Taverne sind nur etwa zu 1/3 bis 1/2 gezeichnet, der Rest ist Fläche [M]. Faustregel: 70 % ruhig, 20 % mittel, 10 % dicht [S].
- **Normalmaps:** nur große Formen (Fasen, Risse, breite Kerben), kein Mikrorauschen [S nach Sculpts]. Der Pinsel sitzt vor allem in der Farbe.
- **Roughness [S]:** Holz 0,75-0,9 · Putz 0,9-0,95 · Stein 0,8-0,9 · Ziegel 0,7-0,8 · Eisen 0,4-0,55 · Messing 0,3-0,4. Varianz großflächig, ±0,08.
- So arbeiten Künstler ähnlicher Stile: Kanten und Verschattung erst aus Krümmung/Position erzeugen, dann von Hand übermalen; Striche mit etwa halber Deckkraft überlagern statt verwischen (Q8). Etwas Licht direkt in die Farbe malen (Q9).

## 3. Farben (alle RGB [M], wenn nicht anders markiert)
| | Tag | Abendsonne | Dämmerung | Nacht |
|---|---|---|---|---|
| Himmel oben | 78,164,212 | 197,94,67 | 69,84,112 | 0,14,43 bis 2,37,82 |
| Himmel unten | 118,193,223 | 240,164,97 | 122,119,143 | 4,27,44 |
| Wolken | fast weiß [S] | rosa-orange [S] | 143,101,120 | 96,62,91 |
| Heller Boden, Licht | 244,241,224 | 249,223,148 | 24,39,70 (Schatten) | 172,90,55 (Holz im Feuerschein) |
| Boden, Schatten | 137,145,162 | 50,36,33 | dito | 12,17,46 (Holz) |
| Holz Licht / Schatten | 130,90,63 / 85,59,52 | 138,53,5 (Palmstamm) / 77,44,26 | 187,117,63 / 17,14,23 | 172,90,55 / 12,17,46 |
| Stein Licht / Schatten | 195,192,174 / 117,99,94 | - / 69,37,18 | - | - / 14,19,22 |
| Grün Licht / Schatten | 97,126,38 / 42,73,44 | 25,31,0 (Schatten) | 36,34,9 | 155,115,1 / 7,21,1 |

- **Tag:** Schatten behalten 50-65 % der Helligkeit und kippen ins Blauviolette (Farbton 220-250°). Unser Pflasterschatten ist mit 49-52 % hell genug, kippt aber ins Türkise (ca. 190°). Zu dunkel sind bei uns die Fassaden im Schatten.
- **Abend:** Fast alles rückt in einen Farbton (12-45°). Grün wird oliv, Schatten bleiben warm und werden sehr dunkel (ca. 1/5).
- **Nacht:** Zweifarbig. Feuerinseln (Farbton 18-45°, Sättigung 0,7+) gegen Blau (210-230°), Helligkeitssprung 1:4 bis 1:5.
- **Akzente:** Rot (224,98,93 / 169,87,72 / 125,30,29), dazu Petrol (79,109,126) und Messing. Tagsüber unter 1 % der Bildfläche [M]. Akzente markieren, wohin man schauen soll (Schild, Eingang, Fahne).
- Dunst: Ferne Felsen werden zu fast einfarbigen Flächen (159,205,219), Kontrast verschwindet, Silhouette bleibt.

## 4. Regeln je Material (abgeleitet; Maße [S], RGB-Werte [M] außer Dachschatten)
**Holz**
1. 3-6 breite Bahnen je Balken, 6-16 % Sprung, Farbton 18-28°; keine Haarmaserung.
2. Mitteltöne statt Schwarz: im Licht um (130,90,63), im Schatten nicht unter (60,45,45).
3. Goldene Kante auf jeder Fase, 60-70 % der Länge.
4. Höchstens 1 Riss je 0,8-1,2 m, dafür deutlich: 1-2 cm breit, 15-40 cm lang, violettbraun, mit heller Lippe.
5. Rautennägel aus Eisen (4-5 cm) an jedem zweiten Knoten; ersetzen viel Texturdetail. Bei uns besser Holznägel, die sind für Fachwerk plausibel [S].

**Putz / Gefache**
1. Große ruhige Fläche, Feinkontrast unter 0,02; unser `putz` liegt mit 0,023 schon fast richtig.
2. 2-3 breite Spachtelbahnen je Gefach (25-50 cm), Sprung 4-7 %.
3. Dunkler Saum an den Balken, 6-10 cm, -20 bis -25 %, Richtung Rotbraun.
4. Schäden als Inseln: in 10-15 % der Gefache eine Ecke mit 4-12 groben Ziegeln und dicker Putzkante.
5. Keine zwei Nachbarfelder gleich: Helligkeit ±4 %, Farbton ±3°.

**Stein / Pflaster**
1. Facettiert: 3-5 Ebenen je Stein, Oberseite hell und warm, Seite dunkel und kühl.
2. Sockelquader groß (45-70 cm), Fase 3-5 cm, Fugen 2-3 cm.
3. Pflaster: nur jeder dritte bis vierte Stein voll gezeichnet, Rest per Fuge mit 40 % Kontrast; Streuung zwischen Nachbarn ±6 % statt ±9 %.
4. Moos und Schmutz in Flächen von 0,5-2 m, nicht als Punkte.

**Dachziegel**
1. Lesbar ist die Reihe, nicht der einzelne Ziegel: Reihenschatten kräftig, senkrechte Fugen nur 40-50 % davon.
2. Farbe in Gruppen von 3-8 Ziegeln variieren (±10 %), dazu 3-5 % Ausreißer: heller, dunkler, verrutscht.
3. Reihenkante ±2-3 cm im Feld, ±5-10 cm an der Traufe.
4. Schatten violettbraun (60,38,44) statt fast schwarz.
5. First und Ortgang als dicke, klare Linie; sie tragen die Silhouette.

**Stoff**
1. Dick und schwer: 2-3 cm Materialstärke, sichtbarer Saum.
2. 3-5 große Falten, Durchhang 8-15 % der Spannweite.
3. Licht scheint durch: von hinten beleuchtet warm (181,112,46) [M].
4. Ausgefranste Kante mit 2-4 Kerben, ein bis zwei Löcher oder ein Flicken je Stück.

**Metall**
1. Dunkelgrau mit leichtem Violett (48,46,50), Fläche ruhig; Glanz nur über Kante (83,78,84).
2. Beschläge 20-40 % dicker als echt, Nieten 3-5 cm als kleine Pyramiden.
3. Stangen leicht krumm (1-2 %); Messing und Gold nur an Schildern, Laternen, Türgriffen.

**Laub**
1. Große Einzelblätter mit klarer Form; Büsche als 3-5 Kugelmassen mit ruhigem Umriss.
2. Zwei Töne plus Glanz: Schatten (42,73,44), Licht (97,126,38), Spitzen (193,205,78).
3. Durchlicht gelbgrün; gegen die Sonne leuchten Blattränder. Roter Akzentbusch höchstens einer je Blickachse.

## 5. Was "nicht billig" macht, und typische Fehler
- Eine Lichtlogik über alles: Kanten, Fugen, Schatten überall gleich gefärbt. Ruhe neben Dichte; alles gleich detailliert ergibt Rauschen.
- Rare setzt stilisierte Formen in ein technisch hochwertiges Umfeld: simuliertes Wasser, räumliche Wolken, berechnete Seilkurven (Q7).

| Fehler von Nachahmern [S] | Gegenmittel |
|---|---|
| Fotorauschen durch Ölfilter gejagt | Bahnen und Flächen bewusst setzen (auch bei Fortnite wurden vereinfachte Fototexturen zu unruhig, Q4) |
| Schwarze Fugen, schwarze Balken, Comic-Outlines | violettbraune Fugen, goldene statt weiße Kanten |
| Alles gleich schief | Haus ruhig, Kleinteile schief |
| Sichtbare Kachelwiederholung | großer Farbverlauf über 8-15 m im Shader |
| Dünne Bretter, papierdünne Dächer | Mindeststärke 4 cm, Dachkante 14-18 cm |

## 6. Fünfzehn Maßnahmen, nach Priorität
Codeangaben beziehen sich auf den Stand 12:14 Uhr und sind ungetestet. Farben als sRGB; im Godot-Shader wird linear gerechnet.

| # | Maßnahme | Wirkung | Aufwand | Umsetzung |
|---|---|---|---|---|
| 1 | Holztextur neu, breite Bahnen | hoch | klein | `tex.py` holz: `noise(4,90)` und `noise(10,220)` ersetzen durch `noise(3,32)`, in 4 Stufen gerastert, Sprung 14 %; Farbton je Bahn ±5°; Risse nur 2-3 je Kachel. Ziel Feinkontrast 0,06 |
| 2 | Goldkante auf Balken | hoch | klein | `balken.gdshader`, siehe unten. Breite 1-3 cm, Stärke 0,6, zu 35 % unterbrochen |
| 3 | Balken aufhellen | hoch | klein | `HLZ` in `bauen.py` ca. x1,35: (.60,.42,.29), (.56,.39,.27), (.64,.30,.21). Ein Drittel der Häuser dunkel lassen, aber nicht unter (.42,.32,.27) |
| 4 | Balkenhierarchie | hoch | klein | `fas2.py`: Eckständer .18 zu .33, Schwelle .22 zu .31, Rähm .17 zu .22, Streben .13-.15. Eck und Schwelle stehen 3-4 cm weiter vor |
| 5 | Schatten färben, Fassaden aufhellen | hoch | klein | `welt.gd`: Umgebungslicht +10-15 %, `ambient_light_color` (.62,.60,.78), `ambient_light_sky_contribution` 0,6. Ziel: Pflasterschatten Farbton 220-250°, dunkelste 5 % des Bildes über 0,22. SDFGI ist an, Wirkung also im Bild prüfen |
| 6 | Gemalter Saum um Balken | hoch | mittel | Zweite Fläche im Modul `balken`: 8 cm breiter je Seite, 3 cm nach unten versetzt, `blend_mul`, (.78,.70,.72), weich auslaufend, nur bis 45 m. Balken werfen laut `SCHATTEN` heute keinen Schatten |
| 7 | Pflaster beruhigen | hoch | mittel | `boden.gdshader`: Fugenkontrast x0,55; ab 12 m Entfernung Mischung zu weichem Mittelton (bis 60 %); dunkle Verlaufszone 0,8 m vor Hauswänden, -20 % |
| 8 | Kerben und Balkenenden | mittel | mittel | 4 Varianten des Moduls `balken` mit 1-3 V-Kerben (2-4 cm tief, 4-7 cm breit), Auswahl per Hash; Stirnflächen +15 % heller, Überstand 4 cm |
| 9 | Dach: Reihen statt Ziegel | mittel | klein | `tex.py` ziegel: senkrechte Fugen auf 45 %, Fugenfarbe (.24,.15,.17), Gruppenfarben; in `dach()` Traufreihe ±6 cm, sonst ±2 cm |
| 10 | Dicke Dachkanten | mittel | mittel | Ortgangbrett .28 x .07 m, Firstziegel Radius .16 m mit ±2 cm, Traufkante .16 m; Schornstein .62 zu .85 m, oben +10 % |
| 11 | Wandverlauf und Großflecken | mittel | klein | Vertexfarbe Putz: unten 0,8 (bis 0,7 m), unter Traufe und Vorkragung 0,78 auf 0,6 m; Weltrauschen mit 9 m Periode ±6 %, warm/kühl |
| 12 | Putzinseln mit Ziegeln | mittel | mittel | 10-15 % der Gefache, 0,3-0,8 m², Putzrand 2 cm dick als Geometrie; an bekannten Häusern weglassen |
| 13 | Sättigung und Akzentplan | mittel | klein | Gefachfarben Sättigung x1,25, `adjustment_saturation` 1,08 zu 1,12; je 25 m Straße ein kräftiger Akzent (Tür, Schild, Markise), zusammen unter 2 % |
| 14 | Kleinteile schief und konisch | mittel | klein | Läden, Schilder, Kisten 2-5° verdreht; Fässer, Kübel, Laternenfüße 1:1,15; Beschläge x1,3 |
| 15 | Laub in Massen | niedrig | mittel | 4-5 Kugelmassen, Blatt x1,4, halbe Anzahl; drei Töne aus Abschnitt 4; Durchlicht (.45,.50,.12) |

Empfohlene Reihenfolge: 1-5 zusammen (alles klein), dann neu rendern und die Tabelle in Abschnitt 0 nachmessen. Danach 6, 7, 9, 11.

**Goldkante, Skizze für `balken.gdshader` (ungetestet):**
```glsl
varying vec2 rand_m;                       // Lage quer zum Balken und halbe Breite, in Metern
// vertex():   rand_m = vec2(v.y, 0.5 * s.y);
// fragment():
vec3 a = texture(farbe, UV).rgb * COLOR.rgb;
float r = texture(farbe, UV * 0.3).g;      // grobes Wackeln
float d = rand_m.y - abs(rand_m.x) + (r - 0.5) * 0.02;
float k = (1.0 - smoothstep(0.010, 0.030, d)) * smoothstep(0.35, 0.55, texture(farbe, UV * 0.17).g);
ALBEDO = mix(a, min(a * vec3(2.0, 2.4, 1.5), vec3(0.62)), 0.6 * k);
```
Die Schwellen 0.35/0.55 hängen von der neuen Holztextur ab und müssen danach eingestellt werden.

**Abwägung 1926:** `haeuser_muster.md` hält für 1926 mehr verputzte Häuser für plausibel (Schätzung); dunkle Balken sind dort von heutigen Fotos abgelesen. Maßnahme 3 und 12 sind daher Stil, nicht Befund; echte Einzelhäuser behalten ihre belegte Farbe und bekommen nur Kante und Bahnen.

## Quellen
- Q1 ArtStation Magazine, Rare Art Blast 2018: https://magazine.artstation.com/2018/04/rare-sea-thieves-art-blast/
- Q2 80 Level zum GDC-Vortrag von Ryan Stevenson: https://80.lv/articles/gdc18-visual-adventures-on-sea-of-thieves (Video https://www.youtube.com/watch?v=BzppoQTG3m0, nicht ausgewertet)
- Q3 Game Developer zum selben Vortrag: https://gamedeveloper.com/art/video-how-rare-crafted-the-look-and-feel-of-i-sea-of-thieves-i-
- Q4 Habrador, Stilnotizen zu Sea of Thieves und Fortnite (Sekundärquelle): https://blog.habrador.com/2018/08/stylized-graphics-fortnite-sea-of-thieves.html
- Q5 Dom Shaw, Golden Sands Outpost (Rare, Level Art), 7 Bilder: https://domshaw.artstation.com/projects/4nPrk
- Q6 George O'Keeffe, Props (Rare), Requisiten und Sculpts: https://tino-george.artstation.com/projects/5LWVg
- Q7 Ang u. a., The Technical Art of Sea of Thieves, SIGGRAPH 2018: https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf
- Q8 Sophee Jay, Breakdown eigener Requisiten (nicht Rare): https://sopheejay.artstation.com/blog
- Q9 Tobias Koepp, Kraken Attack, von Sea of Thieves inspiriert, nicht Rare (2016): https://80.lv/articles/kraken-attack-stylized-approach-to-pbr
- Ergänzend angesehen: Hannah Knowles, Molten Sands Fortress (https://hlsmith.artstation.com/projects/3oLwLJ); Rare, Art of Adventure (https://www.seaofthieves.com/news/a-closer-look-at-the-art-of-adventure)
- Aufwand: 24 von 25 Web-Aufrufen. Nicht geprüft: Digital Foundry, Unreal-Blog.
