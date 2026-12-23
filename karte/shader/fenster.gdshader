shader_type spatial;
// Gemalte Fensterscheibe: Gardinen, Blick ins Dunkle, Himmelsspiegelung, abends Licht
uniform bool gardinen = true;
uniform float art = 0.0;                 // 0 Wohnhaus, 1 Schaufenster, 2 Bleiglas
uniform sampler2D gross : source_color, filter_linear_mipmap, repeat_enable;
global uniform float abend;
varying flat float z1;
varying flat float z2;
varying flat vec2 masse;

float h1(float n) { return fract(sin(n * 91.345) * 47453.5453); }

void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz;
	z1 = fract(sin(dot(o, vec3(12.99, 78.23, 37.72))) * 437.58);
	z2 = fract(sin(dot(o, vec3(39.35, 11.14, 83.16))) * 243.13);
	masse = vec2(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz));
}

void fragment() {
	vec2 u = vec2(UV.x, 1.0 - UV.y);       // u.y = 0 unten
	float pinsel = texture(gross, u * vec2(0.23, 0.11) + z1).g;
	vec3 c;
	vec3 licht = vec3(1.0, 0.60, 0.22);
	float an;
	if (art < 0.5) {
		c = mix(vec3(0.085, 0.080, 0.125), vec3(0.15, 0.18, 0.26), u.y);
		an = step(z2, 0.62);
		vec3 innen = mix(vec3(0.95, 0.50, 0.17), vec3(1.0, 0.74, 0.38), smoothstep(0.1, 0.8, u.y));
		c = mix(c, innen, an * abend);
		// Gardine
		if (gardinen && z1 > 0.28) {
			vec3 stoff = z1 > 0.86 ? vec3(0.62, 0.30, 0.24) : z1 > 0.74 ? vec3(0.42, 0.50, 0.44) : vec3(0.86, 0.80, 0.68);
			float x = abs(u.x - 0.5) * 2.0;
			float offen = mix(0.35, 0.72, h1(z2 * 7.0)) + 0.10 * sin(u.y * 5.0 + z1 * 9.0) - 0.16 * smoothstep(0.55, 1.0, u.y);
			float g = smoothstep(offen, offen + 0.03, x);
			if (z1 > 0.55 && z1 < 0.74) { g = max(g, smoothstep(0.46, 0.44, u.y)); }   // Scheibengardine
			float falte = 0.80 + 0.20 * sin(u.x * 46.0 + sin(u.y * 6.0));
			vec3 tuch = stoff * falte * mix(0.52, 0.72, u.y) * mix(vec3(1.0), licht * 1.5, an * abend);
			c = mix(c, tuch, g);
		}
	} else if (art < 1.5) {
		// Laden: warmes Inneres, zwei Reihen gemalte Ware
		c = mix(vec3(0.20, 0.13, 0.095), vec3(0.42, 0.30, 0.18), smoothstep(0.0, 0.9, u.y) * (0.65 + 0.6 * pinsel));
		an = 1.0;
		c = mix(c, vec3(1.0, 0.64, 0.28), 0.85 * abend);
		float meter = max(masse.x, 0.5);
		for (int r = 0; r < 2; r++) {
			float y0 = 0.05 + 0.33 * float(r);
			float n = floor(meter * (3.2 - 0.6 * float(r))) + 2.0;
			float i = floor(u.x * n);
			vec2 l = vec2(fract(u.x * n) - 0.5, (u.y - y0));
			float a1 = h1(i + z1 * 71.0 + float(r) * 13.0);
			float a2 = h1(i * 1.7 + z2 * 53.0 + float(r) * 5.0);
			float hoch = 0.09 + 0.16 * a1;
			float breit = 0.24 + 0.18 * a2;
			float form = a2 < 0.4 ? breit * sqrt(clamp(1.0 - pow(l.y / hoch, 3.0), 0.0, 1.0)) : a2 < 0.7 ? breit * (l.y > hoch * 0.68 ? 0.38 : 1.0) : breit;
			float da = step(0.0, l.y) * step(l.y, hoch) * smoothstep(form, form - 0.05, abs(l.x)) * step(0.14, a1);
			vec3 w = a1 < 0.34 ? vec3(0.62, 0.17, 0.12) : a1 < 0.52 ? vec3(0.80, 0.60, 0.25) : a1 < 0.68 ? vec3(0.20, 0.38, 0.36) : a1 < 0.84 ? vec3(0.78, 0.70, 0.55) : vec3(0.28, 0.30, 0.46);
			w *= 0.62 + 0.55 * smoothstep(0.3, -0.3, l.x + 0.1);
			c = mix(c, w * mix(vec3(1.0), licht * 1.25, abend), da);
			c = mix(c, vec3(0.30, 0.19, 0.11), step(y0 - 0.022, u.y) * step(u.y, y0));
		}
	} else {
		// Bleiglas
		vec2 f = vec2(u.x * 3.0, u.y * 9.0);
		vec2 q = abs(fract(vec2(f.x + f.y, f.x - f.y) * 0.5) - 0.5);
		vec2 id = floor(vec2(f.x + f.y, f.x - f.y) * 0.5);
		float a1 = h1(id.x * 3.1 + id.y * 7.7 + z1 * 11.0);
		c = a1 < 0.22 ? vec3(0.16, 0.24, 0.42) : a1 < 0.38 ? vec3(0.42, 0.14, 0.12) : a1 < 0.50 ? vec3(0.50, 0.38, 0.14) : vec3(0.22, 0.29, 0.31);
		c *= 0.55 + 0.35 * u.y;
		c = mix(c, vec3(0.07, 0.07, 0.09), step(0.455, max(q.x, q.y)));
		an = 1.0;
		c = mix(c, c * vec3(3.0, 2.2, 1.3), abend);
	}
	// Himmel spiegelt sich als schräger Pinselstrich
	float s = u.x * masse.x * 0.9 + u.y * masse.y * 0.7 + z1 * 3.0;
	float strich = smoothstep(0.12, 0.02, abs(fract(s * 0.62) - 0.42) - 0.09 * pinsel);
	c = mix(c, vec3(0.52, 0.64, 0.74), strich * (art < 1.5 ? 0.26 : 0.10) * (1.0 - 0.75 * abend) * smoothstep(0.05, 0.75, u.y));
	ALBEDO = c * (1.0 - 0.8 * an * abend);
	EMISSION = c * an * abend * 1.6 + c * (art > 0.5 && art < 1.5 ? 0.28 : 0.05);
	ROUGHNESS = 0.16;
	SPECULAR = 0.55;
}
