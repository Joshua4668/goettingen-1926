shader_type spatial;
// Hühner, Katzen und Tauben, gebaut von werkstatt/gen/tiere.py. Sechs Bilder übereinander, je Tier zwei Farben.
// COLOR: r Rumpf, g Hals und Kopf, b Schwanz, siehe tiere.py. INSTANCE_CUSTOM: r Bild, g eigene Zeit, b Radius der Runde in Metern, a Höhe des Tiers
uniform sampler2DArray bilder : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2DArray reliefs : hint_normal, filter_linear_mipmap_anisotropic, repeat_disable;
varying flat float bild;

float zufall(float x) {
	return fract(sin(x * 12.9898) * 43758.5453);
}

// Dreht p und die beiden Richtungen um eine Achse durch den Punkt um: nicken um x, drehen um y
void nicken(inout vec3 p, inout vec3 n, inout vec3 t, vec3 um, float w) {
	mat3 m = mat3(vec3(1.0, 0.0, 0.0), vec3(0.0, cos(w), sin(w)), vec3(0.0, -sin(w), cos(w)));
	p = um + m * (p - um);
	n = m * n;
	t = m * t;
}

void drehen(inout vec3 p, inout vec3 n, inout vec3 t, vec3 um, float w) {
	mat3 m = mat3(vec3(cos(w), 0.0, -sin(w)), vec3(0.0, 1.0, 0.0), vec3(sin(w), 0.0, cos(w)));
	p = um + m * (p - um);
	n = m * n;
	t = m * t;
}

void vertex() {
	bild = INSTANCE_CUSTOM.r;
	float eigen = INSTANCE_CUSTOM.g;
	float h = INSTANCE_CUSTOM.a;
	vec3 p = VERTEX;
	vec3 n = NORMAL;
	vec3 t = TANGENT;
	float seite = dot(cross(n, t), BINORMAL) < 0.0 ? -1.0 : 1.0;
	float rumpf = COLOR.r;
	float kopf = COLOR.g;
	bool taube = bild > 3.5;
	bool katze = bild > 1.5 && !taube;
	// Ein Takt: erst ein paar Schritte, dann picken oder sich umschauen
	float takt = TIME / (taube ? 3.4 : 5.2) * (0.85 + 0.3 * eigen) + eigen * 57.0;
	float nr = floor(takt);
	float f = fract(takt);
	float los = clamp(f / 0.34, 0.0, 1.0);
	float geht = smoothstep(0.0, 0.12, los) * (1.0 - smoothstep(0.88, 1.0, los));
	float schritt = los * TAU * (taube ? 3.0 : 2.0);
	float wuerfel = zufall(nr + eigen * 91.0);
	float rast = clamp((f - 0.40) / 0.54, 0.0, 1.0);
	float ruhe = smoothstep(0.0, 0.08, rast) * (1.0 - smoothstep(0.92, 1.0, rast));
	float pickt = step(0.32, wuerfel) * ruhe * pow(0.5 - 0.5 * cos(rast * TAU * (2.0 + floor(wuerfel * 3.0))), 0.7);
	float schaut = step(wuerfel, 0.32) * ruhe * sin(rast * TAU * 1.0);

	if (katze) {
		// Sitzt still, schaut mal hierhin, mal dorthin, die Schwanzspitze zuckt
		float zeit = TIME / 4.6 + eigen * 37.0;
		float von = zufall(floor(zeit) + eigen * 13.0) - 0.5;
		float nach = zufall(floor(zeit) + 1.0 + eigen * 13.0) - 0.5;
		float blick = mix(von, nach, smoothstep(0.0, 0.16, fract(zeit)));
		vec3 nacken = vec3(0.0, 0.55 * h, 0.06 * h);
		drehen(p, n, t, nacken, kopf * blick * 1.5);
		nicken(p, n, t, nacken, kopf * (0.05 + 0.35 * abs(blick) * sin(eigen * 40.0 + floor(zeit + 0.92))) * 0.6);
		float zuckt = sin(TIME * 2.4 + eigen * 50.0) * (0.35 + 0.65 * smoothstep(0.1, 0.9, sin(TIME * 0.5 + eigen * 30.0)));
		p.x += COLOR.b * COLOR.b * (0.5 + 0.5 * zuckt) * 0.13 * h;
		p.y += COLOR.b * COLOR.b * COLOR.b * max(zuckt, 0.0) * 0.09 * h;
		p += n * 0.004 * h * sin(TIME * 1.9 + eigen * 9.0) * (1.0 - kopf);   // atmet
		p.x += 0.05 * h;   // der Schwanz liegt rechts, der Körper soll in der Mitte sitzen
		geht = 0.0;
		pickt = 0.0;
		schaut = 0.0;
	}

	// Beine: links und rechts im Wechsel
	vec3 huefte = vec3(0.0, 0.20 * h, 0.0);
	nicken(p, n, t, huefte, (1.0 - rumpf) * geht * 0.55 * sin(schritt + (p.x > 0.0 ? PI : 0.0)));
	// Kopf ruckt beim Gehen vor und zurück, dreht sich beim Schauen, geht beim Picken zum Boden
	vec3 hals = vec3(0.0, 0.52 * h, (taube ? 0.20 : 0.16) * h);
	p.z += kopf * geht * 0.055 * h * sin(schritt * 2.0);
	drehen(p, n, t, hals, kopf * schaut * 0.9);
	nicken(p, n, t, hals, kopf * pickt * (taube ? 1.05 : 0.95));
	nicken(p, n, t, huefte, rumpf * (pickt * (taube ? 0.50 : 0.60) + COLOR.b * geht * 0.05 * sin(schritt * 2.0)));
	p.y += rumpf * geht * 0.012 * h * abs(sin(schritt));

	// Kleine Runde um den eigenen Platz
	float weg = (nr + smoothstep(0.0, 1.0, los)) * (taube ? 0.95 : 0.85) + eigen * TAU;
	if (!katze) {
		drehen(p, n, t, vec3(0.0), -weg);
		p += vec3(cos(weg), 0.0, sin(weg)) * INSTANCE_CUSTOM.b;
	}
	VERTEX = p;
	NORMAL = n;
	TANGENT = t;
	BINORMAL = cross(n, t) * seite;
}

void fragment() {
	ALBEDO = texture(bilder, vec3(UV, bild)).rgb * 1.15;
	NORMAL_MAP = texture(reliefs, vec3(UV, bild)).rgb;
	NORMAL_MAP_DEPTH = 0.8;
	ROUGHNESS = 0.82;
	SPECULAR = 0.25;
}
