extends Node
## Bilder der Spielfigur in der Stadt. Aufruf: godot --path . res://tests/spielfigur.tscn -- zielordner


func _ready() -> void:
	var ziel: String = OS.get_cmdline_user_args()[0]
	var welt: Node3D = load("res://spiel/start.tscn").instantiate()
	add_child(welt)
	var karte: Karte = welt.karte
	var s: CharacterBody3D = welt.spieler
	for i in 60:
		await get_tree().process_frame
	var kamera := Camera3D.new()
	kamera.near = 0.05
	kamera.far = 400.0
	add_child(kamera)
	for zeit in 3:
		karte.zeit_setzen(zeit)
		for w in [["hinten", Vector3(0.45, 1.9, -3.4), 1.2, 68.0], ["vorn", Vector3(0.5, 1.75, 2.2), 1.45, 50.0], ["nah", Vector3(0.15, 1.72, 0.95), 1.68, 32.0]]:
			var b := Basis(Vector3.UP, s.figur.rotation.y)
			kamera.fov = w[3]
			kamera.look_at_from_position(s.global_position + b * (w[1] as Vector3), s.global_position + Vector3.UP * float(w[2]))
			kamera.make_current()
			for i in 25:
				await get_tree().process_frame
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png("%s/%d_%s.png" % [ziel, zeit, w[0]])
	get_tree().quit()
