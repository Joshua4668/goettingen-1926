extends Node
## Prüft das Schießen: Abzug, Schnellfeuer, Trefferort, dünne Wände, Streuung und die Höchstzahl der Kleckse.
## Aufruf: godot --headless --fixed-fps 60 --path . res://tests/schiessen.tscn
## Ohne --headless prüft es auch die echten Mausklicks. Bilder und Bildrate: schiessen_bilder.tscn

var welt: Node3D
var s: CharacterBody3D
var gut := true
var treffer: Array = []
var schuesse: Array = []


func _ready() -> void:
	welt = load("res://spiel/start.tscn").instantiate()
	add_child(welt)
	s = welt.spieler
	welt.kugeln.getroffen.connect(func(o, n, f, z): treffer.append([o, n, f, z]))
	welt.waffe.geschossen.connect(func(o, r, _f, z, st): schuesse.append([o, r, z, st]))
	await _warten(40)
	await _abzug()
	await _nachladen()
	await _ort()
	await _duenn()
	await _blickwinkel()
	_streuung()
	_hoechstzahl()
	print("Schießtest: %s" % ("gut" if gut else "FEHLER"))
	get_tree().quit(0 if gut else 1)


func _warten(bilder: int) -> void:
	for i in bilder:
		await get_tree().physics_frame


func _pruefen(ok: bool, was: String) -> void:
	print(("  ok: " if ok else "  FEHLER: ") + was)
	gut = gut and ok


func _maus(knopf: MouseButton, an: bool) -> void:
	var e := InputEventMouseButton.new()
	e.button_index = knopf
	e.pressed = an
	Input.parse_input_event(e)
	Input.flush_buffered_events()


func _abzug() -> void:
	# Ohne Bildschirm kennt Godot keine gefangene Maus, dort wird der Abzug direkt gedrückt
	var echt := DisplayServer.get_name() != "headless"
	if echt:
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
		_maus(MOUSE_BUTTON_LEFT, true)
		await _warten(15)
		_maus(MOUSE_BUTTON_LEFT, false)
		_pruefen(schuesse.is_empty() and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED, "Der Klick, der die Maus einfängt, schießt nicht")
		_maus(MOUSE_BUTTON_LEFT, true)
		_maus(MOUSE_BUTTON_LEFT, false)
		await _warten(15)
		_pruefen(schuesse.size() == 1, "Ein kurzer Klick ist genau ein Schuss (%d)" % schuesse.size())
		schuesse.clear()
		if OS.has_feature("macos"):
			_taste(true, KEY_Q)
			await _warten(30)
			_pruefen(welt.waffe.zielt and s.kamera.fov < 60.0, "Mac: Q gehalten zielt (Blickwinkel %.0f Grad)" % s.kamera.fov)
			_maus(MOUSE_BUTTON_LEFT, true)
			_maus(MOUSE_BUTTON_LEFT, false)
			await _warten(15)
			_pruefen(schuesse.size() == 1 and welt.waffe.zielt, "Mac: Klick schießt, während Q gehalten ist")
			_taste(false, KEY_Q)
			await _warten(30)
			_pruefen(not welt.waffe.zielt, "Mac: Q losgelassen zielt nicht mehr")
			schuesse.clear()
		_maus(MOUSE_BUTTON_LEFT, true)
	else:
		welt.waffe.abzug = true
	await _warten(120)
	if echt:
		_maus(MOUSE_BUTTON_LEFT, false)
	else:
		welt.waffe.abzug = false
	var n := schuesse.size()
	await _warten(30)
	_pruefen(n >= 18 and n <= 21, "Schnellfeuer: %d Schüsse in 2 Sekunden" % n)
	_pruefen(schuesse.size() == n, "Losgelassen ist Schluss")


