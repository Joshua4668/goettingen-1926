extends Node
## Kurzer Film mit Ton: Einzelschüsse, Dauerfeuer bis die Trommel leer ist, Nachladen, dann von außen und im Haus.
## Aufruf: godot --path . --fullscreen --fixed-fps 30 --write-movie film.avi res://tests/schiessen_film.tscn
## Im Fenster schneidet Godot beim Filmen den rechten Rand ab, deshalb Vollbild.

const ORT := "Junkernschänke"

var welt: Node3D
var s: CharacterBody3D
var bild := 0


func _ready() -> void:
	welt = load("res://spiel/start.tscn").instantiate()
	add_child(welt)
	s = welt.spieler
	var w: Waffe = welt.waffe
	w.geraeusch.connect(func(n): print("  %.2f s: %s" % [bild / 30.0, n]))
	var karte: Karte = welt.karte
	var p := karte.platz_vor(ORT)
	karte.laden(p, 230.0)
	await _warten(0.1)
	p.y = karte.boden(p.x, p.z) + 0.1
	s.global_position = p
	var f := karte.fassade(ORT)
	var hin := atan2(p.x - f.x, p.z - f.z)
	s.ego = true
	s.kopf.rotation = Vector3(0.10, hin, 0.0)
	await _warten(1.5)
	print("  %.2f s: Einzelschüsse" % (bild / 30.0))
	for i in 3:
		w._klick = true
		s.kopf.rotation.y = hin - 0.12 + 0.12 * i
		await _warten(0.45)
	w.magazin = 22
	print("  %.2f s: Dauerfeuer" % (bild / 30.0))
	w.abzug = true
	while not w.laedt:
		s.kopf.rotation.y = hin + 0.25 * sin(bild * 0.09)
		await _warten(0.0)
	w.abzug = false
	while w.laedt:
		await _warten(0.0)
	await _warten(0.3)
	w.zielt = true
	await _warten(0.6)
	w.abzug = true
	await _warten(0.7)
	w.abzug = false
	await _warten(0.4)
	w.zielt = false
	# Von außen
	var kamera := Camera3D.new()
	kamera.fov = 42.0
	welt.add_child(kamera)
	s.ego = false
	await _warten(0.6)
	kamera.look_at_from_position(s.global_position + Basis(Vector3.UP, hin) * Vector3(-1.5, 1.6, -1.9), s.global_position + Vector3.UP * 1.2)
	kamera.make_current()
	print("  %.2f s: von außen" % (bild / 30.0))
	w.nachladen()
	while w.laedt:
		await _warten(0.0)
	await _warten(0.4)
	kamera.queue_free()
	s.kamera.make_current()
	# Im Haus
	var weg: Array = karte.innen.haeuser.values()[0].weg
	var hoch: float = weg.map(func(r): return r[1]).max()
	var q: Array = weg.filter(func(r): return absf(r[1] - hoch) < 0.1)[-1]
	karte.laden(Vector3(q[0], q[1], q[2]))
	s.global_position = Vector3(q[0], q[1] + 0.05, q[2])
	s.velocity = Vector3.ZERO
	s.kopf.rotation = Vector3(-0.05, TAU * 5.0 / 6.0, 0.0)
	await _warten(1.0)
	print("  %.2f s: im Haus" % (bild / 30.0))
	w.abzug = true
	await _warten(0.8)
	w.abzug = false
	await _warten(1.2)
	get_tree().quit()


func _warten(sekunden: float) -> void:
	for i in maxi(roundi(sekunden * 30.0), 1):
		await get_tree().process_frame
		bild += 1
