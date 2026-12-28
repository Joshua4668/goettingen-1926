shader_type spatial;
// Stände, Schirme, Lauben, Gräber, Möbel, Plakate (werkstatt/gen/hausrat.py) und Standbilder (standbilder.py). 40 Bilder, Reihenfolge in werkstatt/gen/hausrat_bilder.py.
// UV2.x ist die Nummer des Bildes, ab 100 wird es von drei Seiten aufgelegt (Figuren ohne Nähte). 1 - UV2.y ist die abgestoßene Kante (der Export zählt v von oben).
// COLOR: Schatten in den Ecken mal Farbton des Teils
uniform sampler2DArray bilder : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray reliefs : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
const float BRONZE = 4.0;
const float SANDSTEIN = 5.0;
const float ZINK = 6.0;
const float GUSS = 10.0;
const float SCHIRM = 13.0;
const float EMAIL = 14.0;
const float EISEN = 32.0;
const float MESSING = 33.0;
const float GLAS = 39.0;
varying vec3 ort;
varying vec3 seite;
varying float lage;

void vertex() {
	ort = VERTEX;
	seite = NORMAL;
	// Jedes Stück ist etwas anders getönt und schmutzig
	lage = fract(sin(dot(floor(MODEL_MATRIX[3].xz * 4.0), vec2(12.9898, 78.233))) * 43758.5453);
}

void fragment() {
	float nummer = floor(UV2.x + 0.5);
	bool rundum = nummer > 99.0;
	float schicht = rundum ? nummer - 100.0 : nummer;
	bool blech = schicht == EISEN || schicht == GUSS;
	bool messing = schicht == MESSING;
	bool bronze = schicht == BRONZE;
	bool glatt = schicht == ZINK || schicht == EMAIL;
	float fleck = texture(bilder, vec3(ort.zy * 0.9 + ort.xx * 0.8 + lage * 3.0, EISEN)).g;
	vec3 b;
	if (rundum) {
		vec3 g = pow(abs(seite), vec3(5.0));
		g /= g.x + g.y + g.z;
		vec3 o = ort * (bronze ? 1.1 : 0.8);
		b = texture(bilder, vec3(o.zy, schicht)).rgb * g.x + texture(bilder, vec3(o.xz, schicht)).rgb * g.y + texture(bilder, vec3(o.xy, schicht)).rgb * g.z;
		// Tiefe Falten sind dunkel, was vorsteht, ist blank oder hell gewaschen
		float vor = smoothstep(0.42, 0.62, COLOR.g);
		b *= bronze ? mix(vec3(0.42, 0.50, 0.47), vec3(0.98, 0.86, 0.70), vor) : mix(vec3(0.62, 0.55, 0.47), vec3(0.96), vor);
		b *= mix(0.86, 1.08, smoothstep(-0.2, 0.7, seite.y));
	} else {
		b = texture(bilder, vec3(UV, schicht)).rgb * (blech ? 1.35 : 1.05);
		vec3 hell = blech ? vec3(0.44, 0.46, 0.50) : messing ? vec3(0.95, 0.75, 0.38) : glatt ? vec3(0.34, 0.40, 0.34) : schicht == SANDSTEIN ? vec3(0.86, 0.76, 0.58) : vec3(0.62, 0.40, 0.20);
		b = mix(b, hell, (1.0 - UV2.y) * 0.6 * smoothstep(0.03, 0.22, fleck));
		NORMAL_MAP = texture(reliefs, vec3(UV, schicht)).rgb;
		NORMAL_MAP_DEPTH = 0.7;
	}
	b *= mix(vec3(0.93, 0.90, 0.87), vec3(1.04, 1.03, 1.02), lage);
	ALBEDO = b * COLOR.rgb * 2.24;   // die Farben sind beim Bauen mal 0.625 genommen, damit auch Aufhellen geht
	ROUGHNESS = blech ? 0.5 : messing ? 0.36 : bronze ? 0.55 : glatt ? 0.4 : schicht == GLAS ? 0.12 : 0.85;
	METALLIC = blech ? 0.25 : messing ? 0.45 : bronze ? 0.2 : 0.0;
	SPECULAR = 0.25;
	EMISSION = schicht == SCHIRM ? b * COLOR.rgb * 0.5 : vec3(0.0);   // der Lampenschirm lässt das Licht durch
}
