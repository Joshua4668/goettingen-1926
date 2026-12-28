extends Node
## Bilder von einer Runde Paintball zu viert und die Bildrate, wenn alle dauernd schießen. Die drei anderen sind nachgestellt.
## Aufruf: godot --path . --windowed --resolution 1920x1080 res://tests/paintball_bilder.tscn -- zielordner

var welt: Node3D
var s: CharacterBody3D
var netz: Netz
var ordner := ""
var feuer := false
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
	spiel.starten()
	await _bilder(60)
	await _foto("start")
	spiel.uhr = 0.0
	await _bilder(90)
	await _foto("los")
	feuer = true
	await _bilder(40)
	await _foto("andere_schiessen")
	feuer = false
	# Berta wird getroffen, wir treffen sie
	var zu := s.global_position - netz.figur(51).global_position
	zu = Vector3(zu.x, 0.0, zu.z).normalized()
	spiel.melden(51, zu * 0.32 + Vector3.UP * 1.25, zu, 5)
	await _bilder(12)
	await _foto("faellt")
	await _bilder(60)
	await _foto("liegt")
	var nah := Camera3D.new()
	welt.add_child(nah)
	var b := netz.figur(51).koerper().teile["Rumpf"].global_position as Vector3
	nah.look_at_from_position(b + Vector3(0.9, 1.3, 0.5), b)
	nah.make_current()
	await _bilder(5)
	await _foto("flecken")
	nah.queue_free()
	s.kamera.make_current()
	# Danach trifft Anna uns
	spiel._werten(50, 1, -zu * 0.32 + Vector3.UP * 1.3, -zu, 6)
	await _bilder(45)
	await _foto("selbst_getroffen")
	while spiel.raus.has(1):
		await get_tree().process_frame
	await _bilder(50)
	await _foto("geschuetzt")
	await _messen()
	spiel._sieg.rpc([50])
	await _bilder(50)
	await _foto("sieg")
	get_tree().quit()


## Die drei stehen vor uns im Halbkreis und schauen her
func _physics_process(_delta: float) -> void:
	if netz == null:
		return
	_takt += 1
	for i in 3:
		var f := netz.figur(50 + i)
		if f == null or _takt % 2 != 0:
			continue
		var vorn: Vector3 = -s.kopf.global_basis.z
		vorn = Vector3(vorn.x, 0.0, vorn.z).normalized()
		var p: Vector3 = s.global_position + vorn.rotated(Vector3.UP, 0.35 - 0.35 * i) * (5.0 + i)
		p.y = welt.karte.boden(p.x, p.z)
		var hin := atan2(p.x - s.global_position.x, p.z - s.global_position.z)
		f.zeit = Mitspieler.uhr()
		f.ort = p
		f.blick = Vector2(0.05, hin)
		f.dreh = hin + PI
		f.zustand = Mitspieler.BODEN | (Mitspieler.ANSCHLAG if feuer else 0)
		f._angekommen()
		if feuer and _takt % 6 == 0:
			f.schuss(f.zeit, p + Vector3(0.0, 1.35, 0.0), Vector3.BACK.rotated(Vector3.UP, hin + PI + sin(_takt * 0.02) * 0.9) + Vector3.UP * (0.15 + 0.12 * sin(_takt * 0.031)), randi(), 2.0)


func _messen() -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	welt.kleckse.leeren()
	await _bilder(60)
	print("  Zu viert, Ruhe: ", await _rate(3.0))
	feuer = true
	welt.waffe.abzug = true
	print("  Alle vier im Dauerfeuer: ", await _rate(12.0), ", Kleckse: ", welt.kleckse.anzahl())
	await _foto("dauerfeuer")
	feuer = false
	welt.waffe.abzug = false
	await _bilder(60)
	print("  Danach: ", await _rate(3.0))
	var zahl := 0
	for n: String in welt.karte.innen.haeuser:
		for f: Dictionary in welt.karte.scheiben.fenster(n):
			if (f.mitte as Vector3).distance_to(s.global_position) < 90.0:
				welt.karte.scheibe_brechen(f.nr)
				zahl += 1
	await _bilder(120)
	print("  Dazu %d zerbrochene Scheiben: " % zahl, await _rate(4.0))
	await _foto("scheiben")


func _rate(dauer: float) -> String:
	var zeiten: Array[float] = []
	var anfang := Time.get_ticks_usec()
	var alt := anfang
	while alt - anfang < dauer * 1000000.0:
		welt.waffe.magazin = Waffe.TROMMEL
		await get_tree().process_frame
		var jetzt := Time.get_ticks_usec()
		zeiten.append((jetzt - alt) / 1000.0)
		alt = jetzt
	zeiten.sort()
	return "%d FPS, langsamstes Hundertstel %.1f ms" % [roundi(zeiten.size() / dauer), zeiten[int(zeiten.size() * 0.99)]]


func _bilder(n: int) -> void:
	for i in n:
		await get_tree().process_frame


func _foto(name_: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%s.png" % [ordner, name_])
