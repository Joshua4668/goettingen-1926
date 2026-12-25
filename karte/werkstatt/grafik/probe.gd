extends SceneTree
# Bilder, Messwerte und Dauerlauf im fertigen Spiel. Aufruf über probe.sh
func _initialize() -> void:
	_los.call_deferred()
func _los() -> void:
	var a := OS.get_cmdline_user_args()
	var t0 := Time.get_ticks_msec()
	var welt: Node3D = load("res://spiel/start.tscn").instantiate()
	root.add_child(welt)
	await process_frame
	print("Start ms ", Time.get_ticks_msec() - t0)
	if OS.has_environment("DAUER"):
		await _dauerlauf(float(OS.get_environment("DAUER")), welt)
		quit()
		return
	var karte = welt.karte
	var kamera := Camera3D.new()
	kamera.fov = 68.0
	root.add_child(kamera)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	for v in a.slice(2):
		var x := v.split(";")
		var z := x[1].split_floats(",")
		if x[1] in karte.orte():
			var p1: Vector3 = karte.platz_vor(x[1])
			var p2: Vector3 = karte.fassade(x[1])
			z = PackedFloat64Array([p1.x, p1.z, p2.x, p2.z, 5.0])
		var von := Vector3(z[0], 0.0, z[1])
		var nach := Vector3(z[2], 0.0, z[3])
		karte.laden(von, 200.0)
		welt.spieler.global_position = von + Vector3.UP * 300.0
		for i in 4:
			await physics_frame
		von.y = z[6] if z.size() > 6 else karte.boden(von.x, von.z)
		nach.y = von.y + z[4]
		welt.spieler.global_position = von + Vector3.UP * 0.1
		welt.spieler.visible = false
		karte.zeit_setzen(int(x[2]))
		for k in welt.find_children("*", "CanvasLayer", true, false):
			k.visible = false
		kamera.look_at_from_position(von + Vector3.UP * (z[5] if z.size() > 5 else 1.75), nach)
		for i in 220:
			kamera.make_current()
			await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg(a[0] + x[0] + ".jpg", 0.93)
		if a[1] == "1":
			var vp := root.get_viewport_rid()
			RenderingServer.viewport_set_measure_render_time(vp, true)
			for i in 40:
				await process_frame
			var w := []
			for i in 150:
				await process_frame
				w.append(RenderingServer.viewport_get_measured_render_time_gpu(vp))
			w.sort()
			print("Messung: ", x[0], " ms ", snappedf(w[75], 0.01), " langsam ", snappedf(w[142], 0.01), " Bildspeicher MB ", int(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED) / 1048576.0))
	quit()


# DAUER=Sekunden sucht Abstürze: läuft selbst durch die Stadt, dreht sich, rennt, springt, wechselt jede Minute Ort und Tageszeit. Schreibt alle 5 s, wo es gerade ist
func _dauerlauf(dauer: float, welt: Node3D) -> void:
	seed(int(OS.get_environment("ZUFALL")) if OS.has_environment("ZUFALL") else 1)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	if OS.get_environment("HAEUSER") == "1":
		await _hauslauf(dauer, welt)
		return
	var orte: Array = welt.karte.orte()
	var takt := 0
	while takt * 5.0 < dauer:
		if takt % 12 == 0:
			_taste(KEY_T, true)
			_taste(KEY_T, false)
			if takt > 0:
				var p: Vector3 = welt.karte.platz_vor(orte[randi() % orte.size()])
				welt.karte.laden(p)
				await physics_frame
				welt.spieler.global_position = Vector3(p.x, welt.karte.boden(p.x, p.z) + 0.3, p.z)
		_taste(KEY_W, false)
		await process_frame
		_taste(KEY_W, true)
		if takt % 2 == 0:   # zweimal schnell W: rennen
			await create_timer(0.08).timeout
			_taste(KEY_W, false)
			await create_timer(0.08).timeout
			_taste(KEY_W, true)
		if takt % 5 == 4:
			_taste(KEY_V, true)
			_taste(KEY_V, false)
		_taste(KEY_SPACE, takt % 3 == 0)
		var drehen := randf_range(-1.2, 1.2)
		create_tween().tween_property(welt.spieler.kopf, "rotation:y", welt.spieler.kopf.rotation.y + drehen, 3.0)
		await create_timer(5.0).timeout
		takt += 1
		print("Dauerlauf: ", takt * 5, " s ", welt.spieler.global_position.snappedf(0.1), " Zeit ", welt.karte.zeit, " FPS ", Engine.get_frames_per_second(), " Bildspeicher MB ", int(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / 1048576.0))
	print("Dauerlauf: fertig ohne Absturz")


func _taste(k: Key, an: bool) -> void:
	var t := InputEventKey.new()
	t.physical_keycode = k
	t.keycode = k
	t.pressed = an
	Input.parse_input_event(t)


# DAUER und HAEUSER=1: geht nacheinander in zufällige begehbare Häuser, Tageszeit wechselt, alle vier Häuser ändert sich das Fenster
func _hauslauf(dauer: float, welt: Node3D) -> void:
	var karte = welt.karte
	var namen: Array = karte.innen.haeuser.keys()
	var anfang := Time.get_ticks_msec()
	var nr := 0
	while (Time.get_ticks_msec() - anfang) / 1000.0 < dauer:
		var n: String = namen[randi() % namen.size()]
		var weg: Array = karte.innen.haeuser[n].weg
		var p := Vector3(weg[0][0], weg[0][1], weg[0][2])
		karte.laden(p)
		await physics_frame
		welt.spieler.global_position = p
		await create_timer(1.0).timeout
		karte.tuer_bewegen(p)
		if nr % 3 == 0:
			_taste(KEY_T, true)
			_taste(KEY_T, false)
		var fenster := nr % 8
		if fenster == 3:
			DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
			DisplayServer.window_set_size(Vector2i(1280, 720))
		elif fenster == 5:
			DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_MINIMIZED)
			await create_timer(2.0).timeout
			DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_MAXIMIZED)
		elif fenster == 7:
			DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN)
		elif fenster == 0:
			DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_MAXIMIZED)
		for i in range(1, mini(weg.size(), 40)):
			var q := Vector3(weg[i][0], weg[i][1], weg[i][2])
			var d: Vector3 = q - welt.spieler.global_position
			if Vector2(d.x, d.z).length() > 0.05:
				welt.spieler.kopf.rotation.y = lerp_angle(welt.spieler.kopf.rotation.y, atan2(-d.x, -d.z), 0.5)
			welt.spieler.global_position = q
			await create_timer(0.15).timeout
		nr += 1
		print("Dauerlauf: Haus ", nr, " ", n, " ", int((Time.get_ticks_msec() - anfang) / 1000.0), " s ", welt.spieler.global_position.snappedf(0.1), " drinnen ", karte.drinnen(welt.spieler.global_position), " Zeit ", karte.zeit, " FPS ", Engine.get_frames_per_second())
	print("Dauerlauf: fertig ohne Absturz")
