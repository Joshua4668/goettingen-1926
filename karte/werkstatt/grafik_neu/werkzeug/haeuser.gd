extends Node
# Test: jedes Haus bekommt eigene Wand, eigenes Dach, eigenes Holz und eigene Gardinen. ZUSATZ=haeuser.gd, ändert nur die laufende Szene.
# Was ein Haus trägt, steht in haeuser.bin (gebaut von haeuserkarte.py) und wird hier als Deckkraft der Eckenfarbe in die Kacheln geschrieben.

const DEKO := """
uniform sampler2D deko : source_color, filter_linear_mipmap_anisotropic, repeat_disable;   // 4 x 4: Gardinen, Gardinen, Fensterbank, Zimmer
varying flat float hausnr;

// Ein Feld der Tafel, p von 0 bis 1 mit 0 oben, ausserhalb durchsichtig
vec4 feld(float i, vec2 p, vec2 dx, vec2 dy) {
	vec2 q = clamp(p, vec2(0.004), vec2(0.996));
	vec4 t = textureGrad(deko, (vec2(mod(i, 4.0), floor(i / 4.0)) + q) * 0.25, dx * 0.25, dy * 0.25);
	t.a *= step(abs(p.x - 0.5), 0.5) * step(abs(p.y - 0.5), 0.5);
	return t;
}
"""
const STUBE := """
		// Haus mit eigenem Geschmack: die meisten Fenster gleich, einige anders, manche ohne Gardine
		float hs = h1(hausnr * 0.137 + 0.31);
		vec2 dx = dFdx(UV);
		vec2 dy = dFdy(UV);
		float m = masse.y / max(masse.x, 0.2);
		float z3 = h1(z1 * 5.3 + z2 * 3.1);
		float z4 = h1(z2 * 8.7 + z1 * 2.9);
		c = mix(vec3(0.080, 0.066, 0.075), vec3(0.17, 0.165, 0.19), u.y) * (0.85 + 0.4 * pinsel);
		an = step(z2, 0.62);
		float glut = an * abend;
		// Stube am Abend: warme Wand, heller um die Lampe, unten dunkler
		vec2 lampe = z3 < 0.5 ? vec2(0.5, 0.80) : vec2(0.34 + 0.32 * z4, 0.42);
		float r = length((u - lampe) * vec2(1.0, m) * 1.15);
		vec3 innen = mix(vec3(0.92, 0.52, 0.19), vec3(0.42, 0.155, 0.042), smoothstep(0.05, 0.95, r)) * (0.72 + 0.3 * pinsel);
		c = mix(c, innen, glut);
		vec2 v = vec2(UV.x, UV.y);
		if (z3 < 0.5) {   // Hängelampe
			vec4 t = feld(13.0, vec2((v.x - 0.5) / 0.52 + 0.5, v.y * m / 0.52 + 0.12), dx / 0.52, dy * m / 0.52);
			c = mix(c, t.rgb * mix(0.22, 1.15, glut), t.a);
		} else if (z3 < 0.78) {   // Tischlampe
			vec4 t = feld(12.0, vec2((v.x - lampe.x) / 0.50 + 0.5, (v.y - 1.0) * m / 0.50 + 1.0), dx / 0.50, dy * m / 0.50);
			c = mix(c, t.rgb * mix(0.25, 1.30, glut), t.a);
		}
		if (z4 > 0.72 && glut > 0.01) {   // Schattenriss: Leserin oder Standuhr mit Sessel
			float seite = z4 > 0.86 ? 14.0 : 15.0;
			vec4 t = feld(seite, vec2((v.x - 0.5) / 0.80 + 0.5, (v.y - 1.0) * m / 0.80 + 1.0), dx / 0.80, dy * m / 0.80);
			c = mix(c, vec3(0.17, 0.065, 0.025), t.a * 0.88 * glut);
		}
		if (GARDINEN) {
			float art_g = z1 < 0.80 ? floor(hs * 8.0) : floor(h1(z1 * 13.7) * 8.0);
			if (z1 > 0.12) {
				vec4 t = feld(art_g, v, dx, dy);
				vec3 tuch = t.rgb * mix(0.42, 0.66, u.y);
				// abends leuchtet der Stoff durch
				tuch = mix(tuch, t.rgb * vec3(0.86, 0.45, 0.17) * (0.50 + 0.55 * smoothstep(0.9, 0.1, r)), glut);
				c = mix(c, tuch, t.a * 0.97);
			}
			if (z4 < 0.30) {   // Fensterbank
				float ding = z4 < 0.13 ? 8.0 : z4 < 0.24 ? 9.0 : z4 < 0.27 ? 11.0 : 10.0;
				float gr = 0.54;
				float px = 0.30 + 0.40 * h1(z4 * 31.0);
				vec4 t = feld(ding, vec2((v.x - px) / gr + 0.5, (v.y - 0.985) * m / gr + 1.0), dx / gr, dy * m / gr);
				c = mix(c, t.rgb * mix(0.62, 0.38, abend) * mix(vec3(1.0), vec3(1.0, 0.62, 0.36), glut), t.a);
			}
		}
"""

