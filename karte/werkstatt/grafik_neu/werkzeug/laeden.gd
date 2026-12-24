extends Node
# Test: echte Waren im Schaufenster, neue Reklame, Gemälde, Uhr, Tapeten und Schnitzerei. ZUSATZ=laeden.gd, ändert nur die laufende Szene.
# Warenart je Schaufenster aus laeden.json (ladenkarte.py), übergeben als Deckkraft der Instanzfarbe.

const TEILE := {"auslage": ["auslage", "auslage_fern"], "schauscheibe": ["schauscheibe"]}
# Felder in waren_alle.png (links waren.png 0 bis 15, rechts die 16 vom zweiten Blatt) je Warenart, siehe ARTEN in ladenkarte.py. FUSS = wie hoch die Ware im Feld steht
const WAREN := """
const ivec4 WAREN[26] = {ivec4(3, 25, 13, 31), ivec4(0, 1, 0, 1), ivec4(3, 2, 3, 28), ivec4(17, 2, 17, 16), ivec4(16, 16, 2, 16), ivec4(18, 2, 18, 2), ivec4(19, 16, 19, 19), ivec4(4, 5, 6, 7), ivec4(7, 4, 7, 6), ivec4(23, 27, 23, 4), ivec4(29, 29, 6, 31), ivec4(8, 30, 9, 11), ivec4(30, 11, 28, 11), ivec4(10, 26, 10, 10), ivec4(26, 10, 26, 26), ivec4(12, 12, 31, 12), ivec4(15, 3, 15, 28), ivec4(28, 15, 28, 13), ivec4(20, 3, 20, 20), ivec4(24, 25, 14, 24), ivec4(24, 12, 21, 24), ivec4(27, 31, 27, 27), ivec4(21, 22, 21, 22), ivec4(26, 24, 25, 11), ivec4(3, 25, 3, 13), ivec4(13, 31, 13, 6)};
const float FUSS[32] = {0.117, 0.123, 0.148, 0.133, 0.127, 0.143, 0.084, 0.092, 0.094, 0.094, 0.139, 0.104, 0.086, 0.107, 0.113, 0.119, 0.148, 0.100, 0.074, 0.135, 0.137, 0.131, 0.199, 0.084, 0.084, 0.109, 0.137, 0.074, 0.150, 0.082, 0.076, 0.105};
"""
const REGAL := """
		// Laden: warmer Raum hinter der Scheibe, vorn Waren auf der Auslage, dahinter ein Regal
		float wa = floor(art_ware * 32.0 + 0.5);
		int ia = int(clamp(wa, 0.0, 25.0));
		vec2 ub = u + blick * 0.85;
		c = mix(vec3(0.115, 0.062, 0.036), vec3(0.33, 0.195, 0.10), smoothstep(-0.1, 0.95, ub.y) * (0.75 + 0.5 * pinsel));
		an = 1.0;
		c *= 1.0 - 0.45 * smoothstep(0.25, 0.62, abs(ub.x - 0.5));
		c = mix(c, vec3(0.42, 0.225, 0.085) * (0.45 + 0.75 * ub.y), 0.80 * abend);
		for (int r = 1; r >= 0; r--) {
			float tief = (r == 0 ? 0.16 : 0.55) * (FRONT_FACING ? 1.0 : -1.0);
			vec2 v = u + blick * tief;
			float y0 = r == 0 ? 0.045 : 0.50;
			float gr = r == 0 ? 0.66 : 0.46;   // Größe einer Ware in Metern
			float meter = max(masse.x, 0.5);
			float n = max(floor(meter / (gr * (r == 0 ? 0.98 : 1.10))), 1.0);
			float brett = step(y0 - 0.030, v.y) * step(v.y, y0);
			c = mix(c, vec3(0.30, 0.175, 0.095) * (r == 0 ? 1.0 : 0.75) * mix(vec3(1.0), licht * 1.25, abend), brett);
			float x = v.x * n;
			float i = floor(x);
			float a1 = h1(i + z1 * 71.0 + float(r) * 13.0 + 3.0);
			float a2 = h1(i * 1.7 + z2 * 53.0 + float(r) * 5.0 + 1.0);
			int feld = WAREN[ia][int(a1 * 3.999)];
			vec2 l = vec2((fract(x) - 0.5) * meter / n / gr + 0.5 + (a2 - 0.5) * 0.12, (v.y - y0) * masse.y / gr + FUSS[feld] - 0.004);
			if (a2 > 0.55 && feld != 5 && feld != 7 && feld != 23) { l.x = 1.0 - l.x; }
			vec2 g = vec2(float(feld % 4 + (feld / 16) * 4), float((feld % 16) / 4));
			vec2 ab = vec2(meter / gr, -masse.y / gr) * vec2(0.125, 0.25);
			vec4 w = textureGrad(waren, (g + vec2(l.x, 1.0 - l.y)) * vec2(0.125, 0.25), dFdx(UV) * ab, dFdy(UV) * ab);
			float da = w.a * step(0.0, l.x) * step(l.x, 1.0) * step(0.02, l.y) * step(l.y, 1.0) * step(0.0, i) * step(i, n - 1.0) * step(r == 0 ? 0.10 : 0.16, a2);
			// weicher Schatten auf dem Brett und an der Rückwand
			c *= 1.0 - 0.45 * smoothstep(0.42, 0.10, abs(l.x - 0.5)) * smoothstep(0.24, 0.07, abs(l.y - 0.10)) * step(0.0, i) * step(i, n - 1.0);
			c = mix(c, w.rgb * (r == 0 ? 1.0 : 0.62) * mix(vec3(0.92, 0.86, 0.76), vec3(0.74, 0.50, 0.27), abend), da);
			if (r == 0) { vorn = vec4(c, max(da, brett)); }
		}
"""

