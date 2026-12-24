extends Node
## Misst auf ebenem Boden das Tempo der Spielfigur und wie weit der stehende Fuß dabei rutscht.
## Aufruf: godot --headless --fixed-fps 60 --path . res://tests/schritte.tscn

## So viel vom Tempo darf der Fuß im Mittel rutschen, während er am Boden ist
const ERLAUBT := 0.2


func _ready() -> void:
	var boden := StaticBody3D.new()
	var k := CollisionShape3D.new()
	k.shape = WorldBoundaryShape3D.new()
	boden.add_child(k)
	add_child(boden)
	var s := CharacterBody3D.new()
	s.set_script(load("res://spiel/spieler.gd"))
	add_child(s)
	var gut := true
	for art in [["langsam", [KEY_CTRL], false], ["laufen", [], false], ["rennen", [], true], ["im Haus", [], true], ["rückwärts", [], false]]:
		s.drinnen = art[0] == "im Haus"
		s.global_position = Vector3.ZERO
		s.velocity = Vector3.ZERO
		var vor := KEY_S if art[0] == "rückwärts" else KEY_W
		for t in art[1]:
			_taste(t, true)
		s.letztes_w = -10000
		_taste(vor, true)
		if art[2]:
			_taste(vor, false)
			_taste(vor, true)
		for i in 60:
			await get_tree().physics_frame
		var weg := s.global_position
		var alt := {}
		var rutscht := 0.0
		var bilder := 0
		var schritte := 0
		for i in 180:
			await get_tree().physics_frame
			var tief := ""
			for f in ["L", "R"]:
				# Hüfte senkrecht über dem Fuß heißt: dieses Bein trägt gerade
				if s.teile["Knie_" + f].rotation.x < 0.12 and absf(s.teile["Bein_" + f].rotation.x) < 0.35:
					tief = f
			for f in ["L", "R"]:
				var fuss: Vector3 = s.teile["Knie_" + f].global_transform * Vector3(0, -0.47, 0)
				fuss.y = 0.0
				if f == tief and alt.has(f):
					rutscht += fuss.distance_to(alt[f]) * 60.0
					bilder += 1
				elif f != tief and alt.get("tief", "") == f:
					schritte += 1
				alt[f] = fuss
			alt["tief"] = tief
		var tempo := weg.distance_to(s.global_position) / 3.0
		var anteil := rutscht / maxf(bilder, 1.0) / maxf(tempo, 0.01)
		print("%s: %.1f m/s, Fuß rutscht %d %%, %.1f Schritte je Sekunde, Blickwinkel %d" % [art[0], tempo, roundi(anteil * 100.0), schritte / 3.0, roundi(s.kamera.fov)])
		gut = gut and anteil < ERLAUBT and bilder > 20
		_taste(vor, false)
		for t in art[1]:
			_taste(t, false)
		for i in 30:
			await get_tree().physics_frame
	print("Schritttest: ", "ok" if gut else "FEHLER, die Füße passen nicht zum Tempo")
	get_tree().quit(0 if gut else 1)


func _taste(k: Key, an: bool) -> void:
	var e := InputEventKey.new()
	e.physical_keycode = k
	e.pressed = an
	Input.parse_input_event(e)
	Input.flush_buffered_events()
