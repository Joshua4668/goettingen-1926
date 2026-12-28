shader_type spatial;
// Gemalte Fensterscheibe: Gardinen, Blick ins Dunkle, Himmelsspiegelung, abends Licht
uniform bool gardinen = true;
uniform float art = 0.0;                 // 0 Wohnhaus, 1 Schaufenster, 2 Bleiglas
uniform bool wohnung = true;             // Lampen, Blumen und Schatten hinter dem Glas
uniform sampler2D gross : source_color, filter_linear_mipmap, repeat_enable;
global uniform float abend;
varying flat float z1;
varying flat float z2;
varying flat vec2 masse;
varying flat float nummer;               // Scheibe im Bauteil, siehe scheibe() in gen/geo.py
#include "res://karte/shader/scheiben.gdshaderinc"

void vertex() {
	hausnr = floor(COLOR.a * 255.0 + 0.5);
	vec3 o = MODEL_MATRIX[3].xyz;
	nummer = floor(UV.x * 0.5 + 0.0001);
	z1 = fract(sin(dot(o, vec3(12.99, 78.23, 37.72))) * 437.58 + nummer * 0.618);
	z2 = fract(sin(dot(o, vec3(39.35, 11.14, 83.16))) * 243.13 + nummer * 0.377);
	masse = vec2(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz));
	art_ware = COLOR.a;
	// Blickrichtung in Fensterbreiten je Meter Tiefe
	vec3 zum = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz - CAMERA_POSITION_WORLD;
	auge = vec3(dot(zum, MODEL_MATRIX[0].xyz) / (masse.x * masse.x), dot(zum, MODEL_MATRIX[1].xyz) / (masse.y * masse.y), abs(dot(zum, normalize(MODEL_MATRIX[2].xyz))));
}

void fragment() {
	vec2 v = vec2(UV.x - 2.0 * nummer, UV.y);
	vec2 u = vec2(v.x, 1.0 - v.y);         // u.y = 0 unten
	vec2 dx = dFdx(UV);
	vec2 dy = dFdy(UV);
	vec2 echt = meter(dFdx(VERTEX), dFdy(VERTEX), dx, dy, masse);
	vec2 blick = clamp(auge.xy / max(auge.z, 0.15), vec2(-1.2), vec2(1.2));
	vec4 vorn = vec4(0.0);
	float pinsel = texture(gross, u * vec2(0.23, 0.11) + z1).g;
	vec3 c;
	vec3 licht = vec3(1.0, 0.60, 0.22);
	float an;
	if (art < 0.5) {
#include "res://karte/shader/stube.gdshaderinc"
	} else if (art < 1.5) {
		// Laden: warmes Inneres, zwei Reihen gemalte Ware

#include "res://karte/shader/auslage.gdshaderinc"
	} else {
		// Bleiglas
		vec2 f = (u - vec2(0.5, 0.0)) * echt / clamp(echt.x / 3.0, 0.2, 0.52);
		vec2 q = abs(fract(vec2(f.x + f.y, f.x - f.y) * 0.5) - 0.5);
		vec2 id = floor(vec2(f.x + f.y, f.x - f.y) * 0.5);
		float a1 = h1(id.x * 3.1 + id.y * 7.7 + z1 * 11.0);
		c = a1 < 0.22 ? vec3(0.16, 0.24, 0.42) : a1 < 0.38 ? vec3(0.42, 0.14, 0.12) : a1 < 0.50 ? vec3(0.50, 0.38, 0.14) : vec3(0.22, 0.29, 0.31);
		c *= 0.55 + 0.35 * u.y;
		c = mix(c, vec3(0.07, 0.07, 0.09), step(0.455, max(q.x, q.y)));
		an = 1.0;
		c = mix(c, c * vec3(1.05, 0.72, 0.46), abend);
	}
	// Himmel spiegelt sich als schräger Pinselstrich
	float s = u.x * echt.x * 0.9 + u.y * echt.y * 0.7 + z1 * 3.0;
	float strich = smoothstep(0.12, 0.02, abs(fract(s * 0.62) - 0.42) - 0.09 * pinsel);
	c = mix(c, vec3(0.52, 0.64, 0.74), strich * (art < 1.5 ? 0.26 : 0.10) * (1.0 - 0.75 * abend) * smoothstep(0.05, 0.75, u.y));
	ALBEDO = c * (1.0 - 0.8 * an * abend);
	EMISSION = c * an * abend * 1.6 + c * (art > 0.5 && art < 1.5 ? 0.28 : 0.05);
	ROUGHNESS = 0.16;
	SPECULAR = 0.55;
}
