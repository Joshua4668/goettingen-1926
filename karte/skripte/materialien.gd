class_name Materialien
extends RefCounted
## Gemeinsame Materialien für Kacheln, Bauteile und Marktplatz, nach Namen.

const PFAD := "res://karte/material/%s.png"
const RAUHEIT := {
	"metall": 0.45, "bronze": 0.38, "schilder": 0.5, "schilder2": 0.5,
	"strschild": 0.35, "brett": 0.8, "tuer": 0.62, "rinde": 0.9
}
const OHNE_BILD := ["blatt", "licht"]
const SCHILDER := ["schilder", "schilder2", "strschild"]
const BILD := {"stoffhell": "stoff", "bronze": "metall"}
## Wandartige Flächen: [Ruhe 0..1, Tiefe der Normalmap, Rauheit, Meter je Kachel (wie TILE in
## der Werkstatt), Sockel 0..1, Wetterspuren 0..1]
const WAND := {
	"putz": [0.0, 0.7, 0.93, 3.2, 1.0, 1.0], "backstein": [0.0, 0.8, 0.88, 1.5, 0.5, 0.6],
	"klinker": [0.0, 0.7, 0.88, 1.5, 0.4, 0.5], "bruchstein": [0.0, 0.8, 0.88, 2.6, 0.3, 0.5],
	"sandstein": [0.0, 0.8, 0.88, 2.4, 0.4, 0.8], "ziegel": [0.0, 0.9, 0.80, 1.6, 0.0, 0.0],
	"schiefer": [0.0, 0.8, 0.70, 1.3, 0.0, 0.4]
}
## Davon mit mehreren Bildern übereinander, jedes Haus trägt ein anderes: [Bilder, Art in hauswand.gdshader]
const HAUSWAND := {
	"putz": ["haus_putz", 0], "backstein": ["haus_backstein", 1], "klinker": ["haus_backstein", 1],
	"ziegel": ["haus_ziegel", 2], "bruchstein": ["haus_bruchstein", 3]
}
const REIHE := "res://karte/material/%s.webp"

static var _fertig := {}


