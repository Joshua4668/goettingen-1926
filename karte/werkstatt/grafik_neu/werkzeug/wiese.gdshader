shader_type spatial;
render_mode world_vertex_coords, cull_disabled;
// Halme und Wildblumen. Höhe, Rasenrand, Wildwuchs und Farbe holt sich jeder Halm selbst aus den Karten von wiesenkarte.py,
// deshalb muss das Spiel beim Laufen nichts berechnen. Ohne BLUMEN: Halme als kleine Flächen. Mit BLUMEN: gemalte Karten.
//#define BLUMEN
uniform sampler2D hoehe : filter_linear, repeat_disable;
uniform sampler2D karte : filter_linear, repeat_disable; // r = Rasen, g = Wildwuchs, b = Blumen
uniform sampler2D gras : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D rasen : source_color, filter_linear_mipmap, repeat_enable;
uniform float mit_rasen = 0.0; // 1 = Boden nutzt schon die neue rasen.png
uniform vec4 lage;             // Ecke x, z der Kachel, tiefster Punkt, Kantenlänge
uniform float punkte = 160.0;
uniform vec3 auge;
uniform vec3 figur;
uniform float weit = 34.0;
global uniform float abend;
varying vec3 farbe;
varying float oben;
#ifdef BLUMEN
uniform sampler2D bild : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
varying float halm; // 1 = hohes Gras ohne Blüten
#endif

vec2 stelle(vec2 p) {
	return ((p - lage.xy) / lage.w * punkte + 0.5) / (punkte + 1.0);
}

// Dieselbe Rechnung wie in boden.gdshader, damit die Halme aus dem gemalten Boden herauswachsen
vec3 bodenfarbe(vec2 p) {
	float gross = textureLod(gras, p / 41.0, 0.0).g;
	vec3 g = textureLod(gras, p / 3.1, 4.0).rgb;
	if (mit_rasen > 0.5) {
		float dr = smoothstep(0.2279, 0.2436, textureLod(gras, p / 31.0, 4.0).g);
		g = mix(textureLod(rasen, p / 3.1, 5.0).rgb, textureLod(rasen, mat2(vec2(0.79, 0.61), vec2(-0.61, 0.79)) * p / 2.7 + 0.4, 5.0).rgb, dr);
	}
	g *= mix(vec3(0.62, 0.74, 0.62), vec3(0.88, 0.90, 0.72), textureLod(gras, p / 17.0, 0.0).g) * mix(0.82, 1.18, gross);
	float wk = textureLod(gras, p.yx / 29.0 + 0.6, 0.0).g;
	return g * mix(vec3(0.95, 0.97, 1.04), vec3(1.07, 1.01, 0.93), smoothstep(0.35, 0.65, wk));
}

