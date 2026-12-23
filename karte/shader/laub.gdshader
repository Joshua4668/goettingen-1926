shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap;
// Laub: Normalen wie eine Kugel, Durchlicht, Wind in zwei Frequenzen
uniform vec3 mitte = vec3(0.0, 5.6, 0.0);
uniform float kugel = 0.8;
uniform float wind = 1.0;
global uniform float abend;
varying float hoehe;

void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 o = MODEL_MATRIX[3].xyz;
	float t = TIME;
	float boe = 0.55 + 0.45 * sin(t * 0.37 + o.x * 0.05 + o.z * 0.07);
	float h = clamp(VERTEX.y / 8.0, 0.0, 1.2);
	vec3 v = vec3(sin(t * 1.1 + o.x), 0.0, cos(t * 0.9 + o.z)) * 0.10 * h * h * boe;
	v += vec3(sin(t * 3.1 + w.x * 1.7 + w.y), cos(t * 2.7 + w.z * 1.9) * 0.6, sin(t * 3.7 + w.z * 1.3)) * 0.035 * boe * step(0.001, kugel);
	VERTEX += v * wind;
	NORMAL = normalize(mix(NORMAL, normalize(VERTEX - mitte), kugel));
	hoehe = h;
}

void fragment() {
	vec3 n = NORMAL;
	if (!FRONT_FACING && kugel > 0.5) { n = -n; }
	NORMAL = n;
	ALBEDO = COLOR.rgb;
	BACKLIGHT = COLOR.rgb * vec3(0.85, 0.80, 0.35);
	// Eigenlicht hellt die Schattenseite auf, nachts würde das Laub sonst leuchten
	EMISSION = COLOR.rgb * vec3(0.38, 0.43, 0.30) * mix(1.0, 0.07, smoothstep(0.6, 1.0, abend));
	ROUGHNESS = 0.82;
	SPECULAR = 0.25;
}
