extends Node3D
## Stellt einzelne Bauteile aus karte/stadt/module.glb nebeneinander und macht ein Bild davon.
## Aufruf: Godot --path . res://tests/bauteile.tscn -- bild.jpg name1,name2 [Kamerahöhe] [Drehung in Grad]


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var karte := Karte.new()
	add_child(karte)
	await get_tree().process_frame
	karte.stadt.visible = false
	var boden := MeshInstance3D.new()
	boden.mesh = PlaneMesh.new()
	boden.mesh.size = Vector2(200, 200)
	var stoff := StandardMaterial3D.new()
	stoff.albedo_color = Color(0.42, 0.45, 0.34)
	boden.material_override = stoff
	boden.position.y = 300.0
	add_child(boden)
	var x := 0.0
	var tief := 1.0
	var hoch := 1.0
	var drehung := deg_to_rad(float(a[3]) if a.size() > 3 else 0.0)
	for n in a[1].split(","):
		var netz: ArrayMesh = karte.stadt.teile[n]
		var box := Transform3D(Basis(Vector3.UP, drehung), Vector3.ZERO) * netz.get_aabb()
		var mi := MeshInstance3D.new()
		mi.mesh = netz
		add_child(mi)
		x += 0.35 - box.position.x
		mi.position = Vector3(x, 300.0, 0.0)
		mi.rotation.y = drehung
		x += box.end.x
		tief = maxf(tief, box.end.z)
		hoch = maxf(hoch, box.end.y)
	var kamera := Camera3D.new()
	add_child(kamera)
	kamera.fov = 40.0
	var weit := maxf(x * 0.5 / tan(deg_to_rad(20.0)) / 1.75, hoch * 0.6 / tan(deg_to_rad(20.0))) + tief
	kamera.look_at_from_position(Vector3(x * 0.5, 300.0 + (float(a[2]) if a.size() > 2 else hoch * 0.8), weit), Vector3(x * 0.5, 300.0 + hoch * 0.45, 0.0))
	kamera.make_current()
	for i in 20:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg(a[0], 0.9)
	get_tree().quit()
