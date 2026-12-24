extends SceneTree
# Schreibt die Ecken der Kachelwände so, wie Godot sie nach dem Import hält (haeuserkarte.py ordnet ihnen Häuser zu).
# Aufruf im Spielordner: godot --headless --path . --script .../haeuser_ecken.gd -- <zielordner>
func _initialize() -> void:
	var ziel := OS.get_cmdline_user_args()[0]
	var plan: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://karte/stadt/stadt.json"))
	var liste := {}
	var d := FileAccess.open(ziel + "/ecken.bin", FileAccess.WRITE)
	for k in plan.kacheln:
		var w: Node = load("res://karte/stadt/kacheln/%s.glb" % k.n).instantiate()
		for mi: MeshInstance3D in w.find_children("*", "MeshInstance3D", true, false):
			for i in mi.mesh.get_surface_count():
				var m := mi.mesh.surface_get_material(i)
				if m == null or m.resource_name not in ["putz", "backstein", "klinker", "bruchstein", "ziegel", "schiefer", "holz"]:
					continue
				var a := mi.mesh.surface_get_arrays(i)
				var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
				liste.get_or_add(k.n, []).append([m.resource_name, v.size(), i, String(mi.name), mi.mesh.surface_get_format(i), mi.transform == Transform3D.IDENTITY])
				d.store_buffer(v.to_byte_array())
				d.store_buffer((a[Mesh.ARRAY_NORMAL] as PackedVector3Array).to_byte_array())
				d.store_buffer((a[Mesh.ARRAY_TEX_UV] as PackedVector2Array).to_byte_array())
				var c := PackedFloat32Array()
				for f in a[Mesh.ARRAY_COLOR]:
					c.append_array([f.r, f.g, f.b])
				d.store_buffer(c.to_byte_array())
		w.free()
	FileAccess.open(ziel + "/ecken.json", FileAccess.WRITE).store_string(JSON.stringify(liste))
	print("Kacheln ", liste.size())
	quit()
