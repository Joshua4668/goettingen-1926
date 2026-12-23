shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap;
// Schwärme: jeder Vogel kreist um den Ursprung. COLOR: r Phase, g Radius/30, b Höhe/12
void vertex() {
	float p = COLOR.r * 6.28318;
	float r = COLOR.g * 30.0;
	float w = TIME * (0.30 + 0.10 * COLOR.b) + p * 0.35;
	float weit = r * (1.0 + 0.18 * sin(TIME * 0.21 + p));
	vec3 mitte = vec3(cos(w) * weit, COLOR.b * 12.0 + sin(TIME * 0.5 + p) * 1.6, sin(w) * weit);
	vec3 vorn = vec3(-sin(w), 0.0, cos(w));
	vec3 aussen = vec3(cos(w), 0.35, sin(w));
	float schlag = sin(TIME * 13.0 + p * 5.0) * step(0.1, sin(TIME * 0.8 + p));
	vec3 v = VERTEX;
	v.y += abs(v.x) * (0.25 + 0.75 * schlag);
	VERTEX = mitte + aussen * v.x + vorn * v.z + vec3(0.0, v.y, 0.0);
	NORMAL = vec3(0.0, 1.0, 0.0);
}
void fragment() {
	ALBEDO = vec3(0.30, 0.31, 0.38);
	ROUGHNESS = 0.9;
}