var stadt: Node
var karte_: Dictionary
var daten: PackedByteArray
var fertig := {}


static func anwenden(welt: Node3D, _karte, stadt_: Node, t: String) -> void:
	var mat = load("res://karte/skripte/materialien.gd")
	var fl = load(t + "/werkzeug/flaechen.gd")
	var wand := Shader.new()
	wand.code = FileAccess.get_file_as_string(t + "/werkzeug/haeuser_wand.gdshader")
	# Material: [Bilder, Schichten, Art im Shader]
	var reihen := {}
	for z in [["putz", 6], ["backstein", 5], ["ziegel", 5], ["bruchstein", 2], ["holz", 5]]:
		reihen[z[0]] = [_reihe(t, z[0], z[1], false), _reihe(t, z[0], z[1], true)]
	for z in [["putz", "putz", 0], ["backstein", "backstein", 1], ["klinker", "backstein", 1], ["ziegel", "ziegel", 2], ["bruchstein", "bruchstein", 3]]:
		var m: ShaderMaterial = mat.hol(z[0])
		m.shader = wand
		m.set_shader_parameter("farben", reihen[z[1]][0])
		m.set_shader_parameter("normalen", reihen[z[1]][1])
		m.set_shader_parameter("stoff", z[2])
	mat.hol("klinker").set_shader_parameter("umfaerben", Vector3(0.617, 0.485, 0.251))
	# Balken: eigenes Holz je Haus, Kantenlicht wie bisher
	var b: ShaderMaterial = mat.hol("balken_holz")
	var c := b.shader.code
	c = _ersetzen(c, "varying float zufall;", "varying float zufall;\nvarying flat float schicht;\nuniform sampler2DArray hoelzer : source_color, filter_linear_mipmap_anisotropic, repeat_enable;")
	c = _ersetzen(c, "void vertex() {", "void vertex() {\n\tint z = int(COLOR.a * 255.0 + 0.5);\n\tschicht = (z & 7) == 7 ? 0.0 : float(z >> 6) + 1.0;")
	c = _ersetzen(c, "vec3 a = texture(farbe, UV).rgb * COLOR.rgb;", "vec3 a = texture(hoelzer, vec3(UV, schicht)).rgb * COLOR.rgb;")
	_neu(b, c)
	b.set_shader_parameter("hoelzer", reihen["holz"][0])
	# Fensterläden und Türen aus gestrichenen Brettern
	for z in [["brett", ["laden", "laden_fern", "hoftor", "torblatt_rund", "torblatt_spitz"], 1.7], ["tuer", ["tuer", "tuer_fern", "tuerblatt", "portal", "bogentuer"], 1.0]]:
		var h: StandardMaterial3D = mat.hol("holz").duplicate()
		h.albedo_texture = fl._bild(t + "/haeuser_%s.png" % z[0], false)
		h.normal_texture = fl._bild(t + "/haeuser_%s_n.png" % z[0], true)
		h.uv1_scale = Vector3(1.0, z[2], 1.0)
		h.roughness = 0.62 if z[0] == "tuer" else 0.8
		for teil in z[1]:
			if not stadt_.teile.has(teil):
				continue
			var netz: ArrayMesh = stadt_.teile[teil]
			for i in netz.get_surface_count():
				if netz.surface_get_material(i) == mat.hol("holz"):
					netz.surface_set_material(i, h)
	var deko: ImageTexture = fl._bild(t + "/haeuser_fenster.png", false)
	for n in ["glas", "glasklar", "scheibe"]:
		_fenster(mat.hol(n), n, deko)
	var k: Node = load(t + "/werkzeug/haeuser.gd").new()
	k.stadt = stadt_
	k.karte_ = JSON.parse_string(FileAccess.get_file_as_string(t + "/haeuser.json"))
	k.daten = FileAccess.get_file_as_bytes(t + "/haeuser.bin")
	welt.add_child(k)
	k._process(0.0)


