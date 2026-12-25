extends Node
## Echte Fenster der großen Gebäude: Kugel durch jede Scheibe, Sprung hinaus, Sicht hinein und hinaus, Zerbrechen und Heilen.
## Aufruf: godot --headless --fixed-fps 60 --path . res://tests/grossfenster.tscn [-- aula ...]
## Mit "bilder <ordner>" und Fenster statt --headless kommen je Gebäude Bilder dazu.

var welt: Node3D
var s: CharacterBody3D
var karte: Karte
var gross: Node3D
var ordner := ""
var fehler := 0


func _ready() -> void:
	var wahl := OS.get_cmdline_user_args()
	if wahl.size() > 1 and wahl[0] == "bilder":
		ordner = wahl[1]
		wahl = wahl.slice(2)
	welt = load("res://spiel/start.tscn").instantiate()
	add_child(welt)
	s = welt.spieler
	karte = welt.karte
	gross = karte.gross
	await _schritte(20)
	var namen: Array = Array(wahl) if not wahl.is_empty() else gross.haeuser.keys().filter(func(n: String) -> bool: return not gross.haeuser[n].fenster.is_empty())
	_pruefen(not namen.is_empty(), "%d große Gebäude mit echten Fenstern" % namen.size())
	for n: String in namen:
		await _haus(n)
	print("Großfenstertest: ", "ok" if fehler == 0 else "%d FEHLER" % fehler)
	get_tree().quit(mini(fehler, 1))


func _haus(n: String) -> void:
	var h: Dictionary = gross.haeuser[n]
	s.fest = true
	s.velocity = Vector3.ZERO
	for i in 2:
		s.global_position = Vector3(h.weltmitte.x, 40.0, h.weltmitte.y)
		karte.laden(s.global_position, 100.0)
		await _schritte(25)
	_pruefen(gross.da.has(n) and not gross.da[n].fenster.is_empty(), "%s: Scheiben sind eingebaut" % n)
	if not gross.da.has(n) or gross.da[n].fenster.is_empty():
		return
	var liste: Array = karte.scheiben.fenster(n)
	_pruefen(liste.size() == h.fenster.size(), "%s: %d Scheiben, erwartet %d" % [n, liste.size(), h.fenster.size()])
	var durch := 0
	var frei := []
	for f: Dictionary in liste:
		var nummern: Array[int] = []
		var von: Vector3 = f.mitte - f.aus * 1.45
		var t: Dictionary = welt.kugeln.strahl(von, f.mitte + f.aus * 0.7, false, nummern)
		var gut: bool = t.is_empty() and (nummern.has(f.nr) or karte.scheiben.gekreuzt(von, f.mitte + f.aus * 0.7).has(f.nr))
		durch += int(gut)
		if not gut:
			print("  Kugel bleibt hängen: %s Nr. %d %s, %s" % [n, f.nr, _hausmass(h, f.mitte), "Scheibe nicht bemerkt" if t.is_empty() else "%.2f m vor der Scheibe" % (t.position - f.mitte).dot(f.aus)])
		var fuss := _fuss(f)
		if fuss.is_finite() and not karte.ausstieg(fuss, f.aus).is_empty():
			frei.append([f, fuss])
	_pruefen(durch == liste.size(), "%s: Kugeln fliegen durch %d von %d Fenstern" % [n, durch, liste.size()])
	print("  %s: Hinausspringen geht an %d von %d Fenstern" % [n, frei.size(), liste.size()])
	if n != "reitstall":   # dort sitzen die Fenster 2,7 m über dem Boden
		_pruefen(not frei.is_empty(), "%s: Es gibt ein Fenster zum Hinausspringen" % n)
	await _sicht(n, h, liste)
	if not frei.is_empty():
		await _sprung(n, frei[0][0], frei[0][1])
		await _sprung(n, frei[-1][0], frei[-1][1])


## Fußboden im Raum vor dem Fenster, INF wenn keiner nah genug unter der Fensterbank liegt. Am Auditorium und am Theater
## liegen viele Fenster direkt am Kartenrand, dort gibt es keinen Sprung
func _fuss(f: Dictionary) -> Vector3:
	var p: Vector3 = f.mitte - f.aus * 1.4
	p.y = f.mitte.y - f.hoehe * 0.5 + 0.25
	var t := s.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p, p + Vector3.DOWN * 1.9, 1))
	return t.position + Vector3.UP * 0.03 if t else Vector3.INF


