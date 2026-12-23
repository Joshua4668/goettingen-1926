shader_type spatial;
// Putz, Mauerwerk, Dachziegel: großer Farbverlauf in Weltkoordinaten gegen Kachelwiederholung
uniform sampler2D farbe : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normale : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D gross : source_color, filter_linear_mipmap, repeat_enable;
uniform float ruhe = 0.0;
uniform float tiefe = 0.8;
uniform float rauheit = 0.9;
varying vec3 welt;

void vertex() {
	welt = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec3 a = texture(farbe, UV).rgb;
	float fern = smoothstep(14.0, 60.0, -VERTEX.z);
	vec2 g = vec2(welt.x + welt.z * 0.7, welt.y * 1.3 + welt.z * 0.35);
	float w1 = texture(gross, g / 23.0).g;
	float w2 = texture(gross, g.yx / 9.0 + 0.37).g;
	// Detailinseln: nur ein Teil der Fläche ist voll gezeichnet
	float insel = smoothstep(0.42, 0.62, w2);
	vec3 weich = textureLod(farbe, UV, 6.0).rgb;
	a = mix(a, weich, clamp(ruhe * (1.0 - 0.65 * insel) + 0.45 * fern * step(0.01, ruhe), 0.0, 0.85));
	float t = (w1 - 0.45) * 2.0;
	a *= 1.0 + 0.10 * (w2 - 0.45) * 2.0;
	a *= mix(vec3(0.96, 0.97, 1.05), vec3(1.05, 1.0, 0.93), clamp(t * 0.5 + 0.5, 0.0, 1.0));
	ALBEDO = a * COLOR.rgb;
	NORMAL_MAP = texture(normale, UV).rgb;
	NORMAL_MAP_DEPTH = tiefe * (1.0 - 0.5 * ruhe) * (1.0 - fern * 0.6);
	ROUGHNESS = rauheit;
	SPECULAR = 0.3;
}
