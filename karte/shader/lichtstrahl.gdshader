shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, fog_disabled, shadows_disabled;
// Staubige Sonnenstrahlen vom Fenster in den Raum. UV.y 1 am Fenster, 0 am Ende
uniform sampler2D gross : source_color, filter_linear_mipmap, repeat_enable;
uniform float staerke = 0.10;
global uniform float abend;
varying vec3 ort;
void vertex() { ort = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	float rand = smoothstep(0.0, 0.25, UV.x) * smoothstep(1.0, 0.75, UV.x);
	float nebel = texture(gross, vec2(UV.x * 0.6 + TIME * 0.004, UV.y * 0.25 - TIME * 0.006)).g;
	float nah = smoothstep(0.4, 2.5, -VERTEX.z);
	ALBEDO = mix(vec3(1.0, 0.90, 0.68), vec3(1.0, 0.70, 0.40), smoothstep(0.0, 0.45, abend)) * COLOR.rgb;
	ALPHA = staerke * rand * UV.y * (0.4 + 1.2 * nebel) * nah * (1.0 - smoothstep(0.45, 0.8, abend));
}