static func hol(n: String) -> Material:
	if _fertig.has(n):
		return _fertig[n]
	var m: Material
	if WAND.has(n):
		if HAUSWAND.has(n):
			m = _shader("hauswand")
			m.set_shader_parameter("farben", load(REIHE % HAUSWAND[n][0]))
			m.set_shader_parameter("normalen", load(REIHE % (HAUSWAND[n][0] + "_n")))
			m.set_shader_parameter("stoff", HAUSWAND[n][1])
			if n == "klinker":
				m.set_shader_parameter("umfaerben", Vector3(0.617, 0.485, 0.251))
		else:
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
			for t in ["pflaster", "platten", "kies"]:
				m.set_shader_parameter(t, load(PFAD % t))
				m.set_shader_parameter(t + "_n", load(PFAD % (t + "_n")))
			for t in ["rasen", "pflaster_gras", "pflaster_fahrt", "platten_alt", "strasse_karte", "strasse_spur"]:
				m.set_shader_parameter(t, load(PFAD % t))
			m.set_shader_parameter("moos", load(PFAD % "pflaster_moos"))
			m.set_shader_parameter("wellen", load(PFAD % "wasser_wellen"))
			m.set_shader_parameter("fluss", load(PFAD % "wasser_fluss"))
			var ort: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://karte/stadt/wasser.json"))
			m.set_shader_parameter("flussort", Vector3(ort.x, ort.z, ort.breite))
		"bodensaum", "saum":
			m = _shader(n)
		"balken_holz":
			m = _shader("hausbalken")
			m.set_shader_parameter("farbe", load(PFAD % "holz"))
			m.set_shader_parameter("hoelzer", load(REIHE % "haus_holz"))
		"balken_stein":
			m = _shader("balken")
			m.set_shader_parameter("farbe", load(PFAD % "stein"))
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
			m.set_shader_parameter("wohnung", n == "glas")
			m.set_shader_parameter("deko", load(PFAD % "gardinen"))
			m.set_shader_parameter("waren", load(PFAD % "waren"))
		"scheibe", "schauscheibe", "rundscheibe":
			m = _shader("scheibe")
			m.set_shader_parameter("gross", load(PFAD % "gras"))
			m.set_shader_parameter("schau", n == "schauscheibe")
			m.set_shader_parameter("deko", load(PFAD % "gardinen"))
			m.set_shader_parameter("waren", load(PFAD % "waren"))
		"innenwand", "dielen":
			m = _shader(n)
			m.set_shader_parameter("gross", load(PFAD % "gras"))
			m.set_shader_parameter("holz", load(PFAD % "holz"))
			if n == "innenwand":
				m.set_shader_parameter("streifen", load(PFAD % "tapete_streifen"))
				m.set_shader_parameter("blumen", load(PFAD % "tapete_blumen"))
		"kram":   # Fässer, Kisten, Bänke, Obst, Bücher: ein gemaltes Sammelblatt mit 4 x 4 Feldern
			var k := StandardMaterial3D.new()
			k.vertex_color_use_as_albedo = true
			k.roughness = 0.82
			k.metallic_specular = 0.35
			k.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
			k.albedo_texture = load(REIHE % "kram")
			k.normal_enabled = true
			k.normal_scale = 0.8
			k.normal_texture = load(REIHE % "kram_n")
			return k
		"wagen", "zunft", "kleinkram", "tiere", "hausrat":   # gemalte Bilder übereinander, gebaut von den gleichnamigen Skripten in werkstatt/gen
			m = _shader(n)
			m.set_shader_parameter("bilder", load(REIHE % n))
			m.set_shader_parameter("reliefs", load(REIHE % (n + "_n")))
		"markise":
			m = _shader(n)
			m.set_shader_parameter("bilder", load(REIHE % "hausrat"))
			m.set_shader_parameter("reliefs", load(REIHE % "hausrat_n"))
		"laub":
			m = _shader("laub")
		"blatt":
			m = _shader("laub")
			m.set_shader_parameter("kugel", 0.0)
			m.set_shader_parameter("wind", 0.6)
		"pflanze", "pflanze_ruhig", "blume":   # Bäume und Sträucher, Beete und Hecken, Blüten
			m = _shader("pflanze")
			m.set_shader_parameter("bild", load(PFAD % ("blumen" if n == "blume" else "pflanzen")))
			var w: Array = {"pflanze": [1.0, 1.0], "pflanze_ruhig": [0.6, 0.35], "blume": [0.3, 0.2]}[n]
			m.set_shader_parameter("wind", w[0])
			m.set_shader_parameter("flattern", w[1])
			if n == "blume":
				for q in [["kraft", 2.2], ["sorten", 3.0], ["eigen", 0.45]]:
					m.set_shader_parameter(q[0], q[1])
		"wasser":   # Pumpen, Tonnen, Tröge. Kanal und Teiche rechnet der Boden
			m = _shader("wasser_klein")
			m.set_shader_parameter("wellen", load(PFAD % "wasser_wellen"))
		"tuch":
			m = _shader("tuch")
			m.set_shader_parameter("farbe", load(PFAD % "stoff"))
		"pholz", "pmetall":
			m = _shader("pendel")
			m.set_shader_parameter("farbe", load(PFAD % ("holz" if n == "pholz" else "metall")))
			m.set_shader_parameter("metall", 0.0 if n == "pholz" else 1.0)
		"rauch":
			m = _shader("rauch")
		"dampf":
			m = _shader("rauch")
			for p in [["hoch", 2.2], ["gross", 0.7], ["klein", 0.18], ["tempo", 0.22], ["dicht", 0.35], ["anzahl", 6.0]]:
				m.set_shader_parameter(p[0], p[1])
		"vogel":
			m = _shader("vogel")
		"laternenglas", "laternenscheibe":   # innen glühendes Glas und Kerze, davor die dünne Scheibe. An und aus macht stadt.gd
			m = _shader("laterne" if n == "laternenglas" else "laternenscheibe")
			m.set_shader_parameter("bild", load(PFAD % "laternenglas"))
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
		var bild: String = BILD.get(n, n)
		m.albedo_texture = load(PFAD % bild)
		if bild not in SCHILDER:
			m.normal_enabled = true
			m.normal_scale = 0.6
			m.normal_texture = load(PFAD % (bild + "_n"))
	match n:
		"rinde":
			m.albedo_color = Color(1.45, 1.38, 1.28)   # das Bild ist dunkler als das alte Holz
			m.metallic_specular = 0.3
			m.normal_scale = 0.8
		"brett":
			m.uv1_scale = Vector3(1.0, 1.7, 1.0)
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
