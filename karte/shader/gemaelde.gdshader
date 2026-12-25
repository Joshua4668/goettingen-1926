shader_type spatial;
// Gemälde und Zifferblatt aus gemaelde.png. Welches Bild hängt, entscheidet der Standort
uniform sampler2D tafel : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform int art = 0;   // 0 quer, 1 hoch, 2 Zifferblatt
void vertex() {
	float z = fract(sin(dot(floor(MODEL_MATRIX[3].xyz * 4.0), vec3(12.99, 78.23, 37.72))) * 437.58);
	vec4 f = vec4(0.2755, 0.544, 0.201, 0.402);
	if (art == 0) {
		int i = int(z * 4.999);
		f = i == 0 ? vec4(0.0, 0.08, 0.25, 0.339) : i == 1 ? vec4(0.0, 0.58, 0.25, 0.346) : i == 2 ? vec4(0.5, 0.02, 0.25, 0.345) : i == 3 ? vec4(0.5, 0.60, 0.25, 0.345) : vec4(0.75, 0.62, 0.25, 0.345);
		f = f + vec4(0.002, 0.004, -0.004, -0.008);
	} else if (art == 1) {
		f = z < 0.4 ? vec4(0.2815, 0.004, 0.186, 0.492) : z < 0.8 ? vec4(0.786, 0.004, 0.178, 0.492) : vec4(0.535, 0.004, 0.18, 0.492);
	}
	UV = f.xy + UV * f.zw;
}
void fragment() {
	ALBEDO = texture(tafel, UV).rgb;
	ROUGHNESS = 0.7;
	SPECULAR = 0.25;
}
