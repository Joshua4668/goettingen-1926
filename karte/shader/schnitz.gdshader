shader_type spatial;
// Schnitzband: Muster läuft in echter Größe über die Länge des Balkens
uniform sampler2D farbe : source_color, filter_linear_mipmap_anisotropic, repeat_enable;

void vertex() {
	float lang = length(MODEL_MATRIX[0].xyz);
	float hoch = length(MODEL_MATRIX[1].xyz);
	float z = fract(sin(dot(MODEL_MATRIX[3].xyz, vec3(12.99, 78.23, 37.72))) * 437.58);
	UV.x = VERTEX.x * lang / (hoch * 2.0) + floor(z * 4.0) * 0.25;
	// Normale für gestreckte MultiMesh-Instanzen richten, wie in balken.gdshader
	mat3 m = mat3(MODEL_MATRIX);
	NORMAL = normalize(inverse(transpose(m) * m) * NORMAL);
}

void fragment() {
	vec3 t = texture(farbe, UV).rgb;
	// Relief hell, Grund in der Balkenfarbe
	float relief = smoothstep(0.62, 0.86, t.g);
	ALBEDO = t * mix(COLOR.rgb, vec3(0.72, 0.52, 0.24), relief);
	ROUGHNESS = 0.8;
}
