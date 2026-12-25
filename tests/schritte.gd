extends Node
## Misst auf ebenem Boden das Tempo der Spielfigur und wie weit der stehende Fuß dabei rutscht.
## Aufruf: godot --headless --fixed-fps 60 --path . res://tests/schritte.tscn

## So viel vom Tempo darf der Fuß im Mittel rutschen, während er am Boden ist
const ERLAUBT := 0.2

var gehoert: Array[float] = []


func _ready() -> void:
	var boden := StaticBody3D.new()
	var k := CollisionShape3D.new()
	k.shape = WorldBoundaryShape3D.new()
	boden.add_child(k)
	add_child(boden)
	var s := CharacterBody3D.new()
	s.set_script(load("res://spiel/spieler.gd"))
	add_child(s)
	for i in 30:
		await get_tree().physics_frame
	var knoechel: float = s.figur.knochen("LeftFoot").origin.y - s.global_position.y
	var gut := true
	s.figur.aufgetreten.connect(func(weit: float) -> void: gehoert.append(weit))
	for art in [["langsam", [KEY_CTRL], false], ["laufen", [], false], ["rennen", [], true], ["im Haus", [], true], ["rückwärts", [], false], ["geduckt", [], false]]:
		s.drinnen = art[0] == "im Haus"
		s.global_position = Vector3.ZERO
		s.velocity = Vector3.ZERO
		var vor := KEY_S if art[0] == "rückwärts" else KEY_W
		for t in art[1]:
			_taste(t, true)
		s.letztes_w = -10000
		if art[0] == "geduckt":
			_taste(KEY_C, true)
			_taste(KEY_C, false)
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
		gehoert.clear()
		for i in 180:
			await get_tree().physics_frame
			for f: String in ["LeftFoot", "RightFoot"]:
				# Ein Fuß trägt, wenn der Knöchel so tief ist wie im Stehen
				var fuss: Vector3 = s.figur.knochen(f).origin
				var traegt := fuss.y - s.global_position.y < knoechel + 0.012
				fuss.y = 0.0
				if traegt and alt.has(f):
					rutscht += fuss.distance_to(alt[f]) * 60.0
					bilder += 1
				elif alt.has(f):
					schritte += 1
				if traegt:
					alt[f] = fuss
				else:
					alt.erase(f)
		var tempo := weg.distance_to(s.global_position) / 3.0
		var anteil := rutscht / maxf(bilder, 1.0) / maxf(tempo, 0.01)
		print("%s: %.1f m/s, Fuß rutscht %d %%, %.1f Schritte je Sekunde, Blickwinkel %d, %d Schritte %d m weit zu hören" % [art[0], tempo, roundi(anteil * 100.0), schritte / 3.0, roundi(s.kamera.fov), gehoert.size(), roundi(gehoert[0]) if gehoert else 0])
		gut = gut and anteil < ERLAUBT and bilder > 20 and absi(gehoert.size() - schritte) <= 2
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
