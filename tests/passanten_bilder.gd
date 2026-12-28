extends Node3D
## Stellt alle Passanten in Reihen auf und macht ein Bild, um Kleidung und Haltung anzusehen.
## Argumente: ziel.png, Drehung in Grad (0 von vorn), Stärke der Bewegung 0..1, "fern" für die einfachen Figuren


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var leute := Node3D.new()
	leute.set_script(load("res://spiel/passanten.gd"))
	add_child(leute)
	leute.set_process(false)
	var licht := DirectionalLight3D.new()
	licht.rotation_degrees = Vector3(-45, 35, 0)
	licht.light_energy = 0.7
	licht.shadow_enabled = true
	add_child(licht)
	var welt := WorldEnvironment.new()
	welt.environment = Environment.new()
	welt.environment.background_mode = Environment.BG_COLOR
	welt.environment.background_color = Color(0.62, 0.66, 0.7)
	welt.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	welt.environment.ambient_light_color = Color.WHITE
	welt.environment.ambient_light_energy = 0.35
	add_child(welt)
	var kamera := Camera3D.new()
	kamera.projection = Camera3D.PROJECTION_ORTHOGONAL
	kamera.size = 6.6
	add_child(kamera)
	kamera.look_at_from_position(Vector3(0, 3.1, 20), Vector3(0, 3.1, 0))
	kamera.make_current()
	leute.blick = Vector3(0, 0, 900.0 if a.has("fern") else 0.0)
	var zahl := {}
	var i := 0
	for art: String in leute.netze:
		zahl[art] = [0, 0]
		var ort := Vector3((i % 7 - 3) * 1.6, 4.4 - (i / 7) * 2.15, 0)
		var g := {"art": art, "farbe": i, "zufall": fmod(i * 0.37, 1.0), "gross": 1.0, "dreh": deg_to_rad(float(a[1]))}
		leute._zeigen(g, zahl, fmod(i * 0.13, 1.0), float(a[2]), ort)
		for s in 2:
			leute.netze[art][s].multimesh.visible_instance_count = zahl[art][s]
			leute.netze[art][s].visible = zahl[art][s] > 0
		i += 1
	# Ohne Grafikkarte dauert jedes Bild, darum zählt nur das letzte
	RenderingServer.render_loop_enabled = false
	for k in 6:
		await get_tree().process_frame
	RenderingServer.render_loop_enabled = true
	for k in 2:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(a[0])
	get_tree().quit()
