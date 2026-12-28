// Gemeinsames für fenster.gdshader und scheibe.gdshader: Bilder, Warenliste, Zufall je Haus.
// Die Deckkraft der Instanzfarbe ist bei Schaufenstern die Warenart / 32 (ladenkarte.py), sonst die Hausart (hausart.py).
// WAREN: Felder in waren.png je Warenart. FUSS: wie hoch die Ware im Feld steht
varying float art_ware;
varying vec3 auge;
uniform sampler2D waren : source_color, filter_linear_mipmap_anisotropic, repeat_disable;

const ivec4 WAREN[26] = {ivec4(3, 25, 13, 31), ivec4(0, 1, 0, 1), ivec4(3, 2, 3, 28), ivec4(17, 2, 17, 16), ivec4(16, 16, 2, 16), ivec4(18, 2, 18, 2), ivec4(19, 16, 19, 19), ivec4(4, 5, 6, 7), ivec4(7, 4, 7, 6), ivec4(23, 27, 23, 4), ivec4(29, 29, 6, 31), ivec4(8, 30, 9, 11), ivec4(30, 11, 28, 11), ivec4(10, 26, 10, 10), ivec4(26, 10, 26, 26), ivec4(12, 12, 31, 12), ivec4(15, 3, 15, 28), ivec4(28, 15, 28, 13), ivec4(20, 3, 20, 20), ivec4(24, 25, 14, 24), ivec4(24, 21, 24, 24), ivec4(27, 31, 27, 27), ivec4(21, 22, 21, 22), ivec4(26, 24, 25, 11), ivec4(3, 25, 3, 13), ivec4(13, 31, 13, 6)};
const float FUSS[32] = {0.117, 0.123, 0.148, 0.133, 0.127, 0.143, 0.084, 0.092, 0.094, 0.094, 0.139, 0.104, 0.086, 0.107, 0.113, 0.119, 0.148, 0.100, 0.074, 0.135, 0.137, 0.131, 0.199, 0.084, 0.084, 0.109, 0.137, 0.074, 0.150, 0.082, 0.076, 0.105};

uniform sampler2D deko : source_color, filter_linear_mipmap_anisotropic, repeat_disable;   // 4 x 4: Gardinen, Gardinen, Fensterbank, Zimmer
varying flat float hausnr;

// Ein Feld der Tafel, p von 0 bis 1 mit 0 oben, ausserhalb durchsichtig
vec4 feld(float i, vec2 p, vec2 dx, vec2 dy) {
	vec2 q = clamp(p, vec2(0.004), vec2(0.996));
	vec4 t = textureGrad(deko, (vec2(mod(i, 4.0), floor(i / 4.0)) + q) * 0.25, dx * 0.25, dy * 0.25);
	t.a *= step(abs(p.x - 0.5), 0.5) * step(abs(p.y - 0.5), 0.5);
	return t;
}

// Wie breit und hoch ein ganzes Bild (UV 0 bis 1) auf dieser Scheibe in Metern ist. Die Größe des Bauteils taugt dafür nicht:
// In Erkern, Zwerchhäusern und am Rathaus stecken mehrere Scheiben in einem Teil, ihre Bilder wären verzogen.
vec2 meter(vec3 px, vec3 py, vec2 dx, vec2 dy, vec2 ersatz) {
	float d = dx.x * dy.y - dx.y * dy.x;
	if (abs(d) < 1e-12) {
		return ersatz;
	}
	return clamp(vec2(length(px * dy.y - py * dx.y), length(py * dx.x - px * dy.x)) / abs(d), vec2(0.15), vec2(12.0));
}

float h1(float n) { return fract(sin(n * 91.345) * 47453.5453); }

