shader_type spatial;
render_mode cull_disabled;
// Zunftzeichen, Aushängeschilder und Fahnen, gebaut von werkstatt/gen/zunft.py. 20 Bilder übereinander.
// UV2.x: Schicht, ab 100 fest an der Wand, ab 200 Aufhängung 45 cm höher. UV2.y: Schatten, ab 2 abgestoßene Kante. COLOR färbt nur das Fahnentuch.
uniform sampler2DArray bilder : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray reliefs : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float ausschlag = 0.075;
const float GOLD = 8.0;
const float LEINEN = 12.0;
const float STAHL = 15.0;
const float EISEN = 16.0;
const float MESSING = 17.0;
const float MOTIV = 20.0;
varying flat float schicht;
varying float falte;
varying vec3 ort;

void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz;
	float art = floor(UV2.x / 100.0 + 0.001);
	schicht = floor(UV2.x - art * 100.0 + 0.5);
	ort = VERTEX;
	float p = o.x * 0.7 + o.z * 1.3;
	falte = 0.0;
	if (schicht == LEINEN) {
		// Das Tuch hängt oben fest und weht unten
		vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
		float boe = 0.5 + 0.5 * sin(TIME * 0.41 + w.x * 0.04 + w.z * 0.06);
		float t = TIME * 2.1 + w.x * 1.6 + w.z * 1.6 + w.y * 1.4;
		falte = (sin(t) * 0.6 + sin(t * 1.9 + 1.3) * 0.4) * UV.y;
		VERTEX.x += (falte * 0.13 + 0.10 * boe * sin(TIME * 0.9 + p) * UV.y) * UV.y * (0.35 + 0.9 * boe);
	} else if (art != 1.0) {
		float hoch = art == 2.0 ? 0.45 : 0.0;
		float boe = 0.35 + 0.65 * max(0.0, sin(TIME * 0.8 + p * 0.1));
		float w = ausschlag * boe * sin(TIME * (art == 2.0 ? 3.3 : 4.2) + p);
		mat2 d = mat2(vec2(cos(w), sin(w)), vec2(-sin(w), cos(w)));
		VERTEX.xy = d * (VERTEX.xy - vec2(0.0, hoch)) + vec2(0.0, hoch);
		NORMAL.xy = d * NORMAL.xy;
		TANGENT.xy = d * TANGENT.xy;
		BINORMAL.xy = d * BINORMAL.xy;
	}
	if (schicht == MOTIV) {
		// Welches der sieben Motive hier hängt, bestimmt der Standort
		schicht = 1.0 + floor(fract(sin(dot(floor(o.xz * 2.0), vec2(12.9898, 78.233))) * 43758.5453) * 6.999);
	}
}

void fragment() {
	bool eisen = schicht == EISEN || schicht == STAHL;
	bool gold = schicht == GOLD || schicht == MESSING;
	float y = 1.0 - UV2.y;   // der Export zählt v von oben
	float kante = step(1.5, y);
	float schatten = y - 2.0 * kante;
	vec3 b = texture(bilder, vec3(UV, schicht)).rgb;
	float fleck = texture(bilder, vec3(ort.zy * 1.7 + ort.xx, EISEN)).g;
	if (schicht == LEINEN) {
		b *= COLOR.rgb * (1.0 + 0.16 * falte);
		BACKLIGHT = COLOR.rgb * vec3(0.45, 0.38, 0.28);
	} else {
		b *= eisen ? 1.35 : schicht > 0.5 && schicht < 7.5 ? 1.55 : 1.1;   // Tafeln hängen meist im Schatten der Häuser
		vec3 hell = eisen ? vec3(0.42, 0.42, 0.46) : gold ? vec3(1.0, 0.80, 0.40) : vec3(0.62, 0.40, 0.20);
		b = mix(b, hell, kante * (0.25 + 0.4 * smoothstep(0.05, 0.25, fleck)));
	}
	ALBEDO = b * mix(vec3(0.62, 0.52, 0.52), vec3(1.0), schatten) * (0.35 + 0.65 * schatten) * 1.4;
	NORMAL_MAP = texture(reliefs, vec3(UV, schicht)).rgb;
	NORMAL_MAP_DEPTH = 0.7;
	ROUGHNESS = eisen ? 0.5 : gold ? 0.38 : schicht == LEINEN ? 0.92 : 0.6;
	METALLIC = eisen ? 0.3 : gold ? 0.45 : 0.0;
	SPECULAR = schicht == LEINEN ? 0.12 : 0.3;
}