## Eine Trommel hat 50 Schuss, danach wird von selbst nachgeladen. Mit R geht es auch früher.
func _nachladen() -> void:
	var w: Waffe = welt.waffe
	var toene: Array = []
	w.geraeusch.connect(func(n): toene.append(n))
	var klang: Dictionary = welt.klang.gespielt
	w.magazin = Waffe.TROMMEL
	w.nachladen()
	_pruefen(not w.laedt, "Volle Trommel: nichts zu laden")
	schuesse.clear()
	var vorher: int = klang.get("schuss", 0)
	var bilder := 0
	while not w.laedt and bilder < 600:
		w.abzug = true
		await get_tree().physics_frame
		bilder += 1
	_pruefen(schuesse.size() == Waffe.TROMMEL and w.magazin == 0, "Eine Trommel hat %d Schuss" % schuesse.size())
	_pruefen(klang["schuss"] - vorher == schuesse.size(), "Jeder Schuss ist zu hören")
	var weit := 0.0
	bilder = 0
	while w.laedt and bilder < 600:
		w.abzug = true
		weit = maxf(weit, (w._teile[0].trommel as Node3D).position.length())
		await get_tree().physics_frame
		bilder += 1
	_pruefen(schuesse.size() == Waffe.TROMMEL and w.magazin == Waffe.TROMMEL, "Beim Nachladen fällt kein Schuss, danach ist sie voll")
	_pruefen(absf(bilder / 60.0 - Waffe.LADEZEIT - 0.3) < 0.1, "Nachladen dauert %.1f Sekunden" % (bilder / 60.0))
	_pruefen(toene == ["leer", "trommel_raus", "trommel_rein", "spannen"], "Geräusche in der richtigen Folge: %s" % ", ".join(toene))
	await _warten(30)
	w.abzug = false
	_pruefen(schuesse.size() > Waffe.TROMMEL, "Wer den Abzug hält, schießt danach weiter")
	_pruefen(weit > 0.4 and (w._teile[0].trommel as Node3D).position.length() < 0.001, "Die Trommel kommt heraus und sitzt wieder")
	# Mit Bildschirm über die echte Taste
	if DisplayServer.get_name() == "headless":
		w.nachladen()
	else:
		_taste(true, KEY_R)
		_taste(false, KEY_R)
	_pruefen(w.laedt, "R beginnt das Nachladen")
	await _warten(roundi(Waffe.LADEZEIT * 60.0) + 5)
	_pruefen(not w.laedt and w.magazin == Waffe.TROMMEL, "R lädt auch eine halb volle Trommel")
	await _warten(30)
	_pruefen(klang.get("klecks", 0) > 0, "Aufschläge sind zu hören (%d)" % klang.get("klecks", 0))
	schuesse.clear()


## Schüsse ohne Streuung in viele Richtungen müssen dort landen, wohin die Bildmitte zeigt
func _ort() -> void:
	for ansicht in ["Ego", "Verfolger", "Visier"]:
		s.ego = ansicht == "Ego"
		welt.waffe.zielt = ansicht == "Visier"
		await _warten(60)
		var weit := 0.0
		var zahl := 0
		var schief := 0
		var richtungen := 24 if DisplayServer.get_name() == "headless" else 6
		for i in richtungen:
			s.kopf.rotation = Vector3([-0.5, -0.12, 0.08][i % 3], TAU * i / richtungen, 0.0)
			await _warten(12)
			var ziel: Vector3 = welt.waffe.zielpunkt()
			var d := ziel.distance_to(s.global_position)
			if d > 60.0 or d < 2.0:
				continue
			treffer.clear()
			schuesse.clear()
			welt.waffe._schiessen()
			# Derselbe Schuss noch einmal ohne Streuung
			welt.kugeln.schuss(schuesse[0][0], schuesse[0][1], Color.WHITE, 0)
			await _warten(60)
			for t in treffer:
				if t[2] != Color.WHITE:
					continue
				zahl += 1
				weit = maxf(weit, (t[0] as Vector3).distance_to(ziel))
				if (t[1] as Vector3).dot(schuesse[0][1]) > 0.0 or absf((t[1] as Vector3).length() - 1.0) > 0.01:
					schief += 1
		_pruefen(zahl > richtungen / 3 and weit < 0.6, "%s: %d Treffer, höchstens %.2f m neben der Bildmitte" % [ansicht, zahl, weit])
		_pruefen(schief == 0, "%s: Klecks zeigt zum Schützen" % ansicht)
	s.ego = false
	welt.waffe.zielt = false


func _duenn() -> void:
	var wand := StaticBody3D.new()
	var k := CollisionShape3D.new()
	var form := BoxShape3D.new()
	form.size = Vector3(4.0, 4.0, 0.01)
	k.shape = form
	wand.add_child(k)
	welt.add_child(wand)
	wand.global_position = Vector3(0.0, 300.0, -20.0)
	await _warten(2)
	treffer.clear()
	for i in 20:
		welt.kugeln.schuss(Vector3(0.0, 300.0, i * 0.07), Vector3.FORWARD, Color.RED, i)
	await _warten(60)
	var fest := treffer.filter(func(t): return absf(t[0].z + 19.995) < 0.01).size()
	_pruefen(fest == 20, "Dünne Wand hält alle Kugeln auf (%d von 20)" % fest)
	wand.queue_free()


