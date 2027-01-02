extends "res://tests/daecher.gd"
## Klettert mit der echten Figur und der Taste E jede Leiter hinauf (karte/stadt/leitern.json) und schaut, ob sie oben steht und dort bleibt.
## Aufruf: godot --headless --fixed-fps 60 --path . res://tests/leitern.tscn -- [teil teile]

func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var teil := int(a[0]) if a.size() > 1 else 0
	var teile := int(a[1]) if a.size() > 1 else 1
	welt = load("res://spiel/start.tscn").instantiate()
	add_child(welt)
	s = welt.spieler
	var liste: Array = welt.karte.leitern.liste
	@warning_ignore("integer_division")
	liste = liste.slice(liste.size() * teil / teile, liste.size() * (teil + 1) / teile)
	for l: Array in liste:
		welt.karte.laden(l[0], 90.0)
		_hin(l[0] + Vector3.UP * 0.1)
		for i in 30:
			await get_tree().physics_frame
		var da := s.global_position
		_taste(KEY_E, true)
		await get_tree().physics_frame
		await get_tree().physics_frame
		_taste(KEY_E, false)
		if s.kunst != "klettern":
			_schlecht(l, "E tut nichts, die Figur steht bei %s" % da.snapped(Vector3.ONE * 0.1))
			continue
		for i in 1200:
			await get_tree().physics_frame
			if s.kunst != "klettern":
				break
		for i in 30:
			await get_tree().physics_frame
		if s.kunst == "klettern" or s.global_position.distance_to(l[2]) > 1.5:
			_schlecht(l, "landet bei %s statt %s" % [s.global_position.snapped(Vector3.ONE * 0.1), l[2]])
	print("Leitertest Teil %d: %d Leitern, %d Fehler, %.0f s" % [teil, liste.size(), fehler, Time.get_ticks_msec() / 1000.0])
	get_tree().quit(1 if fehler > 0 else 0)


func _schlecht(l: Array, was: String) -> void:
	fehler += 1
	print("FEHLER Leiter %s: %s" % [l[0], was])
