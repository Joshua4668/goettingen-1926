shader_type spatial;
// Gemalte Oberfläche der Kutsche. Punktfarben aus werkstatt/kutsche.py: Rot = Schatten in Ecken, Grün = abgestoßene Kante, Blau = Helligkeit des Teils
uniform sampler2D bild : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D relief : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D schlamm : source_color, filter_linear_mipmap, repeat_enable;
uniform float rauheit = 0.6;
uniform float metall = 0.0;
uniform float hell = 1.0;
uniform vec3 kantenfarbe : source_color = vec3(0.6);
uniform float kanten = 0.6;
uniform bool lackiert = false;
uniform vec3 lack : source_color = vec3(1.0);
varying vec3 ort;

void vertex() {
	ort = VERTEX;
}

void fragment() {
	vec3 b = texture(bild, UV).rgb;
	float l = dot(b, vec3(0.3, 0.6, 0.1));
	if (lackiert) {
		// Das Bild ist hellgrau, nur abgeplatzte Stellen sind braun und bleiben es
		float bunt = (max(b.r, max(b.g, b.b)) - min(b.r, min(b.g, b.b))) / max(max(b.r, max(b.g, b.b)), 0.01);
		vec3 satt = mix(vec3(dot(lack, vec3(0.3, 0.6, 0.1))), lack, 0.86);
		vec3 tief = mix(satt * vec3(0.60, 0.62, 0.74), satt * vec3(1.10, 1.04, 0.92), smoothstep(0.55, 1.30, ort.y));
		// Pinselstriche: helle und dunkle Züge aus dem gemalten Schlammbild, lang gezogen
		float strich = texture(schlamm, vec2(ort.z * 0.55 + ort.x, ort.y * 1.5)).g;
		float l2 = clamp(l / 0.55, 0.0, 1.6);
		b = mix(tief * (0.25 + 0.60 * l2 * l2) * (0.72 + 1.9 * strich), b, smoothstep(0.22, 0.45, bunt));
	}
	b *= hell * (0.80 + 0.40 * COLOR.b);
	// Große weiche Pinselflecken, damit keine Fläche einfarbig bleibt
	vec3 fleck = texture(schlamm, ort.zy * 0.21 + ort.xx * 0.17).rgb;
	float f = dot(fleck, vec3(0.33));
	b *= 0.86 + 1.1 * f;
	// Abgestoßene Kanten, unregelmäßig
	float rau = texture(schlamm, UV * 0.9 + ort.xy).g;
	b = mix(b, kantenfarbe * kantenfarbe * 0.4 + kantenfarbe * 0.6, COLOR.g * kanten * smoothstep(0.02, 0.22, rau));
	// Getrockneter Schlamm von unten, reicht mal höher, mal weniger hoch
	vec3 s = texture(schlamm, vec2(ort.z + ort.x * 0.3, ort.y) * 1.3).rgb;
	float hoch = 0.10 + 0.55 * f + 0.9 * s.g;
	float dreck = (1.0 - smoothstep(hoch * 0.55, hoch * 1.5 + 0.08, ort.y)) * 0.75;
	b = mix(b, s * 1.35 + vec3(0.03, 0.02, 0.01), dreck);
	float schatten = COLOR.r;
	ALBEDO = b * mix(vec3(0.50, 0.43, 0.46), vec3(1.0), smoothstep(0.05, 0.9, schatten));
	AO = schatten;
	AO_LIGHT_AFFECT = 0.25;
	NORMAL_MAP = texture(relief, UV).rgb;
	NORMAL_MAP_DEPTH = 0.7;
	ROUGHNESS = mix(rauheit, 0.95, dreck);
	METALLIC = metall * (1.0 - dreck);
	SPECULAR = 0.25;
}
