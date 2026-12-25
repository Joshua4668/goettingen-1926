extends Node
## Geht in jedes große Gebäude: Haupttür öffnen, den ganzen Weg aus karte/innen/gross/<name>.json ab, wieder hinaus, danach jede weitere Tür.
## Mit Namen dahinter nur diese Gebäude: Godot --headless --fixed-fps 60 --path . res://tests/gross.tscn -- aula
## Mit "bilder <ordner>" (Fenster nötig): Bilder der Kameras am Tag, am Abend und in der Nacht und die Rechenzeit je Bild.
## Mit Fenster und ohne --fixed-fps ist der Gang ein Dauerlauf in Echtzeit, danach steht je Gebäude da, wie lange die Bilder gebraucht haben.

var _misst := false
var _bilder_ms := PackedFloat32Array()
var _summe := 0.0


func _ready() -> void:
	var welt: Node3D = load("res://spiel/start.tscn").instantiate()
	add_child(welt)
	var s: CharacterBody3D = welt.spieler
	for i in 20:
		await get_tree().physics_frame
	var wahl := OS.get_cmdline_user_args()
	var ordner := ""
	if wahl.size() > 1 and wahl[0] == "bilder":
		ordner = wahl[1]
		wahl = wahl.slice(2)
	if wahl.size() > 1 and wahl[0] == "aussen":
		await _aussen(welt, s, wahl[1], wahl.slice(2))
		get_tree().quit()
		return
	var gross: Node3D = welt.karte.gross
	var namen: Array = Array(wahl) if wahl.size() > 0 else gross.haeuser.keys()
	var gut := 0
	for n in namen:
		var h: Dictionary = gross.haeuser[n]
		if ordner != "":
			await _bilder(welt, s, n, h, ordner)
		elif await _gehen(welt, s, n, h):
			gut += 1
			print("ok: ", n)
		if not _bilder_ms.is_empty():   # nur mit Fenster: Dauer der Bilder auf dem Weg durch dieses Haus
			_bilder_ms.sort()
			var m := _bilder_ms.size()
			print("Lauf %s: %d Bilder, Mittel %.1f ms, 99 von 100 unter %.1f ms, längstes %.1f ms, über 16,7 ms: %d" % [n, m, _summe / m, _bilder_ms[int(m * 0.99)], _bilder_ms[-1], m - _bilder_ms.bsearch(16.7)])
			_bilder_ms.clear()
			_summe = 0.0
	if ordner == "":
		print("Großbautest: %d von %d Gebäuden" % [gut, namen.size()])
	get_tree().quit(0 if ordner != "" or gut == namen.size() else 1)


func _process(delta: float) -> void:
	if _misst:
		_bilder_ms.append(delta * 1000.0)
		_summe += delta * 1000.0


func _hin(welt: Node3D, s: CharacterBody3D, p: Vector3, boden := true) -> void:
	welt.karte.laden(p, 100.0)
	s.global_position = Vector3(p.x, p.y + 3.0, p.z)   # gleich hin, sonst räumt die Stadt die neuen Kacheln wieder weg
	for i in 3:
		await get_tree().physics_frame
	s.global_position = Vector3(p.x, welt.karte.boden(p.x, p.z) + 0.1 if boden else p.y + 0.05, p.z)
	s.velocity = Vector3.ZERO
	for i in 10:
		await get_tree().physics_frame


