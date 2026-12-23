shader_type spatial;
render_mode unshaded, blend_mul, depth_draw_never, shadows_disabled, cull_back, fog_disabled;
// Gemalter dunkler Saum neben und unter jedem Balken, ersetzt feine Schatten
varying vec2 q;
varying vec2 halb;

void vertex() {
	vec3 s = vec3(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz), 1.0);
	halb = 0.5 * s.xy;
	float rand = 0.10;
	vec2 g = (halb + vec2(0.03, rand)) / max(halb, vec2(0.01));
	VERTEX.xy *= g;
	float oben = normalize(MODEL_MATRIX[1].xyz).y;
	VERTEX.y -= 0.035 * oben / max(s.y, 0.01);
	q = VERTEX.xy * s.xy;
	q.y += 0.035 * oben;
}

void fragment() {
	float d = abs(q.y) - halb.y;
	float a = 1.0 - smoothstep(-0.02, 0.085, d);
	a *= 1.0 - smoothstep(halb.x - 0.02, halb.x + 0.03, abs(q.x));
	a *= 1.0 - smoothstep(30.0, 44.0, -VERTEX.z);
	ALBEDO = mix(vec3(1.0), vec3(0.60, 0.51, 0.55), a);
}
