shader_type spatial;
render_mode unshaded, blend_mul, depth_draw_never, shadows_disabled, cull_disabled, fog_disabled;
// Weiche dunkle Zone am Fuß der Hauswände
void vertex() {
	POSITION = PROJECTION_MATRIX * vec4((MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz * 0.996, 1.0);
}

void fragment() {
	float a = COLOR.r * COLOR.r;
	a *= 1.0 - smoothstep(60.0, 90.0, -VERTEX.z);
	ALBEDO = mix(vec3(1.0), vec3(0.58, 0.52, 0.60), a);
}
