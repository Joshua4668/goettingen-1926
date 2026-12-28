shader_type spatial;
render_mode cull_disabled;
// Markise über einem Schaufenster, gebaut von werkstatt/gen/hausrat.py mit Breite 1. Beim Aufstellen wird sie auf die Breite des Ladens gestreckt.
// Streifen und Bögen am Saum richten sich hier nach der echten Breite, Arme und Halter behalten ihre Dicke. Die Farbe des Ladens kommt mit COLOR.
uniform sampler2DArray bilder : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray reliefs : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
varying float quer;
varying float breite;

void vertex() {
	breite = length(MODEL_MATRIX[0].xyz);
	if (UV2.x > 0.5) {
		float ende = 0.5 * sign(VERTEX.x);
		VERTEX.x = ende + (VERTEX.x - ende) / breite;
	}
	quer = VERTEX.x + 0.5;
}

void fragment() {
	if (UV2.x > 0.5) {
		ALBEDO = texture(bilder, vec3(UV, 32.0)).rgb * 0.9;
		NORMAL_MAP = texture(reliefs, vec3(UV, 32.0)).rgb;
		ROUGHNESS = 0.5;
		METALLIC = 0.25;
	} else {
		float streifen = 2.0 * floor(breite / 0.76) + 1.0;
		float s = quer * streifen;
		float saum = 1.0 - UV2.y;
		if (saum > 0.66 + 0.34 * sin(3.14159 * fract(s))) {
			discard;
		}
		vec2 uv = vec2(quer * breite / 0.8, UV.y);
		vec3 tuch = texture(bilder, vec3(uv, 0.0)).rgb * 1.45;
		float hell = step(0.5, fract(floor(s) * 0.5));
		float naht = smoothstep(0.0, 0.03, abs(fract(s + 0.5) - 0.5)) * 0.25 + 0.75;
		ALBEDO = tuch * mix(COLOR.rgb * 1.6, vec3(0.80, 0.68, 0.48), hell) * naht * (FRONT_FACING ? 1.0 : 0.62);
		NORMAL_MAP = texture(reliefs, vec3(uv, 0.0)).rgb;
		ROUGHNESS = 0.9;
	}
	NORMAL_MAP_DEPTH = 0.7;
	SPECULAR = 0.25;
}
