extends Node
## Hocken und Schritte: Wie klein ist die Figur, kommt sie zum Schießen hoch, wie weit hört man Mitspieler, und was dämpft eine Wand?
## Aufruf: godot --headless --fixed-fps 60 --path . res://tests/hocken.tscn
## Mit "-- zielordner" und Fenster statt --headless kommen Bilder dazu.

var welt: Node3D
var s: CharacterBody3D
var fehler := 0


func _ready() -> void:
	welt = load("res://spiel/start.tscn").instantiate()
	add_child(welt)
	s = welt.spieler
	await _bilder(90)
	await _haltungen()
	await _rennen()
	await _hoeren()
	await _mitspieler()
	if not OS.get_cmdline_user_args().is_empty():
		await _fotos(OS.get_cmdline_user_args()[0])
	print("Hocktest: ", "ok" if fehler == 0 else "%d FEHLER" % fehler)
	get_tree().quit(mini(fehler, 1))


## Scheitel über den Füßen: der Kopfknochen und 26 cm Kopf mit Mütze darüber
func _scheitel(k: Koerper) -> float:
	var kopf := k.knochen("Head")
	return (kopf.origin + kopf.basis.y.normalized() * 0.264).y - k.global_position.y


func _haltungen() -> void:
	s.ego = true
	_pruefen(_scheitel(s.figur) > 1.7, "Steht aufrecht, Scheitel %.2f m" % _scheitel(s.figur))
	_taste(KEY_SHIFT, true)
	await _bilder(60)
	var auge: float = s.kopf.global_position.y - s.global_position.y
	_pruefen(s.hockt and _scheitel(s.figur) < 0.95, "Shift: hockt, Scheitel %.2f m, Augen %.2f m" % [_scheitel(s.figur), auge])
	_pruefen(absf(auge - 0.72) < 0.03, "Der Blick ist mit unten")
	welt.waffe.zielt = true
	# Im Test ist die Maus nicht gefangen, ohne Fenster lässt die Waffe trotzdem nicht los
	await _bilder(40)
	_pruefen(_scheitel(s.figur) > 1.15 and _scheitel(s.figur) < 1.45, "Zielen: kommt hoch, Scheitel %.2f m" % _scheitel(s.figur))
	welt.waffe.zielt = false
	welt.waffe.magazin = 3
	welt.waffe.nachladen()
	await _bilder(60)
	_pruefen(welt.waffe.laedt and _scheitel(s.figur) < 0.95, "Nachladen geht unten, Scheitel %.2f m" % _scheitel(s.figur))
	_taste(KEY_SHIFT, false)
	await _bilder(60)
	_pruefen(not s.hockt and _scheitel(s.figur) > 1.7, "Shift losgelassen: steht wieder")
	_taste(KEY_SHIFT, true)
	await _bilder(30)
	_tippen(KEY_SPACE, 3)
	await _bilder(5)
	_pruefen(not s.hockt and not s.is_on_floor(), "Springen richtet auf")
	await _bilder(60)
	_pruefen(s.hockt, "Nach der Landung wieder geduckt, Shift ist noch gedrückt")
	_taste(KEY_SHIFT, false)
	await _bilder(30)


## Zielen und Schleichen bremsen das Rennen nur. Danach rennt sie weiter, ohne neues Doppel-W.
func _rennen() -> void:
	_tippen(KEY_W)
	await _bilder(3)
	_taste(KEY_W, true)
	await _bilder(60)
	_pruefen(_tempo() > 7.0, "Zweimal W: rennt, %.1f m/s" % _tempo())
	welt.waffe.zielt = true
	await _bilder(40)
	_pruefen(_tempo() < 3.7, "Zielen bremst, %.1f m/s" % _tempo())
	welt.waffe.zielt = false
	await _bilder(40)
	_pruefen(_tempo() > 7.0, "Nicht mehr zielen: rennt sofort weiter, %.1f m/s" % _tempo())
	_taste(KEY_SHIFT, true)
	await _bilder(40)
	_pruefen(_tempo() < 1.9 and s.hockt, "Shift: schleicht, %.1f m/s" % _tempo())
	_taste(KEY_SHIFT, false)
	await _bilder(40)
	_pruefen(_tempo() > 7.0, "Shift losgelassen: rennt weiter, %.1f m/s" % _tempo())
	_taste(KEY_W, false)
	await _bilder(40)
	OS.delay_msec(500)   # Doppeltippen misst echte Zeit, ohne Bild läuft der Test schneller als sie
	_taste(KEY_W, true)
	await _bilder(40)
	_pruefen(absf(_tempo() - 5.0) < 0.3, "Einmal W nach dem Anhalten: läuft nur, %.1f m/s" % _tempo())
	_taste(KEY_W, false)
	await _bilder(40)


func _tempo() -> float:
	return Vector2(s.velocity.x, s.velocity.z).length()


