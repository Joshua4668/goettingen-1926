extends "res://tests/paintball.gd"
## Sucht Startplätze für die Viertel der Gänsejagd: auf der Straße, überall ungefähr gleich weit zu laufen bis zur Gans und weit auseinander.
## Druckt Zeilen für Gaensejagd.VIERTEL. Aufruf: godot --headless --fixed-fps 60 --path . res://tests/viertel_suchen.tscn -- Zindelstraße
## Ein Viertel dauert ein bis zwei Minuten, mehrere am besten gleichzeitig starten.

const WO := {"Zindelstraße": Vector2(24, 91), "Groner Straße": Vector2(-48, 113), "Rote Straße": Vector2(93, 45), "Jüdenstraße": Vector2(166, -95), "Rote Straße Ost": Vector2(216, 5), "Johannisstraße": Vector2(-104, -1), "Barfüßerstraße": Vector2(89, -39), "Nikolaistraße": Vector2(-13, 27)}
const WEITE := 75.0
const RAND := 78
const PLAETZE_JE := 6
## So lang darf der Weg zur Gans sein
const WEG := Vector2(52.0, 88.0)

var netzlinien: Array = []


func _ready() -> void:
	welt = load("res://spiel/start.tscn").instantiate()
	add_child(welt)
	await get_tree().physics_frame
	var daten: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://karte/stadt/stadt.json"))
	for linien: Array in daten.strassen.values():
		netzlinien.append_array(linien)
	for n: String in OS.get_cmdline_user_args() if OS.get_cmdline_user_args() else PackedStringArray(WO.keys()):
		await _suchen(n, WO[n])
	get_tree().quit()


func _suchen(name_: String, m: Vector2) -> void:
	welt.spieler.global_position = Vector3(m.x, 60.0, m.y)
	welt.spieler.fest = true
	welt.karte.laden(Vector3(m.x, 0.0, m.y), 140.0)
	await get_tree().physics_frame
	await get_tree().physics_frame
	# Begehbare Meter: frei auf Kopfhöhe und keine Stufe zum Nachbarn
	var raum: PhysicsDirectSpaceState3D = (welt as Node3D).get_world_3d().direct_space_state
	var frage := PhysicsShapeQueryParameters3D.new()
	var form := CapsuleShape3D.new()
	form.radius = 0.4
	form.height = 1.6
	frage.shape = form
	frage.exclude = [welt.spieler.get_rid()]
	var hoehe := {}
	for x in range(-RAND, RAND + 1):
		for z in range(-RAND, RAND + 1):
			var h: float = welt.karte.boden(m.x + x, m.y + z)
			frage.transform.origin = Vector3(m.x + x, h + 1.25, m.y + z)
			if absf(h) < 6.0 and raum.intersect_shape(frage, 1).is_empty():
				hoehe[Vector2i(x, z)] = h
	var gitter := AStarGrid2D.new()
	gitter.region = Rect2i(-RAND, -RAND, 2 * RAND + 1, 2 * RAND + 1)
	gitter.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	gitter.update()
	for x in range(-RAND, RAND + 1):
		for z in range(-RAND, RAND + 1):
			var c := Vector2i(x, z)
			var zu := not hoehe.has(c)
			for d: Vector2i in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
				if not zu and hoehe.has(c + d) and absf(hoehe[c + d] - hoehe[c]) > 0.6:
					zu = true
			gitter.set_point_solid(c, zu)
	# Punkte auf den Straßen, die Gans steht auf dem mittelsten
	var punkte: Array[Array] = []
	for l: Array in netzlinien:
		for i in l.size() - 1:
			var a := Vector2(l[i][0], l[i][1])
			var b := Vector2(l[i + 1][0], l[i + 1][1])
			var schritte := maxi(1, int(a.distance_to(b) / 3.0))
			for j in schritte:
				var p := a.lerp(b, (j + 0.5) / schritte)
				if p.distance_to(m) < WEITE - 7.0 and not gitter.is_point_solid(Vector2i((p - m).round())):
					punkte.append([p, (b - a).normalized()])
	if punkte.is_empty():
		print(name_, ": keine Straße")
		return
	punkte.sort_custom(func(a: Array, b: Array) -> bool: return (a[0] as Vector2).distance_to(m) < (b[0] as Vector2).distance_to(m))
	var gans: Vector2 = punkte[0][0]
	var ziel := Vector2i((gans - m).round())
	var gut: Array[Array] = []
	for e in punkte:
		var p: Vector2 = e[0]
		var weg := gitter.get_id_path(Vector2i((p - m).round()), ziel)
		var lang := 0.0
		for i in weg.size() - 1:
			lang += Vector2(weg[i + 1] - weg[i]).length()
		if lang < WEG.x or lang > WEG.y:
			continue
		var hin := Vector2(weg[8] - weg[0])
		var vorn: Vector2 = e[1] if hin.dot(e[1]) > 0.0 else -e[1]
		for seite: float in [1.0, -1.0]:
			var platz := [p.snappedf(0.1), (p + vorn * 25.0).snappedf(0.1), seite]
			if (await _platz_fehler(platz)).is_empty():
				gut.append([platz, lang])
				break
	# Die Auswahl, bei der der kleinste Abstand am größten ist
	var beste: Array[Array] = []
	var weit := 0.0
	for anfang in gut:
		var wahl: Array[Array] = [anfang]
		var klein := INF
		while wahl.size() < PLAETZE_JE and wahl.size() < gut.size():
			var naechster: Array = []
			var d := -1.0
			for g in gut:
				var nah := INF
				for w in wahl:
					nah = minf(nah, (g[0][0] as Vector2).distance_to(w[0][0]))
				if nah > d:
					d = nah
					naechster = g
			wahl.append(naechster)
			klein = minf(klein, d)
		if klein > weit:
			weit = klein
			beste = wahl
	beste.sort_custom(func(a: Array, b: Array) -> bool: return ((a[0][0] as Vector2) - m).angle() < ((b[0][0] as Vector2) - m).angle())
	print("# %s: %d gute Stellen, kleinster Abstand %.0f m, Wege %s, %d Haustüren" % [name_, gut.size(), weit, ", ".join(beste.map(func(b: Array) -> String: return "%.0f" % b[1])), welt.karte.haustueren(Vector3(m.x, 0.0, m.y), WEITE).size()])
	print("	{\"name\": \"%s\", \"mitte\": Vector2%s, \"weite\": %.1f, \"gans\": Vector2%s, \"plaetze\": [" % [name_, m, WEITE, gans.snappedf(0.1)])
	for b in beste:
		print("		[Vector2%s, Vector2%s, %.1f]," % [b[0][0], b[0][1], b[0][2]])
	print("	]},")
