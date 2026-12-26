shader_type spatial;
// Wände und Decken im Haus. UV in Metern, y ab dem Fußboden, u + 64 je Stil:
// 0 gestrichener Sockel, 1 Streifentapete, 2 Tapete mit Blumen, 3 Holzpaneel, 4 nur gekalkt
uniform sampler2D gross : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D streifen : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D blumen : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D holz : source_color, filter_linear_mipmap_anisotropic, repeat_enable;

float strich(float x, float a, float b, float w) { return smoothstep(a - w, a + w, x) - smoothstep(b - w, b + w, x); }

varying float steil;

void vertex() {
	steil = 1.0 - abs(NORMAL.y);
}

void fragment() {
	float stil = floor(UV.x / 64.0 + 0.0005);
	vec2 p = vec2(UV.x - 64.0 * stil, UV.y);
	float w = clamp(fwidth(p.x) + fwidth(p.y), 0.0008, 0.05);
	float wolke = texture(gross, p * 0.23).g;
	float korn = texture(gross, p * 1.9).g;
	vec3 kalk = vec3(0.80, 0.76, 0.67);
	vec3 f = COLOR.rgb;
	float rau = 0.92;
	if (stil < 0.5) {
		vec3 sockel = f * vec3(0.52, 0.60, 0.54);
		f = mix(sockel, f, smoothstep(1.25 - w, 1.25 + w, p.y));
		f = mix(f, COLOR.rgb * vec3(0.34, 0.20, 0.15), strich(p.y, 1.25, 1.28, w));
		rau = p.y < 1.25 ? 0.6 : 0.92;
	} else if (stil < 1.5) {
		f *= pow(texture(streifen, p / vec2(0.62, -0.62)).rgb / 0.72, vec3(1.7));
	} else if (stil < 2.5) {
		f *= pow(texture(blumen, p / vec2(0.72, -0.72)).rgb / 0.72, vec3(1.7));
	}
	if (stil > 0.5 && stil < 3.5) {
		// über der Bilderleiste nur noch Kalkfarbe
		f = mix(f, kalk, smoothstep(2.42 - w, 2.42 + w, p.y));
		f = mix(f, vec3(0.20, 0.115, 0.06), strich(p.y, 2.40, 2.44, w));
	}
	f *= mix(0.90, 1.06, wolke) * mix(0.96, 1.03, korn);
	if (stil > 2.5 && stil < 3.5) {
		vec3 h = texture(holz, p.yx * vec2(0.6, 0.6)).rgb * vec3(0.30, 0.17, 0.09);
		float feld = abs(fract(p.x / 0.46) - 0.5) * 0.46;
		float rand = min(0.23 - feld, min(p.y - 0.14, 1.08 - p.y));
		h *= mix(1.0, 0.72, strich(rand, 0.045, 0.060, w)) * mix(1.0, 1.18, smoothstep(0.06, 0.075, rand));
		h = mix(h, h * 1.35, strich(p.y, 1.10, 1.15, w));
		float unten = smoothstep(1.15 + w, 1.15 - w, p.y);
		f = mix(f, h, unten);
		rau = mix(rau, 0.55, unten);
	} else if (stil < 3.5) {
		float leiste = smoothstep(0.12 + w, 0.12 - w, p.y);
		f = mix(f, texture(holz, p.xy * 0.6).rgb * vec3(0.26, 0.15, 0.08) * mix(1.0, 1.4, smoothstep(0.10, 0.115, p.y)), leiste);
	}
	if (stil > 3.5) {
		f *= mix(1.0, 0.58, steil);   // Fensterlaibungen stehen im vollen Tageslicht und glühten von außen gesehen
	}
	ALBEDO = f;
	ROUGHNESS = rau;
	SPECULAR = 0.3;
}

// Die gekalkten Wände sind heller als jeder Außenputz. Direkte Sonne durchs Fenster überstrahlte sie zu einem weißen Loch.
void light() {
	DIFFUSE_LIGHT += max(dot(NORMAL, LIGHT), 0.0) * ATTENUATION * LIGHT_COLOR / PI * (LIGHT_IS_DIRECTIONAL ? 0.5 : 1.0);
}
