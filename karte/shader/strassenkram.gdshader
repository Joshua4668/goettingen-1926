shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_back;
// Flache Bodenteile (Laub, Stroh, Deckel). INSTANCE_CUSTOM: x Feld im Blatt, y Ton, z Reichweite, w Zufall
uniform sampler2D bild : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float felder = 4.0;
uniform float erstes = 0.0;
uniform float glanz = 0.0;
varying flat vec4 eigen;

void vertex() {
	eigen = INSTANCE_CUSTOM;
	float f = eigen.x - erstes;
	UV = (vec2(mod(f, felder), floor(f / felder + 0.001)) + 0.02 + UV * 0.96) / felder;
	float weg = distance(MODEL_MATRIX[3].xyz, CAMERA_POSITION_WORLD);
	if (weg > eigen.z) {
		VERTEX = vec3(0.0);
	}
	// ein Hauch zur Kamera hin, damit nichts mit dem Boden flimmert
	vec4 v = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	v.xyz *= 1.0 - min(0.0022, 0.00012 * weg);
	POSITION = PROJECTION_MATRIX * v;
}

void fragment() {
	vec4 c = texture(bild, UV);
	float weg = length(VERTEX);
	c.rgb = mix(vec3(dot(c.rgb, vec3(0.3, 0.6, 0.1))), c.rgb, 0.82) * vec3(0.98, 0.92, 0.88);   // sonst leuchten Stroh und Laub im Schatten
	ALBEDO = c.rgb * eigen.y * mix(vec3(0.97, 1.0, 1.02), vec3(1.05, 1.0, 0.93), eigen.w);
	ALPHA = c.a * (eigen.x > 24.5 ? 0.72 : 1.0) * (1.0 - smoothstep(eigen.z * 0.65, eigen.z * 0.97, weg));
	ROUGHNESS = mix(0.85, 0.5, glanz);
	SPECULAR = mix(0.25, 0.5, glanz);
}
