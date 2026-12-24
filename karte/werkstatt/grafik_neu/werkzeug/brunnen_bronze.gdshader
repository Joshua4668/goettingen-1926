shader_type spatial;
// Bronze (art 0), Schmiedeeisen (art 1), Stein der Schale (art 2). COLOR = Ton, bei Bronze ist COLOR.a die Patina
uniform sampler2D fleck : filter_linear_mipmap, repeat_enable;
uniform sampler2D stein : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float art = 0.0;
varying vec3 ort;
varying vec3 nn;

void vertex() {
	ort = VERTEX;
	nn = NORMAL;
}

void fragment() {
	float f = texture(fleck, ort.xy * 1.3 + ort.z * 0.7).g * 0.5 + texture(fleck, ort.zy * 3.1 + ort.x).g * 0.5;
	if (art < 0.5) {
		// Patina nur als leiser Hauch, damit Gesicht und Falten klar lesbar bleiben
		float g = COLOR.a * (0.75 + 0.5 * f);
		float lauf = smoothstep(0.46, 0.62, texture(fleck, vec2((ort.x + ort.z) * 2.1, ort.y * 0.16)).g);
		g = clamp(g + lauf * 0.14 * step(0.25, COLOR.a), 0.0, 0.75);
		ALBEDO = mix(COLOR.rgb * 0.86, vec3(0.125, 0.165, 0.125), g * 0.55);
		METALLIC = 0.50 * (1.0 - 0.7 * g);
		ROUGHNESS = mix(0.33, 0.56, g);
		SPECULAR = 0.5;
	} else if (art < 1.5) {
		ALBEDO = COLOR.rgb * (0.8 + 0.5 * f);
		METALLIC = 0.35;
		ROUGHNESS = 0.5;
	} else {
		vec3 w = abs(nn);
		w /= w.x + w.y + w.z;
		vec3 s = texture(stein, ort.zy * 0.62).rgb * w.x + texture(stein, ort.xz * 0.62).rgb * w.y + texture(stein, ort.xy * 0.62).rgb * w.z;
		// Unter dem Rand läuft Wasser herab: dunkler, etwas moosig
		float nass = smoothstep(0.40, 0.60, texture(fleck, vec2(atan(ort.x, ort.z) * 1.1, ort.y * 0.25)).g + 0.10 * smoothstep(2.75, 2.2, ort.y));
		ALBEDO = s * COLOR.rgb * vec3(1.62, 1.58, 1.66) * mix(vec3(1.0), vec3(0.60, 0.62, 0.52), nass * 0.6);
		ROUGHNESS = mix(0.86, 0.42, nass);
	}
}
