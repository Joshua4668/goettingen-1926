extends Node
## Macht viele Bilder in einem einzigen Start. Aufruf über werkzeuge/rundgang.sh.
## Argumente: Ordner für die Bilder, Liste als JSON: [{"name", "von": [x, z], "nach": [x, z], "auge": 1.75, "ziel": 2.0,
## "zeit": 0, "fov": 68, "frei": false}, ...]. Höhen zählen ab dem Boden, mit "frei" ab Null (für Luftbilder und
## Bilder im Haus). Mit "tuer": [x, y, z] geht vorher die Haustür dort auf. Mit "innen": false bleiben Räume und Möbel
## der begehbaren Häuser unsichtbar, um die Bildrate mit und ohne zu vergleichen.
## Mit "fps" als drittem Argument: keine Bilder, sondern an jeder Stelle zwei Sekunden die Bildrate messen.


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var liste: Array = JSON.parse_string(FileAccess.get_file_as_string(a[1]))
	var welt: Node3D = load("res://spiel/start.tscn").instantiate()
	add_child(welt)
	var karte: Karte = welt.karte
	welt.spieler.visible = false
	var kamera := Camera3D.new()
	kamera.far = welt.spieler.kamera.far
	add_child(kamera)
	var messen := a.size() > 2 and a[2] == "fps"
	if messen:
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	for b: Dictionary in liste:
		var von := Vector3(b.von[0], 0.0, b.von[1])
		var nach := Vector3(b.nach[0], 0.0, b.nach[1])
		karte.laden(von, float(b.get("umkreis", 330.0)))
		for i in 3:
			await get_tree().physics_frame
		if not b.get("frei", false):
			von.y = karte.boden(von.x, von.z)
			nach.y = von.y
		welt.spieler.global_position = von + Vector3.UP * 0.1
		if b.has("tuer") and karte.tuer(Vector3(b.tuer[0], b.tuer[1], b.tuer[2])) == "zu":
			karte.tuer_bewegen(Vector3(b.tuer[0], b.tuer[1], b.tuer[2]))
		karte.zeit_setzen(int(b.get("zeit", 0)))
		karte.innen.visible = b.get("innen", true)
		kamera.fov = float(b.get("fov", 68.0))
		kamera.look_at_from_position(von + Vector3.UP * float(b.get("auge", 1.75)), nach + Vector3.UP * float(b.get("ziel", 2.0)))
		kamera.make_current()
		for i in int(b.get("warten", 14)):
			await get_tree().process_frame
		kamera.make_current()
		if messen:
			await _bildrate(b.name)
			continue
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg(a[0].path_join(b.name + ".jpg"), 0.88)
		print("Bild: ", b.name)
	get_tree().quit()


func _bildrate(stelle: String) -> void:
	for i in 40:
		await get_tree().process_frame
	var zeiten: Array[float] = []
	var anfang := Time.get_ticks_usec()
	var zuletzt := anfang
	while zuletzt - anfang < 2_000_000:
		await get_tree().process_frame
		var jetzt := Time.get_ticks_usec()
		zeiten.append((jetzt - zuletzt) / 1000.0)
		zuletzt = jetzt
	zeiten.sort()
	var dreiecke := RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)
	var aufrufe := RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)
	print("%-16s %5.0f FPS im Mittel, %5.0f in den langsamsten 5 %%, %5.1f Mio. Dreiecke, %d Aufrufe" % [
		stelle, zeiten.size() / 2.0, 1000.0 / zeiten[int(zeiten.size() * 0.95)], dreiecke / 1e6, aufrufe
	])
