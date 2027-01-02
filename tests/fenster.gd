extends Node
## Fenster: Kugel zerbricht die Scheibe und fliegt weiter, Sprung aus jedem Stockwerk, Abrollen, Heilen, Haus aus- und wieder einbauen.
## Aufruf: godot --headless --fixed-fps 60 --path . res://tests/fenster.tscn
## Mit "-- zielordner" und Fenster statt --headless kommen Bilder dazu.

const HAEUSER := 14

var welt: Node3D
var s: CharacterBody3D
var karte: Karte
var ordner := ""
var fehler := 0


func _ready() -> void:
	if not OS.get_cmdline_user_args().is_empty():
		ordner = OS.get_cmdline_user_args()[0]
	welt = load("res://spiel/start.tscn").instantiate()
	add_child(welt)
	s = welt.spieler
	karte = welt.karte
	await _schritte(20)
	var haeuser: Array = karte.innen.haeuser.keys()
	haeuser.sort_custom(func(a: String, b: String) -> bool: return _weit(a) < _weit(b))
	await _alle_oeffnungen(haeuser.slice(0, HAEUSER))
	await _spruenge(haeuser)
	await _heilen(haeuser[0])
	print("Fenstertest: ", "ok" if fehler == 0 else "%d FEHLER" % fehler)
	get_tree().quit(mini(fehler, 1))


func _weit(n: String) -> float:
	return (karte.innen.haeuser[n].mitte as Vector2).distance_to(Vector2(Karte.START.x, Karte.START.z))


func _hin(n: String) -> void:
	var m: Vector2 = karte.innen.haeuser[n].mitte
	s.fest = true
	s.global_position = Vector3(m.x, 30.0, m.y)
	s.velocity = Vector3.ZERO
	karte.laden(s.global_position, 90.0)
	await _schritte(3)
	karte.laden(s.global_position, 90.0)
	await _schritte(3)


## Eine Kugel durch jede Scheibe: Kommt sie durch?
func _alle_oeffnungen(liste: Array) -> void:
	var zahl := 0
	var durch := 0
	var aus := 0
	var hoch := 0
	for n: String in liste:
		await _hin(n)
		if not karte.innen.da.has(n):
			_pruefen(false, "Haus %s ist geladen" % n)
			continue
		var h: Dictionary = karte.innen.haeuser[n]
		for f: Dictionary in karte.scheiben.fenster(n):
			zahl += 1
			var nummern: Array[int] = []
			var von: Vector3 = f.mitte - f.aus * 0.8
			var t: Dictionary = welt.kugeln.strahl(von, f.mitte + f.aus * 0.5, false, nummern)
			var gut: bool = t.is_empty() and (nummern.has(f.nr) or karte.scheiben.gekreuzt(von, f.mitte + f.aus * 0.5).has(f.nr))
			durch += int(gut)
			if not gut:
				print("  Kugel bleibt hängen: %s Nr. %d, %s" % [n, f.nr, "keine Wand" if t.is_empty() else "%.2f m vor der Scheibe" % (t.position - f.mitte).dot(f.aus)])
			# Von einem Platz im Zimmer aus: Springt die Figur hier hinaus?
			var boden := -INF
			for b: float in h.boden:
				if b < f.mitte.y - f.hoehe * 0.5 + 0.35:
					boden = maxf(boden, b)
			var a := karte.ausstieg(Vector3(f.mitte.x, boden, f.mitte.z) - f.aus * 0.8, f.aus)
			aus += int(not a.is_empty())
			hoch += int(not a.is_empty() and a.bank.y - h.boden[0] > 2.6)
	_pruefen(durch > zahl * 0.97, "Kugeln fliegen durch %d von %d Fenstern" % [durch, zahl])
	_pruefen(hoch > zahl * 0.4, "Hinausspringen geht an %d von %d Fenstern, davon %d oben" % [aus, zahl, hoch])


## Aus jedem Stockwerk einmal: schießen, springen, abrollen
func _spruenge(haeuser: Array) -> void:
	var offen := {1: true, 2: true, 3: true}
	for n: String in haeuser.slice(0, 40):
		if offen.is_empty():
			break
		await _hin(n)
		var h: Dictionary = karte.innen.haeuser[n]
		for f: Dictionary in karte.scheiben.fenster(n):
			var stock := -1
			for i in h.boden.size():
				if h.boden[i] < f.mitte.y - f.hoehe * 0.5 + 0.35:
					stock = i
			if not offen.has(stock) or karte.kaputte_scheiben().has(f.nr):
				continue
			var fuss: Vector3 = Vector3(f.mitte.x, h.boden[stock] + 0.05, f.mitte.z) - f.aus * 0.85
			if karte.ausstieg(fuss, f.aus).is_empty() or not s.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(fuss + Vector3.UP, fuss + Vector3.UP * 0.3, 1)).is_empty():
				continue
			# Hier zählt der tiefe Sturz bis zur Straße, Sprünge auf Nachbardächer prüft tests/daecher.gd
			var davor: Vector3 = f.mitte + f.aus * 1.5
			if Daecher.darunter(s.get_world_3d().direct_space_state, davor, 15.0) or Daecher.darunter(s.get_world_3d().direct_space_state, davor + f.aus * 2.5, 15.0):
				continue
			offen.erase(stock)
			await _sprung(f, fuss, stock)
			break
	_pruefen(offen.is_empty(), "Aus jedem Stockwerk gesprungen, es fehlen %s" % [offen.keys()])


