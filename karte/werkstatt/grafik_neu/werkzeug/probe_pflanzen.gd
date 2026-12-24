extends SceneTree
# Zeigt und misst die neuen Pflanzen und Blumen in der laufenden Stadt. Ändert keine Spieldatei.
# Aufruf: --script .../probe_pflanzen.gd -- <zielordner/> <alt|neu|gras> <texturen_neu> <messen 0|1> "Name;x,z,zielx,zielz,zielhöhe;Tageszeit" ... (mit ";lauf" am Ende: geht zusätzlich 10 s zum Ziel und weiter)

func _initialize() -> void:
	_los.call_deferred()

func _bild(p: String, normal: bool) -> ImageTexture:
	var i := Image.load_from_file(p)
	i.generate_mipmaps(normal)
	i.compress(Image.COMPRESS_BPTC if not normal else Image.COMPRESS_S3TC, Image.COMPRESS_SOURCE_GENERIC)
	return ImageTexture.create_from_image(i)

func _laub(t: String, bild: Texture2D, wind: float, flattern: float) -> ShaderMaterial:
	var s := Shader.new()
	s.code = FileAccess.get_file_as_string(t + "/werkzeug/pflanze.gdshader")
	var m := ShaderMaterial.new()
	m.shader = s
	m.set_shader_parameter("bild", bild)
	m.set_shader_parameter("wind", wind)
	m.set_shader_parameter("flattern", flattern)
	return m

# Boden mit der neuen rasen.png, wie in probe.gd (Umgebungsvariable RASEN=1)
func _rasen(t: String) -> ImageTexture:
	var b: ShaderMaterial = load("res://karte/skripte/materialien.gd").hol("boden")
	var werte := {}
	for p in b.shader.get_shader_uniform_list():
		werte[p.name] = b.get_shader_parameter(p.name)
	var s := Shader.new()
	var c := b.shader.code.replace("varying vec3 welt;", "uniform sampler2D rasen : source_color, filter_linear_mipmap_anisotropic, repeat_enable;\nvarying vec3 welt;")
	var alt := "texture(gras, p / 3.1).rgb"
	assert(c.count(alt) == 1)
	s.code = c.replace(alt, "mix(texture(rasen, p / 3.1), texture(rasen, mat2(vec2(0.79, 0.61), vec2(-0.61, 0.79)) * p / 2.7 + 0.4), smoothstep(0.2279, 0.2436, textureLod(gras, p / 31.0, 4.0).g)).rgb")
	b.shader = s
	for p in werte:
		b.set_shader_parameter(p, werte[p])
	var r := _bild(t + "/rasen.png", false)
	b.set_shader_parameter("rasen", r)
	return r

func _tauschen(stadt: Node, t: String) -> void:
	var bild := _bild(t + "/pflanzen.png", false)
	var rinde := StandardMaterial3D.new()
	rinde.vertex_color_use_as_albedo = true
	rinde.albedo_color = Color(1.45, 1.38, 1.28)   # das Bild ist dunkler als das alte Holz
	rinde.roughness = 0.9
	rinde.metallic_specular = 0.3
	rinde.albedo_texture = _bild(t + "/rinde.png", false)
	rinde.normal_enabled = true
	rinde.normal_scale = 0.8
	rinde.normal_texture = _bild(t + "/rinde_n.png", true)
	rinde.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	var stoffe := {"laub": _laub(t, bild, 1.0, 1.0), "blatt": _laub(t, bild, 0.6, 0.35), "rinde": rinde}
	var mat = load("res://karte/skripte/materialien.gd")
	var blume := _laub(t, _bild(t + "/blumen.png", false), 0.3, 0.2)
	blume.set_shader_parameter("kraft", 2.2)
	blume.set_shader_parameter("sorten", 3.0)
	blume.set_shader_parameter("eigen", 0.45)
	stoffe["blume"] = blume
	stoffe["holz"] = mat.hol("holz")
	var d := GLTFDocument.new()
	var z := GLTFState.new()
	assert(d.append_from_file(t + "/pflanzen.glb", z) == OK)
	var szene := d.generate_scene(z)
	var neu := {}
	for mi in szene.find_children("*", "", true, false):
		if not (mi is MeshInstance3D or mi is ImporterMeshInstance3D):
			continue
		var n := String(mi.name)
		var i := n.rfind("_")
		var teil := n.left(i)
		var netz: Mesh = mi.mesh if mi is MeshInstance3D else mi.mesh.get_mesh()
		var ziel: ArrayMesh = stadt.teile[teil]
		if not neu.has(teil):
			neu[teil] = true
			# Kästen, Kübel, Töpfe und Eimer bleiben, nur das Grün und die Blüten werden ersetzt
			var weg := [mat.hol("blatt")]
			if teil.begins_with("blumen_"):
				weg.append(mat.hol("stoff"))   # die alten Blütenkugeln
			var bleibt := []
			if teil.begins_with("blumen") or teil in ["kuebel", "tisch", "grab_platte"]:
				for s in ziel.get_surface_count():
					if ziel.surface_get_material(s) not in weg:
						bleibt.append([ziel.surface_get_arrays(s), ziel.surface_get_material(s)])
			ziel.clear_surfaces()
			for b in bleibt:
				ziel.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, b[0])
				ziel.surface_set_material(ziel.get_surface_count() - 1, b[1])
		ziel.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, netz.surface_get_arrays(0))
		ziel.surface_set_material(ziel.get_surface_count() - 1, stoffe[n.substr(i + 1)])
	szene.free()
	print("Getauscht: ", neu.keys())

