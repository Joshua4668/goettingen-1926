shader_type spatial;
// Fachwerkbalken, eigenes Holz je Haus, sonst wie balken.gdshader: Textur bleibt in echter Größe, Kanten bekommen gemaltes Licht
uniform sampler2D farbe : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float groesse = 1.6;
uniform float rauheit = 0.86;
uniform vec3 kantenfarbe = vec3(1.9, 2.1, 1.45);
uniform float kantenstaerke = 0.6;
varying vec2 quer;
varying float zufall;
varying flat float schicht;
uniform sampler2DArray hoelzer : source_color, filter_linear_mipmap_anisotropic, repeat_enable;

// Godot dreht Normalen von MultiMesh-Instanzen nur mit der Matrix selbst. Bei langen, flachen
// Balken kippen schräge Teilflächen dann fast in Längsrichtung, jedes Stück wird zum Verlauf
// von dunkel nach hell. Vorab mit (MᵀM)⁻¹ ausgleichen ergibt die richtige Normale M⁻ᵀ·n.
vec3 normale_richten(mat3 m, vec3 n) {
	return normalize(inverse(transpose(m) * m) * n);
}

void vertex() {
	// Die Deckkraft sagt, welches Holz das Haus trägt (hausart.py)
	int z = int(COLOR.a * 255.0 + 0.5);
	schicht = (z & 7) == 7 ? 0.0 : float(z >> 6) + 1.0;
	vec3 s = vec3(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz), length(MODEL_MATRIX[2].xyz));
	vec3 o = MODEL_MATRIX[3].xyz;
	zufall = fract(sin(dot(o, vec3(12.99, 78.23, 37.72))) * 437.58);
	vec3 v = VERTEX * s;
	UV = vec2(v.x, v.y + v.z) / groesse + vec2(zufall, zufall * 7.3);
	quer = vec2(v.y, 0.5 * s.y);
	NORMAL = normale_richten(mat3(MODEL_MATRIX), NORMAL);
}

void fragment() {
	vec3 a = texture(hoelzer, vec3(UV, schicht)).rgb * COLOR.rgb;
	float wackeln = texture(farbe, UV * 0.31 + 0.2).g - 0.85;
	float d = quer.y - abs(quer.x) + wackeln * 0.05;
	float breit = clamp(quer.y * 0.28, 0.010, 0.034);
	float k = 1.0 - smoothstep(breit * 0.55, breit, d);
	// Kante ist stellenweise abgestoßen, die obere kräftiger als die untere
	k *= smoothstep(0.70, 0.84, texture(farbe, vec2(UV.x * 0.37 + zufall, UV.y * 0.05 + 0.3)).g);
	k *= quer.x > 0.0 ? 1.0 : 0.55;
	// Balkenmitte etwas heller, Ränder dunkler
	float innen = quer.y - abs(quer.x);
	a *= mix(0.88, 1.06, smoothstep(0.0, min(quer.y * 0.7, 0.09), innen));
	ALBEDO = mix(a, min(a * kantenfarbe + vec3(0.02, 0.012, 0.004), vec3(0.66, 0.60, 0.50)), kantenstaerke * k);
	ROUGHNESS = rauheit - 0.12 * k;
	SPECULAR = 0.35;
}
