class_name Materialien
extends RefCounted
## Gemeinsame Materialien für Kacheln, Bauteile und Marktplatz, nach Namen.

const PFAD := "res://karte/material/%s.png"
const RAUHEIT := {
	"wasser": 0.05, "metall": 0.45, "bronze": 0.38, "schilder": 0.5, "schilder2": 0.5,
	"strschild": 0.35
}
const OHNE_BILD := ["blatt", "wasser", "licht"]
const SCHILDER := ["schilder", "schilder2", "strschild"]
const NEUTRAL := ["stoff", "stoffhell", "metall", "bronze"]
## Wandartige Flächen: [Ruhe 0..1, Tiefe der Normalmap, Rauheit, Meter je Kachel (wie TILE in
## der Werkstatt), Sockel 0..1, Wetterspuren 0..1]
const WAND := {
	"putz": [0.0, 0.7, 0.93, 3.2, 1.0, 1.0], "backstein": [0.50, 0.8, 0.88, 1.5, 0.5, 0.6],
	"klinker": [0.55, 0.7, 0.88, 1.5, 0.4, 0.5], "bruchstein": [0.45, 0.8, 0.88, 2.6, 0.3, 0.5],
	"sandstein": [0.35, 0.8, 0.88, 2.4, 0.4, 0.8], "ziegel": [0.18, 0.9, 0.80, 1.6, 0.0, 0.0],
	"schiefer": [0.25, 0.8, 0.70, 1.3, 0.0, 0.4]
}

static var _fertig := {}


static func hol(n: String) -> Material:
	if _fertig.has(n):
		return _fertig[n]
	var m: Material
	if WAND.has(n):
		m = _shader("wand")
		m.set_shader_parameter("farbe", load(PFAD % n))
		m.set_shader_parameter("normale", load(PFAD % (n + "_n")))
		m.set_shader_parameter("gross", load(PFAD % "gras"))
		m.set_shader_parameter("ruhe", WAND[n][0])
		m.set_shader_parameter("tiefe", WAND[n][1])
		m.set_shader_parameter("rauheit", WAND[n][2])
		m.set_shader_parameter("kachel", WAND[n][3])
		m.set_shader_parameter("sockel", WAND[n][4])
		m.set_shader_parameter("wetter", WAND[n][5])
	else:
		m = _besonders(n)
	if m == null:
		m = _standard(n)
	_fertig[n] = m
	return m


static func _shader(n: String) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://karte/shader/%s.gdshader" % n)
	return m


static func _besonders(n: String) -> Material:
	var m: ShaderMaterial
	match n:
		"boden":
			m = _shader("boden")
			m.set_shader_parameter("gras", load(PFAD % "gras"))
			for t in ["pflaster", "platten", "reihen", "bogen", "asphalt", "kies"]:
				m.set_shader_parameter(t, load(PFAD % t))
				m.set_shader_parameter(t + "_n", load(PFAD % (t + "_n")))
		"bodensaum", "saum":
			m = _shader(n)
		"balken_holz", "balken_stein":
			m = _shader("balken")
			m.set_shader_parameter("farbe", load(PFAD % n.trim_prefix("balken_")))
			if n == "balken_stein":
				m.set_shader_parameter("groesse", 2.0)
				m.set_shader_parameter("kantenfarbe", Vector3(1.35, 1.35, 1.25))
				m.set_shader_parameter("kantenstaerke", 0.45)
		"balken_schnitz":
			m = _shader("schnitz")
			m.set_shader_parameter("farbe", load(PFAD % "schnitz"))
		"glas", "schauglas", "bleiglas", "glasklar":
			m = _shader("fenster")
			m.set_shader_parameter("gross", load(PFAD % "gras"))
			m.set_shader_parameter("art", {"glas": 0.0, "schauglas": 1.0, "bleiglas": 2.0, "glasklar": 0.0}[n])
			m.set_shader_parameter("gardinen", n == "glas")
		"scheibe", "schauscheibe":
			m = _shader("scheibe")
			m.set_shader_parameter("gross", load(PFAD % "gras"))
			m.set_shader_parameter("schau", n == "schauscheibe")
		"innenwand", "dielen":
			m = _shader(n)
			m.set_shader_parameter("gross", load(PFAD % "gras"))
			m.set_shader_parameter("holz", load(PFAD % "holz"))
		"laub":
			m = _shader("laub")
		"blatt":
			m = _shader("laub")
			m.set_shader_parameter("kugel", 0.0)
			m.set_shader_parameter("wind", 0.6)
		"tuch":
			m = _shader("tuch")
			m.set_shader_parameter("farbe", load(PFAD % "neutral"))
		"pholz", "pmetall":
			m = _shader("pendel")
			m.set_shader_parameter("farbe", load(PFAD % ("holz" if n == "pholz" else "neutral")))
			m.set_shader_parameter("metall", 0.0 if n == "pholz" else 1.0)
		"rauch":
			m = _shader("rauch")
		"dampf":
			m = _shader("rauch")
			for p in [["hoch", 2.2], ["gross", 0.7], ["klein", 0.18], ["tempo", 0.22], ["dicht", 0.35], ["anzahl", 6.0]]:
				m.set_shader_parameter(p[0], p[1])
		"vogel":
			m = _shader("vogel")
		"wirbel":
			m = _shader("wirbel")
	return m


static func _standard(n: String) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.resource_name = n
	m.vertex_color_use_as_albedo = n != "stoffhell"
	m.roughness = RAUHEIT.get(n, 0.88)
	m.metallic_specular = 0.35
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	if n == "stoffhell":
		m.albedo_color = Color(0.95, 0.91, 0.82)
	if n in OHNE_BILD:
		if n == "licht":
			m.emission_enabled = true
			m.emission = Color(1.0, 0.72, 0.40)
			m.emission_energy_multiplier = 0.8
	else:
		var bild: String = "neutral" if n in NEUTRAL else n
		m.albedo_texture = load(PFAD % bild)
		if bild not in SCHILDER:
			m.normal_enabled = true
			m.normal_scale = 0.6
			m.normal_texture = load(PFAD % (bild + "_n"))
	if n in ["metall", "bronze"]:
		m.metallic = 0.45
	if n in ["stoff", "stoffhell"] or n in SCHILDER:
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
	return m


static func anwenden(wurzel: Node) -> void:
	for mi: MeshInstance3D in wurzel.find_children("*", "MeshInstance3D", true, false):
		for i in mi.mesh.get_surface_count():
			var alt := mi.mesh.surface_get_material(i)
			if alt:
				mi.set_surface_override_material(i, hol(alt.resource_name))
				if alt.resource_name == "bodensaum":
					mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
