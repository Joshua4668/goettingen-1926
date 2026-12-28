shader_type spatial;
render_mode cull_disabled, shadows_disabled;
// Scheibe eines begehbaren Hauses: aus der Ferne gemalt wie in fenster.gdshader (Art 0), von nahem klar
uniform sampler2D gross : source_color, filter_linear_mipmap, repeat_enable;
uniform float klar_ab = 12.0;
uniform float gemalt_ab = 18.0;   // wie KLAR in innen.gd
uniform bool schau = false;   // Schaufenster, gemalt wie Art 1 in fenster.gdshader
const bool gardinen = true;
const bool wohnung = true;
global uniform float abend;
varying flat float z1;
varying flat float z2;
varying flat vec2 masse;
varying float weit;
#include "res://karte/shader/scheiben.gdshaderinc"

void vertex() {
	hausnr = floor(COLOR.a * 255.0 + 0.5);
	vec3 o = MODEL_MATRIX[3].xyz;
	z1 = fract(sin(dot(o, vec3(12.99, 78.23, 37.72))) * 437.58);
	z2 = fract(sin(dot(o, vec3(39.35, 11.14, 83.16))) * 243.13);
	masse = vec2(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz));
	art_ware = COLOR.a;
	// Blickrichtung in Fensterbreiten je Meter Tiefe
	vec3 zum = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz - CAMERA_POSITION_WORLD;
	auge = vec3(dot(zum, MODEL_MATRIX[0].xyz) / (masse.x * masse.x), dot(zum, MODEL_MATRIX[1].xyz) / (masse.y * masse.y), abs(dot(zum, normalize(MODEL_MATRIX[2].xyz))));
	weit = distance(o, CAMERA_POSITION_WORLD);
}

void fragment() {
	vec2 v = UV;
	vec2 u = vec2(UV.x, 1.0 - UV.y);
	vec2 dx = dFdx(UV);
	vec2 dy = dFdy(UV);
	vec2 echt = masse;
	vec2 blick = clamp(auge.xy / max(auge.z, 0.15), vec2(-1.2), vec2(1.2));
	vec4 vorn = vec4(0.0);
	float pinsel = texture(gross, u * vec2(0.23, 0.11) + z1).g;
	vec3 licht = vec3(1.0, 0.60, 0.22);
	vec3 c = vec3(0.0);
	float an = 1.0;
	if (schau) {

#include "res://karte/shader/auslage.gdshaderinc"
	} else {
#include "res://karte/shader/stube.gdshaderinc"
	}
	float s = u.x * masse.x * 0.9 + u.y * masse.y * 0.7 + z1 * 3.0;
	float strich = smoothstep(0.12, 0.02, abs(fract(s * 0.62) - 0.42) - 0.09 * pinsel) * (1.0 - 0.75 * abend) * smoothstep(0.05, 0.75, u.y);
	vec3 himmel = vec3(0.52, 0.64, 0.74);
	c = mix(c, himmel, strich * 0.26);
	float gemalt = FRONT_FACING ? smoothstep(klar_ab, gemalt_ab, weit) : 0.0;   // von innen schaut man immer hinaus, auch durch die ferne Wand eines Saals
	// klar: von innen fast unsichtbar, von außen spiegelt etwas Himmel
	float glanz = FRONT_FACING ? 0.10 + 0.22 * strich : 0.03 + 0.05 * strich;
	ALBEDO = mix(himmel * (1.0 - 0.85 * abend), c * (1.0 - 0.8 * an * abend), gemalt);
	EMISSION = c * (an * abend * 1.6 + 0.05) * gemalt;
	ALPHA = mix(glanz, 1.0, gemalt);
	if (schau) {
		float k = smoothstep(0.35, 0.65, vorn.a) * (1.0 - gemalt);
		ALBEDO = mix(ALBEDO, vorn.rgb, k);
		EMISSION = mix(EMISSION, vorn.rgb * (0.25 + 0.6 * abend), k);
		ALPHA = max(ALPHA, k);
	}
	ROUGHNESS = 0.16;
	SPECULAR = 0.55;
}
