shader_type spatial;
// Gemalte Wagen der Stadt, gebaut von werkstatt/gen/wagen.py. 12 Bilder übereinander, UV2.x ist die Nummer, 1 - UV2.y die abgestoßene Kante (der Export zählt v von oben).
// COLOR: Schatten in den Ecken mal Helligkeit des Teils mal Farbton dieses einen Wagens
uniform sampler2DArray bilder : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray reliefs : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
const float SCHLAMM = 9.0;
varying vec3 ort;
varying float lage;

void vertex() {
	ort = VERTEX;
	// Jeder Wagen ist woanders schmutzig
	lage = fract(dot(MODEL_MATRIX[3].xz, vec2(0.37, 0.61))) * 7.0;
}

void fragment() {
	float schicht = floor(UV2.x + 0.5);
	vec3 b = texture(bilder, vec3(UV, schicht)).rgb;
	bool eisen = schicht == 2.0;
	bool stroh = schicht == 6.0;
	vec3 fleck = texture(bilder, vec3(ort.xz * 0.19 + ort.yy * 0.23 + lage, SCHLAMM)).rgb;
	float f = dot(fleck, vec3(0.33));
	b *= (0.86 + 1.1 * f) * (eisen ? 1.25 : 1.05);
	vec3 hell = eisen ? vec3(0.42, 0.42, 0.46) : vec3(0.62, 0.40, 0.20);
	float rau = texture(bilder, vec3(UV * 0.9 + ort.xy, SCHLAMM)).g;
	if (schicht == 10.0) {
		b *= 1.35;   // Bücher stehen im Schatten der Fächer
	}
	b = mix(b, hell, (1.0 - UV2.y) * 0.8 * smoothstep(0.02, 0.22, rau));
	vec3 s = texture(bilder, vec3(vec2(ort.x + ort.z * 0.3, ort.y) * 1.3 + lage, SCHLAMM)).rgb;
	float hoch = 0.08 + 0.45 * f + 0.8 * s.g;
	float dreck = stroh ? 0.0 : (1.0 - smoothstep(hoch * 0.5, hoch * 1.4 + 0.06, ort.y)) * 0.7;
	b = mix(b, s * 1.35 + vec3(0.03, 0.02, 0.01), dreck);
	ALBEDO = b * COLOR.rgb * 1.45;
	NORMAL_MAP = texture(reliefs, vec3(UV, schicht)).rgb;
	NORMAL_MAP_DEPTH = 0.7;
	ROUGHNESS = mix(eisen ? 0.5 : 0.82, 0.95, dreck);
	METALLIC = eisen ? 0.3 * (1.0 - dreck) : 0.0;
	SPECULAR = 0.25;
}
