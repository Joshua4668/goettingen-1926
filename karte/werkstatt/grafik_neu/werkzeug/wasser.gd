extends RefCounted
# Test: Gänseliesel nah am Original, sprudelnder Brunnen und bewegtes Wasser in der ganzen Stadt. ZUSATZ=wasser.gd, nach strasse.gd nennen.
# Bauteile aus brunnen.glb/brunnen.json (brunnen.py), Strömung und Wellen aus wasser*.png/wasser.json (wasserkarte.py). Ändert nur die laufende Szene.
# NUR=wasser oder NUR=brunnen schaltet zum Messen den anderen Teil ab.

const ALTE_TEILE := ["brunnen_bronze", "brunnen_metall", "brunnen_blatt", "brunnen_wasser"]
const MITTE := Vector3(-2.0, 0.0, 16.24)   # Brunnenmitte in markt.glb

# Steht am Anfang des Boden-Shaders
const KOPF := """
uniform sampler2D wellen : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D fluss : filter_linear, repeat_disable;
uniform vec3 flussort;
global uniform float abend;
varying vec3 welt;
"""

# Ersetzt die beiden alten Zeilen "float w = ..." und "c = mix(c, vec3(0.10, 0.21, 0.21) ..."
const WASSER := """
	vec2 wn = vec2(0.0);
	float wschaum = 0.0;
	vec2 wx = dFdx(p);
	vec2 wy = dFdy(p);
	if (fw > 0.001) {
		vec3 fl = textureLod(fluss, (p - flussort.xy) / flussort.z, 0.0).rgb;
		vec2 stroem = (fl.rg * 2.0 - 1.0) * step(0.02, abs(fl.r - 0.5) + abs(fl.g - 0.5));
		float zieht = length(stroem);
		float t1 = fract(TIME * 0.16);
		float t2 = fract(TIME * 0.16 + 0.5);
		vec2 lauf = stroem * 3.6;   // Strömung: zwei versetzte Durchläufe, ineinander geblendet
		vec3 a1 = textureGrad(wellen, (p - lauf * t1) / 4.6, wx / 4.6, wy / 4.6).rgb;
		vec3 a2 = textureGrad(wellen, (p - lauf * t2) / 4.6 + 0.37, wx / 4.6, wy / 4.6).rgb;
		vec3 a = mix(a1, a2, abs(t1 * 2.0 - 1.0));
		vec3 b1 = textureGrad(wellen, p.yx / 7.3 + vec2(0.020, -0.013) * TIME, wx.yx / 7.3, wy.yx / 7.3).rgb;
		vec3 b2 = textureGrad(wellen, p / 2.1 - vec2(0.031, 0.022) * TIME, wx / 2.1, wy / 2.1).rgb;
		wn = (a.rg - 0.5) * mix(0.16, 0.26, zieht) + (b1.gr - 0.5) * 0.16 + (b2.rg - 0.5) * 0.08;
		float hoehe = a.b * 0.55 + b1.b * 0.45;
		float ufer = clamp(fl.b * 1.5 - 0.10 + (hoehe - 0.5) * 0.25, 0.0, 1.0);
		vec3 tief = mix(vec3(0.115, 0.135, 0.075), vec3(0.018, 0.052, 0.050), smoothstep(0.0, 0.75, ufer));
		tief *= 0.85 + 0.5 * (hoehe - 0.3);
		// Saum: helle, atmende Linie am Ufer und dünne Schlieren in der Strömung
		float rand = COLOR.b + (hoehe - 0.5) * 0.10 + 0.012 * sin(TIME * 0.9 + p.x * 0.7 + p.y * 0.5);
		wschaum = smoothstep(0.50, 0.545, rand) * (1.0 - smoothstep(0.555, 0.64, rand)) * smoothstep(0.38, 0.62, b2.b) * 0.55;
		wschaum += zieht * smoothstep(0.70, 0.86, a.b) * smoothstep(0.45, 0.65, b2.b) * 0.10;
		c = mix(c, mix(tief, vec3(0.50, 0.56, 0.50), wschaum), fw);
	}
"""

const NORMALE := """NORMAL_MAP = n;
	if (fw > 0.001) {
		float wfern = mix(1.0, 0.45, smoothstep(12.0, 70.0, -VERTEX.z));
		vec3 wo = normalize((VIEW_MATRIX * vec4(normalize(vec3(-wn.x * wfern, 1.0, -wn.y * wfern)), 0.0)).xyz);
		NORMAL = normalize(mix(NORMAL, wo, fw));
	}"""


static func anwenden(welt: Node3D, karte: Node, stadt: Node, t: String) -> void:
	var nur := OS.get_environment("NUR")
	var f = load(t + "/werkzeug/flaechen.gd")
	var wellen: ImageTexture = f._bild(t + "/wasser_wellen.png", false)
	if nur != "brunnen":
		_boden(t, wellen)
		_klein(karte, stadt, t, wellen)
		_umland(karte, wellen)
	if nur != "wasser":
		_brunnen(karte, t, wellen)


