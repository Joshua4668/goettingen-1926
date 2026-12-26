shader_type spatial;
render_mode cull_back, diffuse_lambert_wrap;
// Laub mit gemaltem Bild: ausgeschnittene Blätter, Durchlicht, Wind in zwei Frequenzen (wie laub.gdshader)
uniform sampler2D bild : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float wind = 1.0;
uniform float flattern = 1.0;
uniform float kraft = 2.7;
uniform float sorten = 0.0; // nur blumen.png: so viele Farben wechseln je Standort (Felder nebeneinander, je 1/4 breit)
uniform float eigen = 1.0; // Eigenlicht: 1 = Laub, weniger bei hellen Blüten, sonst leuchten sie im Schatten
global uniform float abend;
varying float fest;

void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 o = MODEL_MATRIX[3].xyz;
	float t = TIME;
	float boe = 0.55 + 0.45 * sin(t * 0.37 + o.x * 0.05 + o.z * 0.07);
	float h = clamp(VERTEX.y / 8.0, 0.0, 1.2);
	vec3 v = vec3(sin(t * 1.1 + o.x), 0.0, cos(t * 0.9 + o.z)) * 0.10 * h * h * boe;
	v += vec3(sin(t * 3.1 + w.x * 1.7 + w.y), cos(t * 2.7 + w.z * 1.9) * 0.6, sin(t * 3.7 + w.z * 1.3)) * 0.035 * boe * flattern;
	VERTEX += v * wind;
	// Kennzeichen in COLOR.a: 1 = Blattkarte, 0.6 = feste Fläche, 0.3 = Karte, deren Farbe je Standort wechselt
	fest = step(0.45, COLOR.a) * step(COLOR.a, 0.8);
	if (sorten > 0.5 && COLOR.a < 0.45) {
		float z = floor(fract(sin(dot(floor(o.xz * 2.0 + o.y), vec2(12.9898, 78.233))) * 43758.5453) * sorten);
		UV.x = mod(UV.x + z * 0.25, sorten * 0.25);
	}
}

void fragment() {
	vec4 b = texture(bild, UV);
	// Karten, die man fast von der Kante sieht, verschwinden; der dichte Kern bleibt immer
	vec3 g = normalize(cross(dFdx(VERTEX), dFdy(VERTEX)));
	float seite = max(fest, smoothstep(0.06, 0.28, abs(dot(g, VIEW))));
	// In der Ferne würden die Blätter sonst immer dünner
	float fern = 1.0 + 0.25 * max(textureQueryLod(bild, UV).x, 0.0);
	ALPHA = clamp(b.a * seite * fern, 0.0, 1.0);
	ALPHA_SCISSOR_THRESHOLD = 0.42;
	vec3 c = b.rgb * COLOR.rgb * kraft * mix(vec3(1.0), vec3(1.10, 0.86, 0.68), smoothstep(0.0, 0.45, abend));
	ALBEDO = min(c, vec3(0.92));
	BACKLIGHT = c * vec3(0.60, 0.58, 0.25);
	EMISSION = eigen * c * vec3(0.24, 0.27, 0.19) * mix(1.0, 0.07, smoothstep(0.1, 1.0, abend));
	ROUGHNESS = 0.82;
	SPECULAR = 0.2;
}
