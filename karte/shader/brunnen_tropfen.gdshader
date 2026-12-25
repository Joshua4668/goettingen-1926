shader_type spatial;
render_mode blend_mix, shadows_disabled, depth_draw_never;
// Spritzer: runder Tropfen, immer zur Kamera gedreht, in Flugrichtung etwas gestreckt
void vertex() {
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1], INV_VIEW_MATRIX[2], MODEL_MATRIX[3]);
	VERTEX *= vec3(length(MODEL_MATRIX[0].xyz));
}

void fragment() {
	float d = length(UV - 0.5) * 2.0;
	ALBEDO = vec3(0.88, 0.94, 0.96);
	ROUGHNESS = 0.2;
	ALPHA = smoothstep(1.0, 0.35, d) * 0.75 * COLOR.a;
}