func _los() -> void:
	var a := OS.get_cmdline_user_args()
	a[2] = a[2].replace("\\", "/").simplify_path()
	if OS.get_environment("FLAECHEN") == "1":   # alle neuen Oberflächen dazu
		load(a[2] + "/werkzeug/flaechen.gd").anwenden(a[2])
	var welt: Node3D = load("res://spiel/start.tscn").instantiate()
	root.add_child(welt)
	await process_frame
	var karte = welt.karte
	if a[1] != "alt":
		for k in karte.find_children("*", "", true, false) + [karte]:
			if "teile" in k and "plan" in k:
				_tauschen(k, a[2])
	var wiese: Node3D
	var rasen: ImageTexture = _rasen(a[2]) if OS.get_environment("RASEN") == "1" else null
	if OS.get_environment("FLAECHEN") == "1":
		rasen = load("res://karte/skripte/materialien.gd").hol("boden").get_shader_parameter("rasen")
	if a[1] == "gras":
		wiese = Node3D.new()
		wiese.set_script(load(a[2] + "/werkzeug/wiese.gd"))
		wiese.ordner = a[2]
		wiese._geladen["wiese"] = _bild(a[2] + "/wiese.png", false)
		wiese.folgt = welt.spieler
		if OS.has_environment("WIESE"):   # Versuch: "Reichweite,Haufen"
			var w := OS.get_environment("WIESE").split_floats(",")
			wiese.weit = w[0]
			wiese.haufen = int(w[1])
		wiese.mit_rasen = rasen != null
		wiese._geladen["rasen"] = rasen
		welt.add_child(wiese)
	# ZUSATZ=a.gd,b.gd: weitere Testskripte aus werkzeug/, jedes mit "static func anwenden(welt: Node3D, karte, stadt: Node, ordner: String) -> void"
	for z in OS.get_environment("ZUSATZ").split(",", false):
		for k in karte.find_children("*", "", true, false):
			if "teile" in k and "plan" in k:
				load(a[2] + "/werkzeug/" + z).anwenden(welt, karte, k, a[2])
	var himmel: GDScript = load(a[2] + "/werkzeug/himmel.gd") if OS.get_environment("HIMMEL") == "1" else null
	var tafel: ImageTexture = _bild(a[2] + "/himmel_wolken.png", false) if himmel else null
	if OS.get_environment("SPIELEN") == "1":   # selbst herumlaufen statt Bilder machen, siehe texturen_neu/spielen.cmd
		if himmel:
			himmel.anwenden(karte, a[2], tafel)
			karte.zeit_gewechselt.connect(func(_n: String, _d: bool) -> void: himmel.anwenden.call_deferred(karte, a[2], tafel))
		if OS.has_environment("DAUER"):
			await _dauerlauf(float(OS.get_environment("DAUER")), welt)
			quit()
		elif OS.has_environment("SPIELTEST"):
			await _spieltest(a[0], welt)
			quit()
		return
	var kamera := Camera3D.new()
	kamera.fov = 68.0
	root.add_child(kamera)
	for v in a.slice(4):
		var x := v.split(";")
		var z := x[1].split_floats(",")
		if x[1] in karte.orte():   # statt Zahlen geht auch ein Ortsname
			var p1: Vector3 = karte.platz_vor(x[1])
			var p2: Vector3 = karte.fassade(x[1])
			z = PackedFloat64Array([p1.x, p1.z, p2.x, p2.z, 5.0])
		var von := Vector3(z[0], 0.0, z[1])
		var nach := Vector3(z[2], 0.0, z[3])
		karte.laden(von, 200.0)
		welt.spieler.global_position = von + Vector3.UP * 300.0   # sonst trifft die Höhenmessung die Figur vom vorigen Bild
		for i in 4:
			await physics_frame
		von.y = karte.boden(von.x, von.z)
		if z.size() > 6:   # siebter Wert: feste Fußbodenhöhe, für Zimmer (die Höhenmessung träfe das Dach)
			von.y = z[6]
		nach.y = von.y + z[4]
		welt.spieler.global_position = von + Vector3.UP * 0.1
		welt.spieler.visible = false
		if OS.get_environment("FIGUR") == "1":   # Figur steht am Zielpunkt, um das niedergetretene Gras zu zeigen
			welt.spieler.global_position = Vector3(nach.x, karte.boden(nach.x, nach.z) + 0.05, nach.z)
			welt.spieler.visible = true
		karte.zeit_setzen(int(x[2]))
		if himmel:   # HIMMEL=1: neuer Himmel und neues Licht
			himmel.anwenden(karte, a[2], tafel)
		for n in OS.get_environment("OHNE").split(",", false):   # zum Messen: OHNE=sdfgi,ssao,glow,fog,fuellung,schatten
			if n == "fuellung":
				karte.fuellung.visible = false
			elif n == "schatten":
				karte.sonne.shadow_enabled = false
			else:
				karte.umwelt.set(n + "_enabled", false)
		for k in welt.find_children("*", "CanvasLayer", true, false):
			k.visible = false
		kamera.look_at_from_position(von + Vector3.UP * (z[5] if z.size() > 5 else 1.75), nach)
		# Das indirekte Licht (SDFGI) braucht nach einem Wechsel der Tageszeit rund 200 Bilder, bis es stimmt
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
		for i in int(OS.get_environment("BILDER")) if OS.has_environment("BILDER") else 220:
			kamera.make_current()
			await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg(a[0] + x[0] + "_" + a[1] + ".jpg", 0.93)
		if a[3] == "1":
			var vp := root.get_viewport_rid()
			RenderingServer.viewport_set_measure_render_time(vp, true)
			DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
			for i in 60:
				await process_frame
			var w := []
			for i in 150:
				await process_frame
				w.append(RenderingServer.viewport_get_measured_render_time_gpu(vp))
			w.sort()
			print("Messung: ", x[0], " ", a[1], " ms Mitte ", snappedf(w[75], 0.01), " langsam ", snappedf(w[142], 0.01), " Dreiecke ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), " Bildspeicher MB ", int(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED) / 1048576.0))
		if x.size() > 3:
			DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
			var schritt := (nach - von) * Vector3(1, 0, 1)
			schritt = schritt.normalized() * 5.0
			var ort := von
			var w := []
			var zeit := 0.0
			var t := Time.get_ticks_usec()
			if wiese:
				wiese.dauer = 0
			while zeit < 10.0:
				await process_frame
				var dt := (Time.get_ticks_usec() - t) / 1e6
				t = Time.get_ticks_usec()
				w.append(dt * 1000.0)
				zeit += dt
				ort += schritt * dt
				ort.y = karte.boden(ort.x, ort.z)
				welt.spieler.global_position = ort + Vector3.UP * 0.1
				kamera.global_position = ort + Vector3.UP * 1.75
			w.sort()
			print("Lauf: ", x[0], " ", a[1], " Bilder ", w.size(), " ms Mitte ", snappedf(w[w.size() / 2], 0.01), " 99% ", snappedf(w[int(w.size() * 0.99)], 0.1), " längstes ", snappedf(w[-1], 0.1), " Wiese längstens ms ", (wiese.dauer / 1000.0) if wiese else 0.0)
	quit()


# Prüft den Spielmodus: läuft los, drückt zweimal T und macht dabei Bilder
func _spieltest(ordner: String, welt: Node3D) -> void:
	for n in ["start", "gelaufen", "abend", "nacht"]:
		if n == "gelaufen":
			var w := InputEventKey.new()
			w.physical_keycode = KEY_W
			w.keycode = KEY_W
			w.pressed = true
			Input.parse_input_event(w)
		elif n != "start":
			var t := InputEventKey.new()
			t.physical_keycode = KEY_T
			t.keycode = KEY_T
			t.pressed = true
			Input.parse_input_event(t)
		await create_timer(5.0).timeout
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg(ordner + n + ".jpg", 0.9)
		print("Spieltest: ", n, " ", welt.spieler.global_position, " FPS ", Engine.get_frames_per_second())


# Absturzsuche: DAUER=Sekunden läuft selbst durch die Stadt, dreht sich, rennt, springt, wechselt jede Minute Ort und Tageszeit. Schreibt alle 5 s, wo es gerade ist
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
