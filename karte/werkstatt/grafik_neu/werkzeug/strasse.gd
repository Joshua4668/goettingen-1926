extends Node
# Belebt Straßen, Plätze und Gehwege, nur in der laufenden Szene: ZUSATZ=strasse.gd (läuft nach flaechen.gd).
# Belag, Wagenspuren, Fugengras und Pfützen rechnet der Boden-Shader aus strasse_karte.png und strasse_spur.png,
# Laub, Stroh, Deckel und Halme liegen als MultiMesh auf den Kacheln (strasse.json, strasse.bin). Standorte: strassenkarte.py

var stadt: Node
var ordner: String
var kopf := {}
var stoffe := []
var netze := []
var fertig := {}


static func _bild(p: String) -> ImageTexture:
	var i := Image.load_from_file(p)
	i.generate_mipmaps()
	i.compress(Image.COMPRESS_BPTC, Image.COMPRESS_SOURCE_GENERIC)
	return ImageTexture.create_from_image(i)


static func _tausch(c: String, alt: String, neu: String) -> String:
	assert(c.count(alt) == 1, "Stelle im Boden-Shader fehlt: " + alt)
	return c.replace(alt, neu)


static func anwenden(_welt: Node3D, _karte, st: Node, t: String) -> void:
	_boden(t)
	var k: Node = load(t + "/werkzeug/strasse.gd").new()
	k.stadt = st
	k.ordner = t
	st.add_child(k)


