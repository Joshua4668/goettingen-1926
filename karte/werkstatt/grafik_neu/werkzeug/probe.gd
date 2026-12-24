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
		load(a[2] + "/werkzeug/flaechen.gd").anwenden(a[2])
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
		await RenderingServer.frame_post_draw
		print("Bild: ", x[0], " ", root.get_texture().get_image().save_png(a[0] + x[0] + "_" + a[1] + ".png"))
	quit()