## Rennen weitet den Blick, Zielen verengt ihn. Beides zusammen darf sich nicht in die Quere kommen.
func _blickwinkel() -> void:
	# Auf einer ebenen Platte hoch über der Stadt, damit nichts im Weg steht
	var platte := StaticBody3D.new()
	var k := CollisionShape3D.new()
	k.shape = WorldBoundaryShape3D.new()
	platte.add_child(k)
	welt.add_child(platte)
	platte.global_position.y = 200.0
	s.global_position = Vector3(80.0, 200.1, 10.0)
	s.velocity = Vector3.ZERO
	_taste(true)
	_taste(false)
	_taste(true)
	await _warten(90)
	var rennen: float = s.kamera.fov
	welt.waffe.magazin = Waffe.TROMMEL
	welt.waffe.abzug = true
	await _warten(30)
	var feuer: float = s.kamera.fov
	welt.waffe.abzug = false
	welt.waffe.zielt = true
	await _warten(60)
	var ziel: float = s.kamera.fov
	var tempo := Vector2(s.velocity.x, s.velocity.z).length()
	welt.waffe.zielt = false
	await _warten(120)
	var danach: float = s.kamera.fov
	_taste(false)
	_pruefen(absf(rennen - s.BLICK_RENNEN) < 0.5 and absf(feuer - s.BLICK_RENNEN) < 0.5, "Rennen weitet den Blick auf %.0f Grad, auch beim Schießen (%.0f)" % [rennen, feuer])
	_pruefen(absf(ziel - Waffe.BLICK_ZIEL) < 0.5 and tempo < 3.6, "Zielen verengt ihn auf %.0f Grad und bremst auf %.1f m/s" % [ziel, tempo])
	_pruefen(absf(danach - s.BLICK) < 0.5, "Danach ist er wieder normal (%.0f)" % danach)
	platte.queue_free()


func _taste(an: bool, taste := KEY_W) -> void:
	var e := InputEventKey.new()
	e.physical_keycode = taste
	e.pressed = an
	Input.parse_input_event(e)
	Input.flush_buffered_events()


func _streuung() -> void:
	var gleich := true
	var weit := 0.0
	var arten := {}
	for i in 200:
		var r := Farbkugeln.streuen(Vector3(1.0, 0.2, -0.5), i, 3.0)
		gleich = gleich and r == Farbkugeln.streuen(Vector3(1.0, 0.2, -0.5), i, 3.0)
		weit = maxf(weit, rad_to_deg(r.angle_to(Vector3(1.0, 0.2, -0.5))))
		arten[r.snapped(Vector3.ONE * 0.0001)] = true
	_pruefen(gleich and weit <= 3.01 and weit > 2.0 and arten.size() > 150, "Streuung: gleiche Startzahl, gleiche Bahn, höchstens %.1f Grad" % weit)


func _hoechstzahl() -> void:
	var k: Kleckse = welt.kleckse
	k.leeren()
	k.klecks(Vector3(0.0, 200.0, 0.0), Vector3.UP, Color.RED, 1)
	k.klecks(Vector3(0.02, 200.0, 0.0), Vector3.UP, Color.RED, 2)
	_pruefen(k.anzahl() == 1, "Zweimal dieselbe Stelle gibt einen Klecks")
	for i in 400:
		k.klecks(Vector3(i, 200.0, 5.0), Vector3(0.0, 0.0, 1.0), Color.RED, i)
	var aelteste: float = k._liste[0].ort.x
	var kleber := k.get_children().filter(func(d): return d is Decal and not d.is_queued_for_deletion()).size()
	_pruefen(k.anzahl() == Kleckse.HOECHSTENS and kleber == Kleckse.HOECHSTENS, "400 Treffer, aber nur %d Kleckse (%d Aufkleber)" % [k.anzahl(), kleber])
	_pruefen(aelteste == 400 - Kleckse.HOECHSTENS, "Die ältesten verschwinden zuerst")
	var b: Basis = k._liste.back().fleck.global_basis
	_pruefen(b.y.is_equal_approx(Vector3.BACK) and b.z.y < -0.9, "Der Klecks liegt flach an der Wand, Nasen nach unten")
	k.leeren()
