shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap;
// Passanten als MultiMesh: Die Bewegungen stecken als Knochenmatrizen in einem Bild (gebaut in spiel/passanten.gd),
// CUSTOM0 sind die Knochen, CUSTOM1 ihre Gewichte. Je Zeile ein Zeitpunkt, je Knochen drei Bildpunkte.
// INSTANCE_CUSTOM: x Schrittphase 0..1, y Stärke der Bewegung, z Farbnummer, w Zufall
uniform sampler2D farbe : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
// Rot: wie stark der Stoff gefärbt wird, Grün: Haar, Blau: mittlere Helligkeit an dieser Stelle
uniform sampler2D maske : filter_linear_mipmap, repeat_disable;
uniform sampler2D bewegung : filter_nearest, repeat_disable;
uniform int zeiten = 24;
uniform int gehen = 0;
uniform int stehen = 24;
// Aus der Ferne reicht der nächste Zeitpunkt
uniform bool fein = true;
// Graue Köpfe bei den Alten, sonst jede Haarfarbe
uniform bool grau = false;

varying flat vec4 stoff;
varying flat vec4 unten;
varying flat vec4 haar;

// Farben wie im Malprogramm. Alpha: wie stark gefärbt wird. Mehrere bleiben, wie sie gemalt sind
const vec4 STOFFE[10] = vec4[](
	vec4(0.0), vec4(0.0), vec4(0.0),
	vec4(0.42, 0.31, 0.22, 1.0), vec4(0.27, 0.34, 0.43, 1.0), vec4(0.31, 0.36, 0.27, 1.0),
	vec4(0.55, 0.48, 0.36, 1.0), vec4(0.43, 0.27, 0.24, 1.0), vec4(0.30, 0.30, 0.32, 1.0),
	vec4(0.37, 0.30, 0.36, 1.0));
const vec4 HOSEN[6] = vec4[](
	vec4(0.0), vec4(0.0), vec4(0.38, 0.29, 0.21, 1.0), vec4(0.26, 0.31, 0.38, 1.0),
	vec4(0.27, 0.27, 0.27, 1.0), vec4(0.50, 0.44, 0.34, 1.0));
const vec4 HAARE[6] = vec4[](
	vec4(0.0), vec4(0.0), vec4(0.27, 0.18, 0.12, 1.0), vec4(0.45, 0.30, 0.18, 1.0),
	vec4(0.17, 0.14, 0.13, 1.0), vec4(0.66, 0.50, 0.30, 1.0));

vec4 malfarbe(vec4 f) {
	return vec4(pow(f.rgb, vec3(2.2)), f.a);
}

mat4 misch(mat4 a, mat4 b, float u) {
	return mat4(mix(a[0], b[0], u), mix(a[1], b[1], u), mix(a[2], b[2], u), a[3]);
}

// Zeilen der Matrix liegen in den Spalten, darum steht der Vektor beim Malnehmen links
mat4 matrix(int zeile, ivec4 kn, vec4 g) {
	mat4 m = mat4(vec4(0.0), vec4(0.0), vec4(0.0), vec4(0.0, 0.0, 0.0, 1.0));
	for (int i = 0; i < 4; i++) {
		if (g[i] > 0.0) {
			for (int r = 0; r < 3; r++) {
				m[r] += texelFetch(bewegung, ivec2(kn[i] * 3 + r, zeile), 0) * g[i];
			}
		}
	}
	return m;
}

mat4 clip(int ab, float t, ivec4 kn, vec4 g) {
	float f = fract(t) * float(zeiten);
	int a = int(f) % zeiten;
	mat4 m = matrix(ab + a, kn, g);
	return fein ? misch(m, matrix(ab + (a + 1) % zeiten, kn, g), fract(f)) : m;
}

void vertex() {
	ivec4 kn = ivec4(CUSTOM0 + 0.5);
	vec4 g = CUSTOM1 / max(dot(CUSTOM1, vec4(1.0)), 0.001);
	float a = INSTANCE_CUSTOM.y;
	float w = INSTANCE_CUSTOM.w;
	mat4 m;
	if (a > 0.999) {
		m = clip(gehen, INSTANCE_CUSTOM.x, kn, g);
	} else {
		m = clip(stehen, TIME * 0.25 + w, kn, g);
		if (a > 0.001) {
			m = misch(m, clip(gehen, INSTANCE_CUSTOM.x, kn, g), a);
		}
	}
	VERTEX = (vec4(VERTEX, 1.0) * m).xyz;
	NORMAL = normalize((vec4(NORMAL, 0.0) * m).xyz);
	stoff = malfarbe(STOFFE[int(INSTANCE_CUSTOM.z + 0.5) % 10]);
	unten = malfarbe(HOSEN[int(w * 97.0) % 6]);
	haar = grau ? vec4(0.0) : malfarbe(HAARE[int(w * 61.0) % 6]);
}

void fragment() {
	vec3 f = texture(farbe, UV).rgb;
	vec3 m = texture(maske, UV).rgb;
	float hell = min(dot(f, vec3(0.2126, 0.7152, 0.0722)) / max(pow(m.b, 2.2), 0.004), 2.2);
	// Links im Bild liegt der Körper mit Hose oder Rock, rechts liegen Jacken und Zubehör
	vec4 t = UV.x < 0.5 ? unten : stoff;
	f = mix(f, t.rgb * hell, m.r * t.a);
	f = mix(f, haar.rgb * hell, m.g * haar.a);
	// Etwas dunkler, sonst brennt weißes Leinen in der Sonne aus
	ALBEDO = f * COLOR.rgb * 0.88;
	ROUGHNESS = 0.9;
	SPECULAR = 0.2;
	RIM = 0.15;
	RIM_TINT = 0.7;
}