## Ein Mitspieler geht in verschiedenen Entfernungen, freie Sicht und hinter einer Wand
func _hoeren() -> void:
	var klang: Klang = welt.klang
	s.ego = true
	await _bilder(20)
	var ohr: Vector3 = s.kamera.global_position
	# In die Luft gelegt, dort steht nichts dazwischen
	for art: Array in [["geduckt", 1.7, true, 3.0], ["langsam", 2.0, false, 8.0], ["laufen", 5.0, false, 25.0], ["rennen", 7.5, false, 45.0]]:
		var weit := Koerper.hoerweite(art[1], art[2])
		_pruefen(is_equal_approx(weit, art[3]), "%s hört man %d m weit" % [art[0], roundi(weit)])
		_pruefen(klang.schritt(ohr + Vector3.UP * weit * 0.9, weit, "stein") and not klang.schritt(ohr + Vector3.UP * weit * 1.05, weit, "stein"), "%s: knapp davor zu hören, knapp dahinter nicht" % art[0])
	var wand := StaticBody3D.new()
	var form := CollisionShape3D.new()
	var kasten := BoxShape3D.new()
	kasten.size = Vector3(8.0, 0.3, 8.0)
	form.shape = kasten
	wand.add_child(form)
	add_child(wand)
	wand.global_position = ohr + Vector3.UP * 4.0
	await _bilder(3)
	var vorher: int = klang.gespielt.get("schritt_dumpf", 0)
	_pruefen(klang.schritt(ohr + Vector3.UP * 10.0, 25.0, "holz") and klang.gespielt.get("schritt_dumpf", 0) == vorher + 1, "Hinter einer Wand klingt es dumpf")
	_pruefen(not klang.schritt(ohr + Vector3.UP * 20.0, 25.0, "holz"), "Hinter einer Wand hört man weniger weit")
	wand.queue_free()
	await _bilder(3)
	var eigene: int = klang.gespielt.get("schritt_eigen", 0)
	_taste(KEY_W, true)
	await _bilder(90)
	_taste(KEY_W, false)
	await _bilder(30)
	_pruefen(klang.gespielt.get("schritt_eigen", 0) - eigene in range(3, 9), "Eigene Schritte beim Laufen: %d in 1,5 s" % (klang.gespielt.get("schritt_eigen", 0) - eigene))


## Eine Figur aus dem Netz hockt: Name weg, kleiner zu treffen. Ihre Kugelform endet am Scheitel.
func _mitspieler() -> void:
	var f := Mitspieler.new()
	f.farbe = 2
	f.spielername = "Probe"
	add_child(f)
	var hier: Vector3 = s.global_position + Vector3(0.0, 0.0, 3.0)
	for art: Array in [["steht", 0, 1.8], ["hockt", Mitspieler.HOCKT, 0.88], ["zielt aus der Hocke", Mitspieler.HOCKT | Mitspieler.ANSCHLAG | Mitspieler.ZIELT, 1.33]]:
		for i in 60:
			f.zeit = Time.get_ticks_msec()
			f.ort = hier
			f.zustand = Mitspieler.BODEN | art[1]
			f._angekommen()
			await get_tree().process_frame
			if DisplayServer.get_name() == "headless":
				OS.delay_msec(12)
		var hoch: float = (f._form.shape as CapsuleShape3D).height
		_pruefen(absf(hoch - art[2]) < 0.03 and absf(hoch - _scheitel(f.koerper())) < 0.14, "Mitspieler %s: treffbar bis %.2f m, Scheitel %.2f m" % [art[0], hoch, _scheitel(f.koerper())])
		_pruefen(f._schild.visible == (art[1] == 0), "Name %s" % ("sichtbar" if art[1] == 0 else "ausgeblendet"))
	f.queue_free()


## Alle vier Haltungen von der Seite, dazu der Blick des Spielers aus der Hocke
func _fotos(ordner: String) -> void:
	s.ego = false
	var k := Camera3D.new()
	k.fov = 40.0
	add_child(k)
	k.make_current()
	var hin := func(name_: String, zielen: bool) -> void:
		for i in 45:
			welt.waffe._seit_schuss = 0.0 if zielen else 10.0
			await get_tree().process_frame
		var b := Basis(Vector3.UP, s.figur.rotation.y)
		k.look_at_from_position(s.global_position + b * Vector3(2.4, 1.1, 1.9), s.global_position + Vector3.UP * 0.7)
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/%s.png" % [ordner, name_])
	_taste(KEY_SHIFT, true)
	await hin.call("hocken", false)
	await hin.call("knien", true)
	_taste(KEY_W, true)
	await hin.call("hockgang", false)
	await hin.call("hockgang_zielen", true)
	_taste(KEY_W, false)
	s.kamera.make_current()
	await _bilder(60)
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(ordner + "/verfolger.png")
	_taste(KEY_SHIFT, false)


func _pruefen(gut: bool, was: String) -> void:
	print("ok      " if gut else "FEHLER  ", was)
	fehler += int(not gut)


func _bilder(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func _tippen(k: Key, halten := 1) -> void:
	_taste(k, true)
	for i in halten:
		await get_tree().physics_frame
	_taste(k, false)


func _taste(k: Key, an: bool) -> void:
	var e := InputEventKey.new()
	e.physical_keycode = k
	e.pressed = an
	Input.parse_input_event(e)
	Input.flush_buffered_events()
