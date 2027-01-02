extends Node
## Fällt man durch ein Dach? Setzt die Spielfigur auf viele Dächer der ganzen Stadt, lässt sie fallen und in alle Richtungen laufen und springen.
## Gemessen wird gegen die sichtbaren Ziegel, nicht gegen die unsichtbare Fläche zum Laufen: Die Figur darf nie durch sie hindurch.
## Zuerst wird ohne Figur gezählt, wie viel der sichtbaren Dächer überhaupt trägt.
## Danach springt sie aus den Fenstern der begehbaren Häuser auf Nachbardächer und muss von dort weglaufen können, höchstens JE_HAUS mal je Haus.
## Aufruf: godot --headless --fixed-fps 60 --path . res://tests/daecher.tscn -- teil teile    oder "nahe x z" für einen Umkreis von 12 m
## "dicht" dahinter misst 20 mal so viele Stellen und läuft nicht, "zeigen" nennt jede, die nicht trägt

## Stoffe der Dachhaut in den Kacheln
const DACH := ["ziegel", "schiefer", "neutral"]
const SICHTBAR := 1 << 9
## Stellen je Kachel: nur gemessen, und mit Figur
const MESSEN := 60
const LAUFEN := 2
## So weit darf die feste Fläche von den Ziegeln abweichen
const DANEBEN := 0.45
## Sprünge je Haus, mit "spruenge" im Aufruf alle und nur diese
const JE_HAUS := 2
## Anteil der gemessenen Stellen, der tragen muss
const ANTEIL := 0.985

var welt: Node3D
var s: CharacterBody3D
var raum: PhysicsDirectSpaceState3D
var hilfe: StaticBody3D
var zufall := RandomNumberGenerator.new()
var fehler := 0
var gemessen := Vector2i.ZERO
var gelaufen := 0
var strecke := 0.0
var gesprungen := 0
var befreit := 0


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var teil := int(a[0]) if a.size() > 1 else 0
	var teile := int(a[1]) if a.size() > 1 else 1
	welt = load("res://spiel/start.tscn").instantiate()
	add_child(welt)
	s = welt.spieler
	raum = s.get_world_3d().direct_space_state
	for i in 10:
		await get_tree().physics_frame
	var kacheln: Array = welt.karte.stadt.plan.kacheln.duplicate()
	var nahe := Vector2.INF
	if "nahe" in a:
		nahe = Vector2(float(a[a.find("nahe") + 1]), float(a[a.find("nahe") + 2]))
		kacheln = kacheln.filter(func(k: Dictionary) -> bool: return Vector2(k.x, k.z).distance_to(nahe) < 75.0)
		teile = 1
		teil = 0
	kacheln.sort_custom(func(x: Dictionary, y: Dictionary) -> bool: return x.x * 1000.0 + x.z < y.x * 1000.0 + y.z)
	@warning_ignore("integer_division")
	kacheln = kacheln.slice(kacheln.size() * teil / teile, kacheln.size() * (teil + 1) / teile)
	if not "spruenge" in a:
		for k: Dictionary in kacheln:
			await _kachel(k, nahe)
	if nahe == Vector2.INF and not "dicht" in a:
		var haeuser: Array = welt.karte.innen.haeuser.keys()
		for i in haeuser.size():
			if i % teile == teil:
				await _springen(haeuser[i], 999 if "spruenge" in a else JE_HAUS)
	var anteil := gemessen.x / maxf(gemessen.y, 1.0)
	print("Dachtest Teil %d: %d von %d Stellen tragen (%.1f %%), %d mal gelaufen, %.0f m, %d Fenstersprünge, davon %d nur mit F weiter, %d Fehler, %.0f s" % [teil, gemessen.x, gemessen.y, anteil * 100.0, gelaufen, strecke, gesprungen, befreit, fehler, Time.get_ticks_msec() / 1000.0])
	if anteil < ANTEIL and gemessen.y > 0:
		fehler += 1
		print("FEHLER: zu viele Dächer tragen nicht")
	get_tree().quit(0 if fehler == 0 else 1)


