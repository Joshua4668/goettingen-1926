extends Node3D
## Gänseliesel und Marktbrunnen: Figur, Laube, Schale, Wasserstrahlen und Spritzer. Becken, Stufen und Pfeiler bleiben in markt.glb.
## Bauteile: brunnen.glb und brunnen.json (karte/werkstatt/grafik_neu/werkzeug/brunnen.py). Kind des Marktplatzes.

const ALTE_TEILE := ["brunnen_bronze", "brunnen_metall", "brunnen_blatt", "brunnen_wasser"]
const MITTE := Vector3(-2.0, 0.0, 16.24)   # Brunnenmitte in markt.glb


func _ready() -> void:
	position = MITTE
	for n in ALTE_TEILE:
		get_parent().find_child(n, true, false).visible = false
	var wellen: Texture2D = load("res://karte/material/wasser_wellen.png")
	var stoffe := {}
	for n in [["bronze", 0.0], ["eisen", 1.0], ["schale", 2.0]]:
		var m := _stoff("brunnen_eisen" if n[0] == "eisen" else "brunnen_bronze")
		m.set_shader_parameter("art", n[1])
		m.set_shader_parameter("fleck", load("res://karte/material/gras.png"))
		m.set_shader_parameter("stein", load("res://karte/material/stein.png"))
		stoffe[n[0]] = m
	stoffe["strahl"] = _stoff("brunnen_strahl")
	var daten: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://karte/stadt/brunnen.json"))
	for n in ["oben", "unten"]:
		var m := _stoff("brunnen_spiegel")
		m.set_shader_parameter("wellen", wellen)
		var liste := PackedVector3Array()
		for s in daten.strahlen:
			if is_equal_approx(s.y, daten[n]):
				liste.append(Vector3(s.x, s.z, s.stark))
		m.set_shader_parameter("anzahl", liste.size())
		liste.resize(12)
		m.set_shader_parameter("treffer", liste)
		stoffe["spiegel_" + n] = m
	var szene := (load("res://karte/stadt/brunnen.glb") as PackedScene).instantiate()
	for k: MeshInstance3D in szene.find_children("*", "MeshInstance3D", true, false):
		var n := String(k.name)
		var mi := MeshInstance3D.new()
		mi.name = n
		mi.mesh = k.mesh
		mi.material_override = stoffe[n if n.begins_with("spiegel") else n.trim_suffix("_fern").replace("figur", "bronze")]
		mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		add_child(mi)
		if n in ["figur", "eisen"]:
			mi.visibility_range_end = 26.0
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF   # den Schatten wirft das einfache Netz
		elif n.ends_with("_fern"):
			mi.visibility_range_begin = 26.0
			var sch: MeshInstance3D = mi.duplicate()
			sch.visibility_range_begin = 0.0
			sch.visibility_range_end = 26.0
			sch.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
			add_child(sch)
		elif n == "strahl" or n.begins_with("spiegel"):
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mi.visibility_range_end = 140.0
	szene.free()
	add_child(_spritzer(daten))


func _stoff(n: String) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://karte/shader/%s.gdshader" % n)
	return m


## Ein einziger Partikelknoten für alle Einschlagstellen
func _spritzer(daten: Dictionary) -> GPUParticles3D:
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
	q.material = _stoff("brunnen_tropfen")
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
