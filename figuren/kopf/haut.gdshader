shader_type spatial;
// Haut mit Falten: falten.png R = Lachen, G = Zorn, B = Stirn, A = Lid (0,5 = keine Falte)
uniform sampler2D haut : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D falten : hint_default_white, filter_linear_mipmap, repeat_disable;
uniform vec4 stark = vec4(0.0);
// 0 = Mund zu, 1 = offen. COLOR.r ist 0, wo die Lippen aufeinanderliegen
uniform float mund_offen = 0.0;
uniform float rau : hint_range(0.0, 1.0) = 0.52;

void fragment() {
	vec3 f = texture(haut, UV).rgb;
	// Das Faltenbild deckt den Gesichtsausschnitt unten links in haut.png ab
	vec2 g = vec2(UV.x * 2048.0 / 1096.0, 1.0 - (1.0 - UV.y) * 2048.0 / 1100.0);
	if (g.x < 1.0 && g.y > 0.0) {
		vec4 k = mix(vec4(1.0), texture(falten, g) * 2.0, clamp(stark, 0.0, 1.0));
		float m = k.r * k.g * k.b * k.a;
		f *= pow(vec3(max(m, 0.0)), vec3(0.8, 1.05, 1.2));
	}
	// Etwas wärmer, sonst wirkt die Haut im blauen Schattenlicht der Stadt violett
	float licht = mix(mix(0.08, 0.75, mund_offen), 1.0, COLOR.r);
	ALBEDO = licht * f * vec3(1.07, 1.05, 0.90);
	ROUGHNESS = rau;
	// Kopfhaut unter den Haaren glänzt nicht
	SPECULAR = licht * 0.3 * smoothstep(0.08, 0.3, f.r);
}
