shader_type spatial;
render_mode cull_disabled, depth_draw_never, shadows_disabled, diffuse_lambert_wrap, specular_disabled;
// Rauch und Dampf: Karten steigen auf, wachsen und vergehen; Nummer steckt in UV.x
uniform float hoch = 7.0;
uniform float gross = 1.7;
uniform float klein = 0.35;
uniform float tempo = 0.10;
uniform float dicht = 0.55;
uniform float anzahl = 9.0;
varying float alter;
varying float nr;

void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz;
	float ph = fract(sin(dot(o.xz, vec2(12.99, 78.23))) * 437.58);
	nr = floor(UV.x + 0.0001);
	alter = fract(TIME * tempo + nr / anzahl + ph);
	float s = mix(klein, gross, sqrt(alter));
	vec2 e = (vec2(fract(UV.x + 0.0001), UV.y) - 0.5) * 2.0;
	float dreh = nr * 2.1 + alter * 1.2;
	e = mat2(vec2(cos(dreh), sin(dreh)), vec2(-sin(dreh), cos(dreh))) * e;
	vec3 m = vec3(alter * alter * hoch * 0.55 + sin(alter * 5.0 + nr) * 0.18, alter * hoch, alter * alter * hoch * 0.25);
	vec3 w = o + m;
	VERTEX = (VIEW_MATRIX * vec4(w, 1.0)).xyz + vec3(e * s, 0.0);
	VERTEX = (inverse(MODELVIEW_MATRIX) * vec4(VERTEX, 1.0)).xyz;
	NORMAL = normalize((inverse(MODEL_MATRIX) * vec4(0.2, 1.0, 0.3, 0.0)).xyz);
}

void fragment() {
	vec2 e = (vec2(fract(UV.x + 0.0001), UV.y) - 0.5) * 2.0;
	float r = length(e);
	// gemalter Rand statt Weichzeichner
	float zacke = sin(atan(e.y, e.x) * 5.0 + nr * 3.0) * 0.07 + sin(atan(e.y, e.x) * 9.0 + nr) * 0.04;
	float f = smoothstep(0.98, 0.62, r + zacke);
	ALBEDO = mix(COLOR.rgb * 0.70, COLOR.rgb, clamp(0.5 + e.y * 0.4 - e.x * 0.3, 0.0, 1.0));
	ALPHA = f * dicht * smoothstep(0.0, 0.10, alter) * (1.0 - smoothstep(0.45, 1.0, alter));
}
