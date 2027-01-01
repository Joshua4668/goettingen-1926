class_name Sichtblenden
extends Node3D
## Nur auf dem Mac (welt.gd): Die Hauswände jeder Stadtkachel werden zu unsichtbaren Sichtblenden. Der Prozessor lässt damit weg,
## was ganz hinter Häusern liegt, das entlastet die Grafikeinheit. Die Karte selbst bleibt, wie sie ist.

const WAENDE := ["putz", "backstein", "klinker", "bruchstein", "stein", "sandstein"]
## So weit stehen die Blenden hinter der Wand, sonst verschwinden Fensterrahmen und Balken, die flach darauf sitzen
const DAHINTER := 0.5

var karte: Karte
var blenden := {}


func _process(_delta: float) -> void:
	# In Häusern aus: Dort stünde die Blende mitten im Zimmer
	var kamera := get_viewport().get_camera_3d()
	get_viewport().use_occlusion_culling = kamera != null and not karte.drinnen(kamera.global_position)
	var kacheln: Dictionary = karte.stadt.aktiv
	for n: String in blenden.keys():
		if not kacheln.has(n):
			blenden[n].free()
			blenden.erase(n)
	for n: String in kacheln:
		if not blenden.has(n):
			blenden[n] = _bauen(kacheln[n])
			add_child(blenden[n])
			return   # eine Kachel je Bild (rund 5 ms), sonst ruckelt es beim Laden


func _bauen(kachel: Node3D) -> OccluderInstance3D:
	var punkte := PackedVector3Array()
	var ecken := PackedInt32Array()
	for mi: MeshInstance3D in kachel.find_children("*", "MeshInstance3D", true, false):
		for i in mi.mesh.get_surface_count():
			var stoff := mi.mesh.surface_get_material(i)
			if stoff == null or not stoff.resource_name in WAENDE:
				continue
			var netz := mi.mesh.surface_get_arrays(i)
			var orte: PackedVector3Array = netz[Mesh.ARRAY_VERTEX]
			var normalen: PackedVector3Array = netz[Mesh.ARRAY_NORMAL]
			var ab := punkte.size()
			for j in orte.size():
				punkte.append(mi.global_transform * (orte[j] - normalen[j] * DAHINTER))
			for e: int in netz[Mesh.ARRAY_INDEX]:
				ecken.append(ab + e)
	var blende := OccluderInstance3D.new()
	if not ecken.is_empty():
		var form := ArrayOccluder3D.new()
		form.set_arrays(punkte, ecken)
		blende.occluder = form
	return blende
