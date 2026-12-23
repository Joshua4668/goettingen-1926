extends Node
## Macht ein Bild an einem Ort der Stadt. Aufruf über werkzeuge/foto.sh.
## Argumente: ziel.png, Ort oder "x,z,zielx,zielz" (dahinter auch noch Ziel- und Standhöhe), Tageszeit 0..2


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var datei: String = a[0]
	var ort: String = a[1]
	var welt: Node3D = load("res://spiel/start.tscn").instantiate()
	add_child(welt)
	var karte: Karte = welt.karte
	var von: Vector3
	var nach: Vector3
	var hoehe := NAN
	if ort in karte.orte():
		von = karte.platz_vor(ort)
		nach = karte.fassade(ort)
	else:
		var z := ort.split_floats(",")
		if z.size() < 4:
			print("Unbekannter Ort. Bekannt sind: ", ", ".join(karte.orte()))
			get_tree().quit(1)
			return
		von = Vector3(z[0], 0.0, z[1])
		nach = Vector3(z[2], 0.0, z[3])
		if z.size() > 4:
			hoehe = z[4]
		if z.size() > 5:
			von.y = z[5]
	karte.laden(von, 230.0)
	for i in 3:
		await get_tree().physics_frame
	if von.y == 0.0:
		von.y = karte.boden(von.x, von.z)
	nach.y = von.y + 5.0 if is_nan(hoehe) else hoehe
	welt.spieler.global_position = von + Vector3.UP * 0.1
	welt.spieler.visible = false
	karte.zeit_setzen(int(a[2]) if a.size() > 2 else 0)
	var kamera := Camera3D.new()
	kamera.fov = 68.0
	add_child(kamera)
	kamera.look_at_from_position(von + Vector3.UP * 1.75, nach)
	kamera.make_current()
	for i in 12:
		await get_tree().process_frame
	kamera.make_current()
	await RenderingServer.frame_post_draw
	var fehler := get_viewport().get_texture().get_image().save_png(datei)
	print("Bild: ", datei if fehler == OK else "FEHLER %d" % fehler)
	get_tree().quit()
