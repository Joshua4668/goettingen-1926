extends Node
## Sucht Stellen, an denen man stecken bleibt: Die Figur fällt auf jeden Wagen und jeden anderen Kasten der Stadt,
## läuft über alle Treppen am Wall und muss überall von selbst wieder wegkommen.
## Aufruf: "teil teile" zum Aufteilen, dahinter "alle" für jeden Kasten statt einer Stichprobe von JE_ART
## oder "umher x z", um rund um einen Punkt eine Minute lang kreuz und quer zu laufen und zu springen.
## "nahe x z" prüft nur die Kästen im Umkreis von 6 m um einen Punkt.
## In drei Fällen wird die Figur außerdem eingemauert und muss mit F wieder herauskommen.

## Gegenstände mit eigener Kollision, auf die man springen kann
const KAESTEN := ["leiterwagen", "pritschenwagen", "bollerwagen", "baeckerkarren", "stand", "stand2", "pumpe", "kompost", "huehnerstall", "fahrradstaender",
	"fass", "kisten", "kistenstapel", "holzstapel", "buecherkarren", "auslagetisch", "regentonne", "kuebel", "bank"]
## Davon ist Deckung: Farbkugeln müssen darin stecken bleiben, außer in engen Gassen, dort sind sie nicht fest
const DECKUNG := ["fass", "kisten", "kistenstapel", "holzstapel", "buecherkarren", "auslagetisch", "regentonne", "bank"]
## Treppen am Wall: unteres Ende, oberes Ende (x, z). Ohne die bei (556, -18) und (358, -477), dort verläuft der Rand des Spielfelds.
const TREPPEN := [
	[-434.5, 162.6, -437.3, 158.8], [-163.6, 340.4, -166.8, 344.5], [-111.7, -459.0, -113.3, -464.5], [-113.3, -464.5, -117.0, -470.1],
	[-117.0, -470.1, -120.8, -473.5], [383.7, 322.0, 376.2, 323.4], [548.6, -13.1, 540.9, -7.7],
	[-380.3, 245.7, -376.7, 242.8], [223.4, -605.6, 219.8, -603.2], [219.1, -601.9, 219.3, -599.3], [236.7, -554.6, 238.0, -557.8],
	[-171.6, 323.2, -171.5, 326.5], [151.4, -584.2, 149.6, -580.7], [149.6, -580.7, 149.2, -578.6], [-414.0, 163.1, -411.1, 168.0],
	[318.8, -507.4, 323.9, -509.6], [428.2, -270.7, 431.6, -256.2],
	[412.0, -268.6, 420.8, -271.8], [422.8, -272.5, 427.0, -271.1], [59.3, -538.9, 58.3, -542.4]
]

## So viele Kästen je Art prüft die Stichprobe, gleichmäßig über die Stadt verteilt
const JE_ART := 12

var welt: Node3D
var s: CharacterBody3D
var fehler := 0
var deckung := Vector2i.ZERO


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var teil := int(a[0]) if a.size() > 1 else 0
	var teile := int(a[1]) if a.size() > 1 else 1
	welt = load("res://spiel/start.tscn").instantiate()
	add_child(welt)
	s = welt.spieler
	for i in 20:
		await get_tree().physics_frame
	if "umher" in a:
		var i := a.find("umher")
		await _umher(Vector3(float(a[i + 1]), 0.0, float(a[i + 2])), teil)
		print("Umhergelaufen, %d Fehler" % fehler)
		get_tree().quit(0 if fehler == 0 else 1)
		return
	if "nahe" in a:
		var i := a.find("nahe")
		var ort := Vector2(float(a[i + 1]), float(a[i + 2]))
		for k: Array in _kaesten(true):
			if Vector2(k[1].x, k[1].z).distance_to(ort) < 6.0:
				print("%s bei %s" % [k[0], k[1].snapped(Vector3.ONE * 0.01)])
				await _kasten(k[0], k[1])
		print("Rundum geprüft, %d Fehler" % fehler)
		get_tree().quit(0 if fehler == 0 else 1)
		return
	var proben := _kaesten("alle" in a)
	var anzahl := 0
	for i in proben.size():
		if i % teile == teil:
			anzahl += 1
			await _kasten(proben[i][0], proben[i][1])
	if teil == 0:
		await _taste_f()
	for i in TREPPEN.size():
		if i % teile == teil:
			anzahl += 1
			await _treppe(TREPPEN[i])
	print("Deckung: %d von %d Fässern, Kisten und Bänken halten Farbkugeln auf" % [deckung.x, deckung.y])
	if deckung.x < deckung.y * 0.7:
		fehler += 1
		print("FEHLER: zu wenig feste Deckung")
	print("Steckentest: %d Stellen geprüft, %d Fehler" % [anzahl, fehler])
	get_tree().quit(0 if fehler == 0 else 1)