static func _reihe(t: String, n: String, anzahl: int, normal: bool) -> Texture2DArray:
	var l: Array[Image] = []
	for i in anzahl:
		var b := Image.load_from_file(t + "/haeuser_%s_%d%s.png" % [n, i, "_n" if normal else ""])
		b.convert(Image.FORMAT_RGB8 if normal else Image.FORMAT_RGBA8)
		b.generate_mipmaps(normal)
		b.compress(Image.COMPRESS_S3TC if normal else Image.COMPRESS_BPTC, Image.COMPRESS_SOURCE_GENERIC)
		l.append(b)
	var a := Texture2DArray.new()
	var f := a.create_from_images(l)
	assert(f == OK, "ZUSATZ haeuser.gd: Texturreihe " + n)
	return a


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
	assert(c.count(alt) == 1, "ZUSATZ haeuser.gd: Stelle fehlt: " + alt)
	return c.replace(alt, neu)


# Nur der Zweig für Wohnhäuser (Art 0), Schaufenster und Bleiglas bleiben unberührt
static func _fenster(m: ShaderMaterial, n: String, deko: Texture2D) -> void:
	var c := m.shader.code
	c = _ersetzen(c, "float h1(float n)", DEKO + "\nfloat h1(float n)")
	c = _ersetzen(c, "void vertex() {", "void vertex() {\n\thausnr = floor(COLOR.a * 255.0 + 0.5);")
	if n == "scheibe":
		var a := c.find("vec3 c = mix(vec3(0.085")
		var e := c.find("if (schau) {", a)
		assert(a > 0 and e > a)
		c = c.substr(0, a) + "vec3 c = vec3(0.0);\n\tfloat an = 1.0;\n\t" + c.substr(e)
		a = c.find("} else if (z1 > 0.28) {")
		e = c.find("\n\t}\n", a)
		assert(a > 0 and e > a)
		c = c.substr(0, a) + "} else {" + STUBE.replace("GARDINEN", "true") + c.substr(e)
	else:
		var a := c.find("if (art < 0.5) {") + 16
		var e := c.find("\n\t} else if (art < 1.5)", a)
		assert(a > 16 and e > a)
		c = c.substr(0, a) + STUBE.replace("GARDINEN", "gardinen") + c.substr(e)
	_neu(m, c)
	m.set_shader_parameter("deko", deko)


func _process(_d: float) -> void:
	for n in stadt.aktiv:
		if fertig.get(n) == stadt.aktiv[n] or not karte_.has(n):
			continue
		fertig[n] = stadt.aktiv[n]
		for mi in stadt.aktiv[n].find_children("*", "MeshInstance3D", true, false):
			var f = karte_[n].flaechen.get(String(mi.name))
			if f != null:
				_netz(mi.mesh, int(f[0]), int(f[1]))
		for mi in stadt.aktiv[n].find_children("*", "MultiMeshInstance3D", true, false):
			for typ in karte_[n].teile:
				var f: Array = karte_[n].teile[typ]
				if mi.multimesh.instance_count == int(f[1]) and mi.multimesh.mesh in [stadt.teile.get(typ), stadt.teile.get(typ + "_fern")]:
					var p: PackedFloat32Array = mi.multimesh.buffer
					for i in int(f[1]):
						p[i * 16 + 15] = daten[int(f[0]) + i] / 255.0
					mi.multimesh.buffer = p


# Deckkraft der Eckenfarbe direkt im Netz ändern, damit Fernstufen und Schattennetze erhalten bleiben
func _netz(netz: ArrayMesh, ab: int, anzahl: int) -> void:
	if netz.has_meta("haeuser"):
		return
	netz.set_meta("haeuser", true)
	var s := RenderingServer.mesh_get_surface(netz.get_rid(), 0)
	var p: PackedByteArray = s.attribute_data
	var schritt := p.size() / int(s.vertex_count)
	if int(s.vertex_count) != anzahl or p.size() % anzahl != 0:
		print("ZUSATZ haeuser.gd: Eckenzahl passt nicht, haeuserkarte.py neu laufen lassen")
		return
	for i in anzahl:
		p[i * schritt + 3] = daten[ab + i]
	netz.surface_update_attribute_region(0, 0, p)