static func _ersetzen(c: String, alt: String, neu: String) -> String:
	assert(c.count(alt) == 1, "Nicht genau einmal im Shader: " + alt)
	return c.replace(alt, neu)


static func _tauschen(m: ShaderMaterial, code: String) -> void:
	var werte := {}
	for p in m.shader.get_shader_uniform_list():
		werte[p.name] = m.get_shader_parameter(p.name)
	var s := Shader.new()
	s.code = code
	m.shader = s
	for p in werte:
		m.set_shader_parameter(p, werte[p])


static func _boden(t: String, wellen: Texture2D) -> void:
	var m: ShaderMaterial = load("res://karte/skripte/materialien.gd").hol("boden")
	var c: String = m.shader.code
	c = _ersetzen(c, "varying vec3 welt;", KOPF if not c.contains("global uniform float abend") else KOPF.replace("global uniform float abend;\n", ""))
	c = _ersetzen(c, "	float w = sin(p.x * 2.1 + TIME * 0.9) * sin(p.y * 1.7 - TIME * 0.7);\n", "")
	c = _ersetzen(c, "	c = mix(c, vec3(0.10, 0.21, 0.21) + 0.02 * w, fw);\n", WASSER)
	c = _ersetzen(c, "NORMAL_MAP = n;", NORMALE)
	var i := c.find("NORMAL_MAP_DEPTH = ")
	var j := c.find(";", i)
	assert(i > 0 and j > i)
	c = c.substr(0, j) + " * (1.0 - fw)" + c.substr(j)
	i = c.find("	ROUGHNESS = ")
	j = c.find(";", i)
	assert(i > 0 and j > i)
	c = c.substr(0, j + 1) + "\n	ROUGHNESS = mix(ROUGHNESS, 0.07 + 0.5 * wschaum, fw);\n	SPECULAR = mix(0.5, 0.6, fw);" + c.substr(j + 1)
	_tauschen(m, c)
	var ort: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(t + "/wasser.json"))
	m.set_shader_parameter("wellen", wellen)
	var i2 := Image.load_from_file(t + "/wasser_fluss.png")
	m.set_shader_parameter("fluss", ImageTexture.create_from_image(i2))
	m.set_shader_parameter("flussort", Vector3(ort.x, ort.z, ort.breite))


# Pumpen, Regentonnen, Tröge: neues gemeinsames Material "wasser"
static func _klein(karte: Node, stadt: Node, t: String, wellen: Texture2D) -> void:
	var mat = load("res://karte/skripte/materialien.gd")
	var alt: Material = mat.hol("wasser")
	var neu := ShaderMaterial.new()
	neu.shader = Shader.new()
	neu.shader.code = FileAccess.get_file_as_string(t + "/werkzeug/wasser_klein.gdshader")
	neu.set_shader_parameter("wellen", wellen)
	mat._fertig["wasser"] = neu
	var n := 0
	for name in stadt.teile:
		var netz: ArrayMesh = stadt.teile[name]
		for s in netz.get_surface_count():
			if netz.surface_get_material(s) == alt:
				netz.surface_set_material(s, neu)
				n += 1
	for mi: MeshInstance3D in karte.find_children("*", "MeshInstance3D", true, false):
		for s in mi.get_surface_override_material_count():
			if mi.get_surface_override_material(s) == alt:
				mi.set_surface_override_material(s, neu)
	print("ZUSATZ Wasser in ", n, " Bauteilen")


# Umland: Wasser ist dort nur dunkles Blaugrün in der Eckenfarbe
static func _umland(karte: Node, wellen: Texture2D) -> void:
	var fertig := {}
	for g in karte.find_children("*", "GeometryInstance3D", true, false):
		var m: ShaderMaterial = g.material_override as ShaderMaterial
		if m == null or fertig.has(m) or not m.shader.resource_path.ends_with("umland.gdshader"):
			continue
		fertig[m] = true
		var c := _ersetzen(m.shader.code, "varying vec3 welt;", "uniform sampler2D wellen : filter_linear_mipmap_anisotropic, repeat_enable;\nvarying vec3 welt;")
		c = _ersetzen(c, "exp(VERTEX.z / 260.0));\n", """exp(VERTEX.z / 260.0));
		float nass = smoothstep(0.0, 0.022, COLOR.b - COLOR.r);
		if (nass > 0.0) {
			vec2 wh = texture(wellen, welt.xz / 9.0 + vec2(0.014, 0.010) * TIME).rg + texture(wellen, welt.zx / 14.0 - vec2(0.009, 0.013) * TIME).rg - 1.0;
			NORMAL = normalize(mix(NORMAL, (VIEW_MATRIX * vec4(normalize(vec3(-wh.x * 0.10, 1.0, -wh.y * 0.10)), 0.0)).xyz, nass));
			c = mix(c, vec3(0.018, 0.052, 0.050), nass);
			ROUGHNESS = mix(0.92, 0.10, nass);
			SPECULAR = mix(0.2, 0.6, nass);
		}
""")
		_tauschen(m, c)
		m.set_shader_parameter("wellen", wellen)
	assert(fertig.size() > 0)


