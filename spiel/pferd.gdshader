shader_type spatial;
// Pferd vor der Kutsche. Es atmet, schlägt mit dem Schweif und nickt ab und zu. Punktfarben aus werkstatt/pferd.py: Rot = Schweif, Grün = Kopf, Blau = Bauch
uniform sampler2D bild : source_color, filter_linear_mipmap_anisotropic;

void vertex() {
	float zeit = TIME + NODE_POSITION_WORLD.x * 1.7 + NODE_POSITION_WORLD.z * 0.9;   // nicht alle Pferde im Takt
	VERTEX.x *= 1.0 + 0.022 * COLOR.b * sin(zeit * 1.9);
	float schlag = sin(zeit * 1.3) * 0.05 + sin(zeit * 5.2) * 0.16 * smoothstep(0.55, 0.95, sin(zeit * 0.61));
	VERTEX.x += schlag * COLOR.r;
	float nicken = sin(zeit * 0.8) * 0.018 + sin(zeit * 4.4) * 0.05 * smoothstep(0.75, 1.0, sin(zeit * 0.37 + 2.0));
	VERTEX.y += nicken * COLOR.g;
	VERTEX.x += sin(zeit * 0.43) * 0.05 * COLOR.g;
}

void fragment() {
	vec3 b = texture(bild, UV).rgb;
	ALBEDO = b;
	ROUGHNESS = 0.72;
	SPECULAR = 0.25;
	RIM = 0.25;
	RIM_TINT = 0.8;
}
