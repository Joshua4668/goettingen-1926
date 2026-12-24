extends Node
# Nimmt an jedem Ort der Probe eine kurze Bildfolge auf. ZUSATZ=wasser.gd,wasser_film.gd FILM=<ordner> BILDER=900. Macht wasserfilm.py daraus ein GIF.
const ANZAHL := 48
const TAKT := 1.0 / 15.0
var ziel := ""
var ort := Vector3.INF
var nummer := -1
var ruhig := 0
var zeit := 0.0
var bilder: Array[Image] = []

static func anwenden(welt: Node3D, _karte, _stadt: Node, t: String) -> void:
	var k: Node = load(t + "/werkzeug/wasser_film.gd").new()
	k.ziel = OS.get_environment("FILM")
	DirAccess.make_dir_recursive_absolute(k.ziel)
	welt.add_child(k)

func _process(dt: float) -> void:
	var c := get_viewport().get_camera_3d()
	if c == null:
		return
	if c.global_position.distance_to(ort) > 0.01:
		ort = c.global_position
		nummer += 1
		ruhig = 0
		bilder.clear()
	ruhig += 1
	zeit += dt
	if ruhig < 230 or zeit < TAKT or bilder.size() >= ANZAHL:
		return
	zeit = fmod(zeit, TAKT)
	var b := get_viewport().get_texture().get_image()
	b.resize(960, 540, Image.INTERPOLATE_BILINEAR)
	bilder.append(b)
	if bilder.size() == ANZAHL:
		for i in ANZAHL:
			bilder[i].save_jpg("%s/o%d_%02d.jpg" % [ziel, nummer, i], 0.92)
