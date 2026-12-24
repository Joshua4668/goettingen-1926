shader_type spatial;
// Wasser in Becken und Schale: Ringe um jede Einschlagstelle, kleine Wellen, weißer Schaum. COLOR.r = 0 Rand .. 1 Mitte
uniform sampler2D wellen : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 treffer[12];   // x, z, Stärke
uniform int anzahl = 0;
varying vec3 ort;

void vertex() {
	ort = VERTEX;
}

void fragment() {
	vec2 p = ort.xz;
	vec2 h = (texture(wellen, p * 0.62 + vec2(0.021, 0.013) * TIME).rg + texture(wellen, p.yx * 0.93 - vec2(0.017, 0.026) * TIME).rg - 1.0) * 0.16;
	float schaum = 0.0;
	for (int i = 0; i < anzahl; i++) {
		vec2 d = p - treffer[i].xy;
		float l = length(d) + 0.001;
		float s = treffer[i].z;
		float a = exp(-l * 3.4) * s;
		h += d / l * sin(l * 46.0 - TIME * 13.0 + float(i) * 1.9) * a * 0.42;
		schaum += exp(-l * l * 130.0 / s) * s;
	}
	float ruhe = smoothstep(30.0, 8.0, -VERTEX.z);
	h *= mix(0.35, 1.0, ruhe);
	float k = texture(wellen, p * 1.7 + h * 0.5 + TIME * 0.05).b;
	float netz = pow(1.0 - abs(k * 2.0 - 1.0), 7.0);   // Lichtnetz auf dem Grund
	vec3 grund = mix(vec3(0.115, 0.165, 0.150), vec3(0.030, 0.075, 0.080), smoothstep(0.0, 0.45, COLOR.r));
	ALBEDO = mix(grund * (0.9 + 0.7 * netz * (1.0 - 0.6 * COLOR.r)), vec3(0.82, 0.90, 0.91), clamp(schaum * (0.45 + 0.9 * k), 0.0, 0.85));
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(vec3(-h.x, 1.0, -h.y)), 0.0)).xyz);
	ROUGHNESS = mix(0.06, 0.5, clamp(schaum, 0.0, 1.0));
	SPECULAR = 0.6;
}
