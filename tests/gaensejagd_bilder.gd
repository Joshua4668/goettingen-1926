extends Node
## Bilder von einer Gänsejagd zu viert. Die drei anderen sind nachgestellt.
## Aufruf: godot --path . --windowed --resolution 1920x1080 res://tests/gaensejagd_bilder.tscn -- zielordner

var welt: Node3D
var s: CharacterBody3D
var netz: Netz
var jagd: Gaensejagd
var ordner := ""
var orte := {}
var _takt := 0


func _ready() -> void:
	ordner = OS.get_cmdline_user_args()[0]
	welt = load("res://spiel/start.tscn").instantiate()
	add_child(welt)
	s = welt.spieler
	netz = welt.netz
	await _bilder(30)
	netz.eroeffnen("Joshua", 0, true)
	netz.suche.stop_advertising()
	for i in 3:
		netz._aufstellen(50 + i, ["Anna", "Berta", "Carl"][i], 1 + i)
	var spiel := netz.paintball
	jagd = spiel.arten[1]
	jagd.viertel = 1
	seed(3)
	spiel.starten(jagd)
	await _bilder(90)
	await _foto("start")
	spiel.uhr = 0.0
	await _bilder(100)
	await _foto("unterwegs")
	# Vor der Gans, noch zu weit weg zum Greifen
	await _vor(jagd.ort, 2.6)
	for i in 3:
		orte[50 + i] = jagd.ort + Vector3(-9.0 + 2.0 * i, 0.0, 7.0)
	s.ego = true
	await _bilder(80)
	await _foto("gans")
	jagd._gans.flattern(1.0)
	await _bilder(8)
	await _foto("flattert")
	# Selbst tragen
	jagd._gegriffen.rpc(1)
	spiel.punkte[1] = 21.0
	await _bilder(60)
	await _foto("ego")
	s.ego = false
	await _bilder(60)
	await _foto("verfolger")
	var nah := Camera3D.new()
	nah.fov = 50.0
	welt.add_child(nah)
	nah.make_current()
	for w: Array in [["von_vorn", Vector3(0.5, 0.1, 1.9)], ["von_links", Vector3(1.9, 0.2, 0.5)], ["von_rechts", Vector3(-1.7, 0.2, 0.9)]]:
		var m: Vector3 = s.global_position + Vector3.UP * 1.15
		nah.look_at_from_position(m + Basis(Vector3.UP, s.figur.global_rotation.y) * (w[1] as Vector3), m)
		await _bilder(4)
		await _foto(w[0])
	nah.queue_free()
	s.kamera.make_current()
	# Anna trägt sie, Tür mit Laterne
	jagd._gegriffen.rpc(50)
	s.ego = true
	var tuer: Dictionary = welt.karte.haustueren(jagd.ort, 60.0)[0]
	orte[50] = tuer.ort + tuer.aus * 1.6
	await _vor(tuer.ort + tuer.aus * 1.2, 4.0, tuer.aus)
	await _bilder(80)
	await _foto("anna")
	welt.karte.zeit_setzen(2)
	await _bilder(60)
	await _foto("nacht")
	welt.karte.zeit_setzen(0)
	# Grenze
	var g: Dictionary = jagd.grenze()
	var platz: Vector2 = jagd.plaetze()[0][0]
	var raus: Vector2 = (platz - Vector2(g.ort.x, g.ort.z)).normalized()
	var p: Vector2 = Vector2(g.ort.x, g.ort.z) + raus * (g.weite - 7.0)
	s.global_position = Vector3(p.x, welt.karte.boden(p.x, p.y) + 0.1, p.y)
	s.kopf.rotation = Vector3(0.0, atan2(-raus.x, -raus.y), 0.0)
	await _bilder(60)
	await _foto("grenze")
	add_child(_menue())
	await _bilder(20)
	await _foto("menue_laeuft")
	spiel.beenden()
	await _bilder(20)
	await _foto("menue")
	get_tree().quit()


func _menue() -> Menue:
	var m := Menue.new()
	m.welt = welt
	return m


## Stellt uns so weit vor einen Ort, dass wir ihn ansehen
func _vor(ort: Vector3, weit: float, seite := Vector3.ZERO) -> void:
	var weg := seite
	if weg == Vector3.ZERO:
		var e: Array = jagd.plaetze()[0]
		weg = Vector3(e[0].x - ort.x, 0.0, e[0].y - ort.z).normalized()
	var p := ort + weg * weit
	s.aufhoeren()
	s.global_position = Vector3(p.x, welt.karte.boden(p.x, p.z) + 0.1, p.z)
	s.velocity = Vector3.ZERO
	s.kopf.rotation = Vector3(-0.22, atan2(weg.x, weg.z), 0.0)
	await _bilder(3)


func _physics_process(_delta: float) -> void:
	_takt += 1
	for n: int in orte:
		var f := netz.figur(n)
		if f == null or _takt % 2 != 0:
			continue
		var p: Vector3 = orte[n]
		p.y = welt.karte.boden(p.x, p.z)
		var hin := atan2(s.global_position.x - p.x, s.global_position.z - p.z)
		f.zeit = Mitspieler.uhr()
		f.ort = p
		f.dreh = hin + 0.4
		f.blick = Vector2(0.0, hin + PI)
		f.zustand = Mitspieler.BODEN
		f._angekommen()


func _bilder(zahl: int) -> void:
	for i in zahl:
		await get_tree().process_frame


func _foto(name_: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(ordner.path_join(name_ + ".png"))
