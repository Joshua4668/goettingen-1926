shader_type spatial;
// Gemalter Kleinkram der Stadt, gebaut von werkstatt/gen/kleinkram.py. 26 Bilder übereinander, UV2.x ist die Nummer, 1 - UV2.y die abgestoßene Kante (der Export zählt v von oben).
// COLOR: Schatten in den Ecken mal Farbton des Teils
uniform sampler2DArray bilder : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray reliefs : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
const float ZINK = 0.0;
const float GRUEN = 9.0;
const float LAUGE = 12.0;
const float POST = 15.0;
const float EISEN = 17.0;
const float MESSING = 18.0;
varying vec3 ort;
varying float lage;

void vertex() {
	ort = VERTEX;
	// Jedes Stück ist etwas anders getönt und schmutzig
	lage = fract(sin(dot(floor(MODEL_MATRIX[3].xz * 4.0), vec2(12.9898, 78.233))) * 43758.5453);
}

void fragment() {
	float schicht = floor(UV2.x + 0.5);
	bool blech = schicht == ZINK || schicht == EISEN;
	bool messing = schicht == MESSING;
	bool lack = schicht == GRUEN || schicht == POST;
	vec3 b = texture(bilder, vec3(UV, schicht)).rgb;
	float fleck = texture(bilder, vec3(ort.zy * 0.9 + ort.xx * 0.8 + lage * 3.0, EISEN)).g;
	b *= schicht == EISEN ? 1.3 : 1.05;
	vec3 hell = blech ? vec3(0.50, 0.52, 0.56) : messing ? vec3(0.95, 0.75, 0.38) : lack ? vec3(0.30, 0.26, 0.24) : vec3(0.62, 0.40, 0.20);
	b = mix(b, hell, (1.0 - UV2.y) * 0.6 * smoothstep(0.03, 0.22, fleck));
	b *= mix(vec3(0.90, 0.86, 0.82), vec3(1.05, 1.04, 1.02), lage);
	// Unten sammelt sich der Schmutz der Straße
	float dreck = (1.0 - smoothstep(0.0, 0.04 + 0.28 * fleck, ort.y)) * 0.38 * step(-0.02, ort.y);
	b = mix(b, vec3(0.115, 0.085, 0.06), dreck);
	ALBEDO = b * COLOR.rgb * 2.24;   // die Farben sind beim Bauen mal 0.625 genommen, damit auch Aufhellen geht
	NORMAL_MAP = texture(reliefs, vec3(UV, schicht)).rgb;
	NORMAL_MAP_DEPTH = 0.7;
	ROUGHNESS = mix(blech ? 0.48 : messing ? 0.36 : lack ? 0.42 : schicht == LAUGE ? 0.15 : 0.8, 0.95, dreck);
	METALLIC = blech ? 0.3 * (1.0 - dreck) : messing ? 0.45 : 0.0;
	SPECULAR = 0.25;
}
