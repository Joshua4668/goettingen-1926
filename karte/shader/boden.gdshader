shader_type spatial;
// Vertexfarbe: r = Garten, g = Gehweg, b = Wasser
// UV.x: +1 Fahrbahn der Hauptstraßen (Reihenpflaster aus kleinerem Stein), -1 Kies
// gras gibt nur die großen Farbverläufe und Unregelmäßigkeiten vor, gemalt ist die Wiese aus rasen. Die Rasenformel steht noch einmal in wiese.gdshaderinc.
// strasse_karte: r Gras in den Fugen, g glatt gefahren, a Pfützen. strasse_spur: r Abstand zur Straßenmitte, g Stärke der Wagenspuren
// wellen, fluss: bewegtes Wasser. Alle Karten baut karte/werkstatt/grafik (Aufruf über bauen.sh)
uniform sampler2D platten : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D platten_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D pflaster : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D pflaster_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D moos : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D kies : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D kies_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D gras : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rasen : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D pflaster_gras : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D pflaster_fahrt : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D platten_alt : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D strasse_karte : filter_linear_mipmap, repeat_disable;
uniform sampler2D strasse_spur : filter_linear, repeat_disable;
uniform vec3 strasse_lage;

uniform sampler2D wellen : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D fluss : filter_linear, repeat_disable;
uniform vec3 flussort;
varying vec3 welt;

