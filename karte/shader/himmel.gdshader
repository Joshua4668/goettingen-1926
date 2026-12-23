// Gemalter Himmel mit ziehenden Haufenwolken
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
	float b = textureLod(ballen, u * zahl * 0.5 + saat * 0.13, 0.0).r * 0.82 + textureLod(ballen, u * zahl * 1.5 + saat * 0.37, 0.0).r * 0.18;
	return form + (b - 0.58) * 1.15 * smoothstep(-0.55, 0.15, form);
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
		// Richtung zur Sonne am Himmel entlang: x zu wachsendem q.x hin (im Bild nach links), y nach oben. Aus dem Winkelabstand
		// gerechnet spränge x genau gegenüber der Sonne von +1 auf -1, das gab dort eine senkrechte Kante in den Wolken.
		vec2 quer = normalize(EYEDIR.zx * vec2(1.0, -1.0) + vec2(0.00001, 0.0));
		vec2 l = vec2(dot(s.xz, quer), s.y * length(EYEDIR.xz) - EYEDIR.y * dot(s.xz, normalize(EYEDIR.xz + vec2(0.00001, 0.0))));
		l = normalize(l + 0.0001) * vec2(0.25, 1.0);
		float strich = textureLod(pinsel, vec2(q.x * 12.0, q.y * 5.0), 0.0).r;
		f *= 0.97 + 0.06 * textureLod(pinsel, vec2(q.x * 3.0, q.y * 2.0), 0.0).r;               // gemalter Grund
		f += sterne * step(0.9975, zufall(floor(q.x * 900.0) + 311.0 * zufall(floor(q.y * 225.0)))) * auf;
		f = mix(f, sf * 2.0, smoothstep(0.9994, 0.9996, mu));
		vec4 w = wolken(q, l, strich, 18.0, 0.10, 0.13, 40.0);
		f = mix(f, mix(w.rgb, dunst, 0.45), w.a);                 // ferne Reihe, im Dunst
		w = wolken(q, l, strich, 8.0, 0.21, 0.27, 0.0);
		f = mix(f, w.rgb + sf * 0.35 * pow(mu, 10.0), w.a);       // nahe Reihe, Durchlicht um die Sonne
	}
	COLOR = mix(f, dunst * 0.55, smoothstep(0.0, -0.15, auf));
}