func _sprung(f: Dictionary, fuss: Vector3, stock: int) -> void:
	s.global_position = fuss
	s.velocity = Vector3.ZERO
	s.fest = false
	s.kopf.rotation = Vector3(0.0, atan2(-f.aus.x, -f.aus.z), 0.0)
	await _schritte(30)
	if ordner != "" and stock == 2:
		await _foto("1_heil")
	if stock != 1:   # aus dem ersten Stock durch die heile Scheibe
		var auge: Vector3 = s.kopf.global_position
		welt.waffe.geschossen.emit(auge, (f.mitte - auge).normalized(), Color("0fa3b1"), 7, 0.0)
		await _schritte(8 if ordner != "" else 3)
		_pruefen(karte.kaputte_scheiben().has(f.nr), "%d. Stock: Der Schuss hat die Scheibe zerbrochen" % stock)
		if ordner != "" and stock == 2:
			await _foto("2_bricht")
			await _schritte(60)
			await _foto("3_offen")
	var a: Dictionary = welt.ausstieg
	_pruefen(not a.is_empty(), "%d. Stock: Das Spiel bietet den Sprung an" % stock)
	if a.is_empty():
		return
	var aussen: Camera3D
	if ordner != "":
		aussen = Camera3D.new()
		welt.add_child(aussen)
		aussen.look_at_from_position(f.mitte + f.aus * 2.4 + f.quer * 2.2 + Vector3.UP * 0.3, f.mitte)
		aussen.make_current()
	s.hinausspringen(a)
	var gerollt := false
	var tiefster := 0.0
	var bild := 0
	for i in 300:
		await _schritte(1)
		if aussen:
			aussen.look_at(s.global_position + Vector3.UP * 0.7)
			aussen.global_position.y = lerpf(aussen.global_position.y, maxf(s.global_position.y + 1.2, 1.5), 0.08)
			# Im Haus sieht man die eigene Figur sonst nicht
			for m: GeometryInstance3D in s.figur.find_children("*", "GeometryInstance3D", true, false):
				m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
			if i % 7 == 4 and bild < 24:
				await _foto("sprung%d_%02d" % [stock, bild])
				bild += 1
		gerollt = gerollt or s.kunst == "abrollen"
		tiefster = minf(tiefster, s.velocity.y)
		if gerollt and s.kunst == "":
			break
	if aussen:
		s.kamera.make_current()
		aussen.queue_free()
	_pruefen(karte.kaputte_scheiben().has(f.nr), "%d. Stock: Die Scheibe ist nach dem Sprung kaputt" % stock)
	_pruefen(gerollt and s.is_on_floor() and s.kunst == "", "%d. Stock: %.1f m gefallen, abgerollt und wieder auf den Beinen" % [stock, fuss.y - s.global_position.y])
	_pruefen(not karte.drinnen(s.global_position) and (s.global_position - f.mitte).dot(f.aus) > 1.0, "%d. Stock: Die Figur steht draußen" % stock)
	await _schritte(40)
	_pruefen(absf(s.figur._modell.rotation.x) < 0.01 and s.figur._modell.position.length() < 0.01, "%d. Stock: Die Figur steht gerade" % stock)


## Das Haus wird abgebaut und wieder aufgebaut, danach heilt die Scheibe
func _heilen(n: String) -> void:
	await _hin(n)
	var f: Dictionary = karte.scheiben.fenster(n)[0]
	welt.netz.fenster.alle_heil()
	welt.netz.fenster.treffen(f.nr, f.mitte, f.aus)
	_pruefen(karte.innen.da[n].kaputt.size() == 1, "Scheibe ist im Haus geöffnet")
	karte.innen._ausbauen(n)
	await _schritte(2)
	karte.innen.sofort(s.global_position)
	_pruefen(karte.innen.da[n].kaputt.size() == 1, "Nach dem Neuladen ist sie noch offen")
	s.fest = true
	welt.netz.fenster._seit[f.nr] = Fensterbruch.HEIL
	s.global_position = f.mitte
	await _schritte(3)
	_pruefen(karte.kaputte_scheiben().size() == 1, "Solange jemand davor steht, heilt sie nicht")
	s.global_position = f.mitte + f.aus * 12.0 + Vector3.UP * 3.0
	welt.netz.fenster._seit[f.nr] = Fensterbruch.HEIL
	await _schritte(20)
	_pruefen(karte.kaputte_scheiben().is_empty() and karte.innen.da[n].kaputt.is_empty(), "Danach ist sie wieder heil")


func _schritte(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func _foto(name_: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%s.png" % [ordner, name_])


func _pruefen(gut: bool, was: String) -> void:
	print("  ok: " if gut else "  FEHLER: ", was)
	fehler += int(not gut)
