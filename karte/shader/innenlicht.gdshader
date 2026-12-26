shader_type spatial;
render_mode unshaded, fog_disabled, shadows_disabled;
// Große Innenräume: Das Licht ist fertig ausgerechnet (karte/werkstatt/gross), je Raumgruppe ein Lichtbild für den Tag und eins für die Lampen.
// Die Helligkeit ist grau gespeichert, Wurzel(Licht / 8), der Farbton extra in halber Größe. Godot legt die Helligkeit beim Einlesen
// in den Alphakanal, nur der ist fein genug abgestuft. Zusammen in einem Bild gäbe es auf glatten Decken Farbflecken.
// UV in Metern, UV2 im Lichtbild.
uniform sampler2D farbe : source_color, filter_linear_mipmap_anisotropic, repeat_enable, hint_default_white;
uniform sampler2D tag : filter_linear_mipmap, repeat_disable, hint_default_black;
uniform sampler2D tag_ton : filter_linear_mipmap, repeat_disable, hint_default_white;
uniform sampler2D lampen : filter_linear_mipmap, repeat_disable, hint_default_black;
uniform sampler2D lampen_ton : filter_linear_mipmap, repeat_disable, hint_default_white;
uniform sampler2D gross : source_color, filter_linear_mipmap, repeat_enable;
uniform float meter = 1.0;
uniform float kraft = 1.0;
uniform float glanz = 0.1;
uniform float metall = 0.0;
uniform float unruhe = 0.10;   // große, weiche Farbflecken wie mit dem Pinsel gemischt
global uniform float abend;
varying vec3 ort;

void vertex() { ort = VERTEX; }

vec3 licht(vec2 u) {
	float a = texture(tag, u).a;
	float b = texture(lampen, u).a;
	// Abendsonne wärmer und schwächer, nachts bleibt ein Hauch Mondblau
	float t = abend < 0.5 ? mix(1.0, 0.62, abend / 0.45) : mix(0.62, 0.0, clamp((abend - 0.45) / 0.5, 0.0, 1.0));
	vec3 ton = mix(vec3(1.0), vec3(1.16, 0.86, 0.62), smoothstep(0.0, 0.45, abend));
	return a * a * 8.0 * texture(tag_ton, u).rgb * (t * ton + vec3(0.012, 0.018, 0.035) * abend) + b * b * 8.0 * texture(lampen_ton, u).rgb * smoothstep(0.1, 1.0, abend) * 0.72;
}

void fragment() {
	vec2 u = meter > 0.0 ? UV / meter : UV;
	vec3 f = texture(farbe, u).rgb * COLOR.rgb * kraft;
	float fleck = texture(gross, ort.xz * 0.11 + ort.y * vec2(0.13, 0.07)).g + texture(gross, ort.xz * 0.43 + ort.y * vec2(0.31, 0.37)).g;
	f *= 1.0 + unruhe * (fleck - 1.0);
	vec3 l = licht(UV2);
	float s = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 4.0);
	float hell = dot(f, vec3(0.33));
	vec3 g = l * glanz * (0.10 + 0.9 * s) * mix(vec3(0.55), f * 2.2, metall) * (0.6 + 0.8 * hell);
	vec3 c = f * l + g;
	// Sonnenflecken und Fensterlaibungen weich deckeln, sonst glühen sie von der Straße aus gesehen weiß
	float m = max(c.r, max(c.g, c.b));
	ALBEDO = m > 0.85 ? c * (0.85 + 0.35 * (1.0 - exp(0.85 - m))) / m : c;
}
