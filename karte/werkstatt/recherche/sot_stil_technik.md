# Sea of Thieves, Stil-Technik Teil B: Licht, Himmel, Nebel, Laub, Shader, Nachbearbeitung

Ziel: Stil auf „Göttingen 1926“ (Godot 4.8, Forward+, RTX 4070) übertragen, keine Assets. Stand 23.12.2026, 25 von 25 Web-Aufrufen verbraucht.
Kennung: **[B]** belegt (Quelle Q1 bis Q9 unten) · **[M]** am Projekt gemessen oder gerechnet · **[E]** Engine-Wissen, nicht nachgeschlagen, in 4.8 prüfen · **[S]** Schätzung nach Augenmaß.

**Lücken:** Zu Schatten, Tageszeiten, Nebel, Laub und Nachbearbeitung in Sea of Thieves (SoT) fand ich keine lesbare Primärquelle. Rares Lichtvideo („Let There Be Light“) war nicht abrufbar, PC Games Hardware gesperrt, Digital Foundry nur als Forenlink zu finden, der GDC-Vortrag von Ryan Stevenson nur als Video (youtube.com/watch?v=BzppoQTG3m0, nicht ausgewertet). Solche Aussagen stehen hier als [S].

**Shadertest:** Die vier Shader unten wurden aus dieser Datei gelesen, in GLSL umgeschrieben, in Chromium/WebGL2 übersetzt und mit dem echten Baum-Mesh und den echten Texturen gerendert (ohne Schatten, SDFGI, Nebel; eigene Filmic-Kurve, Belichtung 1,35 bis 1,5). Kantenlicht, Pfützen und Fensterglut liefen dabei in einem Testmaterial. In Godot 4.8 selbst lief noch nichts, die Ergänzungsschnipsel vor 7d sind ungeprüft.
## 0. Was belegt ist
- Rares Art Director beschreibt eine illustrierte Welt mit sichtbaren Pinselspuren, in der alles in Bewegung ist und große, plastische Wolken am Himmel stehen. [B Q2]
- Regeln aus dem GDC-Vortrag, aus zweiter Hand: Formen vereinfachen, Fotos nie direkt als Textur, leicht schiefe Objekte, Gebrauchs- und Reparaturspuren, Licht als Stimmungsträger. [B Q3]
- Wolken sind dort undurchsichtige Meshes mit Licht je Vertex und angenähertem Streulicht, kein Raymarching. Sie laufen über einen Puffer in Viertelauflösung mit Weichzeichner und Verzerrungstextur; ferne Wolken bekommen harte, comichafte Kanten. Wind schiebt sie, am Rand springen sie auf die andere Seite. [B Q1]
- Wasser mischt Tiefen- und Streulichtfarbe nach Blickwinkel, Sonnenstand und Wellenkamm. Gleiche Idee für uns: Durchlicht nach Sonne und Dicke fälschen statt rechnen. [B Q1]
## 1. Beleuchtung
Ist-Zustand aus `Goettingen-1926_Strassen-in-Godot.jpg`: Pflaster Sonne zu Schatten 5,7 : 1 (linear, aus dem fertigen Bild nach dem Tonemapping). Balken, Türen, Stamm und Kronenunterseite liegen im Schatten bei sRGB 22 bis 30, also fast schwarz. [M] Das ist der größte Abstand zum gemalten Look.
- **Verhältnis:** Ziel 3 bis 4 : 1 vormittags, 4 bis 5 : 1 abends; große dunkle Flächen nie unter sRGB 45. Dunkle Albedos anheben: Holz mindestens sRGB 60/50/42, Laub 61/90/36. [S]
- **Schattenfarbe:** blauviolett statt grau, Licht cremegelb. Hebel ist `umgebung` im Himmel-Shader, denn SDFGI liest das Himmelslicht (`sdfgi_read_sky_light`, Standard an [B Q4]). `ambient_light_color` greift erst bei `sky_contribution` unter 1 [B Q4] und in SDFGI-Reichweite kaum [E].
- **Fülllicht:** zweites DirectionalLight gegenüber der Sonne, ohne Schatten, `light_specular = 0`, `sky_mode = SKY_MODE_LIGHT_ONLY`. Gibt Schattenfassaden Form, kostet fast nichts. [S]
- **Weichheit:** Kontakt scharf, weiter weg weich. `light_angular_distance` 0,6 (Tag) bis 1,0 (abends). `shadow_opacity` 0,90 bis 0,94 hellt billig auf. Schattenreichweite von 110 auf 180 m, sonst endet der Schatten sichtbar in den langen Straßen. [S]
- **Durchlicht:** Laub, Markisen, Fahnen, Wäsche über `BACKLIGHT`; laut Doku die billigere Näherung an Subsurface Scattering [B Q5]. Markise: 0,35 × Stofffarbe [S]. Echtes SSS nur für Gesichter in Nahaufnahme.
- **Kantenlicht:** `RIM` 0,15, `RIM_TINT` 0,7 auf Fassaden, 0,3 auf Figuren. Mehr wirkt wie Plastik. [S]
- **GI:** SDFGI behalten, einzige automatische Lösung für bewegte Sonne im Freien; laut Doku aber die langsamste [B Q6]. LightmapGI wäre schneller, ihr indirektes Licht folgt der Sonne jedoch nicht [B Q6]; mit 251 Kacheln × 3 Tageszeiten unpraktisch.
- **Stärkste Tageszeiten [S]:** 1. goldene Stunde (warm gegen violett), 2. blaue Stunde/Nacht mit Fensterglühen, 3. Vormittag mit 40 bis 45° Sonnenhöhe. Mittag ist am schwächsten.
- **Achtung Straßenschlucht [M]:** 12 m Traufhöhe werfen bei 42° 13 m Schatten, bei 14° 48 m. Quer zur Straße liegt abends alles im Schatten. Azimut deshalb so wählen, dass die Sonne eine Hauptachse entlangstreift.
## 2. Himmel und Wolken
- **Form:** wenige große Haufenwolken mit flachem Boden und runden Ballen, dazu eine kleine ferne Reihe im Dunst. Genau drei Tonstufen je Wolke, Pinselkante statt Weichzeichner. Heute sind es waagerechte Schleier, die wenig Volumen zeigen. [S]
- **Farbe:** Licht cremeweiß, nie reines Weiß; Schatten blaugrau bis violett. **Bewegung:** 0,1 bis 0,2°/s, ferne Reihe halb so schnell. [S]
- **Umsetzung:** `himmel.gdshader` ersetzt das Panorama. Zwei Dichteproben (hier und Richtung Sonne) ergeben das Wolkenlicht, das ist unser billiger Ersatz für das Vertexlicht aus Q1. Näher am Original wären 40 bis 60 Wolken-Meshes; in engen Straßen sieht man dafür zu wenig Himmel. [S]
- **Falle:** `TIME` im Himmel-Shader lässt die Radiance-Cubemap jeden Frame neu rechnen [B Q7]. Deshalb 128er Größe, `PROCESS_MODE_INCREMENTAL` und keine Wolken im Cubemap-Durchgang.
## 3. Luftperspektive und Nebel
- Dichte 0,0010 schluckt heute auf 300 m nur 26 %. Mit 0,0020 sind es 45 %, mit 0,0022 48 %; auf 100 m bleiben rund 80 % Klarheit. [M, exponentielle Formel]
- Nebelfarbe gleich `dunst` im Himmel, sonst entsteht am Straßenende eine Kante. `fog_sky_affect` 0 lassen, der Shader malt den Dunst selbst. `fog_aerial_perspective` 0,2 bis 0,35 zieht Himmelsfarbe in die Ferne und braucht `BG_SKY` [B Q4].
- Höhennebel nur morgens und nachts in Senken und am Leinekanal: `fog_height` knapp über Straßenniveau, `fog_height_density` 0,03 bis 0,06. Das Gelände ist uneben, also am tiefsten Punkt prüfen. [S]
- God Rays: Volumetric Fog nur abends und nachts, dünn (0,005 statt Standard 0,05), `anisotropy` 0,6 und Sonne mit `light_volumetric_fog_energy` 2,5; `volumetric_fog_sky_affect` auf 0,2, sonst wird der gemalte Himmel grau. Strahlen entstehen dann von selbst in Gassen und unter Kronen. [S]
## 4. Vegetation
- **Krone:** 5 bis 9 abgeflachte Ballen, asymmetrisch, dazu 10 bis 15 % Karten, die den Umriss brechen. **Karten:** 250 bis 400 Stück zu 0,6 bis 0,9 m mit je 6 bis 10 gemalten Blättern statt der heutigen einzelnen Vierecke; Alpha-Scissor plus MSAA. [S]
- **Normalen-Trick:** Karten übernehmen die Normalen einer glatten Hülle im Inneren, so läuft ein Lichtverlauf über die ganze Krone; die innere Hülle verdeckt zugleich die hinteren Karten [B Q8]. Bei uns im Vertexshader mit 75 % Kugelanteil, kein neuer Export nötig. `LIGHT_VERTEX` verschiebt nur Licht- und Schattenberechnung [B Q5]; dass so der harte Eigenschatten der Krone verschwindet, ist zu prüfen [E].
- **Farbe:** unten/innen dunkel und kühl, oben hell und gelb, je Baum anderer Ton. **Wind:** drei Ebenen (Krone mit Böe, Äste, Blattflattern); Auslenkung wächst mit Höhe², deshalb bleibt der Kronenansatz am starren Stamm.
## 5. Gebäude
Bausteine in `stil.gdshaderinc`: Weltfarbe, Verlauf, Sockelschmutz mit Moos an Nordseiten, Kantenlicht, Pfützen, Fensterglut.
- **Kacheln brauchen UV2:** x = Meter über Gelände am Haus, y = Kantenmaske. Ohne UV2 ist alles „Sockel“ und wird dunkel. Die Maske braucht eine Punktreihe etwa 6 cm neben jeder Kante (4 bis 8 Dreiecke je Wand). Blender spiegelt V beim glTF-Export, dann 1 − y schreiben. [E]
- **Balken und Werkstein** brauchen nichts davon: `kasten_kante()` rechnet die Kante aus Größe und Position (Mesh reicht von −0,5 bis 0,5, z 0 bis 1 [M]).
- **Glanz:** `SPECULAR` 0,3 bis 0,35, Rauheit 0,8 bis 0,95. Glänzen dürfen nur Glas, Metall, Glasur, Nässe. **Pfützen:** Spiegelung über eine ReflectionProbe je Platz im Modus „Once“, laut Doku der schnellste Modus [B Q6]; SSR nur als Option.
## 6. Nachbearbeitung
- **Tonemapper:** Filmic behalten, `tonemap_white` 4 auf 6. AgX entsättigt helle Farben, das kostet gemalte Buntheit; nur als A/B-Test mit Sättigung 1,2. ACES meiden, zu hart. [S]
- **LUT:** `adjustment_color_correction` arbeitet nach dem Tonemapping und nur in SDR [B Q4]. Ein GradientTexture1D reicht: Schwarz auf #0B0A14, Mitte neutral, Weiß auf #FFF8EC. [S]
- **Glow:** Modus Screen, Schwelle 1,0 am Tag, nachts 0,8. **Vignette:** höchstens 15 %. **Schärfe:** kein Filter; MSAA 4x, 16x anisotrop und `texture_mipmap_bias` −0,25 halten Pinselstriche klar. TAA verschmiert sie. [S]
- **Kuwahara: Nein als Vollbildfilter.** Test am eigenen Bild, 960 × 540 je Ansicht [M] (in 1080p etwa doppelter Radius): Bei Radius 2 werden Ladenschilder unlesbar, bei Radius 4 zerfallen Fenstersprossen und fernes Fachwerk. Die kreisförmige Variante braucht rund 40 × Radius Lesezugriffe je Pixel (aus dem Code in Q9 abgeleitet), bei Radius 4 in 1440p etwa 590 Mio. je Bild. Besser: Filter **offline über die Albedo-Texturen** laufen lassen, kostet zur Laufzeit nichts und flimmert nicht.
## 7. Code
Vorbereitung. Farben immer als `Color()` aus dem Skript setzen: Ob Standardwerte im Shader linear umgerechnet werden, ist offen [E]. Rauschbilder: `ballen` = umgekehrtes, kachelbares Zellrauschen (0,6 × 8 Zellen + 0,28 × 16 + 0,12 × 32, auf 0..1 normiert), `pinsel` und `rauschen` = weiches fBm um 0,5, je 512².
```gdscript
# project.godot:  [shader_globals]
# nacht={"type":"float","value":0.0}   naesse={"type":"float","value":0.0}      (je eine Zeile)
# wind={"type":"vec4","value":Vector4(0.8, 0.6, 0.4, 0)}   sonne_richtung={"type":"vec3","value":Vector3(0.7, 0.6, 0.3)}
himmel.sky_material = himmel_mat; himmel.radiance_size = Sky.RADIANCE_SIZE_128     # ShaderMaterial mit himmel.gdshader
himmel.process_mode = Sky.PROCESS_MODE_INCREMENTAL
himmel_mat.set_shader_parameter("zenit", Color("2f7fc4"))   # übrige Farben ebenso, Werte in 7d
RenderingServer.global_shader_parameter_set("sonne_richtung", sonne.global_basis.z)   # +Z zeigt zur Sonne
```
### 7a) Himmel: `shader/himmel.gdshader`
```glsl
shader_type sky;
render_mode disable_fog;
uniform sampler2D ballen : repeat_enable, filter_linear;   // R: Zellrauschen, hell = Ballenmitte, nahtlos
uniform sampler2D pinsel : repeat_enable, filter_linear;   // R: weiches Rauschen/Pinselstriche, nahtlos
uniform vec3 zenit : source_color; uniform vec3 mitte : source_color; uniform vec3 dunst : source_color;
uniform vec3 wolke_licht : source_color; uniform vec3 wolke_schatten : source_color;
uniform vec3 umgebung : source_color;   // färbt NUR das Umgebungslicht, nicht den sichtbaren Himmel
uniform float menge = 0.65; uniform float sterne = 0.0;
uniform float tempo = 0.0004;           // Umläufe je Sekunde (0.0004 = 0,14 Grad/s)
float zufall(float n) { return fract(sin(n * 91.345) * 47453.5453); }
// q.x = Himmelsrichtung in Umläufen, q.y = Höhe (0 Horizont, 1 Zenit); > 0 = Wolke; zahl muss gerade sein (Naht)
float dichte(vec2 q, float zahl, float basis, float gross, float saat) {
	float z = q.x * zahl; float form = -2.0;
	for (int i = -1; i <= 1; i++) {
		float c = floor(z) + float(i); float k = mod(c, zahl) + saat;
		vec2 m = vec2(c + 0.5 + 0.6 * (zufall(k) - 0.5), basis * (0.75 + 0.6 * zufall(k + 1.3)));
		vec2 d = (vec2(z, q.y) - m) / vec2(0.42 + 0.30 * zufall(k + 5.1), gross * (0.55 + 0.75 * zufall(k + 2.1)));
		d.y *= d.y < 0.0 ? 3.5 : 1.0;   // flacher Boden, runde Kuppel
		form = max(form, 1.0 - length(d) - 3.0 * step(menge, zufall(k + 3.7)));
	}
	vec2 u = vec2(q.x, q.y * 0.25);
	float b = textureLod(ballen, u * zahl * 0.5 + saat * 0.13, 0.0).r * 0.7 + textureLod(ballen, u * zahl * 1.5 + saat * 0.37, 0.0).r * 0.3;
	return form + (b - 0.60) * 1.5 * smoothstep(-0.55, 0.15, form);
}
vec4 wolken(vec2 q, vec2 zur_sonne, float strich, float zahl, float basis, float gross, float saat) {
	q += vec2(TIME * tempo * (zahl < 12.0 ? 1.0 : 0.5), 0.0) + (strich - 0.5) * vec2(0.004, 0.010);   // Zug + Pinselkante
	float d = dichte(q, zahl, basis, gross, saat);
	if (d < 0.0) { return vec4(0.0); }
	float v = dichte(q + zur_sonne * gross * 0.25, zahl, basis, gross, saat);     // zweite Probe Richtung Sonne
	float hell = clamp(0.42 + (d - v) * 0.85, 0.0, 1.0) + (strich - 0.5) * 0.30;
	float ton = 0.55 * smoothstep(0.22, 0.38, hell) + 0.45 * smoothstep(0.55, 0.75, hell);   // drei Farbtöne
	return vec4(mix(wolke_schatten, wolke_licht, ton), smoothstep(0.0, 0.07, d));
}
void sky() {
	float auf = asin(clamp(EYEDIR.y, -1.0, 1.0)) / (0.5 * PI);
	vec3 f = mix(mix(dunst, mitte, smoothstep(-0.02, 0.24, auf)), zenit, smoothstep(0.15, 0.80, auf));
	vec3 s = LIGHT0_ENABLED ? LIGHT0_DIRECTION : vec3(0.0, 1.0, 0.0);      // zeigt zur Sonne
	vec3 sf = LIGHT0_ENABLED ? LIGHT0_COLOR : vec3(0.0);
	float mu = max(dot(EYEDIR, s), 0.0);
	f += sf * (0.16 * pow(mu, 6.0) + 0.30 * pow(mu, 48.0));
	if (AT_CUBEMAP_PASS) {
		f *= umgebung;                  // Schattenfarbe steuern; Wolken weglassen, damit nichts flackert
	} else if (auf > 0.0) {
		vec2 q = vec2(atan(EYEDIR.x, EYEDIR.z) / TAU, auf);
		vec2 sq = vec2(atan(s.x, s.z) / TAU, asin(clamp(s.y, -1.0, 1.0)) / (0.5 * PI));
		vec2 l = vec2((fract(sq.x - q.x + 0.5) - 0.5) * 4.0, sq.y - q.y);
		l = normalize(l + 0.0001) * vec2(0.25, 1.0);
		float strich = textureLod(pinsel, vec2(q.x * 12.0, q.y * 5.0), 0.0).r;
		f *= 0.97 + 0.06 * textureLod(pinsel, vec2(q.x * 3.0, q.y * 2.0), 0.0).r;               // gemalter Grund
		f += sterne * step(0.9975, zufall(dot(floor(q * vec2(900.0, 225.0)), vec2(1.0, 57.0)))) * auf;
		f = mix(f, sf * 2.0, smoothstep(0.9994, 0.9996, mu));
		vec4 w = wolken(q, l, strich, 18.0, 0.10, 0.13, 40.0);
		f = mix(f, mix(w.rgb, dunst, 0.45), w.a);                 // ferne Reihe, im Dunst
		w = wolken(q, l, strich, 8.0, 0.21, 0.27, 0.0);
		f = mix(f, w.rgb + sf * 0.35 * pow(mu, 10.0), w.a);       // nahe Reihe, Durchlicht um die Sonne
	}
	COLOR = mix(f, dunst * 0.55, smoothstep(0.0, -0.15, auf));
}
```
### 7b) Laub: `shader/laub.gdshader`
```glsl
shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap;
global uniform vec4 wind;             // xy Richtung (Länge 1), z Stärke 0..1
global uniform vec3 sonne_richtung;   // Weltraum, zeigt ZUR Sonne
uniform sampler2D blatt : source_color, hint_default_white, filter_linear_mipmap_anisotropic;
uniform vec3 farbe_unten : source_color; uniform vec3 farbe_oben : source_color;
uniform vec3 krone_mitte = vec3(0.0, 6.2, 0.0); uniform vec3 krone_radius = vec3(3.4, 3.6, 3.4);   // passt zu "baum"
uniform float kugel = 0.75;           // 0 = echte Normalen, 1 = reine Kugelnormalen
uniform float durchlicht = 0.7; uniform float licht_schub = 2.0;   // Meter; nimmt der Krone den harten Eigenschatten
varying vec3 krone; varying float eigen;
void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz; vec3 p = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	eigen = fract(sin(dot(o.xz, vec2(12.99, 78.23))) * 437.58);
	krone = (VERTEX - krone_mitte) / krone_radius;
	NORMAL = normalize(mix(NORMAL, normalize(krone + vec3(0.0, 0.2, 0.0)), kugel));
	float h = clamp(VERTEX.y / (krone_mitte.y + krone_radius.y), 0.0, 1.0);
	float boe = 0.5 + 0.5 * sin(TIME * 0.9 - dot(o.xz, wind.xy) * 0.08);             // Böe läuft durch die Straße
	vec3 weg = vec3(wind.x, 0.0, wind.y) * h * h * (0.08 + 0.25 * boe) * (0.8 + 0.2 * sin(TIME * 1.4 + eigen * TAU));
	weg += 0.07 * h * sin(vec3(1.9, 2.3, 1.7) * TIME + p.zxy * 1.1 + eigen * TAU);   // Äste
	weg += 0.018 * (0.4 + boe) * sin(TIME * 7.0 + p.yzx * 6.0);                      // Blattflattern
	mat3 m = mat3(MODEL_MATRIX);
	VERTEX += (weg * wind.z) * m / dot(m[0], m[0]);   // Welt -> Objekt bei gleichmäßiger Skalierung
}
void fragment() {
	vec4 t = texture(blatt, UV);
	if (!FRONT_FACING) { NORMAL = -NORMAL; }          // Godot dreht Rückseiten um; die Kugel soll bleiben
	float aussen = smoothstep(0.35, 0.95, length(krone));
	vec3 c = mix(farbe_unten, farbe_oben, smoothstep(-0.9, 0.8, krone.y)) * (0.75 + 0.9 * COLOR.g);  // g = Streuung je Blatt
	c *= mix(vec3(0.95, 1.0, 1.05), vec3(1.20, 1.03, 0.75), eigen) * mix(0.50, 1.0, aussen);         // je Baum; innen dunkel
	ALBEDO = c * t.rgb;
	BACKLIGHT = c * vec3(1.15, 1.10, 0.55) * durchlicht * aussen;
	LIGHT_VERTEX += (VIEW_MATRIX * vec4(sonne_richtung, 0.0)).xyz * licht_schub;
	AO = mix(0.45, 1.0, aussen); ROUGHNESS = 0.85; SPECULAR = 0.25;
	ALPHA = t.a; ALPHA_SCISSOR_THRESHOLD = 0.4;       // bei Geometrieblättern ohne Bild diese Zeile löschen
}
```
### 7c) Bausteine: `shader/stil.gdshaderinc`
```glsl
global uniform float nacht;    // 0 Tag .. 1 Nacht
global uniform float naesse;   // 0 trocken .. 1 nass
uniform sampler2D rauschen : repeat_enable, filter_linear_mipmap;   // R weich, nahtlos
float zufall3(vec3 p) { return fract(sin(dot(p, vec3(12.99, 78.23, 37.72))) * 437.58); }
vec3 welt_farbe(vec3 c, vec3 w, float staerke) {   // Ton wandert über Meter, Kacheln wirken nie gleich
	float a = texture(rauschen, (w.xz + w.y * 0.4) / 23.0).r - 0.5;
	float b = texture(rauschen, (w.zx - w.y * 0.7) / 4.3).r - 0.5;
	c *= 1.0 + staerke * (a * 1.2 + b * 0.8);
	return c * mix(vec3(0.95, 1.0, 1.07), vec3(1.07, 1.0, 0.90), clamp(0.5 + a * 2.5, 0.0, 1.0));
}
vec3 verlauf(vec3 c, float hoehe, float traufe) {  // unten dunkel/kühl, oben hell/warm
	return c * mix(vec3(0.74, 0.77, 0.84), vec3(1.10, 1.05, 0.97), smoothstep(0.0, traufe, hoehe));
}
void sockel(inout vec3 c, inout float rau, float hoehe, vec3 w, vec3 nw) {   // nw = Weltnormale, -Z = Norden
	float n = texture(rauschen, vec2(w.x + w.z, w.y * 0.6) / 1.9).r - 0.5;
	float schmutz = 1.0 - smoothstep(0.05, 0.95, hoehe + n * 1.3);
	float moos = (1.0 - smoothstep(0.0, 0.40, hoehe + n)) * smoothstep(-0.1, 0.7, -nw.z);
	c = mix(mix(c, c * vec3(0.50, 0.45, 0.38), schmutz * 0.75), vec3(0.085, 0.120, 0.030), moos * 0.8);
	rau = mix(rau, 0.97, max(schmutz, moos));
}
vec3 kante_malen(vec3 c, float kante, vec2 uv) {   // kante 0..1, vom Pinsel unterbrochen
	float s = smoothstep(0.40, 0.60, texture(rauschen, uv).r);
	return mix(c, min(c * 1.7 + vec3(0.035, 0.028, 0.020), vec3(0.9)), kante * mix(0.35, 0.9, s));
}
float kasten_kante(vec3 v, vec3 halb, float breite) {   // Balken/Werkstein: Kante rein rechnerisch
	vec3 d = halb - abs(v);
	return 1.0 - smoothstep(breite * 0.3, breite, d.x + d.y + d.z - min(d.x, min(d.y, d.z)) - max(d.x, max(d.y, d.z)));
}
void pfuetze(vec2 p, float eben, inout vec3 c, inout vec3 nmap, inout float rau) {
	float n = texture(rauschen, p / 7.0).r * 0.8 + texture(rauschen, p / 1.7).r * 0.2;
	float w = smoothstep(0.0, 0.05, n - mix(1.0, 0.54, naesse)) * eben;
	c *= mix(1.0, 0.68, naesse) * mix(1.0, 0.55, w);    // nass = dunkler
	rau = mix(mix(rau, 0.42, naesse), 0.04, w);
	nmap = mix(nmap, vec3(0.5, 0.5, 1.0), w);           // Wasser glättet das Pflaster
}
vec3 fensterglut(vec3 ort, vec2 uv, float anteil) {     // ort = MODEL_MATRIX[3].xyz; uv 0..1 in der Scheibe
	float z = zufall3(ort);
	float an = step(z, anteil) * smoothstep(z * 0.8, z * 0.8 + 0.2, nacht);   // gehen nacheinander an
	vec2 d = uv - vec2(0.5, 0.35);
	return mix(vec3(1.0, 0.42, 0.10), vec3(1.0, 0.66, 0.30), zufall3(ort.zxy)) * an * mix(0.35, 1.0, exp(-4.0 * dot(d, d)));
}
```
### 7c) Fassade: `shader/fassade.gdshader`
```glsl
shader_type spatial;
#include "res://shader/stil.gdshaderinc"
uniform sampler2D farbe : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D normale : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform float traufe = 9.0;
varying vec3 welt; varying vec3 nw;
void vertex() { welt = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; nw = normalize(mat3(MODEL_MATRIX) * NORMAL); }
void fragment() {   // UV2 aus dem Export: x = Meter über Gelände am Haus, y = Kantenmaske 0..1
	vec3 c = texture(farbe, UV).rgb * COLOR.rgb; float rau = 0.88;
	c = verlauf(welt_farbe(c, welt, 0.45), UV2.x, traufe);
	sockel(c, rau, UV2.x, welt, nw);
	ALBEDO = kante_malen(c, UV2.y, UV * 1.7);
	NORMAL_MAP = texture(normale, UV).rgb; NORMAL_MAP_DEPTH = 0.8;
	ROUGHNESS = mix(rau, rau * 0.6, naesse); SPECULAR = 0.35; RIM = 0.15; RIM_TINT = 0.7;
}
```
**Bestehende Shader ergänzen** (jeweils `stil.gdshaderinc` einbinden):
```glsl
// balken.gdshader, dazu varying vec3 v, halb;   vertex(): v = (VERTEX - vec3(0.0, 0.0, 0.5)) * s; halb = 0.5 * s;
ALBEDO = kante_malen(ALBEDO, kasten_kante(v, halb, 0.03), UV * 1.3);            // fragment(), 3 cm breit
// glas (heute StandardMaterial, braucht einen eigenen Shader): varying flat vec3 ort; varying vec2 scheibe;   vertex(): ort = MODEL_MATRIX[3].xyz; scheibe = VERTEX.xy + vec2(0.5, 0.0);
EMISSION = fensterglut(ort, scheibe, 0.45) * 0.9;     // 45 % der Fenster; ort nur in vertex() lesen, sonst fehlt die MultiMesh-Lage
// boden.gdshader, vor ALBEDO (rau vorher als Variable):   pfuetze(p, 1.0 - max(fg, fw), c, n, rau);
```
### 7d) Einstellungen je Tageszeit (alle Zielwerte [S], „heute“ aus `welt.gd`)
| Eigenschaft | heute | Vormittag | Goldene Stunde | Nacht (Mond) |
|---|---|---|---|---|
| Sonne: Höhe / Farbe / `light_energy` | 37° / FFE3C2 / 1,45 | 42° / FFF0DC / 1,6 | 14° / FFB870 / 2,0 | 35° / 8FB0FF / 0,25 |
| `light_angular_distance` / `shadow_opacity` | 0,6 / 1,0 | 0,6 / 0,94 | 1,0 / 0,90 | 1,0 / 0,85 |
| Fülllicht: Farbe / Energie | keins | AFC4E6 / 0,18 | 9A90C8 / 0,22 | 4A6AA0 / 0,06 |
| `zenit` / `mitte` / `dunst` | Panorama | 2F7FC4 / 86BFE0 / E6E2D2 | 4A7AB8 / A8B6C6 / FFC47A | 0B1730 / 1B3354 / 33506A |
| `wolke_licht` / `wolke_schatten` / `umgebung` / `sterne` | – | FFF4DC / 9FB0CF / E6ECFA / 0 | FFD9A0 / 8478A4 / D8CFF0 / 0 | 5F7C9C / 1C2B47 / 9FB4E0 / 0,8 |
| `background_energy_multiplier` / `sdfgi_energy` | 1,0 / 1,0 | 1,3 / 1,0 | 1,3 / 1,1 | 1,0 / 0,8 |
| `tonemap_exposure` / `tonemap_white` (Filmic) | 1,0 / 4 | 1,0 / 6 | 1,05 / 6 | 1,4 / 6 |
| `ssao_radius` / `_intensity` / `_light_affect` | 1,2 / 2,0 / 0 | 0,8 / 1,6 / 0,15 | 0,8 / 1,6 / 0,10 | 0,8 / 1,2 / 0 |
| `glow_intensity` / `_bloom` / `_hdr_threshold` | 0,35 / 0 / 1,0 | 0,35 / 0 / 1,0 | 0,6 / 0,04 / 0,9 | 0,8 / 0,05 / 0,8 |
| `fog_density` / `fog_light_color` | 0,0010 / CCD4DB | 0,0020 / D5DEE6 | 0,0022 / FFD2A0 | 0,0020 / 22344C |
| `fog_sun_scatter` / `_aerial_perspective` / `_height_density` | 0 / 0 / 0 | 0,10 / 0,35 / 0 | 0,35 / 0,25 / 0,03 | 0,05 / 0,20 / 0,06 |
| Volumetrisch: Dichte / Anisotropie / Länge | aus | aus | 0,005 / 0,6 / 96 | 0,006 / 0,3 / 64 |
| `adjustment_saturation` / `_contrast` | 1,08 / 1,0 | 1,10 / 1,04 | 1,15 / 1,06 | 1,05 / 1,05 |
| `nacht` / `naesse` / `wind.z` | – | 0 / 0 / 0,4 | 0,12 / 0 / 0,25 | 1 / 0 bis 1 / 0,15 |

