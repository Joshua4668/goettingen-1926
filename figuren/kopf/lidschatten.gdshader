shader_type spatial;
render_mode unshaded, shadows_disabled, depth_draw_never;
// Weicher Schatten des Oberlids auf dem Augapfel, Stärke steckt in der Farbe des Modells

void fragment() {
	ALBEDO = vec3(0.035, 0.018, 0.015);
	ALPHA = COLOR.r;
}
