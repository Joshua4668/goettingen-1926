shader_type spatial;
render_mode unshaded, fog_disabled, shadows_disabled, cull_disabled;
// Fensterscheiben von innen (tags hell, nachts dunkelblau) und Lampen. UV wie im Stoff angegeben.
uniform sampler2D farbe : source_color, filter_linear_mipmap_anisotropic, repeat_enable, hint_default_white;
uniform float meter = 1.0;
uniform float hell = 1.6;
uniform bool ist_lampe = false;
global uniform float abend;

void fragment() {
	vec2 u = meter > 0.0 ? UV / meter : UV;
	vec3 f = texture(farbe, vec2(u.x, 1.0 - u.y)).rgb * COLOR.rgb;
	if (ist_lampe) {
		ALBEDO = mix(f * vec3(0.55, 0.52, 0.46), f * vec3(1.0, 0.76, 0.46) * 2.6, smoothstep(0.1, 0.6, abend));
	} else {
		vec3 ton = mix(vec3(1.0), vec3(1.15, 0.80, 0.50), smoothstep(0.0, 0.45, abend));
		// Von der Straße aus gesehen ist die Scheibe ein dunkles Fenster, keine Lampe
		float h2 = FRONT_FACING ? hell : 0.34;
		ALBEDO = f * h2 * mix(ton, vec3(0.010, 0.017, 0.040), clamp((abend - 0.45) / 0.55, 0.0, 1.0));
	}
}