static func _stoff(t: String, datei: String) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = Shader.new()
	m.shader.code = FileAccess.get_file_as_string(t + "/werkzeug/" + datei + ".gdshader")
	return m


static func _brunnen(karte: Node, t: String, wellen: Texture2D) -> void:
	var eltern: Node3D
	for mi: MeshInstance3D in karte.find_children("brunnen_*", "MeshInstance3D", true, false):
		if String(mi.name) in ALTE_TEILE:
			eltern = mi.get_parent()
			mi.visible = false
	assert(eltern != null)
	var f = load(t + "/werkzeug/flaechen.gd")
	var steinbild: ImageTexture = f._bild(t + "/stein.png", false)
	var stoffe := {}
	for n in [["bronze", 0.0], ["eisen", 1.0], ["schale", 2.0]]:
		var m := _stoff(t, "brunnen_bronze")
		if n[0] == "eisen":   # sonst körniger Halbschatten der Blätter auf den dünnen Stäben
			m.shader.code = m.shader.code.replace("shader_type spatial;", "shader_type spatial;\nrender_mode shadows_disabled;")
		m.set_shader_parameter("art", n[1])
		m.set_shader_parameter("fleck", load("res://karte/material/gras.png"))
		m.set_shader_parameter("stein", steinbild)
		stoffe[n[0]] = m
	stoffe["strahl"] = _stoff(t, "brunnen_strahl")
	var daten: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(t + "/brunnen.json"))
	for n in ["oben", "unten"]:
		var m := _stoff(t, "brunnen_spiegel")
		m.set_shader_parameter("wellen", wellen)
		var liste := PackedVector3Array()
		for s in daten.strahlen:
			if is_equal_approx(s.y, daten[n]):
				liste.append(Vector3(s.x, s.z, s.stark))
		m.set_shader_parameter("anzahl", liste.size())
		liste.resize(12)
		m.set_shader_parameter("treffer", liste)
		stoffe["spiegel_" + n] = m
	var d := GLTFDocument.new()
	var z := GLTFState.new()
	assert(d.append_from_file(t + "/brunnen.glb", z) == OK)
	var szene := d.generate_scene(z)
	var wurzel := Node3D.new()
	wurzel.name = "Gaenseliesel"
	eltern.add_child(wurzel)
	wurzel.position = MITTE
	for k in szene.find_children("*", "", true, false):
		if not (k is MeshInstance3D or k is ImporterMeshInstance3D):
			continue
		var n := String(k.name)
		var mi := MeshInstance3D.new()
		mi.name = n
		mi.mesh = k.mesh if k is MeshInstance3D else k.mesh.get_mesh()
		mi.material_override = stoffe[n if n.begins_with("spiegel") else n.trim_suffix("_fern").replace("figur", "bronze")]
		mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		wurzel.add_child(mi)
		if n in ["figur", "eisen"]:
			mi.visibility_range_end = 26.0
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF   # den Schatten wirft das einfache Netz
		elif n.ends_with("_fern"):
			mi.visibility_range_begin = 26.0
			var sch: MeshInstance3D = mi.duplicate()
			sch.visibility_range_begin = 0.0
			sch.visibility_range_end = 26.0
			sch.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
			wurzel.add_child(sch)
		elif n == "strahl" or n.begins_with("spiegel"):
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mi.visibility_range_end = 140.0
	szene.free()
	wurzel.add_child(_spritzer(t, daten))


# Ein einziger Partikelknoten für alle Einschlagstellen
static func _spritzer(t: String, daten: Dictionary) -> GPUParticles3D:
	var bild := Image.create(daten.strahlen.size(), 1, false, Image.FORMAT_RGBF)
	for i in daten.strahlen.size():
		var s: Dictionary = daten.strahlen[i]
		bild.set_pixel(i, 0, Color(s.x, s.y + 0.01, s.z))
	var p := ParticleProcessMaterial.new()
	p.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_POINTS
	p.emission_point_texture = ImageTexture.create_from_image(bild)
	p.emission_point_count = daten.strahlen.size()
	p.direction = Vector3.UP
	p.spread = 38.0
	p.initial_velocity_min = 0.5
	p.initial_velocity_max = 1.5
	p.gravity = Vector3(0, -9.8, 0)
	p.scale_min = 0.5
	p.scale_max = 1.3
	var q := QuadMesh.new()
	q.size = Vector2(0.013, 0.016)
	q.material = _stoff(t, "brunnen_tropfen")
	var g := GPUParticles3D.new()
	g.name = "Spritzer"
	g.amount = 170
	g.lifetime = 0.26
	g.process_material = p
	g.draw_pass_1 = q
	g.visibility_aabb = AABB(Vector3(-2.6, 1.4, -2.6), Vector3(5.2, 2.0, 5.2))
	g.visibility_range_end = 40.0
	g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return g
