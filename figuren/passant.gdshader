shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap;
// Passanten: Gehbewegung aus einem einzigen Netz. UV.x = Körperteil, 1-UV.y = einfärbbar.
// INSTANCE_CUSTOM: x Schrittphase, y Stärke der Bewegung, z Farbnummer, w Zufall
varying flat vec3 ton;
const vec3 FARBEN[10] = vec3[](
	vec3(0.42, 0.34, 0.30), vec3(0.34, 0.40, 0.46), vec3(0.50, 0.46, 0.38), vec3(0.62, 0.28, 0.24),
	vec3(0.34, 0.46, 0.38), vec3(0.80, 0.66, 0.42), vec3(0.46, 0.36, 0.50), vec3(0.86, 0.78, 0.66),
	vec3(0.30, 0.30, 0.36), vec3(0.58, 0.44, 0.34));

vec2 dreh(vec2 yz, float w) {
	return vec2(yz.x * cos(w) + yz.y * sin(w), -yz.x * sin(w) + yz.y * cos(w));
}

void vertex() {
	int nr = int(floor(UV.x * 8.0));
	float t = INSTANCE_CUSTOM.x;
	float a = INSTANCE_CUSTOM.y;
	float still = (1.0 - a) * sin(TIME * 1.6 + INSTANCE_CUSTOM.w * 6.28);
	float s = sin(t) * a;
	vec2 v = VERTEX.yz;
	vec2 n = NORMAL.yz;
	if (nr == 1 || nr == 2) {
		float r = nr == 1 ? 1.0 : -1.0;
		if (v.x < 0.47) {
			float knie = max(0.0, cos(t) * r) * 0.95 * a;
			v = vec2(0.47, 0.0) + dreh(v - vec2(0.47, 0.0), -knie);
		}
		v = vec2(0.88, 0.0) + dreh(v - vec2(0.88, 0.0), 0.50 * s * r);
		n = dreh(n, 0.50 * s * r);
	} else if (nr == 3 || nr == 4) {
		float r = nr == 3 ? -1.0 : 1.0;
		float w = 0.48 * s * r + 0.10 * still * r;
		v = vec2(1.40, 0.0) + dreh(v - vec2(1.40, 0.0), w);
		n = dreh(n, w);
	} else if (nr == 5) {
		float u = clamp((1.0 - v.x) / 0.7, 0.0, 1.0);
		v.y *= 1.0 + 0.30 * abs(s) * u;
		v.y += 0.05 * sin(t * 2.0 + 0.6) * a * u;
		VERTEX.x += 0.035 * s * u;
	}
	v.x += (abs(cos(t)) - 0.6) * 0.035 * a + 0.004 * still * step(0.9, v.x);
	VERTEX.yz = v;
	VERTEX.x += (0.018 * s + 0.010 * still) * v.x;
	NORMAL.yz = n;
	ton = mix(vec3(1.0), FARBEN[int(INSTANCE_CUSTOM.z + 0.5) % 10], step(0.5, 1.0 - UV.y));
}

void fragment() {
	ALBEDO = COLOR.rgb * ton;
	ROUGHNESS = 0.9;
	SPECULAR = 0.2;
	RIM = 0.25;
	RIM_TINT = 0.7;
}
