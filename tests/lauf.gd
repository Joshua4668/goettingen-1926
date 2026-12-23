extends Node
## Lässt den Spieler zufällige Gehwege ablaufen und meldet, wo er hängen bleibt.

const WEGE := 12


func _ready() -> void:
	var welt: Node3D = load("res://spiel/start.tscn").instantiate()
	add_child(welt)
	var s: CharacterBody3D = welt.spieler
	for i in 40:
		await get_tree().physics_frame
	var ketten: Array = JSON.parse_string(FileAccess.get_file_as_string("res://karte/stadt/wege.json")).ketten
	ketten = ketten.filter(func(x): return x.size() > 12)
	seed(1926)
	ketten.shuffle()
	var gut := 0
	for n in WEGE:
		var weg: Array = ketten[n]
		var a := Vector3(weg[0][0], 0.0, weg[0][2])
		welt.karte.laden(a, 100.0)
		await get_tree().physics_frame
		await get_tree().physics_frame
		s.global_position = Vector3(a.x, welt.karte.boden(a.x, a.z) + 0.3, a.z)
		s.velocity = Vector3.ZERO
		# Zweimal W: rennen
		_taste(KEY_W, true)
		_taste(KEY_W, false)
		_taste(KEY_W, true)
		var i := 1
		var steht := 0
		var alt := s.global_position
		var ziel := mini(weg.size(), 18)
		while i < ziel and steht < 60:
			await get_tree().physics_frame
			var r := Vector2(weg[i][0] - s.global_position.x, weg[i][2] - s.global_position.z)
			if r.length() < 0.7:
				i += 1
				continue
			s.kopf.rotation.y = atan2(-r.x, -r.y)
			steht = steht + 1 if alt.distance_to(s.global_position) < 0.02 else 0
			alt = s.global_position
		_taste(KEY_W, false)
		if i >= ziel:
			gut += 1
		else:
			print("Hängt in ", welt.karte.strasse(s.global_position), " bei ", s.global_position.snapped(Vector3.ONE * 0.1))
	print("Lauftest: %d von %d Wegen" % [gut, WEGE])
	get_tree().quit(0 if gut == WEGE else 1)


func _taste(k: Key, an: bool) -> void:
	var e := InputEventKey.new()
	e.physical_keycode = k
	e.pressed = an
	Input.parse_input_event(e)