func _kaesten(alle: bool) -> Array:
	var je := {}
	for k in welt.karte.stadt.plan.kacheln:
		var datei := FileAccess.open("res://karte/stadt/kacheln/%s.bin" % k.n, FileAccess.READ)
		for e in k.m:
			var p := datei.get_buffer(int(e[1]) * 64).to_float32_array()
			if e[0] in KAESTEN:
				for i in range(0, p.size(), 16):
					je.get_or_add(e[0], []).append([e[0], Vector3(p[i + 3], p[i + 7], p[i + 11])])
	var aus := []
	for art in je:
		var l: Array = je[art]
		var n := l.size() if alle else mini(JE_ART, l.size())
		for i in n:
			aus.append(l[i * l.size() / n])
	return aus


func _hin(p: Vector3) -> void:
	s.global_position = p
	s.velocity = Vector3.ZERO
	s.reset_physics_interpolation()


func _kasten(art: String, mitte: Vector3) -> void:
	# Erst hinstellen, dann laden: Was weit weg von der Figur liegt, räumt die Karte sonst gleich wieder weg
	_hin(mitte + Vector3.UP * 2.4)
	welt.karte.laden(mitte, 75.0)
	for i in 2:
		await get_tree().physics_frame
	if art in DECKUNG:
		var frage := PhysicsRayQueryParameters3D.create(mitte + Vector3.UP * 1.4, mitte + Vector3.UP * 0.25, 1)
		var treffer := s.get_world_3d().direct_space_state.intersect_ray(frage)
		deckung += Vector2i(int(not treffer.is_empty()), 1)
	for ab: Vector2 in [Vector2.ZERO, Vector2(0.45, 0.2), Vector2(-0.45, -0.2)]:
		# Steht der Kasten an einer Hauswand, läge der Versatz dahinter, und die Figur fiele ins geschlossene Haus
		var wand := PhysicsRayQueryParameters3D.create(mitte + Vector3.UP * 1.4, mitte + Vector3(ab.x * 1.6, 1.4, ab.y * 1.6), 1, [s.get_rid()])
		wand.hit_back_faces = true
		if ab != Vector2.ZERO and s.get_world_3d().direct_space_state.intersect_ray(wand):
			continue
		_hin(mitte + Vector3(ab.x, 2.4, ab.y))
		for i in 50:
			await get_tree().physics_frame
		var da := s.global_position
		if not await _weg(mitte, 2.6):
			fehler += 1
			print("Steckt in %s bei %s, gelandet %.2f über dem Boden" % [art, mitte.snapped(Vector3.ONE * 0.1), da.y - mitte.y])
			return


## Kommt die Figur mit Laufen und Springen weit genug weg?
func _weg(von: Vector3, weit: float, springen := true) -> bool:
	for r in 8:
		s.kopf.rotation.y = TAU * r / 8.0
		_taste(KEY_W, true)
		_taste(KEY_SPACE, springen)
		var frei := false
		for i in 70:
			await get_tree().physics_frame
			if Vector2(s.global_position.x - von.x, s.global_position.z - von.z).length() > weit:
				frei = true
				break
		_taste(KEY_W, false)
		_taste(KEY_SPACE, false)
		if frei:
			return true
	return false


## Hinauf und hinunter laufen, dazu an jeder Stelle quer über die Breite hineinfallen
func _treppe(t: Array) -> void:
	var u := Vector3(t[0], 0.0, t[1])
	var o := Vector3(t[2], 0.0, t[3])
	_hin(u + Vector3.UP * 3.0)
	welt.karte.laden(u, 90.0)
	for i in 2:
		await get_tree().physics_frame
	var d := (o - u).normalized()
	var n := Vector3(-d.z, 0.0, d.x)
	for seite: float in [0.0, 0.55, -0.55]:
		for r: Array in [[u - d * 0.6, o], [o, u - d * 0.6]]:
			var a: Vector3 = r[0] + n * seite
			var b: Vector3 = r[1] + n * seite
			await _laufen(a, b)
	for q in range(1, 10, 2):
		for seite: float in [-1.4, -1.0, -0.6, 0.0, 0.6, 1.0, 1.4]:
			var p := u.lerp(o, q / 10.0) + n * seite
			p.y = welt.karte.boden(p.x, p.z) + 0.6
			_hin(p)
			for i in 25:
				await get_tree().physics_frame
			var da := s.global_position
			if not await _weg(da, 1.0, false):
				fehler += 1
				print("Steckt an der Treppe %s, %.1f daneben, bei %s, %.2f unter der Fläche" % [t, seite, da.snapped(Vector3.ONE * 0.1), p.y - 0.6 - da.y])


