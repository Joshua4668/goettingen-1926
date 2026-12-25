shader_type spatial;
render_mode cull_disabled, shadows_disabled;
// Glasstücke einer zerbrochenen Scheibe. Jedes Stück fliegt seine Bahn bis zum Boden, bleibt dort flach liegen und verschwindet.
// CUSTOM0: Mitte x, y, Drehtempo, Verzögerung. CUSTOM1: Tempo, w = 0 heißt: steckt fest im Rahmen
instance uniform float zeit = 0.0;
instance uniform float unten = -10.0;   // Boden, gemessen von der Mitte der Scheibe
global uniform float abend;
const float G = 9.8;

vec3 drehen(vec3 v, vec3 a, float w) {
	return v * cos(w) + cross(a, v) * sin(w) + a * dot(a, v) * (1.0 - cos(w));
}

void vertex() {
	if (CUSTOM1.w > 0.5) {
		vec3 m = vec3(CUSTOM0.xy, 0.0);
		vec3 v = CUSTOM1.xyz;
		float t = max(zeit - CUSTOM0.w, 0.0);
		float landung = (v.y + sqrt(max(v.y * v.y + 2.0 * G * (m.y - unten), 0.0))) / G;
		float f = min(t, landung);
		vec3 achse = normalize(vec3(sin(CUSTOM0.z * 7.0), cos(CUSTOM0.z * 5.0), sin(CUSTOM0.z * 3.0) + 0.2));
		vec3 rand = drehen(VERTEX - m, achse, CUSTOM0.z * f);
		NORMAL = drehen(NORMAL, achse, CUSTOM0.z * f);
		if (t > landung) {
			rand.y *= 0.06;
			NORMAL = vec3(0.0, 1.0, 0.0);
		}
		rand *= 1.0 - smoothstep(4.8, 5.9, zeit);
		VERTEX = m + v * f + vec3(0.0, -0.5 * G * f * f, 0.0) + rand;
	}
}

void fragment() {
	ALBEDO = vec3(0.74, 0.86, 0.88) * (1.0 - 0.5 * abend);
	float kante = 1.0 - abs(dot(normalize(NORMAL), normalize(VIEW)));
	ALPHA = mix(0.20, 0.75, kante * kante);
	EMISSION = vec3(0.10, 0.13, 0.14) * (1.0 - 0.8 * abend);
	ROUGHNESS = 0.08;
	SPECULAR = 0.8;
}
