shader_type spatial;
render_mode blend_mix, cull_back, depth_draw_opaque, shadows_disabled, specular_schlick_ggx;
// Wasserstrahl. UV.y = Sekunden seit dem Austritt, UV2.y = Flugzeit, COLOR = Weg 0..1, Nummer, Dicke in 10 cm
varying float weg;
varying float nr;

float wert(float x) {
	float i = floor(x);
	float f = fract(x);
	return mix(fract(sin(i * 91.7) * 4375.5), fract(sin((i + 1.0) * 91.7) * 4375.5), f * f * (3.0 - 2.0 * f));
}

void vertex() {
	weg = COLOR.r;
	nr = COLOR.g * 16.0;
	float t = TIME - UV.y;   // Austrittszeit: das Muster fliegt mit dem Wasser mit
	float w = wert(t * 24.0 + nr * 17.0) - 0.5;
	VERTEX += NORMAL * COLOR.b * 0.1 * (w * 1.1 * smoothstep(0.1, 1.0, weg) + 0.35 * weg);
	VERTEX.x += (wert(t * 5.0 + nr * 7.0) - 0.5) * 0.035 * weg;
	VERTEX.z += (wert(t * 4.3 + nr * 11.0 + 40.0) - 0.5) * 0.035 * weg;
}

void fragment() {
	float t = TIME - UV.y;
	float um = UV.x * 6.2832;
	float a = wert(t * 38.0 + nr * 17.0 + sin(um) * 0.35);
	float b = wert(t * 90.0 + nr * 5.0 + cos(um) * 0.8);
	float loch = (a * 0.7 + b * 0.3) - mix(-0.35, 0.44, smoothstep(0.15, 0.95, weg));   // reißt nach unten in Tropfen auf
	float mitte = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float glanz = pow(1.0 - mitte, 2.0);
	ALBEDO = mix(vec3(0.52, 0.66, 0.70), vec3(0.93, 0.97, 0.98), clamp(b * 0.75 + weg * 0.35, 0.0, 1.0));
	ROUGHNESS = 0.08;
	SPECULAR = 0.7;
	ALPHA = smoothstep(0.0, 0.14, loch) * (0.24 + 0.34 * b + 0.34 * glanz + 0.24 * weg);
}