func _laufen(a: Vector3, b: Vector3) -> void:
	_hin(Vector3(a.x, welt.karte.boden(a.x, a.z) + 0.3, a.z))
	for i in 10:
		await get_tree().physics_frame
	_taste(KEY_W, true)
	var steht := 0
	var alt := s.global_position
	while steht < 45:
		await get_tree().physics_frame
		var r := Vector2(b.x - s.global_position.x, b.z - s.global_position.z)
		if r.length() < 0.4:
			break
		s.kopf.rotation.y = atan2(-r.x, -r.y)
		steht = steht + 1 if alt.distance_to(s.global_position) < 0.02 else 0
		alt = s.global_position
	_taste(KEY_W, false)
	if steht >= 45:
		fehler += 1
		for i in s.get_slide_collision_count():
			var c := s.get_slide_collision(i)
			var wand: Node = c.get_collider()
			print("  dagegen: %s bei %s, Richtung %s" % [wand.get_parent().name if wand.get_parent() != welt.karte.stadt else "Rand des Spielfelds", c.get_position().snapped(Vector3.ONE * 0.1), c.get_normal().snapped(Vector3.ONE * 0.1)])
		print("Hängt auf der Treppe von %s nach %s bei %s" % [a.snapped(Vector3.ONE * 0.1), b.snapped(Vector3.ONE * 0.1), s.global_position.snapped(Vector3.ONE * 0.1)])


func _taste(k: Key, an: bool) -> void:
	var e := InputEventKey.new()
	e.physical_keycode = k
	e.pressed = an
	Input.parse_input_event(e)


## F gedrückt halten, bis die Figur versetzt ist
func _halten() -> void:
	_taste(KEY_F, true)
	for i in 60:
		await get_tree().physics_frame
	_taste(KEY_F, false)
	for i in 100:
		await get_tree().physics_frame


## Vier Meter laufen, eine Kiste um die Figur bauen, F halten: Sie muss in der Nähe, am Boden und frei stehen.
## Einmal auf dem Markt, einmal im Haus, einmal ohne vorher zu laufen.
func _taste_f() -> void:
	var im_haus: Vector3 = welt.karte.platz_vor("Aula")
	for fall in ["Markt", "Aula", "ohne Weg"]:
		var p := Karte.START
		if fall == "Aula":
			p = im_haus
		welt.karte.laden(p, 90.0)
		for i in 2:
			await get_tree().physics_frame
		_hin(Vector3(p.x, welt.karte.boden(p.x, p.z) + 0.2, p.z))
		for i in 20:
			await get_tree().physics_frame
		if fall != "ohne Weg":
			await _weg(s.global_position, 4.0, false)
			for i in 20:
				await get_tree().physics_frame
		var kiste := StaticBody3D.new()
		for w in 4:
			var k := CollisionShape3D.new()
			k.shape = BoxShape3D.new()
			k.shape.size = Vector3(1.2, 3.0, 0.1)
			k.position = Vector3(0.0, 1.5, 0.5).rotated(Vector3.UP, TAU * w / 4.0)
			k.rotation.y = TAU * w / 4.0
			kiste.add_child(k)
		welt.add_child(kiste)
		kiste.global_position = s.global_position
		await get_tree().physics_frame
		var vorher := s.global_position
		var fest := not await _weg(vorher, 1.0)
		await _halten()
		var weit := vorher.distance_to(s.global_position)
		var gut: bool = fest and weit > 1.0 and weit < 16.0 and s.is_on_floor() and await _weg(s.global_position, 1.2)
		print("Taste F (%s): %.1f m versetzt, %s" % [fall, weit, "gut" if gut else "FEHLER, eingemauert war sie: %s" % fest])
		if not gut:
			fehler += 1
		kiste.queue_free()


## Läuft rund um einen Ort zufällig umher, bis zu 6 m weit, und meldet jede Stelle, an der es nicht mehr weitergeht
func _umher(ort: Vector3, keim: int) -> void:
	var zufall := RandomNumberGenerator.new()
	zufall.seed = 1926 + keim
	welt.karte.laden(ort, 90.0)
	for i in 2:
		await get_tree().physics_frame
	for runde in 60:
		var p := ort + Vector3(zufall.randf_range(-3.5, 3.5), 0.0, zufall.randf_range(-3.5, 3.5))
		_hin(Vector3(p.x, welt.karte.boden(p.x, p.z) + 0.4, p.z))
		for i in 12:
			var alt := s.global_position
			s.kopf.rotation.y = zufall.randf() * TAU
			if Vector2(alt.x - ort.x, alt.z - ort.z).length() > 5.0:
				s.kopf.rotation.y = atan2(alt.x - ort.x, alt.z - ort.z)
			_taste(KEY_W, true)
			_taste(KEY_SPACE, zufall.randf() < 0.4)
			for k in 40:
				await get_tree().physics_frame
			_taste(KEY_W, false)
			_taste(KEY_SPACE, false)
			if alt.distance_to(s.global_position) < 0.3 and not await _weg(alt, 1.2):
				fehler += 1
				var fest := s.global_position
				await _halten()
				var weit := fest.distance_to(s.global_position)
				print("  F: %.1f m versetzt, danach %s" % [weit, "frei" if await _weg(s.global_position, 1.2) else "IMMER NOCH FEST"])
				print("Steckt bei %s, oberste Fläche dort %.2f" % [s.global_position.snapped(Vector3.ONE * 0.01), welt.karte.boden(s.global_position.x, s.global_position.z)])
				break