func _gehen(welt: Node3D, s: CharacterBody3D, n: String, h: Dictionary) -> bool:
	var gross: Node3D = welt.karte.gross
	var weg := []
	for p in h.weg:
		var q: Vector3 = gross._welt(h, p[0], p[1], p[2])
		weg.append([q.x, q.y, q.z])
	await _hin(welt, s, Vector3(weg[0][0], 0, weg[0][2]))
	var t: Dictionary = gross.da[n].tueren[0]
	var ok := await _tuer_auf(welt, s, n, t, true)
	if ok:
		var i: int = await _laufen(s, weg)
		var ziel: Array = weg[mini(i, weg.size() - 1)]
		if i < weg.size() or absf(s.global_position.y - float(ziel[1])) > 0.35:
			var hier: Vector3 = gross._innen(h, s.global_position)
			print("Hängt in ", n, " an Punkt ", i, " von ", weg.size(), ": a,b,z = ", hier.snapped(Vector3.ONE * 0.01), " Ziel ", h.weg[mini(i, weg.size() - 1)], _trifft(s, h, gross))
			ok = false
	for k in gross.da[n].tueren.size() if ok else 0:
		t = gross.da[n].tueren[k]
		if t.offen:
			welt.karte.tuer_bewegen(t.ort)
		await _hin(welt, s, Vector3(weg[0][0], 0, weg[0][2]) if k == 0 else t.ort + t.aus * 2.4)
		ok = ok and await _tuer_auf(welt, s, n, t, true)
		for halt: Array in [[t.ort - t.aus * 1.6, true], [t.ort + t.aus * 2.4, false]]:
			if ok:
				await _laufen(s, [[], [halt[0].x, 0.0, halt[0].z]])
				if welt.karte.drinnen(s.global_position) != halt[1]:
					print("Durch Tür ", k, " kommt man nicht ", "hinein" if halt[1] else "hinaus", ": ", n, " bei ", gross._innen(h, s.global_position).snapped(Vector3.ONE * 0.01), " offen ", t.offen, " gesperrt ", not t.sperre.disabled, " trifft ", s.get_slide_collision(0).get_collider() if s.get_slide_collision_count() > 0 else null)
					ok = false
	return ok


## Läuft gegen die geschlossene Tür, dann öffnen mit E
func _tuer_auf(welt: Node3D, s: CharacterBody3D, n: String, t: Dictionary, pruefen: bool) -> bool:
	_taste(KEY_W, true)
	for i in 110:
		_drehen(s, Vector2(t.ort.x - t.aus.x, t.ort.z - t.aus.z))
		await get_tree().physics_frame
	_taste(KEY_W, false)
	await get_tree().process_frame
	if pruefen and (welt.karte.tuer(s.global_position) != "zu" or welt.karte.drinnen(s.global_position)):
		print("Haustür fehlt oder hält nicht auf: ", n, " a,b,z = ", welt.karte.gross._innen(welt.karte.gross.haeuser[n], s.global_position).snapped(Vector3.ONE * 0.01))
		return false
	_taste(KEY_E, true)
	_taste(KEY_E, false)
	for i in 5:
		await get_tree().physics_frame
	if welt.karte.tuer(s.global_position) != "auf":
		print("Haustür geht nicht auf: ", n)
		return false
	return true


func _laufen(s: CharacterBody3D, weg: Array) -> int:
	_taste(KEY_W, true)
	_misst = DisplayServer.get_name() != "headless"
	var i := 1
	var takt := 0
	var alt := s.global_position
	while i < weg.size():
		await get_tree().physics_frame
		if Vector2(weg[i][0] - s.global_position.x, weg[i][2] - s.global_position.z).length() < 0.10:
			i += 1
			takt = 0
			alt = s.global_position
			continue
		_drehen(s, Vector2(weg[i][0], weg[i][2]))
		takt += 1
		if takt == 60:
			if alt.distance_to(s.global_position) < 0.1:
				break
			takt = 0
			alt = s.global_position
	_misst = false
	_taste(KEY_W, false)
	await get_tree().process_frame
	return i


