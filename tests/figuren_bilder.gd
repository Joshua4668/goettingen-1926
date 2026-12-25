extends Node
## Alle vier Spielfiguren mit allen Bewegungen auf der Straße, Bild für Bild. Dauert rund eine Minute.
## Aufruf: godot --path . --windowed --resolution 1280x720 res://tests/figuren_bilder.tscn -- zielordner

const TAKT := 1.0 / 60.0

var ziel := ""
var welt: Node3D
var ort := Vector3.ZERO
var quer := Basis.IDENTITY
var kamera := Camera3D.new()
var figuren: Array[Koerper] = []
var waffen: Array[Node3D] = []
var heben := 0.0


func _ready() -> void:
	ziel = OS.get_cmdline_user_args()[0]
	welt = load("res://spiel/start.tscn").instantiate()
	add_child(welt)
	for i in 60:
		await get_tree().process_frame
	ort = welt.spieler.global_position
	quer = Basis(Vector3.UP, welt.spieler.figur.rotation.y)
	welt.spieler.visible = false
	kamera.fov = 40.0
	add_child(kamera)
	kamera.make_current()
	for i in 4:
		var f := Koerper.new()
		add_child(f)
		f.hemd(Netz.FARBEN[i])
		f.global_position = ort + quer * Vector3(1.5 - i, 0.0, 0.0)
		f.rotation.y = quer.get_euler().y
		var w := Waffe.fuer_figur()
		f.add_child(w)
		figuren.append(f)
		waffen.append(w)
	await _reihe("1_stehen", 60, 0.0, [59])
	_blick(Vector3(0.0, 1.6, 1.9), Vector3(0.0, 1.55, 0.0))
	await _foto("1_nah")
	await _reihe("2_schulter", 520, 0.0, [380, 392, 500])
	await _reihe("3_gehen", 60, 1.3, [40, 55])
	await _reihe("4_laufen", 60, 5.0, [40, 48])
	await _reihe("5_rennen", 60, 7.5, [40, 45])
	heben = 1.0
	await _reihe("6_zielen", 60, 0.0, [59])
	await _reihe("7_laufen_zielen", 60, 5.0, [40, 48])
	heben = 0.0
	for i in range(1, 4):
		figuren[i].visible = false
	figuren[0].global_position = ort
	for k: String in Koerper.DAUER:
		for t in 8:
			for i in int(Koerper.DAUER[k] * 60.0 / 8.0):
				figuren[0].bewegen(0.0, true, false, TAKT)
				figuren[0].kunststueck(k, (t + i * 8.0 / (Koerper.DAUER[k] * 60.0)) / 8.0)
				_waffen()
			_blick(quer.inverse() * Vector3.ZERO + Vector3(3.2, 1.2, 1.0), Vector3(0.0, 0.9, 0.0))
			await _foto("8_%s_%d" % [k, t])
		figuren[0].kunststueck("")
	figuren[0].umfallen()
	for t in 8:
		for i in 8:
			figuren[0].bewegen(0.0, true, false, TAKT)
			_waffen()
		_blick(Vector3(3.2, 1.2, 1.0), Vector3(0.0, 0.7, -0.4))
		await _foto("9_umfallen_%d" % t)
	get_tree().quit()


func _reihe(name_: String, bilder: int, tempo: float, fotos: Array) -> void:
	_blick(Vector3(2.6, 1.5, 4.0) if tempo > 0.0 else Vector3(0.0, 1.4, 5.0), Vector3(0.0, 0.95, 0.0))
	for i in bilder:
		for f in figuren:
			f.bewegen(tempo, true, false, TAKT)
		_waffen()
		if i in fotos:
			await _foto("%s_%03d" % [name_, i])


func _waffen() -> void:
	for i in figuren.size():
		figuren[i].waffe_halten(waffen[i], Vector3(0.05, figuren[i].rotation.y + PI, 0.0), heben)


func _blick(von: Vector3, auf: Vector3) -> void:
	kamera.look_at_from_position(ort + quer * von, ort + quer * auf)


func _foto(name_: String) -> void:
	for i in 3:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%s.png" % [ziel, name_])