func _kachel(k: Dictionary, nahe: Vector2) -> void:
	zufall.seed = hash(k.n)
	var mitte := Vector3(k.x, 30.0, k.z)
	_hin(mitte)
	welt.karte.laden(mitte, 75.0)
	for n: String in welt.karte.innen.haeuser:   # auch die Zimmer darunter, dort fiele man hinein
		if (welt.karte.innen.haeuser[n].mitte as Vector2).distance_to(Vector2(k.x, k.z)) < 60.0:
			if welt.karte.innen._kacheln_da(welt.karte.innen.haeuser[n]):
				welt.karte.innen._einbauen(n, load("res://karte/innen/" + n + ".glb"))
	_sichtbar(welt.karte.stadt.aktiv[k.n])
	for i in 2:
		await get_tree().physics_frame
	var stellen: Array[Vector3] = []
	var dicht := "dicht" in OS.get_cmdline_user_args()
	for i in MESSEN * (20 if dicht else 4 if nahe.is_finite() else 1):
		var p := Vector2(k.x, k.z) + Vector2(zufall.randf_range(-40, 40), zufall.randf_range(-40, 40))
		if nahe.is_finite() and p.distance_to(nahe) > 12.0:
			continue
		var t := _strahl(Vector3(p.x, 90, p.y), Vector3(p.x, -20, p.y), SICHTBAR)
		if t.is_empty() or t.normal.y < 0.3:
			continue
		var f := _strahl(Vector3(p.x, t.position.y + 4.0, p.y), Vector3(p.x, -20, p.y), s.collision_mask)
		gemessen.y += 1
		if f and f.position.y > t.position.y - DANEBEN:
			gemessen.x += 1
			if absf(f.position.y - t.position.y) < DANEBEN:
				stellen.append(t.position)
		else:
			if nahe.is_finite() or "zeigen" in OS.get_cmdline_user_args():
				print("trägt nicht: %s, %.2f darunter, rundum Dach %d, fest %d" % [t.position.snapped(Vector3.ONE * 0.01), t.position.y - (f.position.y if f else -99.0), _rundum(t.position, SICHTBAR), _rundum(t.position, s.collision_mask)])
			stellen.push_front(t.position)   # durch diese fällt die Figur zuerst
	if dicht:
		return
	for p in stellen.slice(0, LAUFEN * (10 if nahe.is_finite() else 1)):
		await _laufen(p)


## Kollision auf allem, was als Dach zu sehen ist, nur für die Strahlen dieses Tests
func _sichtbar(w: Node3D) -> void:
	if hilfe:
		hilfe.queue_free()
	hilfe = StaticBody3D.new()
	hilfe.collision_layer = SICHTBAR
	hilfe.collision_mask = 0
	add_child(hilfe)
	for mi: MeshInstance3D in w.find_children("*", "MeshInstance3D", true, false):
		var ecken := PackedVector3Array()
		for f in mi.mesh.get_surface_count():
			if mi.mesh.surface_get_material(f) and mi.mesh.surface_get_material(f).resource_name in DACH:
				var felder := mi.mesh.surface_get_arrays(f)
				for i: int in felder[Mesh.ARRAY_INDEX]:
					ecken.append(felder[Mesh.ARRAY_VERTEX][i])
		if ecken.is_empty():
			continue
		var form := ConcavePolygonShape3D.new()
		form.backface_collision = true
		form.set_faces(ecken)
		var k := CollisionShape3D.new()
		k.shape = form
		hilfe.add_child(k)
		k.global_transform = mi.global_transform


func _strahl(von: Vector3, nach: Vector3, maske: int) -> Dictionary:
	return raum.intersect_ray(PhysicsRayQueryParameters3D.create(von, nach, maske, [s.get_rid()]))


## Wie viele von acht Stellen im Abstand der halben Figur haben hier ebenfalls Dach?
func _rundum(p: Vector3, maske: int) -> int:
	var zahl := 0
	for i in 8:
		var q := p + Vector3(0.35, 0.0, 0.0).rotated(Vector3.UP, TAU * i / 8.0)
		zahl += int(not _strahl(q + Vector3.UP * 1.0, q + Vector3.DOWN * 1.0, maske).is_empty())
	return zahl


func _hin(p: Vector3) -> void:
	s.aufhoeren()
	s.global_position = p
	s.velocity = Vector3.ZERO
	s.reset_physics_interpolation()


func _taste(k: Key, an: bool) -> void:
	var e := InputEventKey.new()
	e.physical_keycode = k
	e.pressed = an
	Input.parse_input_event(e)


