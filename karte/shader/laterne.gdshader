// Das Innere einer Laterne: die Scheiben von innen, die Kerze und ihre Flamme (UV.x ab 2, UV.y zählt von oben). Gebaut in karte/werkstatt/gen/laternen.py
shader_type spatial;
render_mode cull_back;

uniform sampler2D bild : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float an = 0.0;
varying float takt;

void vertex() {
	vec3 ort = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	float t = TIME + fract(ort.x * 3.7 + ort.z * 5.3) * 40.0;
	takt = 0.94 + 0.04 * sin(t * 7.3) + 0.03 * sin(t * 11.9 + 1.7);
	if (UV.x > 1.5) {
		// Die Spitze tanzt, der Fuß steht
		float h = 1.0 - UV.y;
		VERTEX.xz += h * h * 0.010 * vec2(sin(t * 3.1) + 0.6 * sin(t * 7.7), cos(t * 2.7) + 0.6 * sin(t * 6.1));
	}
}

void fragment() {
	ROUGHNESS = 0.8;
	SPECULAR = 0.1;
	if (UV.x > 1.5) {
		if (an < 0.5) {
			discard;
		}
		float h = 1.0 - UV.y;
		float mitte = clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0);
		vec3 farbe = mix(vec3(1.0, 0.33, 0.04), vec3(1.0, 0.80, 0.34), smoothstep(0.30, 0.90, mitte));
		farbe = mix(farbe, vec3(1.0, 0.90, 0.58), smoothstep(0.75, 1.0, mitte) * (1.0 - smoothstep(0.25, 0.6, h)));
		ALBEDO = vec3(0.0);
		EMISSION = farbe * 1.55 * takt;
	} else {
		vec3 b = texture(bild, UV).rgb;
		bool wachs = UV.x > 0.5 && UV.y > 0.5;
		// Das Licht der Lampe sitzt mitten im Glas und würde es sonst weiß ausbleichen
		vec3 tags = wachs ? b * 0.9 : mix(vec3(dot(b, vec3(0.3, 0.59, 0.11))), b, 0.75) * vec3(0.50, 0.52, 0.56);
		ALBEDO = mix(tags, b * 0.08, an);
		EMISSION = b * an * takt * (wachs ? vec3(1.45, 1.10, 0.75) * mix(1.1, 0.85, smoothstep(0.5, 1.0, UV.y)) : vec3(1.0));
	}
}
