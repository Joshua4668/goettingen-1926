shader_type spatial;
render_mode cull_disabled;
// Stoff im Wind: UV.y 0 = befestigt, 1 = freier Rand
uniform sampler2D farbe : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float weit = 0.10;
varying float falte;

void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float frei = UV.y * UV.y;
	float boe = 0.5 + 0.5 * sin(TIME * 0.41 + w.x * 0.04 + w.z * 0.06);
	float p = TIME * 2.3 + w.x * 1.6 + w.z * 1.6 + w.y * 0.9;
	falte = sin(p) * 0.6 + sin(p * 1.9 + 1.3) * 0.4;
	VERTEX += NORMAL * falte * weit * frei * (0.35 + 0.9 * boe);
	VERTEX.y += abs(falte) * weit * 0.25 * frei * boe;
}

void fragment() {
	vec3 t = texture(farbe, UV * 1.3).rgb;
	ALBEDO = COLOR.rgb * (0.82 + 0.25 * t.g) * (1.0 + 0.10 * falte * UV.y);
	BACKLIGHT = COLOR.rgb * vec3(0.60, 0.48, 0.32);
	ROUGHNESS = 0.92;
	SPECULAR = 0.15;
}