## Jede Haustür von draußen, auch bei Gebäuden ohne fertiges Innere: "aussen <ordner> [namen]"
func _aussen(welt: Node3D, s: CharacterBody3D, ordner: String, wahl: PackedStringArray) -> void:
	var orte: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://karte/innen/gross/orte.json"))
	var k := Camera3D.new()
	add_child(k)
	s.visible = false
	get_viewport().mesh_lod_threshold = 0.0
	for n: String in orte:
		if wahl.size() > 0 and not n in wahl:
			continue
		var o: Dictionary = orte[n]
		var rechts := Vector3(o.e1[0], 0, o.e1[1])
		var hinaus := rechts.cross(Vector3.UP)
		var tuer: Vector3 = Vector3(o.o[0], o.o[1], o.o[2]) + rechts * o.tueren[0].a
		await _hin(welt, s, tuer + hinaus * 6.0)
		k.look_at_from_position(tuer + hinaus * 9.0 + rechts * 2.5 + Vector3.UP * 2.2, tuer + Vector3.UP * (o.tueren[0].z + 1.4))
		k.make_current()
		for i in 40:
			await get_tree().process_frame
		get_viewport().get_texture().get_image().save_jpg("%s/aussen_%s.jpg" % [ordner, n], 0.9)
		print("Bild aussen ", n)
		# Von schräg oben, vorn und hinten: Löcher in Dach und Wänden fallen hier auf
		var mitte: Vector3 = tuer - hinaus * 16.0 + Vector3.UP * 5.0
		for seite: float in [1.0, -1.0]:
			k.look_at_from_position(mitte + hinaus * 34.0 * seite + rechts * 16.0 * seite + Vector3.UP * 34.0, mitte)
			for i in 20:
				await get_tree().process_frame
			get_viewport().get_texture().get_image().save_jpg("%s/oben%d_%s.jpg" % [ordner, 1 if seite > 0.0 else 2, n], 0.9)


func _bilder(welt: Node3D, s: CharacterBody3D, n: String, h: Dictionary, ordner: String) -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	var gross: Node3D = welt.karte.gross
	await _hin(welt, s, gross.da[n].tueren[0].ort if gross.da.has(n) else gross._welt(h, 0, -3, 0))
	s.set_physics_process(false)
	s.visible = false
	var k := Camera3D.new()
	add_child(k)
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	for zeit in 3:
		welt.karte.zeit_setzen(zeit)
		for b in h.kameras:
			var von: Vector3 = gross._welt(h, b[1][0], b[1][1], b[1][2])
			s.global_position = von - Vector3(0, 1.6, 0)
			k.look_at_from_position(von, gross._welt(h, b[2][0], b[2][1], b[2][2]))
			k.fov = 2.0 * rad_to_deg(atan(tan(deg_to_rad(b[3]) * 0.5) * 9.0 / 16.0))
			k.make_current()
			var ms := 0.0
			for i in 50:
				await get_tree().process_frame
				if i >= 30:
					ms += RenderingServer.viewport_get_measured_render_time_gpu(get_viewport().get_viewport_rid()) / 20.0
			get_viewport().get_texture().get_image().save_jpg("%s/%s_%s_%d.jpg" % [ordner, n, b[0], zeit], 0.9)
			print("Bild %s %s Zeit %d: %.1f ms" % [n, b[0], zeit, ms])
	k.queue_free()


func _drehen(s: CharacterBody3D, ziel: Vector2) -> void:
	s.kopf.rotation.y = atan2(s.global_position.x - ziel.x, s.global_position.z - ziel.y)


func _taste(k: Key, an: bool) -> void:
	var e := InputEventKey.new()
	e.physical_keycode = k
	e.pressed = an
	Input.parse_input_event(e)


## Woran hängt die Figur? Für die Fehlersuche
func _trifft(s: CharacterBody3D, h: Dictionary, gross: Node) -> String:
	var aus := ""
	for i in s.get_slide_collision_count():
		var k := s.get_slide_collision(i)
		var wer: Node = k.get_collider()
		aus += " | " + String(wer.get_path()).right(60) + " bei " + str(gross._innen(h, k.get_position()).snapped(Vector3.ONE * 0.01)) + " n " + str(k.get_normal().snapped(Vector3.ONE * 0.01)) + " tiefe " + str(snappedf(k.get_depth(), 0.001))
	return aus + " tempo " + str(s.velocity.snapped(Vector3.ONE * 0.01)) + " fest " + str(s.is_on_floor()) + str(s.is_on_wall()) + str(s.is_on_ceiling())