## Aus einem Meter Höhe aufs Dach, dann in vier Richtungen laufen, zuletzt mit Springen
func _laufen(p: Vector3) -> void:
	gelaufen += 1
	_hin(p + Vector3.UP * 1.0)
	var vorher := s.global_position + Vector3.UP * 0.9
	var anfang := zufall.randf() * TAU
	var weg := 0.0
	var gut := true
	for i in 30 + 4 * 45:
		if i >= 30 and i % 45 == 30:
			_taste(KEY_W, true)
			s.kopf.rotation.y = anfang + TAU * (i / 45) * 0.25
			_taste(KEY_SPACE, i >= 30 + 3 * 45)
		await get_tree().physics_frame
		var hier := s.global_position + Vector3.UP * 0.9
		if hier.distance_to(vorher) > 3.0:   # versetzt
			break
		var t := _strahl(vorher, hier, SICHTBAR) if hier.y < vorher.y else {}
		if t:
			fehler += 1
			gut = false
			print("Durchgefallen bei %s, Dach %s" % [t.position.snapped(Vector3.ONE * 0.1), "ging noch" if i > 30 else "hielt nie"])
			break
		weg += Vector2(hier.x - vorher.x, hier.z - vorher.z).length()
		vorher = hier
	_taste(KEY_W, false)
	_taste(KEY_SPACE, false)
	strecke += weg
	if gut and weg < 1.5:
		fehler += 1
		print("Hängt auf dem Dach bei %s, nur %.1f m weit" % [s.global_position.snapped(Vector3.ONE * 0.1), weg])
	await get_tree().physics_frame


## Echte Sprünge wie mit Taste E aus Fenstern, unter denen ein Dach liegt
func _springen(n: String, hoechstens: int) -> void:
	var karte: Karte = welt.karte
	var h: Dictionary = karte.innen.haeuser[n]
	_hin(Vector3(h.mitte.x, h.oben + 3.0, h.mitte.y))
	karte.laden(s.global_position, 75.0)
	for i in 2:
		await get_tree().physics_frame
	var zahl := 0
	for f: Dictionary in karte.scheiben.fenster(n):
		if zahl >= hoechstens:
			return
		var boden := -INF
		for b: float in h.boden:
			var hoch: float = f.mitte.y - f.hoehe * 0.5 - b
			if hoch > -0.3 and hoch < Scheiben.BANK:
				boden = b
		var unten: Vector3 = f.mitte + f.aus * 1.5
		var t := _strahl(unten, unten + Vector3.DOWN * 15.0, Daecher.FEST)
		if not f.springen or boden == -INF or t.is_empty() or (t.collider as CollisionObject3D).collision_layer != Daecher.EBENE:
			continue
		var p: Vector3 = f.mitte - f.aus * 0.9
		p.y = boden + 0.1
		_hin(p)
		for i in 12:
			await get_tree().physics_frame
		var a := karte.ausstieg(s.global_position, f.aus)
		if a.is_empty():
			continue
		zahl += 1
		gesprungen += 1
		s.hinausspringen(a)
		for i in 130:
			await get_tree().physics_frame
		var da := s.global_position
		if await _weg(da):
			continue
		_hin(da)
		_taste(KEY_F, true)
		for i in 60:
			await get_tree().physics_frame
		_taste(KEY_F, false)
		for i in 30:
			await get_tree().physics_frame
		befreit += 1
		var frei := da.distance_to(s.global_position) > 1.0 and await _weg(s.global_position)
		fehler += int(not frei)
		print("Klemmt nach dem Sprung aus %s bei %s, F hilft: %s" % [f.mitte.snapped(Vector3.ONE * 0.1), da.snapped(Vector3.ONE * 0.1), frei])


func _weg(von: Vector3) -> bool:
	for r in 8:
		s.kopf.rotation.y = TAU * r / 8.0
		_taste(KEY_W, true)
		_taste(KEY_SPACE, r % 2 == 1)
		for i in 45:
			await get_tree().physics_frame
			if s.global_position.distance_to(von) > 1.6:
				break
		_taste(KEY_W, false)
		_taste(KEY_SPACE, false)
		if s.global_position.distance_to(von) > 1.6:
			return true
	return false
