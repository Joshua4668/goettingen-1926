extends Node
## Bilder: Kutsche an jedem Startplatz und das Aussteigen Bild für Bild, aus dem Kopf und von außen.
## Aufruf: godot --path . --windowed --resolution 1280x720 res://tests/kutsche_bilder.tscn -- zielordner

var welt: Node3D
var s: CharacterBody3D
var ordner := ""


func _ready() -> void:
	ordner = OS.get_cmdline_user_args()[0]
	welt = load("res://spiel/start.tscn").instantiate()
	add_child(welt)
	s = welt.spieler
	var netz: Netz = welt.netz
	var spiel := netz.paintball
	await _bilder(20)
	netz.eroeffnen("Joshua", 0, true)
	netz.suche.stop_advertising()
	var aussen := Camera3D.new()
	aussen.fov = 55.0
	welt.add_child(aussen)
	for i in Paintball.PLAETZE.size():
		var platz: Array = Paintball.PLAETZE[i]
		netz.figur(1).farbe = i % 4
		spiel._vorfahren(1, i, true)
		spiel._hinstellen(i)
		await get_tree().physics_frame
		await get_tree().physics_frame
		await get_tree().physics_frame
		var k: Kutsche = spiel.kutschen[1]
		var d: Vector2 = (platz[1] - platz[0]).normalized()
		var vorn := Vector3(d.x, 0.0, d.y)
		var quer := vorn.cross(Vector3.UP) * -(platz[2] as float)
		aussen.look_at_from_position(k.global_position + vorn * 4.2 + quer * 4.6 + Vector3.UP * 1.9, k.global_position + Vector3.UP * 0.9 + quer * 0.5)
		if i == 0:
			for b in 8:
				aussen.make_current()
				# Von innen gesehen ist die eigene Figur sonst unsichtbar
				for m: GeometryInstance3D in s.figur.find_children("*", "GeometryInstance3D", true, false):
					m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
				await get_tree().process_frame
				await _foto("steigt_%02d" % (b * 2))
				s.kamera.make_current()
				await get_tree().process_frame
				await _foto("steigt_%02d" % (b * 2 + 1))
				var bis: float = 1.5 * (b + 1) / 8.0
				while s.kunst != "" and s.kunst_zeit < bis:
					await get_tree().physics_frame
		aussen.make_current()
		await _bilder(50)
		await _foto("platz_%d" % i)
	welt.karte.zeit_setzen(2)
	await _bilder(40)
	await _foto("nacht")
	get_tree().quit()


func _bilder(n: int) -> void:
	for i in n:
		await get_tree().process_frame


func _foto(name_: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%s.png" % [ordner, name_])
