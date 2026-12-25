shader_type spatial;
// Regentonnen, Pumpen, Tröge: ruhiges Wasser mit leisen Wellen, ab und zu fällt ein Tropfen und zieht Ringe. Ersetzt das Material "wasser"
uniform sampler2D wellen : filter_linear_mipmap, repeat_enable;
varying vec3 welt;
varying vec3 mitte;
varying float oben;

void vertex() {
	welt = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	mitte = MODEL_MATRIX[3].xyz;
	oben = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz).y;
}

void fragment() {
	vec2 p = welt.xz;
	vec2 h = (texture(wellen, p * 0.8 + vec2(0.012, 0.007) * TIME).rg + texture(wellen, p.yx * 1.1 - vec2(0.009, 0.014) * TIME).rg - 1.0) * 0.09;
	float zufall = fract(sin(dot(mitte.xz, vec2(12.99, 78.23))) * 43758.5);
	float zeit = TIME / (3.0 + 3.0 * zufall) + zufall * 7.0;
	vec2 ort = (vec2(fract(floor(zeit) * 0.618 + zufall), fract(floor(zeit) * 0.414 + zufall)) - 0.5) * 0.5;
	float t = fract(zeit) * (3.0 + 3.0 * zufall);
	vec2 d = fract(p + 0.5 - ort) - 0.5;
	float l = length(d) + 0.001;
	h += d / l * sin((l - t * 0.22) * 70.0) * smoothstep(0.05, 0.0, abs(l - t * 0.22 + 0.05) - 0.04) * exp(-t * 1.6) * 0.30;
	ALBEDO = COLOR.rgb * vec3(0.17, 0.22, 0.21);
	if (oben > 0.7) {
		NORMAL = normalize((VIEW_MATRIX * vec4(normalize(vec3(-h.x, 1.0, -h.y)), 0.0)).xyz);
	}
	ROUGHNESS = 0.07;
	SPECULAR = 0.6;
}
