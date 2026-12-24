// Gemalter Himmel: Wolken aus himmel_wolken.png, je Tageszeit eingefärbt. Ersetzt karte/shader/himmel.gdshader.
shader_type sky;
render_mode disable_fog;
uniform sampler2D tafel : repeat_disable, filter_linear_mipmap;  // 2 x 3 Wolken, R = Helligkeit, A = Deckkraft
uniform sampler2D pinsel : repeat_enable, filter_linear;         // R: weiches Rauschen, nahtlos
uniform vec3 zenit : source_color; uniform vec3 mitte : source_color;
uniform vec3 dunst : source_color; uniform vec3 dunst_gegen : source_color;     // Horizont zur Sonne hin und gegenüber
uniform vec3 wolke_licht : source_color; uniform vec3 wolke_mitte : source_color; uniform vec3 wolke_schatten : source_color;
uniform vec3 umgebung : source_color;   // färbt NUR das Umgebungslicht, nicht den sichtbaren Himmel
uniform float menge = 0.65; uniform float sterne = 0.0;
uniform float tempo = 0.0004;           // Umläufe je Sekunde
const float PUNKT = 0.0012;             // Blickwinkel eines Bildpunkts, für die passende Schärfe

float zufall(float n) { return fract(sin(n * 91.345) * 47453.5453); }

// Eine Reihe Wolken rund um den Horizont. Jede liegt flach vor dem Blick, damit sie oben am Himmel nicht gestaucht wird.
// rgb = Farbe, a = Deckkraft. arten = welche Felder der Tafel (erstes, Anzahl)
vec4 reihe(vec3 b, vec3 s, vec3 sf, float mu, float strich, float zahl, float hoch, float gross, vec2 arten, float dicht, float saat, float zug) {
	float lauf = fract(TIME * tempo * zug) * zahl;
	float z = atan(b.x, b.z) / TAU * zahl + lauf;
	vec4 bild = vec4(0.0);
	for (int i = -1; i <= 1; i++) {
		float c = floor(z) + float(i);
		float k = mod(c, zahl) + saat;
		if (zufall(k + 3.7) > dicht) { continue; }
		float w = (c + 0.5 + 0.7 * (zufall(k) - 0.5) - lauf) / zahl * TAU;
		float h = hoch * (0.65 + 0.7 * zufall(k + 1.3));
		vec3 quer = vec3(cos(w), 0.0, -sin(w));
		vec3 m = vec3(sin(w) * cos(h), sin(h), cos(w) * cos(h));
		vec3 auf = vec3(-sin(w) * sin(h), cos(h), -cos(w) * sin(h));
		float g = gross * (0.65 + 0.7 * zufall(k + 2.1));
		vec2 p = vec2(dot(b, quer) * (0.85 + 0.3 * zufall(k + 6.3)), dot(b, auf)) / max(dot(b, m), 0.05) / g;
		p += (strich - 0.5) * vec2(0.05, 0.035);
		if (abs(p.x) > 1.0 || p.y < 0.0 || p.y > 1.0 || dot(b, m) < 0.3) { continue; }
		float art = arten.x + floor(zufall(k + 8.9) * arten.y);
		vec2 ecke = vec2(mod(art, 2.0), floor(art * 0.5));
		float lod = log2(max(PUNKT * 512.0 / g, 1.0));
		// Die Bilder sind von links beleuchtet. Steht die Sonne rechts, wird gespiegelt, dazwischen weich überblendet.
		float links = smoothstep(-0.15, 0.15, dot(quer, s));
		vec2 t = vec2(0.0);
		if (links > 0.0) { t += links * textureLod(tafel, (ecke + vec2(0.5 - 0.5 * p.x, 1.0 - p.y)) / vec2(2.0, 3.0), lod).ra; }
		if (links < 1.0) { t += (1.0 - links) * textureLod(tafel, (ecke + vec2(0.5 + 0.5 * p.x, 1.0 - p.y)) / vec2(2.0, 3.0), lod).ra; }
		float hell = clamp(t.x + (strich - 0.5) * 0.12 + 0.10 * (p.y - 0.4), 0.0, 1.0);
		vec3 f = mix(mix(wolke_schatten, wolke_mitte, smoothstep(0.05, 0.50, hell)), wolke_licht, smoothstep(0.45, 0.95, hell));
		// dünne Ränder leuchten vor der Sonne
		f += sf * (0.25 * pow(mu, 8.0) + 0.9 * pow(mu, 14.0) * (1.0 - t.y));
		bild = vec4(mix(bild.rgb * bild.a, f, t.y) , bild.a + t.y * (1.0 - bild.a));
		bild.rgb /= max(bild.a, 0.001);
	}
	return bild;
}