var stadt: Node
var innen: Node3D
var karte_: Dictionary
var fertig := {}


static func anwenden(welt: Node3D, karte, stadt_: Node, t: String) -> void:
	var f = load(t + "/werkzeug/flaechen.gd")
	var mat = load("res://karte/skripte/materialien.gd")
	var bild := func(n: String, normal := false) -> ImageTexture: return f._bild(t + "/" + n + ".png", normal)
	_schaufenster(mat, bild.call("waren_alle"))
	if FileAccess.file_exists(t + "/schilder2.png"):
		mat.hol("schilder2").albedo_texture = bild.call("schilder2")
	_tapeten(mat, bild)
	_schnitz(mat, bild)
	_bilder(stadt_, mat, bild.call("gemaelde_alle"))
	var k: Node = load(t + "/werkzeug/laeden.gd").new()
	k.stadt = stadt_
	k.innen = karte.innen
	k.karte_ = JSON.parse_string(FileAccess.get_file_as_string(t + "/laeden.json"))
	welt.add_child(k)
	k._process(0.0)


static func _neu(m: ShaderMaterial, code: String) -> void:
	var werte := {}
	for p in m.shader.get_shader_uniform_list():
		werte[p.name] = m.get_shader_parameter(p.name)
	var s := Shader.new()
	s.code = code
	m.shader = s
	for p in werte:
		if werte[p] != null:
			m.set_shader_parameter(p, werte[p])


static func _ersetzen(c: String, alt: String, neu: String) -> String:
	assert(c.count(alt) == 1, "ZUSATZ laeden.gd: Stelle fehlt: " + alt)
	return c.replace(alt, neu)


static func _schaufenster(mat, waren: Texture2D) -> void:
	for n in ["schauglas", "glas", "bleiglas", "glasklar", "schauscheibe", "scheibe"]:
		if n not in ["schauglas", "schauscheibe"]:
			continue
		var m: ShaderMaterial = mat.hol(n)
		var c := m.shader.code
		var i0 := c.find("c = mix(vec3(0.20, 0.13, 0.095)")
		i0 = c.rfind("\n", i0) + 1
		var i1 := c.find("\n\t} else", i0) + 1
		assert(i0 > 0 and i1 > i0)
		c = c.substr(0, i0) + REGAL + c.substr(i1)
		c = _ersetzen(c, "varying flat vec2 masse;", "varying flat vec2 masse;\nvarying float art_ware;\nvarying vec3 auge;\nuniform sampler2D waren : source_color, filter_linear_mipmap_anisotropic, repeat_disable;\n" + WAREN)
		c = _ersetzen(c, "length(MODEL_MATRIX[1].xyz));", "length(MODEL_MATRIX[1].xyz));\n\tart_ware = COLOR.a;\n\t// Blickrichtung in Fensterbreiten je Meter Tiefe\n\tvec3 zum = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz - CAMERA_POSITION_WORLD;\n\tauge = vec3(dot(zum, MODEL_MATRIX[0].xyz) / (masse.x * masse.x), dot(zum, MODEL_MATRIX[1].xyz) / (masse.y * masse.y), abs(dot(zum, normalize(MODEL_MATRIX[2].xyz))));")
		c = _ersetzen(c, "vec2 u = vec2(UV.x, 1.0 - UV.y);", "vec2 u = vec2(UV.x, 1.0 - UV.y);\n\tvec2 blick = clamp(auge.xy / max(auge.z, 0.15), vec2(-1.2), vec2(1.2));\n\tvec4 vorn = vec4(0.0);")
		if n == "schauscheibe":   # begehbare Läden: die vordere Reihe Waren bleibt auch durch die klare Scheibe zu sehen, von innen wie von außen
			c = _ersetzen(c, "ALPHA = mix(glanz, 1.0, gemalt);", "ALPHA = mix(glanz, 1.0, gemalt);\n\tif (schau) {\n\t\tfloat k = smoothstep(0.35, 0.65, vorn.a) * (1.0 - gemalt);\n\t\tALBEDO = mix(ALBEDO, vorn.rgb, k);\n\t\tEMISSION = mix(EMISSION, vorn.rgb * (0.25 + 0.6 * abend), k);\n\t\tALPHA = max(ALPHA, k);\n\t}")
		_neu(m, c)
		m.set_shader_parameter("waren", waren)


