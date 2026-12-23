shader_type spatial;
// Putz, Mauerwerk, Dachziegel: großer Farbverlauf in Weltkoordinaten gegen Kachelwiederholung,
// dazu an senkrechten Wänden Sockel, Regenstreifen und je Haus eine eigene Putzvariante
uniform sampler2D farbe : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normale : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D gross : source_color, filter_linear_mipmap, repeat_enable;
uniform float ruhe = 0.0;
uniform float tiefe = 0.8;
uniform float rauheit = 0.9;
// Meter je Texturwiederholung, wie TILE in der Werkstatt: -UV.y * kachel ist die Höhe über dem Boden
uniform float kachel = 3.2;
uniform float sockel = 0.0;
uniform float wetter = 0.0;
varying vec3 welt;
varying vec3 wn;
varying float hoehe;

// Weiches Rauschen für Flecken und Streifen, gröber als die Grastextur
float zufall(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.55);
}

float rausch(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(zufall(i), zufall(i + vec2(1.0, 0.0)), f.x),
		mix(zufall(i + vec2(0.0, 1.0)), zufall(i + vec2(1.0, 1.0)), f.x), f.y);
}

float wolke(vec2 p) {
	return 0.55 * rausch(p) + 0.30 * rausch(p * 2.13 + 7.1) + 0.15 * rausch(p * 4.37 + 3.3);
}

void vertex() {
	welt = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wn = normalize(MODEL_NORMAL_MATRIX * NORMAL);
	hoehe = -UV.y * kachel;
}

void fragment() {
	// Haus erkennen: jedes Haus hat seine Putzfarbe, die Abdunklung nach unten ändert nur die Helligkeit
	vec3 schluessel = COLOR.rgb / max(COLOR.r + COLOR.g + COLOR.b, 0.001);
	vec3 haus = sin(schluessel * vec3(91.7, 57.3, 133.1) + schluessel.yzx * vec3(41.3, 77.9, 23.1));
	float senk = smoothstep(0.55, 0.85, 1.0 - abs(wn.y));

	vec2 uv = UV + vec2(haus.x * 0.31, haus.y * 0.43);
	vec3 a = texture(farbe, uv).rgb;
	float fern = smoothstep(14.0, 60.0, -VERTEX.z);
	vec2 g = vec2(welt.x + welt.z * 0.7, welt.y * 1.3 + welt.z * 0.35);
	float w1 = texture(gross, g / 23.0).g;
	float w2 = texture(gross, g.yx / 9.0 + 0.37).g;
	// Detailinseln: nur ein Teil der Fläche ist voll gezeichnet
	float insel = smoothstep(0.42, 0.62, w2);
	// Putzvariante je Haus: mal glatt gestrichen, mal rau mit sichtbarer Struktur
	float r = clamp(ruhe + sockel * (0.22 + 0.22 * haus.z), 0.0, 0.85);
	vec3 weich = textureLod(farbe, uv, 6.0).rgb;
	a = mix(a, weich, clamp(r * (1.0 - 0.65 * insel) + 0.45 * fern * step(0.01, r), 0.0, 0.85));
	float t = (w1 - 0.45) * 2.0;
	a *= 1.0 + 0.10 * (w2 - 0.45) * 2.0;
	a *= mix(vec3(0.96, 0.97, 1.05), vec3(1.05, 1.0, 0.93), clamp(t * 0.5 + 0.5, 0.0, 1.0));

	// Waagerechte Richtung entlang der Wand
	float u = dot(welt.xz, normalize(vec2(-wn.z, wn.x) + vec2(0.0001)));
	// Altersflecken: große, weiche Stellen, je Haus verschieden stark
	float fleck = smoothstep(0.48, 0.72, wolke(vec2(u, welt.y) * 0.32 + haus.xy * 9.0));
	a *= mix(vec3(1.0), vec3(0.90, 0.88, 0.82), fleck * wetter * senk * (0.55 + 0.45 * haus.y));
	// Regenstreifen: schmal und lang gezogen, ausfransend nach unten
	float streif = smoothstep(0.58, 0.82, rausch(vec2(u * 1.7, welt.y * 0.07) + haus.zx * 13.0));
	streif *= smoothstep(0.30, 0.70, wolke(vec2(u * 0.9, welt.y * 0.35) + haus.yz * 5.0));
	a *= 1.0 - 0.20 * wetter * senk * streif * (1.0 - 0.6 * fern);

	// Sockel: unten dunkler und grauer, Höhe und Art je Haus, Oberkante leicht unruhig
	float rand_ = rausch(vec2(u * 2.5, 0.31) + haus.xz * 7.0) - 0.5;
	float sh = 0.70 + 0.22 * haus.x + rand_ * 0.08;
	float unten = (1.0 - smoothstep(sh - 0.03, sh + 0.03, hoehe)) * step(-1.5, hoehe) * senk * sockel;
	float gestrichen = smoothstep(-0.2, 0.2, haus.y);
	vec3 grau = vec3(dot(a, vec3(0.30, 0.55, 0.15)));
	vec3 sockelfarbe = mix(mix(a, grau, 0.55) * 0.80, grau * vec3(0.62, 0.60, 0.58), gestrichen);
	a = mix(a, sockelfarbe, unten);
	// Spritzwasser direkt über dem Pflaster
	float spritz = 1.0 - smoothstep(0.0, 0.25 + 0.40 * wolke(vec2(u * 1.3, 0.7)), hoehe);
	a *= 1.0 - 0.22 * spritz * step(-1.5, hoehe) * senk * max(sockel, wetter * 0.5);

	ALBEDO = a * COLOR.rgb;
	NORMAL_MAP = texture(normale, uv).rgb;
	NORMAL_MAP_DEPTH = tiefe * (1.0 - 0.5 * r) * (1.0 - fern * 0.6);
	ROUGHNESS = min(rauheit + 0.05 * unten, 1.0);
	SPECULAR = 0.3;
}