void sky() {
	float auf = asin(clamp(EYEDIR.y, -1.0, 1.0)) / (0.5 * PI);
	vec3 s = LIGHT0_ENABLED ? LIGHT0_DIRECTION : vec3(0.0, 1.0, 0.0);      // zeigt zur Sonne
	vec3 sf = LIGHT0_ENABLED ? LIGHT0_COLOR : vec3(0.0);
	float zur = 0.5 + 0.5 * dot(normalize(EYEDIR.xz + 0.0001), normalize(s.xz + 0.0001));
	vec3 rand = mix(dunst_gegen, dunst, smoothstep(0.1, 0.9, zur));
	vec3 f = mix(mix(rand, mitte, smoothstep(-0.02, 0.22, auf)), zenit, smoothstep(0.12, 0.70, auf));
	float mu = max(dot(EYEDIR, s), 0.0);
	f += sf * (0.10 * pow(mu, 6.0) + 0.30 * pow(mu, 48.0));
	if (AT_CUBEMAP_PASS) {
		f *= umgebung;                  // Schattenfarbe steuern; Wolken weglassen, damit nichts flackert
	} else if (auf > 0.0) {
		vec2 q = vec2(atan(EYEDIR.x, EYEDIR.z) / TAU, auf);
		float strich = textureLod(pinsel, vec2(q.x * 12.0, q.y * 5.0), 0.0).r;
		f *= 0.97 + 0.06 * textureLod(pinsel, vec2(q.x * 3.0, q.y * 2.0), 0.0).r;               // gemalter Grund
		if (sterne > 0.0) {
			// runde, verschieden helle Sterne; die Zahl je Ring nimmt nach oben ab, damit sie dort nicht zusammenrücken
			float ring = floor(auf * 60.0);
			float zahl = floor(240.0 * cos((ring + 0.5) / 60.0 * 0.5 * PI)) + 1.0;
			float zelle = floor(fract(q.x) * zahl) + 311.0 * ring;
			vec2 o = vec2(fract(fract(q.x) * zahl), fract(auf * 60.0)) - 0.2 - 0.6 * vec2(zufall(zelle + 0.3), zufall(zelle + 0.7));
			float gr = zufall(zelle + 0.11);
			f += sterne * step(0.62, zufall(zelle)) * mix(0.15, 1.3, gr * gr * gr) * (1.0 - smoothstep(0.02, 0.05 + 0.03 * gr, length(o))) * smoothstep(0.03, 0.25, auf);
		}
		f = mix(f, sf * 2.0, smoothstep(0.9994, 0.9996, mu));
		float fern = 0.75 * exp(-auf * 9.0);
		vec4 w = reihe(EYEDIR, s, sf, mu, strich, 6.0, 0.75, 0.55, vec2(5.0, 1.0), menge * 0.8, 70.0, 1.0);
		f = mix(f, w.rgb, w.a * 0.55);                              // Schleier hoch oben
		w = reihe(EYEDIR, s, sf, mu, strich, 20.0, 0.06, 0.16, vec2(0.0, 5.0), menge + 0.15, 40.0, 0.5);
		f = mix(f, mix(w.rgb, rand, 0.45), w.a * 0.9);              // ferne Reihe im Dunst
		w = reihe(EYEDIR, s, sf, mu, strich, 8.0, 0.30, 0.52, vec2(0.0, 5.0), menge + 0.12, 3.0, 1.0);
		f = mix(f, mix(w.rgb, rand, fern), w.a);                    // große Haufenwolken
	}
	COLOR = mix(f, rand * 0.55, smoothstep(0.0, -0.15, auf));
}