static func _tapeten(mat, bild: Callable) -> void:
	var m: ShaderMaterial = mat.hol("innenwand")
	var c := m.shader.code
	c = _ersetzen(c, "uniform sampler2D holz", "uniform sampler2D streifen : source_color, filter_linear_mipmap_anisotropic, repeat_enable;\nuniform sampler2D blumen : source_color, filter_linear_mipmap_anisotropic, repeat_enable;\nuniform sampler2D holz")
	var a := c.find("float s = fract(p.x / 0.17);")
	var b := c.find("\n\t} else if (stil < 2.5)", a)
	c = c.substr(0, a) + "f *= pow(texture(streifen, p / vec2(0.62, -0.62)).rgb / 0.72, vec3(1.7));" + c.substr(b)
	a = c.find("// versetzte Blüten mit Ranken")
	b = c.find("\n\t}\n", a)
	c = c.substr(0, a) + "f *= pow(texture(blumen, p / vec2(0.72, -0.72)).rgb / 0.72, vec3(1.7));" + c.substr(b)
	_neu(m, c)
	m.set_shader_parameter("streifen", bild.call("tapete_streifen"))
	m.set_shader_parameter("blumen", bild.call("tapete_blumen"))


static func _schnitz(mat, bild: Callable) -> void:
	var m: ShaderMaterial = mat.hol("balken_schnitz")
	var c := m.shader.code
	var a := c.find("float relief =")
	var b := c.find("ROUGHNESS", a)
	c = c.substr(0, a) + """float y = fract(UV.y * 2.0) * 0.5;
	// vergoldet sind nur Tau, Fächer und Zahnleiste, der Holzgrund behält die Balkenfarbe
	float zone = smoothstep(0.024, 0.030, y) * smoothstep(0.088, 0.080, y) + smoothstep(0.165, 0.175, y) * smoothstep(0.348, 0.343, y) + smoothstep(0.420, 0.425, y) * smoothstep(0.468, 0.463, y);
	float hell = smoothstep(0.50, 0.85, t.g);
	vec3 gold = mix(vec3(0.52, 0.30, 0.10), vec3(0.86, 0.60, 0.26), hell);
	ALBEDO = mix(COLOR.rgb * (0.35 + 1.0 * t), gold * (0.35 + 0.75 * t.g), zone * hell * 0.85);
	""" + c.substr(b)
	_neu(m, c)
	m.set_shader_parameter("farbe", bild.call("schnitz"))


# Gemälde und Zifferblatt: die einfarbigen Flächen verschwinden hinter einer Fläche mit Bild. Welches Bild hängt, entscheidet der Standort
const BILD := """
shader_type spatial;
uniform sampler2D tafel : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform int art = 0;   // 0 quer, 1 hoch, 2 Zifferblatt
void vertex() {
	float z = fract(sin(dot(floor(MODEL_MATRIX[3].xyz * 4.0), vec3(12.99, 78.23, 37.72))) * 437.58);
	vec4 f = vec4(0.2755, 0.544, 0.201, 0.402);
	if (art == 0) {
		int i = int(z * 4.999);
		f = i == 0 ? vec4(0.0, 0.08, 0.25, 0.339) : i == 1 ? vec4(0.0, 0.58, 0.25, 0.346) : i == 2 ? vec4(0.5, 0.02, 0.25, 0.345) : i == 3 ? vec4(0.5, 0.60, 0.25, 0.345) : vec4(0.75, 0.62, 0.25, 0.345);
		f = f + vec4(0.002, 0.004, -0.004, -0.008);
	} else if (art == 1) {
		f = z < 0.4 ? vec4(0.2815, 0.004, 0.186, 0.492) : z < 0.8 ? vec4(0.786, 0.004, 0.178, 0.492) : vec4(0.535, 0.004, 0.18, 0.492);
	}
	UV = f.xy + UV * f.zw;
}
void fragment() {
	ALBEDO = texture(tafel, UV).rgb;
	ROUGHNESS = 0.7;
	SPECULAR = 0.25;
}
"""


