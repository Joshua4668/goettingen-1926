extends Node
## Bilder aus dem Spiel von der Figur auf den Dächern: steiles Dach, First, großes Gebäude, Hinterhaus, nach dem Sprung aus dem Fenster und auf der Leiter.
## Die Figur fällt und läuft dafür wirklich, gesehen durch ihre eigene Kamera.
## Aufruf: godot --path . --windowed --resolution 1280x720 res://tests/daecher_bilder.tscn -- ordner

var welt: Node3D
var s: CharacterBody3D
var raum: PhysicsDirectSpaceState3D
var ordner := ""


func _ready() -> void:
	ordner = OS.get_cmdline_user_args()[0]
	welt = load("res://spiel/start.tscn").instantiate()
	add_child(welt)
	s = welt.spieler
	raum = s.get_world_3d().direct_space_state
	# Steilstes und höchstes Dach rund um den Markt, dazu Orte mit großen Gebäuden und Hinterhäusern
	await _dach("steil", Vector2(150, 20), 40.0, func(t: Dictionary) -> float: return 1.0 - absf(t.normal.y - 0.60))
	await _farbe()
	await _dach("first", Vector2(150, 20), 40.0, func(t: Dictionary) -> float: return t.position.y)
	await _dach("gross", Vector2(38, -585), 25.0, func(t: Dictionary) -> float: return t.position.y)
	await _dach("hinterhaus", Vector2(-35, 135), 8.0, func(t: Dictionary) -> float: return t.position.y)
	await _sprung()
	await _leiter()
	get_tree().quit()


func _hin(p: Vector3) -> void:
	s.global_position = p
	s.velocity = Vector3.ZERO
	welt.karte.laden(p, 200.0)
	s.reset_physics_interpolation()


func _bild(name_: String) -> void:
	for i in 8:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%s.png" % [ordner, name_])
	print("%s: %s, auf dem Boden %s, Dach %s, drinnen %s" % [name_, s.global_position.snapped(Vector3.ONE * 0.1), s.is_on_floor(), s.auf_dach, s.drinnen])


func _warten(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func _taste(k: Key, an: bool) -> void:
	var e := InputEventKey.new()
	e.physical_keycode = k
	e.pressed = an
	Input.parse_input_event(e)


func _dach(name_: String, mitte: Vector2, weit: float, wert: Callable) -> void:
	_hin(Vector3(mitte.x, 40.0, mitte.y))
	await _warten(3)
	var beste := {}
	for i in range(-20, 21):
		for j in range(-20, 21):
			var p := mitte + Vector2(i, j) * weit / 20.0
			var t := raum.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(p.x, 80, p.y), Vector3(p.x, 0, p.y), Daecher.FEST))
			if t and (t.collider as CollisionObject3D).collision_layer == Daecher.EBENE and t.normal.y > 0.5 and (beste.is_empty() or wert.call(t) > wert.call(beste)):
				beste = t
	_hin(beste.position + Vector3.UP * 0.5)
	s.kopf.rotation.x = -0.3
	# Hinauf zum First
	s.kopf.rotation.y = atan2(beste.normal.x, beste.normal.z)
	await _warten(60)
	await _bild(name_)
	_taste(KEY_W, true)
	await _warten(50)
	_taste(KEY_W, false)
	await _bild(name_ + "_gelaufen")


## Farbkugeln aufs Dach vor den Füßen und aufs Dach gegenüber
func _farbe() -> void:
	for neigung: float in [-0.75, -0.25]:
		s.kopf.rotation.x = neigung
		var e := InputEventMouseButton.new()
		e.button_index = MOUSE_BUTTON_LEFT
		e.pressed = true
		Input.parse_input_event(e)
		for i in 50:
			s.kopf.rotation.y += 0.012
			await get_tree().physics_frame
		e = e.duplicate()
		e.pressed = false
		Input.parse_input_event(e)
		await _warten(40)
	s.kopf.rotation.x = -0.55
	await _bild("farbe")


func _sprung() -> void:
	var karte: Karte = welt.karte
	for n: String in karte.innen.haeuser:
		var h: Dictionary = karte.innen.haeuser[n]
		if h.mitte.length() > 200.0:
			continue
		_hin(Vector3(h.mitte.x, 30.0, h.mitte.y))
		await _warten(3)
		for f: Dictionary in karte.scheiben.fenster(n):
			if f.breite < Scheiben.DURCH.x or f.hoehe < Scheiben.DURCH.y:
				continue
			for b: float in h.boden:
				var hoch: float = f.mitte.y - f.hoehe * 0.5 - b
				if hoch < 0.3 or hoch > 1.1 or b < 4.0:
					continue
				f.springen = true
				var p: Vector3 = f.mitte - f.aus * 0.9
				p.y = b + 0.05
				var unten: Vector3 = f.mitte + f.aus * 2.5
				var t := raum.intersect_ray(PhysicsRayQueryParameters3D.create(unten, unten + Vector3.DOWN * 9.0, Daecher.FEST))
				if t.is_empty() or (t.collider as CollisionObject3D).collision_layer != Daecher.EBENE:
					continue
				_hin(p)
				await _warten(20)
				var a := karte.ausstieg(s.global_position, f.aus)
				if a.is_empty():
					continue
				s.kopf.rotation.y = atan2(-f.aus.x, -f.aus.z)
				await _bild("sprung_vorher")
				s.hinausspringen(a)
				await _warten(150)
				s.kopf.rotation.y += 2.6
				s.kopf.rotation.x = -0.15
				await _warten(20)
				await _bild("sprung_danach")
				return
	print("Kein Fenster über einem Dach gefunden")


func _leiter() -> void:
	var nr := 0
	for l: Array in welt.karte.leitern.liste:
		if l[1].y - l[0].y < 4.0 or Vector2(l[0].x, l[0].z).length() > 700.0:
			continue
		_hin(l[0] + Vector3.UP * 0.1)
		var hin: Vector3 = l[1] - l[0]
		s.kopf.rotation.y = atan2(-hin.x, -hin.z) + 0.5
		s.kopf.rotation.x = 0.25
		await _warten(40)
		await _bild("leiter_%d" % nr)
		s.hochklettern(welt.karte.leiter(s.global_position))
		await _warten(60)
		await _bild("leiter_%d_mitte" % nr)
		await _warten(300)
		s.kopf.rotation.x = -0.4
		await _bild("leiter_%d_oben" % nr)
		nr += 1
		if nr == 3:
			return
