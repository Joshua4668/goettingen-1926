shader_type spatial;
// Putz, Mauerwerk, Dachziegel: großer Farbverlauf in Weltkoordinaten gegen Kachelwiederholung,
// dazu an senkrechten Wänden Sockel, Regenstreifen und je Haus eine eigene Putzvariante.
// Die Deckkraft der Eckenfarbe sagt, was das Haus trägt (hausart.py): Holz * 64 + Wand * 8 + Dach. 255 = kein Haus, Schicht 0.
uniform sampler2DArray farben : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray normalen : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform int stoff = 0;             // 0 Putz, 1 Backstein, 2 Dachziegel, 3 Bruchstein
uniform vec3 umfaerben = vec3(0.0);   // Klinker: Backsteinbilder in dieser Farbe
uniform sampler2D gross : source_color, filter_linear_mipmap, repeat_enable;
uniform float ruhe = 0.0;
uniform float tiefe = 0.8;
uniform float rauheit = 0.9;
// Meter je Texturwiederholung, wie TILE in der Werkstatt: -UV.y * kachel ist die Höhe über dem Boden
uniform float kachel = 3.2;
uniform float sockel = 0.0;
uniform float wetter = 0.0;
varying vec3 welt;
varying vec3 wn;
varying float hoehe;
varying flat float schicht;
varying flat float sanft;   // Putz zwischen Fachwerk: Risse und Relief abgemildert
varying flat vec2 los;      // fester Zufall je Haus, ohne Schwanken innerhalb der Wand
varying flat float bekannt;

// Weiches Rauschen für Flecken und Streifen, gröber als die Grastextur
float zufall(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.55);
}

float rausch(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(zufall(i), zufall(i + vec2(1.0, 0.0)), f.x),
		mix(zufall(i + vec2(0.0, 1.0)), zufall(i + vec2(1.0, 1.0)), f.x), f.y);
}

float wolke(vec2 p) {
	return 0.55 * rausch(p) + 0.30 * rausch(p * 2.13 + 7.1) + 0.15 * rausch(p * 4.37 + 3.3);
}

void vertex() {
	welt = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wn = normalize(MODEL_NORMAL_MATRIX * NORMAL);
	hoehe = -UV.y * kachel;
	int z = int(COLOR.a * 255.0 + 0.5);
	int d = z & 7;
	int w = (z >> 3) & 7;
	bekannt = d == 7 ? 0.0 : 1.0;
	schicht = 0.0;
	sanft = 0.0;
	los = fract(vec2(float(z)) * vec2(0.6180, 0.7549));
	if (d != 7) {
		if (stoff == 2) {
			schicht = float(d);
		} else if (stoff == 0) {
			schicht = w == 6 ? 0.0 : w == 7 ? 2.0 : float(w);
			sanft = w >= 6 ? 1.0 : 0.0;
		} else {
			schicht = stoff == 1 ? float(min(w, 4)) : float(w & 1);
		}
	}
	// Stirnseiten der Ziegelreihen zeigen leicht nach unten. Flach von der Straße aus sieht man nur sie, ohne Licht wäre das Dach schwarz
	if (stoff == 2 && wn.y < 0.0) {
		NORMAL = normalize(vec3(NORMAL.x, 0.45, NORMAL.z));
	}
}