static func _bilder(stadt_: Node, mat, tafel: Texture2D) -> void:
	var stoffe := []
	var s := Shader.new()
	s.code = BILD
	for i in 3:
		var m := ShaderMaterial.new()
		m.shader = s
		m.set_shader_parameter("tafel", tafel)
		m.set_shader_parameter("art", i)
		stoffe.append(m)
	for z in [["bild1", 0.62, 0.42, 0], ["bild2", 0.36, 0.48, 1], ["bild3", 0.52, 0.36, 0]]:
		var netz: ArrayMesh = stadt_.teile[z[0]]
		if z[0] == "bild2":   # plastischer Kopf aus Kugeln weg
			for i in range(netz.get_surface_count() - 1, -1, -1):
				if netz.surface_get_material(i) == mat.hol("neutral"):
					netz.surface_remove(i)
		_flaeche(netz, stoffe[z[3]], z[1] / 2, z[2] / 2, 0.0, 0.036, Rect2(0, 0, 1, 1), 0)
	_flaeche(stadt_.teile["wanduhr"], stoffe[2], 0.115, 0.115, 0.13, 0.1207, Rect2(0, 0, 1, 1), 28)


static func _flaeche(netz: ArrayMesh, m: Material, b: float, h: float, mitte: float, tief: float, uv: Rect2, rund: int) -> void:
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	var ecken := []
	if rund == 0:
		ecken = [Vector2(-1, -1), Vector2(-1, 1), Vector2(1, 1), Vector2(1, -1)]
	else:
		for i in rund:
			ecken.append(Vector2(sin(TAU * i / rund), cos(TAU * i / rund)))
	for i in range(1, ecken.size() - 1):
		for e: Vector2 in [ecken[0], ecken[i], ecken[i + 1]]:
			s.set_normal(Vector3(0, 0, 1))
			s.set_uv(uv.position + Vector2(e.x * 0.5 + 0.5, 0.5 - e.y * 0.5) * uv.size)
			s.add_vertex(Vector3(e.x * b, mitte + e.y * h, tief))
	s.set_material(m)
	s.commit(netz)


func _process(_d: float) -> void:
	for n in stadt.aktiv:
		if fertig.get(n) == stadt.aktiv[n]:
			continue
		fertig[n] = stadt.aktiv[n]
		if not karte_.has(n):
			continue
		for typ in karte_[n]:
			var arten: Array = karte_[n][typ]
			for mi in stadt.aktiv[n].find_children("*", "MultiMeshInstance3D", true, false):
				for teil in TEILE[typ]:
					if mi.multimesh.mesh == stadt.teile.get(teil) and mi.multimesh.instance_count == arten.size():
						for i in arten.size():
							var f: Color = mi.multimesh.get_instance_color(i)
							f.a = float(arten[i]) / 32.0
							mi.multimesh.set_instance_color(i, f)
	# Begehbare Häuser bauen ihre Scheiben ohne Farbe neu auf (innen.gd, _scheiben), dort die Warenart nachtragen
	for n in innen.da:
		var w: Node3D = innen.da[n].wurzel
		if fertig.get(n) == w:
			continue
		fertig[n] = w
		var arten := []
		var h: Dictionary = innen.haeuser[n]
		for k in h.scheiben:
			for i in h.scheiben[k].get("schauscheibe", []):
				arten.append(karte_[k]["schauscheibe"][int(i)])
		for mi in w.get_children():
			if mi is MultiMeshInstance3D and mi.multimesh.mesh == stadt.teile["schauscheibe"]:
				var alt: MultiMesh = mi.multimesh
				var neu := MultiMesh.new()
				neu.transform_format = MultiMesh.TRANSFORM_3D
				neu.use_colors = true
				neu.mesh = alt.mesh
				neu.instance_count = alt.instance_count
				for i in alt.instance_count:
					neu.set_instance_transform(i, alt.get_instance_transform(i))
					neu.set_instance_color(i, Color(1, 1, 1, float(arten[i]) / 32.0))
				mi.multimesh = neu
