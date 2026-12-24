extends Node
## Bilder vom Schießen, auf der Straße und im Haus, und die Bildrate im Dauerfeuer. Dauert rund eine Minute.
## Aufruf: godot --path . --windowed --resolution 1920x1080 res://tests/schiessen_bilder.tscn -- zielordner

const ORT := "Junkernschänke"

var welt: Node3D
var s: CharacterBody3D
var ordner := ""


## Die Trommel bleibt hier immer voll, sonst lädt die Waffe mitten im Bild oder in der Messung nach
func _process(_delta: float) -> void:
	if welt and welt.waffe:
		welt.waffe.magazin = Waffe.TROMMEL


func _ready() -> void:
	ordner = OS.get_cmdline_user_args()[0]
	welt = load("res://spiel/start.tscn").instantiate()
	add_child(welt)
	s = welt.spieler
	var karte: Karte = welt.karte
	var p := karte.platz_vor(ORT)
	karte.laden(p, 230.0)
	await _bilder(3)
	p.y = karte.boden(p.x, p.z) + 0.1
	s.global_position = p
	var f := karte.fassade(ORT)
	var hin := atan2(p.x - f.x, p.z - f.z)
	s.kopf.rotation = Vector3(0.10, hin, 0.0)
	await _bilder(40)
	await _foto("verfolger_ruhe")
	for i in 4:
		s.kopf.rotation = Vector3(0.02 + 0.06 * i, hin - 0.25 + 0.16 * i, 0.0)
		await _feuern(0.45)
	welt.waffe.abzug = true
	await _bilder(20)
	await _foto("verfolger_feuer")
	welt.waffe.abzug = false
	s.ego = true
	s.kopf.rotation = Vector3(0.10, hin, 0.0)
	await _bilder(60)
	await _foto("ego_ruhe")
	welt.waffe.abzug = true
	await _bilder(20)
	await _foto("ego_feuer")
	welt.waffe.abzug = false
	welt.waffe.zielt = true
	await _bilder(60)
	await _foto("visier")
	await _feuern(0.6)
	await _foto("visier_treffer")
	s.ego = false
	s.kopf.rotation = Vector3(-0.55, hin + 0.3, 0.0)
	await _bilder(60)
	await _feuern(0.3)
	await _foto("boden")
	welt.waffe.zielt = false
	# Von außen: die Figur beim Schießen und die Wand aus der Nähe
	s.kopf.rotation = Vector3(0.10, hin, 0.0)
	await _bilder(40)
	var kamera := Camera3D.new()
	kamera.fov = 45.0
	welt.add_child(kamera)
	for n in [["figur_vorn", Vector3(1.1, 1.6, -2.0)], ["figur_seite", Vector3(2.2, 1.5, 0.1)], ["figur_links", Vector3(-1.6, 1.5, -1.2)]]:
		welt.waffe.abzug = true
		var b := Basis(Vector3.UP, hin)
		kamera.look_at_from_position(s.global_position + b * (n[1] as Vector3), s.global_position + Vector3.UP * 1.25)
		kamera.make_current()
		await _bilder(20)
		await _foto(n[0])
	welt.waffe.abzug = false
	await _bilder(90)
	await _foto("figur_ruhe")
	var t: Vector3 = welt.waffe.zielpunkt()
	var zu := (s.global_position + Vector3.UP * 1.6 - t).normalized()
	kamera.look_at_from_position(t + zu * 2.2, t)
	await _bilder(10)
	await _foto("wand_nah")
	for i in 3:
		welt.treffer(t, welt.waffe._strahl(t + zu * 0.5, t - zu * 0.2).get("normal", zu), welt.waffe.farbe, 7 + i)
		await _bilder(4)
	await _foto("tropfen")
	kamera.queue_free()
	s.kamera.make_current()
	await _messen(hin)
	await _im_haus()
	await _nachts(p, hin)
	get_tree().quit()


## In einem oberen Stockwerk, bei Tag und bei Nacht, dazu mit der Nase an der Wand
func _im_haus() -> void:
	var weg: Array = welt.karte.innen.haeuser.values()[0].weg
	var hoch: float = weg.map(func(q): return q[1]).max()
	var p: Array = weg.filter(func(q): return absf(q[1] - hoch) < 0.1)[-1]
	welt.karte.laden(Vector3(p[0], p[1], p[2]))
	s.global_position = Vector3(p[0], p[1] + 0.05, p[2])
	s.velocity = Vector3.ZERO
	await _bilder(90)
	for i in 6:
		s.kopf.rotation = Vector3(-0.05, TAU * i / 6.0, 0.0)
		await _feuern(0.25)
	await _foto("haus_tag")
	welt.karte.zeit_setzen(2)
	await _bilder(40)
	await _foto("haus_nacht")
	welt.waffe.zielt = true
	await _bilder(40)
	await _foto("haus_visier")
	welt.waffe.zielt = false
	var t: Vector3 = welt.waffe.zielpunkt()
	var zu: Vector3 = s.kopf.global_position - t
	s.global_position -= Vector3(zu.x, 0.0, zu.z) - Vector3(zu.x, 0.0, zu.z).normalized() * 0.4
	await _bilder(40)
	await _foto("nase_an_wand")


## Draußen bei Nacht, aus der Hüfte und durchs Visier
func _nachts(p: Vector3, hin: float) -> void:
	welt.karte.laden(p, 230.0)
	s.global_position = p
	s.velocity = Vector3.ZERO
	s.ego = true
	s.kopf.rotation = Vector3(0.10, hin, 0.0)
	await _bilder(90)
	await _foto("nacht_ruhe")
	welt.waffe.zielt = true
	await _bilder(40)
	await _foto("nacht_visier")
	welt.waffe.zielt = false


func _messen(hin: float) -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	welt.kleckse.leeren()
	s.kopf.rotation = Vector3(0.10, hin, 0.0)
	await _bilder(60)
	print("  Bildrate vorher: ", await _rate(3.0, false, hin))
	print("  Dauerfeuer auf eine Wand: ", await _rate(15.0, true, hin), ", Kleckse: ", welt.kleckse.anzahl())
	print("  Danach, alle Kleckse im Bild: ", await _rate(3.0, false, hin))
	welt.waffe.zielt = true
	await _bilder(60)
	print("  Durchs Visier: ", await _rate(3.0, true, hin))
	await _foto("dauerfeuer")
	welt.waffe.zielt = false


func _rate(dauer: float, feuer: bool, hin: float) -> String:
	welt.waffe.abzug = feuer
	var zeiten: Array[float] = []
	var anfang := Time.get_ticks_usec()
	var alt := anfang
	while alt - anfang < dauer * 1000000.0:
		if feuer:
			var t := float(alt - anfang) / 1000000.0
			s.kopf.rotation = Vector3(0.12 + 0.14 * sin(t * 1.3), hin + 0.5 * sin(t * 0.8), 0.0)
		await get_tree().process_frame
		var jetzt := Time.get_ticks_usec()
		zeiten.append((jetzt - alt) / 1000.0)
		alt = jetzt
	welt.waffe.abzug = false
	zeiten.sort()
	return "%d FPS, langsamstes Hundertstel %.1f ms" % [roundi(zeiten.size() / dauer), zeiten[int(zeiten.size() * 0.99)]]


func _feuern(dauer: float) -> void:
	welt.waffe.abzug = true
	await get_tree().create_timer(dauer).timeout
	welt.waffe.abzug = false
	await _bilder(20)


func _bilder(n: int) -> void:
	for i in n:
		await get_tree().process_frame


func _foto(name_: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%s.png" % [ordner, name_])