void fragment() {
	// Haus erkennen: jedes Haus hat seine Putzfarbe, die Abdunklung nach unten ändert nur die Helligkeit
	vec3 schluessel = COLOR.rgb / max(COLOR.r + COLOR.g + COLOR.b, 0.001);
	vec3 haus = sin(schluessel * vec3(91.7, 57.3, 133.1) + schluessel.yzx * vec3(41.3, 77.9, 23.1));
	float senk = smoothstep(0.55, 0.85, 1.0 - abs(wn.y));

	vec2 schub = mix(vec2(haus.x * 0.31, haus.y * 0.43), los, bekannt);
	vec2 uv;
	if (stoff == 2) {
		// Dachreihen liegen genau auf den gebauten Stufen: fünf Reihen je Bild, Biberschwanz sechs
		float reihen = schicht == 1.0 ? 6.0 : 5.0;
		uv = UV * 4.0 / reihen + vec2(schub.x, 0.0);
	} else {
		// Kellen- und Rauputz feiner als das Bild, gemalte Quader bleiben auf gleicher Höhe
		float fein = stoff == 0 && (schicht == 2.0 || schicht == 5.0) ? 1.7 : 1.0;
		uv = UV * fein + schub * (schicht == 4.0 && stoff == 0 ? vec2(1.0, 0.0) : vec2(1.0));
	}
	bool alt_ = stoff == 0 && schicht == 3.0;
	float bild = alt_ ? 1.0 : schicht;
	vec3 a = texture(farben, vec3(uv, bild)).rgb;
	vec3 nm = texture(normalen, vec3(uv, bild)).rgb;
	float fern = smoothstep(14.0, 60.0, -VERTEX.z);
	vec2 g = vec2(welt.x + welt.z * 0.7, welt.y * 1.3 + welt.z * 0.35);
	float w1 = texture(gross, g / 23.0).g;
	float w2 = texture(gross, g.yx / 9.0 + 0.37).g;
	// Detailinseln: nur ein Teil der Fläche ist voll gezeichnet
	float insel = smoothstep(0.42, 0.62, w2);
	// Putzvariante je Haus: mal glatt gestrichen, mal rau mit sichtbarer Struktur
	float r = clamp(ruhe + sockel * (0.22 + 0.22 * haus.z), 0.0, 0.85);
	vec3 weich = textureLod(farben, vec3(uv, bild), 6.0).rgb;
	a = mix(a, weich, 0.55 * sanft);
	if (stoff == 2 && wn.y < 0.0) {
		a = mix(a, weich * 1.15, 0.8);   // Stirnseite der Ziegelreihe: Ton statt Fuge
	}
	if (umfaerben.r > 0.0) {
		a = umfaerben * dot(a, vec3(0.30, 0.59, 0.11)) / max(dot(weich, vec3(0.30, 0.59, 0.11)), 0.02);
	}
	a = mix(a, weich, clamp(r * (1.0 - 0.65 * insel) + 0.45 * fern * step(0.01, r), 0.0, 0.85));
	float t = (w1 - 0.45) * 2.0;
	a *= 1.0 + 0.10 * (w2 - 0.45) * 2.0;
	a *= mix(vec3(0.96, 0.97, 1.05), vec3(1.05, 1.0, 0.93), clamp(t * 0.5 + 0.5, 0.0, 1.0));

	// Waagerechte Richtung entlang der Wand
	float u = dot(welt.xz, normalize(vec2(-wn.z, wn.x) + vec2(0.0001)));
	// Altersflecken: große, weiche Stellen, je Haus verschieden stark
	float fleck = smoothstep(0.48, 0.72, wolke(vec2(u, welt.y) * 0.32 + haus.xy * 9.0));
	a *= mix(vec3(1.0), vec3(0.90, 0.88, 0.82), fleck * wetter * senk * (0.55 + 0.45 * haus.y));
	// Regenstreifen: schmal und lang gezogen, ausfransend nach unten
	float streif = smoothstep(0.58, 0.82, rausch(vec2(u * 1.7, welt.y * 0.07) + haus.zx * 13.0));
	streif *= smoothstep(0.30, 0.70, wolke(vec2(u * 0.9, welt.y * 0.35) + haus.yz * 5.0));
	a *= 1.0 - 0.20 * wetter * senk * streif * (1.0 - 0.6 * fern);

	// Sockel: unten dunkler und grauer, Höhe und Art je Haus, Oberkante leicht unruhig
	float rand_ = rausch(vec2(u * 2.5, 0.31) + haus.xz * 7.0) - 0.5;
	float sh = 0.70 + 0.22 * haus.x + rand_ * 0.08;
	float unten = (1.0 - smoothstep(sh - 0.03, sh + 0.03, hoehe)) * step(-1.5, hoehe) * senk * sockel;
	float gestrichen = smoothstep(-0.2, 0.2, haus.y);
	vec3 grau = vec3(dot(a, vec3(0.30, 0.55, 0.15)));
	vec3 sockelfarbe = mix(mix(a, grau, 0.55) * 0.80, grau * vec3(0.62, 0.60, 0.58), gestrichen);
	a = mix(a, sockelfarbe, unten);
	// Spritzwasser direkt über dem Pflaster
	float spritz = 1.0 - smoothstep(0.0, 0.25 + 0.40 * wolke(vec2(u * 1.3, 0.7)), hoehe);
	a *= 1.0 - 0.22 * spritz * step(-1.5, hoehe) * senk * max(sockel, wetter * 0.5);

	vec3 farbe = a * COLOR.rgb;
	if (alt_) {
		// Alter Putz: stellenweise abgefallen, darunter Ziegel. Unten und an Regenstreifen eher als oben
		float loch = smoothstep(0.605, 0.64, wolke(vec2(u, welt.y) * 0.42 + los * 17.0) + 0.10 * (1.0 - smoothstep(0.3, 2.4, hoehe)) + 0.05 * streif) * senk;
		if (loch > 0.0) {
			vec4 z = texture(farben, vec3(uv, 3.0));
			float hell = max(COLOR.r, max(COLOR.g, COLOR.b));
			float frei = loch * (1.0 - z.a);
			farbe = mix(farbe, z.rgb * hell * (1.0 - 0.22 * spritz), frei);
			nm = mix(nm, texture(normalen, vec3(uv, 3.0)).rgb, loch);
		}
	}
	if (stoff == 2) {
		// Brand und Alter: jedes Dach ein wenig heller, dunkler, röter oder brauner
		farbe *= mix(vec3(1.0), mix(vec3(0.80, 0.84, 0.90), vec3(1.16, 1.08, 0.98), los.x) * mix(0.90, 1.08, los.y), bekannt);
		// Moos und Flechten: auf der Schattenseite (Norden) kräftig, sonst nur ein Hauch, je Haus verschieden viel
		float nord = smoothstep(-0.10, 0.55, -wn.z);
		float menge = (schicht == 3.0 ? 1.0 : 0.25 + 0.5 * los.y) * (0.18 + 0.82 * nord);
		vec2 dp = vec2(dot(welt.xz, vec2(0.83, 0.56)), welt.y * 1.4 + dot(welt.xz, vec2(-0.56, 0.83)));
		float polster = smoothstep(0.44, 0.70, wolke(dp * 0.55 + los * 11.0) * 0.7 + rausch(dp * 5.3) * 0.35);
		float fuge = 1.0 - smoothstep(0.03, 0.16, dot(a, vec3(0.33)));
		float moos = clamp(polster * menge * (0.55 + 0.9 * fuge), 0.0, 0.85) * (1.0 - 0.35 * fern);
		farbe = mix(farbe, vec3(0.105, 0.135, 0.035) * (0.55 + 3.2 * a.r), moos);
		float flechte = smoothstep(0.80, 0.90, rausch(dp * 8.7 + 3.0)) * smoothstep(0.45, 0.60, rausch(dp * 0.9 + los * 5.0)) * menge * (1.0 - fern);
		farbe = mix(farbe, vec3(0.44, 0.42, 0.30), 0.55 * flechte);
	}

	ALBEDO = farbe;
	NORMAL_MAP = nm;
	NORMAL_MAP_DEPTH = tiefe * (1.0 - 0.5 * r) * (1.0 - fern * 0.6) * (1.0 - 0.6 * sanft) * (stoff == 0 && schicht == 2.0 ? 0.75 : 1.0);
	ROUGHNESS = min(rauheit + 0.05 * unten, 1.0);
	SPECULAR = 0.3;
}
