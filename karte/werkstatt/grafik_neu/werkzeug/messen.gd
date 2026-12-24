extends SceneTree
# Bild der Stadt ohne Texturen: nur Formen, Grundfarben und Licht. Aendert nichts am Projekt.
const TON := {
	"putz": "f6f4f1", "backstein": "a55a47", "klinker": "ceb98a", "bruchstein": "beb08a", "sandstein": "c8a488",
	"ziegel": "a35c43", "schiefer": "6b7483", "holz": "dfdfe0", "stein": "f6e4ce", "schnitz": "bbbab6",
	"neutral": "e5e5e5", "platten": "988e83", "balken_holz": "dfdfe0", "balken_stein": "f6e4ce", "balken_schnitz": "bbbab6"
}
const BODEN := "shader_type spatial;
void fragment() {
	vec3 c = vec3(0.24, 0.21, 0.18);
	c = mix(c, vec3(0.34, 0.31, 0.27), smoothstep(0.44, 0.46, COLOR.g));
	c = mix(c, vec3(0.16, 0.24, 0.07), smoothstep(0.45, 0.55, COLOR.r));
	c = mix(c, vec3(0.10, 0.18, 0.20), smoothstep(0.45, 0.55, COLOR.b));
	ALBEDO = c; ROUGHNESS = 0.95; SPECULAR = 0.2;
}"

func _initialize() -> void:
	_los.call_deferred()

func _bild(p: String, normal: bool) -> ImageTexture:
	var i := Image.load_from_file(p)
	i.generate_mipmaps(normal)
	return ImageTexture.create_from_image(i)

func _los() -> void:
	var a := OS.get_cmdline_user_args()
	if a[1] == "neu":
		var mat = load("res://karte/skripte/materialien.gd")
		var t := a[2]
		for n in ["putz", "bruchstein", "ziegel", "backstein", "sandstein"]:
			var m: ShaderMaterial = mat.hol(n)
			m.set_shader_parameter("farbe", _bild(t + "/" + n + ".png", false))
			m.set_shader_parameter("normale", _bild(t + "/" + n + "_n.png", true))
			m.set_shader_parameter("ruhe", 0.0)
		var b: ShaderMaterial = mat.hol("boden")
		var s := Shader.new()
		var c: String = b.shader.code.replace("max(ru, 0.62)", "max(ru, 0.2)").replace("mix(0.62, 0.18,", "mix(0.12, 0.0,")
		var i0 := c.find("vec3 c = ruhig(pflaster")
		var i1 := c.find("c = mix(c, texture(asphalt")
		assert(i0 > 0 and i1 > i0)
		s.code = c.substr(0, i0) + """
		vec2 u1 = q / 2.4;
		vec2 u2 = vec2(0.37, 0.21) - u1;
		float dr = smoothstep(0.2279, 0.2436, textureLod(gras, p / 31.0, 4.0).g);
		float mo = smoothstep(0.2414, 0.2824
	, textureLod(gras, p / 47.0 + 0.3, 3.0).g);
		vec3 c = mix(mix(texture(reihen, u1).rgb, texture(bogen, u1).rgb, mo), mix(texture(reihen, u2).rgb, texture(bogen, u2).rgb, mo), dr);
		vec3 n1 = texture(reihen_n, u1).rgb;
		vec3 n2 = texture(reihen_n, u2).rgb;
		n2.xy = 1.0 - n2.xy;
		vec3 n = mix(n1, n2, dr);
		""" + c.substr(i1).replace("texture(kies, p / 1.9)", "mix(texture(kies, p / 1.05), texture(kies, mat2(vec2(0.34, 0.94), vec2(-0.94, 0.34)) * p / 1.05 + 0.3), dr)").replace("texture(kies_n, p / 1.9)", "texture(kies_n, p / 1.05)").replace("texture(gras, p / 3.1).rgb", "mix(texture(rasen, p / 3.1), texture(rasen, mat2(vec2(0.79, 0.61), vec2(-0.61, 0.79)) * p / 2.7 + 0.4), dr).rgb")
		s.code = s.code.replace("varying vec3 welt;", "uniform sampler2D rasen : source_color, filter_linear_mipmap_anisotropic, repeat_enable;\nvarying vec3 welt;")
		var werte := {}
		for p in ["gras", "asphalt", "asphalt_n"]:
			werte[p] = b.get_shader_parameter(p)
		b.shader = s
		for p in werte:
			b.set_shader_parameter(p, werte[p])
		for p in [["reihen", "pflaster"], ["bogen", "pflaster_moos"], ["platten", "platten"], ["kies", "kies"], ["rasen", "rasen"]]:
			b.set_shader_parameter(p[0], _bild(t + "/" + p[1] + ".png", false))
			b.set_shader_parameter(p[0] + "_n", _bild(t + "/" + p[1] + "_n.png", true))
		for n in ["holz", "stein"]:
			var f := _bild(t + "/" + n + ".png", false)
			var m: StandardMaterial3D = mat.hol(n)
			m.albedo_texture = f
			m.normal_texture = _bild(t + "/" + n + "_n.png", true)
			mat.hol("balken_" + n).set_shader_parameter("farbe", f)
		mat.hol("pholz").set_shader_parameter("farbe", mat.hol("holz").albedo_texture)
	var welt: Node3D = load("res://spiel/start.tscn").instantiate()
	root.add_child(welt)
	await process_frame
	var karte = welt.karte
	var kamera := Camera3D.new()
	kamera.fov = 68.0
	root.add_child(kamera)
	for v in a.slice(3):
		var x := v.split(";")
		var von: Vector3
		var nach: Vector3
		var tief := 5.0
		if x[1] in karte.orte():
			von = karte.platz_vor(x[1])
			nach = karte.fassade(x[1])
		else:
			var z := x[1].split_floats(",")
			von = Vector3(z[0], 0.0, z[1])
			nach = Vector3(z[2], 0.0, z[3])
			if z.size() > 4:
				tief = z[4]
		karte.laden(von, 160.0)
		for i in 3:
			await physics_frame
		von.y = karte.boden(von.x, von.z)
		nach.y = von.y + tief
		welt.spieler.global_position = von + Vector3.UP * 0.1
		welt.spieler.visible = false
		karte.zeit_setzen(int(x[2]))
		for k in welt.find_children("*", "CanvasLayer", true, false):
			k.visible = false
		kamera.look_at_from_position(von + Vector3.UP * 1.75, nach)
		for i in 14:
			kamera.make_current()
			await process_frame
		var vp := root.get_viewport_rid()
		RenderingServer.viewport_set_measure_render_time(vp, true)
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
		for i in 60:
			await process_frame
		var w := []
		for i in 240:
			await process_frame
			w.append(RenderingServer.viewport_get_measured_render_time_gpu(vp))
		w.sort()
		print("Bild: ", x[0], " ", a[1], " Grafikkarte ms, Mitte ", snappedf(w[120], 0.01), " langsam ", snappedf(w[228], 0.01), " Speicher MB ", int(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED) / 1048576.0))
	quit()
