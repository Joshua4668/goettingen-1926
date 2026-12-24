shader_type spatial;
render_mode cull_disabled;
// Haarsträhnen: Farbe steckt im Modell, die Normalen zeigen vom Kopf weg
uniform float glanz : hint_range(0.0, 1.0) = 0.12;

void fragment() {
	ALBEDO = COLOR.rgb * vec3(1.06, 0.98, 0.88);
	NORMAL = FRONT_FACING ? NORMAL : -NORMAL;
	ROUGHNESS = 0.75;
	SPECULAR = glanz;
}
