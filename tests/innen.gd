extends Node
## Geht in jedes begehbare Haus: Haustür öffnen, durch alle Räume und alle Treppen hoch bis unters Dach.
## Der Weg kommt aus der Werkstatt (karte/innen/haeuser.json). Meldet, wo der Spieler hängen bleibt.
## Mit zwei Zahlen dahinter läuft nur ein Teil der Häuser, zum Beispiel "-- 0 6" für den ersten von sechs Teilen.
## Mit dem Namen eines Hauses läuft nur dieses.


func _ready() -> void:
	var welt: Node3D = load("res://spiel/start.tscn").instantiate()
	add_child(welt)
	var s: CharacterBody3D = welt.spieler
	for i in 20:
		await get_tree().physics_frame
	var haeuser: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://karte/innen/haeuser.json"))
	var gut := 0
	var wahl := OS.get_cmdline_user_args()
	var namen := haeuser.keys()
	if wahl.size() == 2:
		namen = range(int(wahl[0]), namen.size(), int(wahl[1])).map(func(i: int) -> String: return namen[i])
	elif wahl.size() == 1:
		namen = [wahl[0]]
	for n in namen:
		var weg: Array = haeuser[n].weg
		var a := Vector3(weg[0][0], 0.0, weg[0][2])
		welt.karte.laden(a, 100.0)
		for i in 3:
			await get_tree().physics_frame
		s.global_position = Vector3(a.x, welt.karte.boden(a.x, a.z) + 0.1, a.z)
		s.velocity = Vector3.ZERO
		if await _gehen(welt, s, n, weg):
			gut += 1
	print("Haustest: %d von %d Häusern" % [gut, namen.size()])
	get_tree().quit(0 if gut == namen.size() else 1)


func _gehen(welt: Node3D, s: CharacterBody3D, n: String, weg: Array) -> bool:
	if not await _haustuer(welt, s, n, Vector2(weg[2][0], weg[2][2])):
		return false
	var i := await _laufen(s, weg)
	var ziel: Array = weg[mini(i, weg.size() - 1)]
	if i < weg.size() or absf(s.global_position.y - float(ziel[1])) > 0.3 or not welt.spieler.drinnen:
		print("Hängt in ", n, " an Punkt ", i, " von ", weg.size(), ": ", s.global_position.snapped(Vector3.ONE * 0.01), " Ziel ", ziel)
		return false
	# Jede Haustür einzeln: hält zu auf, lässt offen hinein und wieder hinaus
	for t in welt.karte.innen.haeuser[n].tueren:
		var ort := Vector2(t.ort[0], t.ort[2])
		var aus := Vector2(t.aus[0], t.aus[1])
		if welt.karte.tuer(Vector3(t.ort[0], t.ort[1], t.ort[2])) == "auf":
			welt.karte.tuer_bewegen(Vector3(t.ort[0], t.ort[1], t.ort[2]))
		var a := ort + aus * 1.5  # wie am Anfang des Wegs, weiter weg steht mancherorts schon ein Karren
		s.global_position = Vector3(a.x, welt.karte.boden(a.x, a.y) + 0.1, a.y)
		s.velocity = Vector3.ZERO
		if not await _haustuer(welt, s, n, ort - aus * 0.9):
			return false
		for halt: Array in [[ort - aus * 0.9, true], [ort + aus * 1.6, false]]:
			var q: Vector2 = halt[0]
			await _laufen(s, [[], [q.x, 0.0, q.y]])
			await get_tree().process_frame
			if welt.karte.drinnen(s.global_position) != halt[1]:
				print("Durch diese Haustür kommt man nicht ", "hinein" if halt[1] else "hinaus", ": ", n, " bei ", s.global_position.snapped(Vector3.ONE * 0.01))
				return false
	return true


## Läuft gegen die geschlossene Tür, dann öffnen mit E
func _haustuer(welt: Node3D, s: CharacterBody3D, n: String, ziel: Vector2) -> bool:
	for i in 10:
		await get_tree().physics_frame
	_taste(KEY_W, true)
	for i in 70:
		_drehen(s, ziel)
		await get_tree().physics_frame
	_taste(KEY_W, false)
	await get_tree().process_frame
	if welt.karte.tuer(s.global_position) != "zu" or welt.karte.drinnen(s.global_position):
		print("Haustür fehlt oder hält nicht auf: ", n, " bei ", s.global_position.snapped(Vector3.ONE * 0.01))
		return false
	_taste(KEY_E, true)
	_taste(KEY_E, false)
	for i in 5:
		await get_tree().physics_frame
	if welt.karte.tuer(s.global_position) != "auf":
		print("Haustür geht nicht auf: ", n)
		return false
	return true


## Läuft den Weg ab dem zweiten Punkt ab und gibt zurück, wie weit es ging.
func _laufen(s: CharacterBody3D, weg: Array) -> int:
	_taste(KEY_W, true)
	var i := 1
	var takt := 0
	var versuche := 0
	var alt := s.global_position
	while i < weg.size():
		await get_tree().physics_frame
		if Vector2(weg[i][0] - s.global_position.x, weg[i][2] - s.global_position.z).length() < 0.06:
			i += 1
			takt = 0
			versuche = 0
			alt = s.global_position
			continue
		_drehen(s, Vector2(weg[i][0], weg[i][2]))
		# Eine Sekunde lang kaum vom Fleck gekommen: hängt. Langsam an einer Ecke entlangrutschen gilt nicht als Hängen
		takt += 1
		if takt == 60:
			if alt.distance_to(s.global_position) < 0.1:
				# Zwei Handbreit vor dem Ziel an der Wand oder unter der Dachschräge ist auch angekommen
				if Vector2(weg[i][0] - s.global_position.x, weg[i][2] - s.global_position.z).length() < 0.16:
					i += 1
				elif versuche == 2:
					break
				else:
					versuche += 1
					print("Ausgewichen bei ", s.global_position.snapped(Vector3.ONE * 0.01), ", Punkt ", i)
					await _ausweichen(s, versuche)
			takt = 0
			alt = s.global_position
	_taste(KEY_W, false)
	await get_tree().process_frame
	return i


## Am Türpfosten hängen geblieben: wie ein Mensch einen Schritt zur Seite, erst links, dann rechts. Hilft das nicht, hängt er
func _ausweichen(s: CharacterBody3D, versuch: int) -> void:
	s.kopf.rotation.y += PI * (0.6 if versuch == 1 else -0.6)
	for i in 10 * versuch:
		await get_tree().physics_frame


func _drehen(s: CharacterBody3D, ziel: Vector2) -> void:
	s.kopf.rotation.y = atan2(s.global_position.x - ziel.x, s.global_position.z - ziel.y)


func _taste(k: Key, an: bool) -> void:
	var e := InputEventKey.new()
	e.physical_keycode = k
	e.pressed = an
	Input.parse_input_event(e)
