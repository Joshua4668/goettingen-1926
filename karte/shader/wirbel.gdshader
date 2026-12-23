shader_type spatial;
render_mode cull_disabled, shadows_disabled;
// Einzelne Blätter fallen und drehen sich im Wind
varying vec3 ton;

void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz;
	float nr = floor(UV.x + 0.0001);
	float ph = fract(sin(dot(o.xz, vec2(12.99, 78.23)) + nr * 7.1) * 437.58);
	float a = fract(TIME * (0.07 + 0.05 * ph) + ph);
	vec2 e = (vec2(fract(UV.x + 0.0001), UV.y) - 0.5) * vec2(0.13, 0.08);
	float d = TIME * (1.5 + ph * 2.0) + nr;
	vec3 q = vec3(e.x * cos(d), e.y * cos(d * 0.7), e.x * sin(d) + e.y * sin(d * 0.7));
	float r = 1.4 + 1.6 * ph;
	vec3 m = vec3(cos(a * 9.0 + nr) * r + a * 2.2, 5.5 * (1.0 - a) + 0.03, sin(a * 9.0 + nr) * r + a * 1.0);
	VERTEX = m + q;
	ton = COLOR.rgb;
}

void fragment() {
	ALBEDO = ton;
	BACKLIGHT = ton * 0.6;
	ROUGHNESS = 0.8;
}