static func _boden(t: String) -> void:
	var b: ShaderMaterial = load("res://karte/skripte/materialien.gd").hol("boden")
	var werte := {}
	for p in b.shader.get_shader_uniform_list():
		werte[p.name] = b.get_shader_parameter(p.name)
	var c := b.shader.code
	c = _tausch(c, "varying vec3 welt;", """uniform sampler2D st_gras : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D st_fahrt : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D st_platten : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D st_karte : filter_linear_mipmap, repeat_disable;
uniform sampler2D st_spur : filter_linear, repeat_disable;
uniform vec3 st_lage;
varying vec3 welt;""")
	# Nur lesen, was man an dieser Stelle sieht: Pflaster nicht unter Asphalt, Rasen oder Gehweg
	c = _tausch(c, "vec3 c = mix(mix(texture(reihen, u1).rgb, texture(bogen, u1).rgb, mo), mix(texture(reihen, u2).rgb, texture(bogen, u2).rgb, mo), dr);", """vec2 gx = dFdx(q) / 2.4;
	vec2 gy = dFdy(q) / 2.4;
	bool steine = as < 0.99 && COLOR.r < 0.85 && COLOR.g < 0.60;
	vec3 c = vec3(0.2);
""")
	c = _tausch(c, "vec3 n1 = texture(reihen_n, u1).rgb;", """vec2 sk = (p - st_lage.xy) / st_lage.z;
	vec4 karte = texture(st_karte, sk);
	vec2 sp = textureLod(st_spur, sk, 0.0).rg;
	float r1 = texture(gras, p / 9.7 + 0.17).g;
	float r2 = texture(gras, p.yx / 3.3 + 0.61).g;
	// zwei Radspuren, leicht schlingernd und stellenweise verwischt, daneben eine schwächere ältere
	float ab = (sp.r - 0.5) * 8.0 + (textureLod(gras, p / 43.0, 5.0).g - 0.24) * 3.0;
	float rad = 1.0 - smoothstep(0.08, 0.22, abs(abs(ab) - 0.70) + (r2 - 0.24) * 0.12);
	rad = max(rad, 0.6 - 0.6 * smoothstep(0.04, 0.13, abs(abs(ab - 0.55) - 0.70)));
	rad *= sp.g * smoothstep(0.17, 0.26, textureLod(gras, p / 21.0 + 0.7, 4.0).g) * (0.75 + r1);
	float sg = smoothstep(0.22, 0.46, karte.r + (r1 - 0.24) * 0.9 + (r2 - 0.24) * 0.5) * (1.0 - rad);
	float sf = clamp(smoothstep(0.35, 0.85, karte.g + (r1 - 0.24) * 0.8) * 0.85 + rad * 0.6, 0.0, 1.0);
	if (steine) {
		vec2 u3 = dr < 0.5 ? u1 : u2;
		if ((1.0 - sf) * (1.0 - sg) > 0.02) {   // das Grundpflaster nur, wo es nicht ganz überdeckt ist
			vec3 a = vec3(0.0);
			vec3 b = vec3(0.0);
			if (mo < 0.98) { a = textureGrad(reihen, u3, gx, gy).rgb; }
			if (mo > 0.02) { b = textureGrad(bogen, u3, gx, gy).rgb; }
			c = mix(a, b, smoothstep(0.02, 0.98, mo));
		}
		if (sf > 0.02 && sg < 0.98) { c = mix(c, textureGrad(st_fahrt, u3, gx, gy).rgb, sf); }
		if (sg > 0.02) { c = mix(c, textureGrad(st_gras, u3, gx, gy).rgb, sg); }
		c *= 1.0 - 0.24 * rad;
	}
	vec3 n1 = vec3(0.5, 0.5, 1.0);
	if (steine && dr < 0.99) { n1 = textureGrad(reihen_n, u1, gx, gy).rgb; }""")
	c = _tausch(c, "vec3 n2 = texture(reihen_n, u2).rgb;", """vec3 n2 = vec3(0.5, 0.5, 1.0);
	if (steine && dr > 0.01) { n2 = textureGrad(reihen_n, u2, -gx, -gy).rgb; }""")
	c = _tausch(c, "	n = mix(n, texture(asphalt_n", """	// Flicken im Asphalt: andere Tönung mit dünner Teernaht am Rand
	float fl = textureLod(gras, p / 95.0 + 0.45, 3.5).g;
	float fb = max(fwidth(fl), 0.0004);
	float naht = (1.0 - smoothstep(0.0008, 0.0008 + fb * 1.5, abs(fl - 0.36))) * (1.0 - smoothstep(12.0, 30.0, -VERTEX.z));
	c *= mix(1.0, mix(1.0, 1.15, smoothstep(0.358, 0.362, fl)) * (1.0 - 0.32 * naht), as);
	n = mix(n, texture(asphalt_n""")
	# Asphalt: wärmer und heller, am Rand sandig, in den Radspuren glatt gefahren
	c = _tausch(c, "* vec3(1.14, 1.05, 0.92), as);", """* mix(vec3(1.62, 1.42, 1.17), vec3(1.86, 1.58, 1.22), smoothstep(0.16, 0.36, r1)) * mix(vec3(1.0), vec3(1.22, 1.14, 0.98), clamp(karte.r * 0.9 + (r2 - 0.24), 0.0, 1.0)) * (1.0 - 0.30 * rad) * (1.0 + 0.16 * sp.g * (1.0 - smoothstep(0.1, 0.45, abs(ab)))), as);""")
	c = _tausch(c, "c = mix(c, ruhig(platten, p / 2.6, ru), fp);", """if (fp > 0.0) {
		float pn = smoothstep(0.17, 0.30, r1 + karte.r * 0.12);
		c = mix(c, mix(ruhig(platten, p / 2.6, ru), textureGrad(st_platten, p / 2.6, dFdx(p) / 2.6, dFdy(p) / 2.6).rgb, pn), fp);
	}""")
	c = _tausch(c, "ALBEDO = c;", """// Pfützen: erst ein feuchter Rand, dann stehendes Wasser zwischen den Steinen
	float pf = karte.b + (r2 - 0.24) * 0.9 + (r1 - 0.26) * 0.5 + (0.30 - dot(c, vec3(0.33))) * 0.40;
	float trocken = (1.0 - fg) * (1.0 - fw);
	float feucht = smoothstep(0.24, 0.42, pf) * step(0.05, karte.b) * trocken;
	pf = smoothstep(0.40, 0.44, pf) * step(0.05, karte.b) * trocken;
	c *= mix(vec3(1.0), vec3(0.62, 0.58, 0.54), feucht);
	c = mix(c, mix(c * 0.4, vec3(0.80, 0.78, 0.74), 0.55), pf);
	n = mix(n, vec3(0.5, 0.5, 1.0), pf);
	ALBEDO = c;""")
	c = _tausch(c, "ROUGHNESS = mix(mix(0.78, 0.95, max(fg, ki)), 0.08, fw);", """ROUGHNESS = mix(mix(mix(0.78, 0.95, max(fg, ki)), 0.08, fw), 0.55, feucht);
	ROUGHNESS = mix(ROUGHNESS, 0.05, pf);
	METALLIC = 0.6 * pf;
	SPECULAR = mix(0.5, 0.9, pf);""")
	var s := Shader.new()
	s.code = c
	b.shader = s
	for p in werte:
		b.set_shader_parameter(p, werte[p])
	for p in [["asphalt", "strasse_asphalt"], ["st_gras", "strasse_pflaster_gras"], ["st_fahrt", "strasse_pflaster_fahrt"], ["st_platten", "strasse_platten"], ["st_karte", "strasse_karte"]]:
		b.set_shader_parameter(p[0], _bild(t + "/" + p[1] + ".png"))
	var i := Image.load_from_file(t + "/strasse_spur.png")
	i.convert(Image.FORMAT_RG8)
	b.set_shader_parameter("st_spur", ImageTexture.create_from_image(i))