Nachts dazu 12 bis 16 nächste Laternen als OmniLight (FFB066, Energie 2 bis 3, Reichweite 9 m, ohne Schatten, `distance_fade_enabled`).
## 8. Kosten auf der RTX 4070, 1440p (alles [S]: gering < 0,3 ms, mittel 0,3 bis 1 ms, hoch > 1 ms; mit dem Profiler prüfen)
| gering | mittel | hoch |
|---|---|---|
| Fassaden- und Balkenshader, Fensterglut, Pfützen, Fülllicht, einfacher Nebel, Glow, LUT, Vignette, Tonemapper, ReflectionProbe „Once“ | Himmel-Shader (viel Himmel im Bild), SSAO, SSIL, Volumetric Fog, Laub mit Scissor (Overdraw), 16 Laternen, SSR | SDFGI, Sonnenschatten 8192 mit weichem Filter bei 3 Mio. Dreiecken, Kuwahara ab Radius 4 |

**Reihenfolge nach Wirkung je Aufwand [S]:** 1. Albedos und Schatten aufhellen, Fülllicht · 2. Himmel-Shader · 3. Laub-Shader · 4. Nebel und Tageszeiten · 5. Balkenkanten · 6. UV2 samt Fassadenshader · 7. Nacht mit Fensterglut · 8. Regen.
## Quellen
- Q1 Rare, SIGGRAPH 2018: https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf
- Q2 ArtStation, Rare Art Blast: https://magazine.artstation.com/2018/04/rare-sea-thieves-art-blast/ · Q3 Notizen zum GDC-Vortrag: https://blog.habrador.com/2018/08/stylized-graphics-fortnite-sea-of-thieves.html
- Q4 Godot Environment: https://docs.godotengine.org/en/stable/classes/class_environment.html · Q5 Spatial-Shader 4.8: https://docs.godotengine.org/en/4.8/tutorials/shaders/shader_reference/spatial_shader.html
- Q6 GI-Vergleich 4.8: https://docs.godotengine.org/en/4.8/_sources/tutorials/3d/global_illumination/introduction_to_global_illumination.rst.txt · Q7 Sky-Shader 4.8: https://docs.godotengine.org/en/4.8/_sources/tutorials/shaders/shader_reference/sky_shader.rst.txt
- Q8 Simon Schreibt, Bäume in Airborn: https://simonschreibt.de/?p=45 · Q9 Maxime Heckel, Kuwahara: https://blog.maximeheckel.com/posts/on-crafting-painterly-shaders