void vertex() {
	welt = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

// Nur ein Teil der Steine ist voll gezeichnet, der Rest bleibt ruhige Fläche
vec3 ruhig(sampler2D bild, vec2 uv, float anteil) {
	return mix(texture(bild, uv).rgb, textureLod(bild, uv, 6.0).rgb, anteil);
}

void fragment() {
	vec2 p = welt.xz;
	// Pflasterreihen liegen quer zur Weender Straße (rund 14 Grad gegen Nord)
	vec2 q = mat2(vec2(0.970, 0.242), vec2(-0.242, 0.970)) * p;
	float gross = texture(gras, p / 41.0).g;
	float fein = texture(gras, p / 6.3).g;
	float kante = (fein - 0.45) * 0.9;
	float as = smoothstep(0.44, 0.52, UV.x + kante * 0.12);
	float ki = smoothstep(0.35, 0.60, -UV.x + kante * 0.4);
	float fern = smoothstep(8.0, 45.0, -VERTEX.z);
	float ru = mix(0.12, 0.0, smoothstep(0.40, 0.60, texture(gras, p / 13.0 + 0.3).g));
	ru = mix(ru, max(ru, 0.2), fern);

	vec2 u1 = q / 2.4;
	vec2 u2 = vec2(0.37, 0.21) - u1;
	float dr = smoothstep(0.2279, 0.2436, textureLod(gras, p / 31.0, 4.0).g);
	float mo = smoothstep(0.2414, 0.2824, textureLod(gras, p / 47.0 + 0.3, 3.0).g);
	vec2 gx = dFdx(q) / 2.4;
	vec2 gy = dFdy(q) / 2.4;
	bool steine = as < 0.99 && COLOR.r < 0.85 && COLOR.g < 0.60;
	vec3 c = vec3(0.2);

	vec2 sk = (p - strasse_lage.xy) / strasse_lage.z;
	vec4 karte = texture(strasse_karte, sk);
	vec2 sp = textureLod(strasse_spur, sk, 0.0).rg;
	float r1 = texture(gras, p / 9.7 + 0.17).g;
	float r2 = texture(gras, p.yx / 3.3 + 0.61).g;
	// zwei Radspuren, leicht schlingernd und stellenweise verwischt, daneben eine schwächere ältere
	float ab = (sp.r - 0.5) * 8.0 + (textureLod(gras, p / 43.0, 5.0).g - 0.24) * 3.0;
	float rad = 1.0 - smoothstep(0.08, 0.22, abs(abs(ab) - 0.70) + (r2 - 0.24) * 0.12);
	rad = max(rad, 0.6 - 0.6 * smoothstep(0.04, 0.13, abs(abs(ab - 0.55) - 0.70)));
	rad *= sp.g * smoothstep(0.17, 0.26, textureLod(gras, p / 21.0 + 0.7, 4.0).g) * (0.75 + r1);
	float sg = smoothstep(0.22, 0.46, karte.r + (r1 - 0.24) * 0.9 + (r2 - 0.24) * 0.5) * (1.0 - rad);
	float sf = clamp(smoothstep(0.35, 0.85, karte.g + (r1 - 0.24) * 0.8) * 0.85 + rad * 0.6, 0.0, 1.0);
	if (steine) {
		vec2 u3 = dr < 0.5 ? u1 : u2;
		if ((1.0 - sf) * (1.0 - sg) > 0.02) {   // das Grundpflaster nur, wo es nicht ganz überdeckt ist
			vec3 a = vec3(0.0);
			vec3 b = vec3(0.0);
			if (mo < 0.98) { a = textureGrad(pflaster, u3, gx, gy).rgb; }
			if (mo > 0.02) { b = textureGrad(moos, u3, gx, gy).rgb; }
			c = mix(a, b, smoothstep(0.02, 0.98, mo));
		}
		if (sf > 0.02 && sg < 0.98) { c = mix(c, textureGrad(pflaster_fahrt, u3, gx, gy).rgb, sf); }
		if (sg > 0.02) { c = mix(c, textureGrad(pflaster_gras, u3, gx, gy).rgb, sg); }
		c *= 1.0 - 0.24 * rad;
	}
	vec3 n1 = vec3(0.5, 0.5, 1.0);
	if (steine && dr < 0.99) { n1 = textureGrad(pflaster_n, u1, gx, gy).rgb; }
	vec3 n2 = vec3(0.5, 0.5, 1.0);
	if (steine && dr > 0.01) { n2 = textureGrad(pflaster_n, u2, -gx, -gy).rgb; }
	n2.xy = 1.0 - n2.xy;
	vec3 n = mix(n1, n2, dr);
	// Fahrbahn der Hauptstraßen: Reihenpflaster, kleiner und grauer als der Platz daneben, in den Radspuren blank gefahren
	if (as > 0.01) {
		vec2 v = dr < 0.5 ? q / 1.55 : vec2(0.61, 0.13) - q / 1.55;
		vec2 vx = gx * 1.548;
		vec2 vy = gy * 1.548;
		vec3 f = textureGrad(pflaster_fahrt, v, vx, vy).rgb;
		if (mo > 0.5) { f = textureGrad(pflaster, v, vx, vy).rgb; }
		f = mix(vec3(dot(f, vec3(0.35, 0.5, 0.15))), f, 0.52) * mix(vec3(1.30, 1.22, 1.12), vec3(1.46, 1.33, 1.12), smoothstep(0.16, 0.36, r1));
		// Sand und Staub, den die Räder an den Rand schieben
		f = mix(f, vec3(0.47, 0.40, 0.31) * (0.75 + fein), 0.30 * smoothstep(0.30, 0.62, karte.r + (r2 - 0.24)));
		c = mix(c, f * (1.0 - 0.16 * rad), as);
		vec3 vn = textureGrad(pflaster_n, v, vx, vy).rgb;
		if (dr >= 0.5) { vn.xy = 1.0 - vn.xy; }
		n = mix(n, vn, as);
	}
	c = mix(c, mix(texture(kies, p / 1.05), texture(kies, mat2(vec2(0.34, 0.94), vec2(-0.94, 0.34)) * p / 1.05 + 0.3), dr).rgb, ki);
	n = mix(n, texture(kies_n, p / 1.05).rgb, ki);
	float fg = smoothstep(0.42, 0.58, COLOR.r + kante * 0.45);
	float g0 = COLOR.g + kante * 0.03;
	float fp = smoothstep(0.44, 0.46, g0) * (1.0 - ki);
	float bord = smoothstep(0.44, 0.45, g0) * (1.0 - smoothstep(0.55, 0.56, g0)) * (1.0 - ki);
	float rinne = smoothstep(0.30, 0.36, g0) * (1.0 - smoothstep(0.43, 0.44, g0)) * (1.0 - ki);
	if (fp > 0.0) {
		float pn = smoothstep(0.17, 0.30, r1 + karte.r * 0.12);
		c = mix(c, mix(ruhig(platten, p / 2.6, ru), textureGrad(platten_alt, p / 2.6, dFdx(p) / 2.6, dFdy(p) / 2.6).rgb, pn), fp);
	}
	n = mix(n, texture(platten_n, p / 2.6).rgb, fp);
	c = mix(c, c * 0.62, rinne * 0.8);
	c = mix(c, vec3(0.42, 0.38, 0.33) * (0.7 + 0.6 * fein), bord * 0.75);
	c = mix(c, mix(texture(rasen, p / 3.1), texture(rasen, mat2(vec2(0.79, 0.61), vec2(-0.61, 0.79)) * p / 2.7 + 0.4), dr).rgb * mix(vec3(0.62, 0.74, 0.62), vec3(0.88, 0.90, 0.72), texture(gras, p / 17.0).g), fg) * mix(0.82, 1.18, gross);
	float fw = smoothstep(0.45, 0.55, COLOR.b);
	n = mix(n, vec3(0.5, 0.5, 1.0), max(fg, fw));

	vec2 wn = vec2(0.0);
	float wschaum = 0.0;
	vec2 wx = dFdx(p);
	vec2 wy = dFdy(p);
	if (fw > 0.001) {
		vec3 fl = textureLod(fluss, (p - flussort.xy) / flussort.z, 0.0).rgb;
		vec2 stroem = (fl.rg * 2.0 - 1.0) * step(0.02, abs(fl.r - 0.5) + abs(fl.g - 0.5));
		float zieht = length(stroem);
		float t1 = fract(TIME * 0.16);
		float t2 = fract(TIME * 0.16 + 0.5);
		vec2 lauf = stroem * 3.6;   // Strömung: zwei versetzte Durchläufe, ineinander geblendet
		vec3 a1 = textureGrad(wellen, (p - lauf * t1) / 4.6, wx / 4.6, wy / 4.6).rgb;
		vec3 a2 = textureGrad(wellen, (p - lauf * t2) / 4.6 + 0.37, wx / 4.6, wy / 4.6).rgb;
		vec3 a = mix(a1, a2, abs(t1 * 2.0 - 1.0));
		vec3 b1 = textureGrad(wellen, p.yx / 7.3 + vec2(0.020, -0.013) * TIME, wx.yx / 7.3, wy.yx / 7.3).rgb;
		vec3 b2 = textureGrad(wellen, p / 2.1 - vec2(0.031, 0.022) * TIME, wx / 2.1, wy / 2.1).rgb;
		wn = (a.rg - 0.5) * mix(0.16, 0.26, zieht) + (b1.gr - 0.5) * 0.16 + (b2.rg - 0.5) * 0.08;
		float hoehe = a.b * 0.55 + b1.b * 0.45;
		float ufer = clamp(fl.b * 1.5 - 0.10 + (hoehe - 0.5) * 0.25, 0.0, 1.0);
		vec3 tief = mix(vec3(0.115, 0.135, 0.075), vec3(0.018, 0.052, 0.050), smoothstep(0.0, 0.75, ufer));
		tief *= 0.85 + 0.5 * (hoehe - 0.3);
		// Saum: helle, atmende Linie am Ufer und dünne Schlieren in der Strömung
		float rand = COLOR.b + (hoehe - 0.5) * 0.10 + 0.012 * sin(TIME * 0.9 + p.x * 0.7 + p.y * 0.5);
		wschaum = smoothstep(0.50, 0.545, rand) * (1.0 - smoothstep(0.555, 0.64, rand)) * smoothstep(0.38, 0.62, b2.b) * 0.55;
		wschaum += zieht * smoothstep(0.70, 0.86, a.b) * smoothstep(0.45, 0.65, b2.b) * 0.10;
		c = mix(c, mix(tief, vec3(0.50, 0.56, 0.50), wschaum), fw);
	}
	// großer warm-kühler Farbwechsel
	float wk = texture(gras, p.yx / 29.0 + 0.6).g;
	c *= mix(vec3(0.95, 0.97, 1.04), vec3(1.07, 1.01, 0.93), smoothstep(0.35, 0.65, wk));
	// Pfützen: erst ein feuchter Rand, dann stehendes Wasser zwischen den Steinen
	float pf = karte.a + (r2 - 0.24) * 0.7 + (r1 - 0.26) * 0.5 + (0.30 - dot(c, vec3(0.33))) * 0.22;
	float trocken = (1.0 - fg) * (1.0 - fw) * smoothstep(0.05, 0.25, karte.a);
	float feucht = smoothstep(0.22, 0.50, pf) * trocken;
	pf = smoothstep(0.44, 0.56, pf) * trocken;
	c *= mix(vec3(1.0), vec3(0.80, 0.76, 0.73), feucht);
	c = mix(c, mix(c * 0.78, vec3(dot(c, vec3(0.33))) * vec3(0.88, 0.95, 0.98), 0.45), pf);   // flaches Wasser: Pflaster scheint durch, dazu etwas Himmel, sonst wird die Pfütze im Schatten ein schwarzes Loch
	n = mix(n, vec3(0.5, 0.5, 1.0), pf * 0.94);
	ALBEDO = c;
	NORMAL_MAP = n;
	if (fw > 0.001) {
		float wfern = mix(1.0, 0.45, smoothstep(12.0, 70.0, -VERTEX.z));
		vec3 wo = normalize((VIEW_MATRIX * vec4(normalize(vec3(-wn.x * wfern, 1.0, -wn.y * wfern)), 0.0)).xyz);
		NORMAL = normalize(mix(NORMAL, wo, fw));
	}
	NORMAL_MAP_DEPTH = mix(0.85, 0.35, max(ru, fern)) * (1.0 - fw);
	ROUGHNESS = mix(mix(mix(0.78, 0.95, max(fg, ki)), 0.08, fw), 0.55, feucht);
	ROUGHNESS = mix(mix(ROUGHNESS, 0.07 + 0.5 * wschaum, fw), 0.10, pf);
	SPECULAR = mix(mix(0.5, 0.6, fw), 0.75, pf);
}