func _ready() -> void:
	var j: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(ordner + "/strasse.json"))
	var l: Array = j.lage
	load("res://karte/skripte/materialien.gd").hol("boden").set_shader_parameter("st_lage", Vector3(l[0], l[1], l[2]))
	for k in j.kacheln:
		kopf[k.n] = k
	var flach := Shader.new()
	flach.code = FileAccess.get_file_as_string(ordner + "/werkzeug/strasse.gdshader")
	for p in [["strasse_details", 4.0, 0.0, 0.0], ["strasse_deckel", 3.0, 20.0, 0.6]]:
		var m := ShaderMaterial.new()
		m.shader = flach
		m.set_shader_parameter("bild", _bild(ordner + "/" + p[0] + ".png"))
		m.set_shader_parameter("felder", p[1])
		m.set_shader_parameter("erstes", p[2])
		m.set_shader_parameter("glanz", p[3])
		stoffe.append(m)
	var h := ShaderMaterial.new()
	h.shader = Shader.new()
	h.shader.code = FileAccess.get_file_as_string(ordner + "/werkzeug/strasse_halme.gdshader")
	stoffe.append(h)
	var q := PlaneMesh.new()
	q.size = Vector2.ONE
	netze = [q, q, _bueschel()]


## Ein Büschel aus elf gebogenen Halmen, rund 1 m groß, die Standorte verkleinern es
func _bueschel() -> ArrayMesh:
	var z := RandomNumberGenerator.new()
	z.seed = 1926
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 11:
		var a := i * 2.4 + z.randf() * 0.5
		var r := Vector3(cos(a), 0.0, sin(a))
		var s := Vector3(-r.z, 0.0, r.x) * 0.055
		var fuss := r * z.randf_range(0.02, 0.28)
		var hoch := z.randf_range(0.55, 1.0)
		var mitte := fuss + r * 0.14 + Vector3.UP * hoch * 0.6
		var spitze := fuss + r * z.randf_range(0.3, 0.6) + Vector3.UP * hoch
		for e in [[fuss - s, 0.0], [fuss + s, 0.0], [mitte - s * 0.8, 0.6], [mitte - s * 0.8, 0.6], [fuss + s, 0.0], [mitte + s * 0.8, 0.6], [mitte - s * 0.8, 0.6], [mitte + s * 0.8, 0.6], [spitze, 1.0]]:
			st.set_normal(Vector3.UP)
			st.set_uv(Vector2(0.5, e[1]))
			st.add_vertex(e[0])
	return st.commit()


func _process(_d: float) -> void:
	for n in fertig.keys():
		if not stadt.aktiv.has(n):
			fertig.erase(n)
	var bild := Engine.get_process_frames()
	for n in stadt.aktiv:
		if kopf.has(n) and fertig.get(n) != stadt.aktiv[n]:
			fertig[n] = stadt.aktiv[n]
			_legen(kopf[n], stadt.aktiv[n])
			if bild > 300:
				return   # beim Gehen höchstens eine Kachel je Bild


func _legen(k: Dictionary, w: Node) -> void:
	var f := FileAccess.open(ordner + "/strasse.bin", FileAccess.READ)
	f.seek(int(k.o))
	var summe := int(k.a[0]) + int(k.a[1]) + int(k.a[2])
	var alle := f.get_buffer(int(k.l)).decompress(summe * 64, FileAccess.COMPRESSION_DEFLATE).to_float32_array()
	var o := 0
	for i in 3:
		var n := int(k.a[i])
		if n == 0:
			continue
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_custom_data = true
		mm.mesh = netze[i]
		mm.instance_count = n
		mm.buffer = alle.slice(o, o + n * 16)
		o += n * 16
		var m := MultiMeshInstance3D.new()
		m.multimesh = mm
		m.material_override = stoffe[i]
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		m.visibility_range_end = [95.0, 135.0, 88.0][i]   # gemessen zur Kachelmitte, die Teile selbst blenden vorher aus
		m.sorting_offset = [0.2, 0.0, 0.0][i]
		w.add_child(m)
