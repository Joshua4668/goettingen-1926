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
	float y = fract(UV.y * 2.0) * 0.5;
	// vergoldet sind nur Tau, Fächer und Zahnleiste, der Holzgrund behält die Balkenfarbe
	float zone = smoothstep(0.024, 0.030, y) * smoothstep(0.088, 0.080, y) + smoothstep(0.165, 0.175, y) * smoothstep(0.348, 0.343, y) + smoothstep(0.420, 0.425, y) * smoothstep(0.468, 0.463, y);
	float hell = smoothstep(0.50, 0.85, t.g);
	vec3 gold = mix(vec3(0.52, 0.30, 0.10), vec3(0.86, 0.60, 0.26), hell);
	ALBEDO = mix(COLOR.rgb * (0.35 + 1.0 * t), gold * (0.35 + 0.75 * t.g), zone * hell * 0.85);
	ROUGHNESS = 0.8;
}
