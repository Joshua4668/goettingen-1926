extends Node3D
## Die weitere Stadt hinter der Grenze des Spielfelds: einfache Häuser, Bäume, Tal und Berge bis zum Horizont.
## Nur zum Anschauen, ohne Kollision. Gebaut in karte/werkstatt/geo_in/umland.py.
## Zu jeder ausgearbeiteten Kachel gibt es hier eine einfache Fassung, sie ist zu sehen, solange stadt.gd die echte nicht geladen hat.

const PFAD := "res://karte/umland/"

var stadt: Node3D
var nah := {}
var takt := 0.0


func _ready() -> void:
	var stoff := ShaderMaterial.new()
	stoff.shader = load("res://karte/shader/umland.gdshader")
	stoff.set_shader_parameter("gras", load("res://karte/material/gras.png"))
	stoff.set_shader_parameter("wellen", load("res://karte/material/wasser_wellen.png"))
	for datei in ["nah", "fern"]:
		var szene := (load(PFAD + datei + ".glb") as PackedScene).instantiate()
		add_child(szene)
		for mi: MeshInstance3D in szene.find_children("*", "MeshInstance3D", true, false):
			_einfach(mi, stoff)
			if datei == "nah":
				nah[String(mi.name)] = [mi]
	_baeume(stoff)
	_abgleichen()


func _einfach(g: GeometryInstance3D, stoff: Material) -> void:
	g.material_override = stoff
	g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	g.gi_mode = GeometryInstance3D.GI_MODE_DISABLED


func _baeume(stoff: Material) -> void:
	var szene := (load(PFAD + "baum.glb") as PackedScene).instantiate()
	var netz: Mesh = (szene.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).mesh
	var gruppen: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(PFAD + "baeume.json"))
	for g: String in gruppen:
		var liste: Array = gruppen[g]
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = netz
		mm.instance_count = liste.size()
		for i in liste.size():
			var b: Array = liste[i]
			var lage := Basis(Vector3.UP, fmod(b[0] * 3.7 + b[2] * 1.9, TAU)).scaled(Vector3.ONE * float(b[3]))
			mm.set_instance_transform(i, Transform3D(lage, Vector3(b[0], b[1] - 0.2, b[2])))
		var mi := MultiMeshInstance3D.new()
		mi.multimesh = mm
		_einfach(mi, stoff)
		add_child(mi)
		if g.begins_with("n_"):
			nah["k_" + g.substr(2)].append(mi)
	szene.free()


func _process(delta: float) -> void:
	takt -= delta
	if takt <= 0.0:
		takt = 0.15
		_abgleichen()


func _abgleichen() -> void:
	for k: String in nah:
		var zeigen: bool = not stadt.aktiv.has(k)
		for g: GeometryInstance3D in nah[k]:
			g.visible = zeigen