## Von draußen sieht man den Raum, von drinnen die Stadt
func _sicht(n: String, h: Dictionary, liste: Array) -> void:
	var kamera := Camera3D.new()
	welt.add_child(kamera)
	kamera.make_current()
	var gesehen := {}
	var raus := 0
	var gruppen := {}
	for f: Dictionary in liste:
		var g: String = gross._gruppe(n, f)
		if gruppen.has(g):
			continue
		gruppen[g] = true
		kamera.look_at_from_position(f.mitte + f.aus * 5.0 + f.quer * 0.7, f.mitte)
		await _schritte(3)
		if gross.da[n].gruppen[g].all(func(mi: MeshInstance3D) -> bool: return mi.visible):
			gesehen[g] = true
		await _foto("%s_%s_1_hinein" % [n, g])
		kamera.look_at_from_position(f.mitte + f.aus * 25.0 + f.quer * 4.0, f.mitte)
		await _schritte(3)
		await _foto("%s_%s_2_weit" % [n, g])
		kamera.look_at_from_position(f.mitte - f.aus * 3.2 - f.quer * 0.8, f.mitte + f.aus * 2.0)
		await _schritte(3)
		raus += int(karte.stadt.visible)
		await _foto("%s_%s_3_hinaus" % [n, g])
	_pruefen(gesehen.size() == gruppen.size(), "%s: Von draußen sieht man in %d von %d Räumen" % [n, gesehen.size(), gruppen.size()])
	_pruefen(raus == gruppen.size(), "%s: Aus %d von %d Räumen sieht man die Stadt" % [n, raus, gruppen.size()])
	s.kamera.make_current()
	kamera.queue_free()


func _sprung(n: String, f: Dictionary, fuss: Vector3) -> void:
	s.global_position = fuss
	s.velocity = Vector3.ZERO
	s.fest = false
	s.kopf.rotation = Vector3(0.0, atan2(-f.aus.x, -f.aus.z), 0.0)
	await _schritte(30)
	var auge: Vector3 = s.kopf.global_position
	welt.waffe.geschossen.emit(auge, (f.mitte - auge).normalized(), Color("0fa3b1"), 7, 0.0)
	await _schritte(8)
	var wo := "%s Nr. %d %s" % [n, f.nr, _hausmass(gross.haeuser[n], f.mitte)]
	_pruefen(karte.kaputte_scheiben().has(f.nr), wo + ": Der Schuss zerbricht die Scheibe")
	await _schritte(60)
	await _foto("%s_%d_4_kaputt" % [n, f.nr])
	var a: Dictionary = welt.ausstieg
	if a.is_empty():
		print("  Figur steht bei %s, wollte %s, drinnen %s, am Boden %s" % [_hausmass(gross.haeuser[n], s.global_position), _hausmass(gross.haeuser[n], fuss), s.drinnen, s.is_on_floor()])
	_pruefen(not a.is_empty(), wo + ": Das Spiel bietet den Sprung an")
	if not a.is_empty():
		s.hinausspringen(a)
		var gerollt := false
		for i in 400:
			await _schritte(1)
			gerollt = gerollt or s.kunst == "abrollen"
			if gerollt and s.kunst == "":
				break
		await _schritte(20)
		_pruefen(s.is_on_floor() and not karte.drinnen(s.global_position) and (s.global_position - f.mitte).dot(f.aus) > 0.6, wo + ": Die Figur steht draußen, %.1f m tiefer" % (fuss.y - s.global_position.y))
	s.fest = true
	welt.netz.fenster.alle_heil()
	await _schritte(3)
	_pruefen(not karte.kaputte_scheiben().has(f.nr), wo + ": Die Scheibe ist wieder heil")


func _hausmass(h: Dictionary, p: Vector3) -> Vector3:
	return gross._innen(h, p).snapped(Vector3.ONE * 0.1)


func _schritte(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func _foto(name_: String) -> void:
	if ordner == "":
		return
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%s.png" % [ordner, name_])


func _pruefen(gut: bool, was: String) -> void:
	print("  ok: " if gut else "  FEHLER: ", was)
	fehler += int(not gut)