void vertex() {
	vec2 p = VERTEX.xz;
#ifdef BLUMEN
	p = MODEL_MATRIX[3].xz;
#endif
	vec2 u = stelle(p);
	vec3 k = textureLod(karte, u, 0.0).rgb;
	float y = textureLod(hoehe, u, 0.0).r + lage.z;
	float e = lage.w / punkte;
	vec2 hang = vec2(textureLod(hoehe, stelle(p + vec2(e, 0.0)), 0.0).r - textureLod(hoehe, stelle(p - vec2(e, 0.0)), 0.0).r,
			textureLod(hoehe, stelle(p + vec2(0.0, e)), 0.0).r - textureLod(hoehe, stelle(p - vec2(0.0, e)), 0.0).r) / (2.0 * e);
	vec3 n = normalize(vec3(-hang.x, 1.0, -hang.y));
	float fein = textureLod(gras, p / 6.3, 0.0).g;
	float da = smoothstep(0.55, 0.80, k.r + (fein - 0.45) * 0.4);
	// an Steilwänden und Mauerkanten steht kein Gras
	da *= 1.0 - smoothstep(1.1, 1.6, length(hang));
	float d = distance(vec3(p.x, y, p.y), auge);
	float t = TIME;
	float boe = 0.55 + 0.45 * sin(t * 0.37 + p.x * 0.05 + p.y * 0.07);
	vec2 wind = vec2(sin(t * 1.9 - p.x * 0.55 - p.y * 0.35), 0.6 * cos(t * 1.6 + p.y * 0.6)) * 0.16 * boe + vec2(sin(t * 4.3 + p.x * 3.1 + p.y * 2.3)) * 0.05 * boe;
	vec2 weg = p - figur.xz;
	float tritt = (1.0 - smoothstep(0.25, 0.75, length(weg))) * step(abs(y - figur.y), 0.8);
	farbe = bodenfarbe(p);
#ifndef BLUMEN
	// UV: x = Seite, y = Höhe am Halm; UV2 = zwei Zufallszahlen je Halm; INSTANCE_CUSTOM.x = Rang (hohe Ränge fallen in der Ferne zuerst weg)
	float bleibt = pow(clamp(1.0 - (d - 4.0) / (weit - 4.0), 0.0, 1.0), 1.4);
	da *= smoothstep(0.0, 0.10, bleibt - INSTANCE_CUSTOM.x) * smoothstep(0.0, 0.22, bleibt);
	float r = fract(UV2.x + INSTANCE_CUSTOM.y);
	float r2 = fract(UV2.y + INSTANCE_CUSTOM.z);
	float h = mix(mix(0.07, 0.15, r), mix(0.14, 0.46, r * r), k.g) * da;
	float a = r2 * 6.2832;
	vec2 quer = vec2(cos(a), sin(a));
	float s = UV.y;
	vec2 neig = vec2(-quer.y, quer.x) * mix(0.25, 0.75, r2) * s * s + wind * s * s + normalize(weg + 0.001) * tritt * 1.1 * s;
	float breit = mix(0.0070, 0.0110, r2) * (1.0 + 0.4 * k.g) * (1.0 + 0.09 * d) * smoothstep(0.0, 0.3, da);
	VERTEX = vec3(p.x, y - 0.015, p.y) + vec3(quer.x, 0.0, quer.y) * UV.x * breit + (n * s * (1.0 - 0.45 * tritt) + vec3(neig.x, 0.0, neig.y)) * h;
	if (h < 0.004) { VERTEX = vec3(p.x, y - 0.5, p.y); }
	// unten so dunkel wie der Boden, Spitzen heller und wärmer
	farbe *= mix(vec3(0.62, 0.70, 0.62), mix(vec3(1.30, 1.34, 1.00), vec3(1.75, 1.58, 0.92), r * 0.8), s) * mix(0.88, 1.12, fract(r * 7.0));
	farbe = mix(farbe, bodenfarbe(p) * mix(0.95, 1.10, s), smoothstep(0.45, 1.0, d / weit));
	oben = s;
#else
	// Mesh: zwei versetzte Karten; VERTEX = Mitte und Höhe, NORMAL = Breitenrichtung, UV.x = Seite; INSTANCE_CUSTOM = Rang, Sorte, Größe
	float art = 1.0; // 0 Mohn und Kornblumen, 1 Gänseblümchen, 2 hohes Gras, 3 gelbe Wildblumen
	float menge = smoothstep(0.45, 0.85, k.b) * 0.5;
	vec2 mass = vec2(0.26, 0.15);
	if (k.g > 0.42) {
		menge = smoothstep(0.42, 0.8, k.g) * (k.b > 0.50 ? 0.48 : 0.30);
		if (k.b > 0.50) {
			art = textureLod(gras, p / 23.0 + 0.2, 0.0).g + (INSTANCE_CUSTOM.y - 0.5) * 0.10 > 0.5 ? 3.0 : 0.0;
			mass = vec2(0.31, 0.36);
		} else {
			art = 2.0;
			mass = vec2(0.32, 0.46);
		}
	}
	da *= step(INSTANCE_CUSTOM.x, menge) * (1.0 - smoothstep(weit * 0.6, weit, d + INSTANCE_CUSTOM.y * weit * 0.25));
	mass *= mix(0.75, 1.15, INSTANCE_CUSTOM.z) * da;
	vec3 v = VERTEX - MODEL_MATRIX[3].xyz;
	float s = v.y;
	// Karten nie genau von der Kante zeigen, sonst bleiben bunte Striche stehen
	vec2 blick = normalize(p - auge.xz + 0.001);
	vec2 br = normalize(NORMAL.xz);
	vec2 frei = vec2(-blick.y, blick.x);
	br = normalize(mix(br, frei * (dot(br, frei) < 0.0 ? -1.0 : 1.0), 0.6));
	v.xz += br * (UV.x * 2.0 - 1.0);
	VERTEX = vec3(p.x, y - 0.03, p.y) + vec3(v.x, 0.0, v.z) * mass.x + n * s * mass.y * (1.0 - 0.5 * tritt);
	VERTEX.xz += (wind * 0.8 * s * s + normalize(weg + 0.001) * tritt * 0.8 * s) * mass.y;
	VERTEX.y += dot(vec2(v.x, v.z) * mass.x, hang);
	// von oben gesehen legen sich die Karten nach hinten, sonst blieben nur gepunktete Striche
	float steil = smoothstep(0.45, 0.9, (auge.y - y) / max(d, 0.01));
	VERTEX.xz += blick * steil * 1.1 * s * mass.y;
	if (da < 0.05) { VERTEX = vec3(p.x, y - 0.5, p.y); }
	if (INSTANCE_CUSTOM.y > 0.5) { UV.x = 1.0 - UV.x; }
	UV = (vec2(mod(art, 2.0), floor(art * 0.5)) + vec2(UV.x, 1.0 - s) * 0.98 + 0.01) * 0.5;
	oben = s;
	halm = step(1.5, art) * step(art, 2.5);
#endif
	NORMAL = n;
}

void fragment() {
	vec3 c = farbe;
#ifdef BLUMEN
	vec4 b = texture(bild, UV);
	float fern = 1.0 + 0.3 * max(textureQueryLod(bild, UV).x, 0.0);
	ALPHA = clamp(b.a * fern, 0.0, 1.0);
	// ausgefranster Fuß statt einer geraden Kante
	ALPHA *= step(0.07 + 0.045 * sin(UV.x * 190.0) + 0.03 * sin(UV.x * 83.0 + 1.3), oben);
	ALPHA_SCISSOR_THRESHOLD = 0.45;
	// Grün am Fuß geht in die Farbe der Wiese über, Blüten bleiben, wie sie gemalt sind
	float gruen = smoothstep(0.0, 0.10, b.g - max(b.r, b.b) * 0.96);
	gruen = max(gruen, halm);
	vec3 g = farbe * (0.50 + 2.2 * b.g);
	c = mix(b.rgb * 1.25, mix(b.rgb * 1.5, g, 0.65), gruen);
	c = mix(farbe * 0.95, c, smoothstep(0.03, 0.35, oben));
#endif
	ALBEDO = min(c, vec3(0.92));
	// Beide Seiten bekommen das Licht des Bodens
	if (!FRONT_FACING) { NORMAL = -NORMAL; }
	BACKLIGHT = c * vec3(0.45, 0.42, 0.18) * oben;
	ROUGHNESS = 0.95;
	SPECULAR = 0.2;
}
