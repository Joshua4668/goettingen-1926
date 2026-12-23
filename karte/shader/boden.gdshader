shader_type spatial;
// Vertexfarbe: r = Garten, g = Gehweg, b = Wasser
// UV.x: +1 Asphalt, -1 Kies   UV.y: +1 Reihenpflaster, -1 Bogenpflaster, 0 Wildpflaster
uniform sampler2D pflaster : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D pflaster_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D platten : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D platten_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D reihen : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D reihen_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D bogen : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D bogen_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D asphalt : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D asphalt_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D kies : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D kies_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D gras : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 welt;

void vertex() {
	welt = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

// Nur ein Teil der Steine ist voll gezeichnet, der Rest bleibt ruhige Fläche
vec3 ruhig(sampler2D bild, vec2 uv, float anteil) {
	return mix(texture(bild, uv).rgb, textureLod(bild, uv, 6.0).rgb, anteil);
}

void fragment() {
	vec2 p = welt.xz;
	// Pflasterreihen liegen quer zur Weender Straße (rund 14 Grad gegen Nord)
	vec2 q = mat2(vec2(0.970, 0.242), vec2(-0.242, 0.970)) * p;
	float gross = texture(gras, p / 41.0).g;
	float fein = texture(gras, p / 6.3).g;
	float kante = (fein - 0.45) * 0.9;
	float re = smoothstep(0.40, 0.55, UV.y + kante * 0.2);
	float bo = smoothstep(0.40, 0.55, -UV.y + kante * 0.2);
	float as = smoothstep(0.44, 0.52, UV.x + kante * 0.12);
	float ki = smoothstep(0.35, 0.60, -UV.x + kante * 0.4);
	float fern = smoothstep(8.0, 45.0, -VERTEX.z);
	float ru = mix(0.62, 0.18, smoothstep(0.40, 0.60, texture(gras, p / 13.0 + 0.3).g));
	ru = mix(ru, max(ru, 0.62), fern);
	vec3 c = ruhig(pflaster, p / 2.2, ru);
	vec3 n = texture(pflaster_n, p / 2.2).rgb;
	c = mix(c, ruhig(reihen, q / 2.1, ru), re);
	n = mix(n, texture(reihen_n, q / 2.1).rgb, re);
	c = mix(c, ruhig(bogen, q / 2.6, ru), bo);
	n = mix(n, texture(bogen_n, q / 2.6).rgb, bo);
	c = mix(c, texture(asphalt, p / 7.0).rgb * vec3(1.14, 1.05, 0.92), as);
	n = mix(n, texture(asphalt_n, p / 7.0).rgb, as);
	c = mix(c, texture(kies, p / 1.9).rgb, ki);
	n = mix(n, texture(kies_n, p / 1.9).rgb, ki);
	float fg = smoothstep(0.42, 0.58, COLOR.r + kante * 0.45);
	float g0 = COLOR.g + kante * 0.03;
	float fp = smoothstep(0.44, 0.46, g0) * (1.0 - ki);
	float bord = smoothstep(0.44, 0.45, g0) * (1.0 - smoothstep(0.55, 0.56, g0)) * (1.0 - ki);
	float rinne = smoothstep(0.30, 0.36, g0) * (1.0 - smoothstep(0.43, 0.44, g0)) * (1.0 - ki);
	c = mix(c, ruhig(platten, p / 2.6, ru), fp);
	n = mix(n, texture(platten_n, p / 2.6).rgb, fp);
	c = mix(c, c * 0.62, rinne * 0.8);
	c = mix(c, vec3(0.42, 0.38, 0.33) * (0.7 + 0.6 * fein), bord * 0.75);
	c = mix(c, texture(gras, p / 3.1).rgb * mix(vec3(0.62, 0.74, 0.62), vec3(0.88, 0.90, 0.72), texture(gras, p / 17.0).g), fg) * mix(0.82, 1.18, gross);
	float fw = smoothstep(0.45, 0.55, COLOR.b);
	n = mix(n, vec3(0.5, 0.5, 1.0), max(fg, fw));
	float w = sin(p.x * 2.1 + TIME * 0.9) * sin(p.y * 1.7 - TIME * 0.7);
	c = mix(c, vec3(0.10, 0.21, 0.21) + 0.02 * w, fw);
	// großer warm-kühler Farbwechsel
	float wk = texture(gras, p.yx / 29.0 + 0.6).g;
	c *= mix(vec3(0.95, 0.97, 1.04), vec3(1.07, 1.01, 0.93), smoothstep(0.35, 0.65, wk));
	ALBEDO = c;
	NORMAL_MAP = n;
	NORMAL_MAP_DEPTH = mix(0.85, 0.35, max(ru, fern));
	ROUGHNESS = mix(mix(0.78, 0.95, max(fg, ki)), 0.08, fw);
}
