shader_type spatial;
// Fußboden im Haus: Dielen längs u, ab u = 64 Fliesen im Schachbrett
uniform sampler2D holz : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D gross : source_color, filter_linear_mipmap, repeat_enable;

float h1(float n) { return fract(sin(n * 91.345) * 47453.5453); }

varying float unten;   // Türstürze liegen über den Lampen und bekämen sonst gar kein Licht

void vertex() {
	unten = NORMAL.y < -0.5 ? 0.45 : 0.0;
}

void fragment() {
	float stil = floor(UV.x / 64.0 + 0.0005);
	vec2 p = vec2(UV.x - 64.0 * stil, UV.y);
	float w = clamp(fwidth(p.x) + fwidth(p.y), 0.0008, 0.04);
	vec3 f;
	if (stil < 0.5) {
		float reihe = floor(p.y / 0.17);
		float quer = abs(fract(p.y / 0.17) - 0.5) * 0.17;
		float lang = p.x + h1(reihe) * 3.0;
		float stueck = floor(lang / 2.7);
		float z = h1(reihe * 7.1 + stueck * 3.3);
		float stoss = abs(fract(lang / 2.7) - 0.5) * 2.7;
		f = texture(holz, vec2(p.x * 0.6 + z * 5.0, p.y * 0.6 + z)).rgb * COLOR.rgb * mix(0.62, 0.86, z);
		float fuge = max(smoothstep(0.0815 - w, 0.0815 + w, quer), smoothstep(1.347 - w, 1.347 + w, stoss));
		f *= mix(1.0, 0.35, fuge * clamp(0.012 / w, 0.25, 1.0));
		ROUGHNESS = 0.62;
	} else {
		vec2 q = p / 0.20;
		vec2 i = floor(q);
		vec2 r = 0.5 - abs(fract(q) - 0.5);
		float z = h1(i.x * 3.7 + i.y * 11.3);
		f = mod(i.x + i.y, 2.0) < 0.5 ? vec3(0.46, 0.42, 0.35) : vec3(0.27, 0.115, 0.075);
		f *= mix(0.86, 1.08, z);
		f = mix(vec3(0.17, 0.155, 0.135), f, smoothstep(0.012, 0.012 + w * 5.0, min(r.x, r.y)));
		ROUGHNESS = 0.45;
	}
	ALBEDO = f * mix(0.86, 1.06, texture(gross, p * 0.31).g);
	SPECULAR = 0.35;
	EMISSION = ALBEDO * unten;
}
