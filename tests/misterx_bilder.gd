extends "res://tests/gaensejagd_bilder.gd"
## Bilder von Mister X zu viert. Die drei anderen sind nachgestellt.
## Aufruf: godot --path . --windowed --resolution 1920x1080 res://tests/misterx_bilder.tscn -- zielordner

var x: MisterX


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
	jagd = spiel.arten[1]
	x = spiel.arten[2]
	seed(3)
	# Erst jagen wir
	var d := x.auswuerfeln(netz.figuren())
	d.x = 50
	d.reihe = [1, 51, 52]
	d.plaetze = {1: 0, 50: 5, 51: 2, 52: 3}
	spiel._aufstellen.rpc(2, d)
	await _bilder(100)
	await _foto("jaeger_start")
	spiel.uhr = 0.0
	await _bilder(100)
	await _foto("jaeger_wartet")
	x.vorsprung = 0.01
	orte[50] = Vector3(73.0, 0.0, -78.0)
	orte[51] = Vector3(90.0, 0.0, -30.0)
	orte[52] = Vector3(70.5, 0.0, -84.0)
	await _bilder(40)
	await _hin(Vector3(71.5, 0.0, -92.0), Vector3(74.0, 0.0, -60.0))
	x._meldung.rpc(Vector3(73.0, 0.0, -78.0), MisterX.MELDEN)
	await _bilder(60)
	await _foto("jaeger_meldung")
	x._vorbei.rpc(1, 97.0)
	await _bilder(30)
	await _foto("gefangen")
	# Dann fliehen wir
	d = x.auswuerfeln(netz.figuren())
	d.x = 1
	d.reihe = [51, 52]
	d.plaetze = {1: 0, 50: 5, 51: 2, 52: 3}
	d.punkte = {50: 97.0}
	spiel._aufstellen.rpc(2, d)
	await _bilder(60)
	await _foto("x_start")
	spiel.uhr = 0.0
	await _bilder(80)
	x.vorsprung = 0.01
	await _bilder(60)
	await _hin(Vector3(71.5, 0.0, -92.0), Vector3(74.0, 0.0, -60.0))
	x._naechste = 12.0
	await _bilder(200)
	await _foto("x_flieht")
	# Aus dem Kreis gelaufen: Warnung, dann zurückgesetzt
	await _hin(Vector3(63.5, 0.0, -224.0), Vector3(63.5, 0.0, -240.0))
	await _bilder(30)
	x._uhren[1] = 3.4
	await _hin(Vector3(63.5, 0.0, -236.0), Vector3(63.5, 0.0, -200.0))
	s.ego = false
	await _bilder(45)
	await _foto("x_draussen")
	x._uhren[1] = 7.9
	await _bilder(60)
	await _foto("x_zurueck")
	# Laternen weit draußen, am Rand des Spielfelds
	var t: Array[Dictionary] = welt.karte.haustueren(MisterX.MITTE, MisterX.WEITE)
	t.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.ort.distance_to(MisterX.MITTE) > b.ort.distance_to(MisterX.MITTE))
	print("Haustüren: ", t.size())
	var gut := 0
	for i in 6:
		var tuer: Dictionary = t[i * t.size() / 6]
		var p: Vector3 = tuer.ort + tuer.aus * 4.0
		await _hin(p, tuer.ort)
		await _bilder(90)
		var da := x._feld._teile.any(func(l: Node3D) -> bool: return l is MeshInstance3D and l.global_position.distance_to(tuer.ort + Vector3.UP * 2.3) < 2.2)
		gut += int(da)
		if i < 2:
			await _foto("tuer%d" % i)
	print("Laternen an %d von 6 Türen, %d hängen insgesamt" % [gut, x._feld.laternen()])
	spiel.beenden()
	add_child(_menue())
	await _bilder(20)
	await _foto("menue")
	get_tree().quit()


func _hin(ort: Vector3, blick: Vector3) -> void:
	s.aufhoeren()
	welt.karte.laden(ort)
	await _bilder(3)
	s.ego = true
	s.global_position = Vector3(ort.x, welt.karte.boden(ort.x, ort.z) + 0.1, ort.z)
	s.velocity = Vector3.ZERO
	s.kopf.rotation = Vector3(0.05, atan2(ort.x - blick.x, ort.z - blick.z), 0.0)
	await _bilder(3)
