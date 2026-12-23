extends Node
## Macht viele Bilder in einem einzigen Start. Aufruf über werkzeuge/rundgang.sh.
## Argumente: Ordner für die Bilder, Liste als JSON: [{"name", "von": [x, z], "nach": [x, z], "auge": 1.75, "ziel": 2.0,
## "zeit": 0, "fov": 68, "frei": false}, ...]. Höhen zählen ab dem Boden, mit "frei" ab Null (für Luftbilder).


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
		karte.zeit_setzen(int(b.get("zeit", 0)))
		kamera.fov = float(b.get("fov", 68.0))
		kamera.look_at_from_position(von + Vector3.UP * float(b.get("auge", 1.75)), nach + Vector3.UP * float(b.get("ziel", 2.0)))
		kamera.make_current()
		for i in 14:
			await get_tree().process_frame
		kamera.make_current()
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg(a[0].path_join(b.name + ".jpg"), 0.88)
		print("Bild: ", b.name)
	get_tree().quit()
