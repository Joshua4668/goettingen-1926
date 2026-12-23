shader_type spatial;
// Hängende Zeichen schwingen um ihre Aufhängung im Ursprung
uniform sampler2D farbe : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float ausschlag = 0.075;
uniform float metall = 0.0;

void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz;
	float p = o.x * 0.7 + o.z * 1.3;
	float boe = 0.35 + 0.65 * max(0.0, sin(TIME * 0.8 + p * 0.1));
	float w = ausschlag * boe * sin(TIME * 4.2 + p);
	mat2 d = mat2(vec2(cos(w), sin(w)), vec2(-sin(w), cos(w)));
	VERTEX.xy = d * VERTEX.xy;
	NORMAL.xy = d * NORMAL.xy;
}

void fragment() {
	ALBEDO = texture(farbe, UV).rgb * COLOR.rgb;
	ROUGHNESS = mix(0.8, 0.42, metall);
	METALLIC = 0.45 * metall;
}
