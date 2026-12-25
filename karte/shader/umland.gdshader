shader_type spatial;
render_mode diffuse_burley;
// Einfache Häuser und Landschaft in der Ferne, ein Material für alles.
// UV: Wand = Fensterachse und Geschoss (ab 100 mit Fachwerk), Dach x = -10, Boden x = -100, Laub x = -200
uniform sampler2D gras : source_color, filter_linear_mipmap, repeat_enable;
global uniform float abend;
uniform sampler2D wellen : filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 welt;

void vertex() {
	welt = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float wuerfel(vec2 p) {
	return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453);
}

void fragment() {
	vec3 c = COLOR.rgb;
	ROUGHNESS = 0.92;
	SPECULAR = 0.2;
	if (UV.x < -150.0) {
		c *= 0.80 + 0.45 * texture(gras, welt.xz / 7.0 + welt.y / 9.0).g;
	} else if (UV.x < -50.0) {
		float g = texture(gras, welt.xz / 37.0).g;
		float f = texture(gras, welt.xz / 9.0).g;
		c *= (0.72 + 0.62 * g) * mix(1.0, 0.75 + 0.55 * f, exp(VERTEX.z / 260.0));
		float nass = smoothstep(0.0, 0.022, COLOR.b - COLOR.r);
		if (nass > 0.0) {
			vec2 wh = texture(wellen, welt.xz / 9.0 + vec2(0.014, 0.010) * TIME).rg + texture(wellen, welt.zx / 14.0 - vec2(0.009, 0.013) * TIME).rg - 1.0;
			NORMAL = normalize(mix(NORMAL, (VIEW_MATRIX * vec4(normalize(vec3(-wh.x * 0.10, 1.0, -wh.y * 0.10)), 0.0)).xyz, nass));
			c = mix(c, vec3(0.018, 0.052, 0.050), nass);
			ROUGHNESS = mix(0.92, 0.10, nass);
			SPECULAR = mix(0.2, 0.6, nass);
		}
	} else if (UV.x > -5.0) {
		float fach = step(50.0, UV.y);
		vec2 w = vec2(UV.x, UV.y - 100.0 * fach);
		// Fenster verschwimmen in der Ferne zu ihrem Mittelwert, sonst flimmern sie
		vec2 breit = max(fwidth(w), vec2(0.0001));
		vec2 q = fract(w);
		vec2 lo = smoothstep(vec2(0.27, 0.30) - breit, vec2(0.27, 0.30) + breit, q);
		vec2 hi = smoothstep(vec2(0.73, 0.80) - breit, vec2(0.73, 0.80) + breit, q);
		float offen = step(0.02, UV.x) * step(0.0, w.y);
		float nah = 1.0 - smoothstep(0.30, 0.80, max(breit.x, breit.y));
		float fenster = mix(0.20, (lo.x - hi.x) * (lo.y - hi.y), nah) * offen;
		vec2 a = min(q, 1.0 - q);
		float balken = 1.0 - smoothstep(0.045 - breit.x, 0.045 + breit.x, a.x) * smoothstep(0.05 - breit.y, 0.05 + breit.y, a.y);
		balken = mix(0.22, balken, nah) * fach * step(0.9, w.y);
		c = mix(c, vec3(0.085, 0.055, 0.040), balken * 0.85);
		float sockel = 1.0 - smoothstep(0.0, 0.35, w.y);
		c *= 1.0 - 0.28 * sockel;
		c = mix(c, vec3(0.055, 0.075, 0.095), fenster * 0.85);
		float licht = step(0.52, wuerfel(floor(w) + floor(welt.xz / 11.0) * 0.37));
		EMISSION = vec3(1.0, 0.62, 0.26) * fenster * mix(0.45, licht, nah) * smoothstep(0.25, 1.0, abend) * 1.25;
	}
	ALBEDO = c;
}
