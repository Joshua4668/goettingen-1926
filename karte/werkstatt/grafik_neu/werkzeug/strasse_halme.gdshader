shader_type spatial;
render_mode cull_disabled;
// Kleine Grasbüschel in Pflasterfugen. UV.y: 0 unten, 1 Spitze
uniform vec3 unten : source_color = vec3(0.20, 0.27, 0.09);
uniform vec3 oben : source_color = vec3(0.50, 0.58, 0.22);
varying flat vec4 eigen;

void vertex() {
	eigen = INSTANCE_CUSTOM;
	vec3 o = MODEL_MATRIX[3].xyz;
	float weg = distance(o, CAMERA_POSITION_WORLD);
	VERTEX *= 1.0 - smoothstep(eigen.z * 0.6, eigen.z, weg);
	VERTEX.x += UV.y * UV.y * 0.12 * sin(TIME * 1.6 + o.x * 0.7 + o.z * 0.5 + eigen.w * 3.0);
	NORMAL = vec3(0.0, 1.0, 0.0);
}

void fragment() {
	vec3 trocken = vec3(1.25, 1.02, 0.70);
	ALBEDO = mix(unten, oben, UV.y) * mix(vec3(1.0), trocken, smoothstep(0.6, 1.0, eigen.w)) * eigen.y;
	NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	ROUGHNESS = 0.9;
	SPECULAR = 0.2;
}
