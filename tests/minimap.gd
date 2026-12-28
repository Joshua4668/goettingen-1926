extends Node
## Minimap: Passt der gemalte Plan zur Stadt, und dreht er sich richtig?
## Aufruf: godot --headless --fixed-fps 60 --path . res://tests/minimap.tscn
## Mit "-- zielordner" und Fenster statt --headless kommen Bilder dazu.

var welt: Node3D
var plan: Image
var fehler := 0


func _ready() -> void:
	welt = load("res://spiel/start.tscn").instantiate()
	add_child(welt)
	await _bilder(5)
	var s: CharacterBody3D = welt.spieler
	var karte: Minimap = welt.minimap
	plan = (load("res://spiel/bilder/plan.webp") as Texture2D).get_image()
	if plan.is_compressed():
		plan.decompress()
	var rot := 0
	var haeuser: Dictionary = welt.karte.innen.haeuser
	for h: Dictionary in haeuser.values():
		var f := _farbe(h.mitte)
		rot += int(f.r > 0.6 and f.g < 0.5)
	_pruefen(rot >= haeuser.size() * 0.95, "Offene Häuser sind rot: %d von %d" % [rot, haeuser.size()])
	var frei := 0
	for ort: String in welt.karte.orte():
		var p: Vector3 = welt.karte.platz_vor(ort)
		frei += int(_farbe(Vector2(p.x, p.z)).get_luminance() > 0.6)
	_pruefen(frei >= welt.karte.orte().size() * 0.9, "Plätze vor bekannten Häusern liegen auf der Straße: %d von %d" % [frei, welt.karte.orte().size()])
	for r: Array in [["Norden", 0.0, Vector3.FORWARD], ["Osten", -PI / 2.0, Vector3.RIGHT], ["Süden", PI, Vector3.BACK], ["Westen", PI / 2.0, Vector3.LEFT]]:
		s.kopf.rotation.y = r[1]
		var l := karte.lage(s.global_position + (r[2] as Vector3) * 40.0)
		_pruefen(l.distance_to(Vector2(0.0, -0.5)) < 0.01 and (-s.kopf.global_basis.z).dot(r[2]) > 0.99, "Blick nach %s: Was vorn liegt, ist auf der Karte oben" % r[0])
	for n: String in welt.karte.stadt.plan.strassen:
		karte.strasse = n
		var breit: float = karte._schrift.get_string_size(karte.strasse, HORIZONTAL_ALIGNMENT_LEFT, -1, karte._name.get_theme_font_size("font_size")).x
		if breit > karte._name.size.x - 105.0 or karte._schild.position.x < -20.0:
			_pruefen(false, "%s passt nicht auf das Schild" % n)
	if not OS.get_cmdline_user_args().is_empty():
		await _fotos(s, OS.get_cmdline_user_args()[0])
	print("Minimaptest: ", "ok" if fehler == 0 else "%d FEHLER" % fehler)
	get_tree().quit(mini(fehler, 1))


func _farbe(p: Vector2) -> Color:
	var q := (p - Minimap.ECKE) / Minimap.SEITE * plan.get_width()
	return plan.get_pixel(int(q.x), int(q.y))


func _fotos(s: CharacterBody3D, ordner: String) -> void:
	for f: Array in [["markt", Vector3(66.0, 0.0, 30.0), 0.35, 0], ["rote_strasse", Vector3(120.0, 0.0, 32.0), -1.2, 1], ["wilhelmsplatz", Vector3(267.0, 0.0, -90.0), 0.4, 2]]:
		welt.karte.zeit_setzen(f[3])
		welt.karte.laden(f[1])
		await _bilder(3)
		s.global_position = Vector3(f[1].x, welt.karte.boden(f[1].x, f[1].z) + 0.1, f[1].z)
		s.velocity = Vector3.ZERO
		s.kopf.rotation = Vector3(0.0, f[2], 0.0)
		welt.minimap.marken = {"nah": {"ort": s.global_position + Vector3(20.0, 0.0, -20.0), "farbe": Netz.FARBEN[2]}, "fern": {"ort": Vector3(-300.0, 0.0, 0.0), "farbe": Netz.FARBEN[1], "rand": true}}
		await _bilder(90)
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/%s.png" % [ordner, f[0]])
	welt.set_process(false)
	welt.minimap.strasse = "Herzberger Landstraße"
	await _bilder(5)
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/langer_name.png" % ordner)


func _pruefen(gut: bool, was: String) -> void:
	print("ok      " if gut else "FEHLER  ", was)
	fehler += int(not gut)


func _bilder(n: int) -> void:
	for i in n:
		await get_tree().physics_frame
