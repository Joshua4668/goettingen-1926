shader_type spatial;
render_mode cull_back, diffuse_lambert_wrap;
// Ranken: gemalte Blattkarten aus ranken.png (5 x 4 Felder). INSTANCE_CUSTOM = erstes Feld, zweites Feld, Zufall, gespiegelt
uniform sampler2D bild : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float kraft = 1.35;
uniform float wind = 1.0;
global uniform float abend;

void vertex() {
	float f = floor((COLOR.a > 0.75 ? INSTANCE_CUSTOM.x : INSTANCE_CUSTOM.y) + 0.5);
	vec2 u = vec2(INSTANCE_CUSTOM.w > 0.5 ? 1.0 - UV.x : UV.x, UV.y);
	UV = (vec2(mod(f, 5.0), floor(f / 5.0)) + mix(vec2(0.004), vec2(0.996), u)) / vec2(5.0, 4.0);
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float boe = 0.55 + 0.45 * sin(TIME * 0.37 + w.x * 0.05 + w.z * 0.07);
	// nur was von der Wand absteht, bewegt sich
	float frei = clamp(VERTEX.z * 5.0, 0.0, 1.0);
	VERTEX += vec3(sin(TIME * 2.3 + w.x * 1.9 + w.y * 1.3), cos(TIME * 1.9 + w.z * 1.7) * 0.5, 0.6 * sin(TIME * 1.6 + w.y * 1.1 + w.x)) * 0.014 * boe * frei * wind;
}

void fragment() {
	vec4 b = texture(bild, UV);
	float fern = 1.0 + 0.25 * max(textureQueryLod(bild, UV).x, 0.0);
	ALPHA = clamp(b.a * fern, 0.0, 1.0);
	ALPHA_SCISSOR_THRESHOLD = 0.42;
	vec3 c = b.rgb * COLOR.rgb * kraft;
	ALBEDO = min(c, vec3(0.92));
	BACKLIGHT = c * vec3(0.40, 0.38, 0.16);
	EMISSION = c * vec3(0.13, 0.145, 0.10) * mix(1.0, 0.07, smoothstep(0.6, 1.0, abend));
	ROUGHNESS = 0.82;
	SPECULAR = 0.2;
}
