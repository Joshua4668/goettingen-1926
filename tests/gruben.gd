extends "res://tests/hoefe.gd"
## Sucht alle Stellen der Stadt, in die man vom Dach fallen kann und aus denen man nicht mehr herauskäme: Lichthöfe, Blockinnenflächen, Spalten.
## Tastet die Stadt von oben ab und läuft von jeder Stelle unter freiem Himmel weiter, auch mit Springen, Stürzen und über die Leitern (karte/skripte/leitern.gd).
## Aufruf: bash werkzeuge/gruben.sh          prüft, ob jede Grube einen Ausgang hat
##         bash werkzeuge/gruben.sh leitern  stellt die Leitern neu auf (karte/stadt/leitern.json), nach jedem Kartenbau

## Abstand der Strahlen von oben, in Rasterschritten
const WEITE := 2
const GROB := 2.0
const NAH_AM_DACH := 8.0
## So hoch dürfen Leitern sein
const HOECHSTENS := 16.0
## Kleinere Winkel zwischen Haus und Mauer bekommen keine Leiter. F bringt dort den eigenen Weg zurück aufs Dach, mit der echten Figur geprüft
const ECKE := 2.0

var gruben: Array[Dictionary] = []


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var ziel := a[0]
	if ziel == "sammeln":
		get_tree().quit(_sammeln(a[1]))
		return
	var teil := int(a[1])
	var teile := int(a[2])
	var bauen := "leitern" in a
	_stadt()
	if bauen:
		leitern.clear()
	var kacheln: Array = karte.stadt.plan.kacheln.filter(func(k: Dictionary) -> bool: return not k.has("haus"))
	kacheln.sort_custom(func(x: Dictionary, y: Dictionary) -> bool: return x.x * 1000.0 + x.z < y.x * 1000.0 + y.z)
	@warning_ignore("integer_division")
	kacheln = kacheln.slice(kacheln.size() * teil / teile, kacheln.size() * (teil + 1) / teile)
	if "nahe" in a:
		var ort := Vector2(float(a[a.find("nahe") + 1]), float(a[a.find("nahe") + 2]))
		kacheln = kacheln.filter(func(k: Dictionary) -> bool: return absf(k.x - ort.x) <= 41.0 and absf(k.z - ort.y) <= 41.0)
	for k: Dictionary in kacheln:
		karte.stadt.sofort(Vector3(k.x, 0.0, k.z), 125.0)
	for n: String in karte.innen.haeuser:
		if kacheln.any(func(k: Dictionary) -> bool: return (karte.innen.haeuser[n].mitte as Vector2).distance_to(Vector2(k.x, k.z)) < 110.0) and karte.innen._kacheln_da(karte.innen.haeuser[n]):
			karte.innen._einbauen(n, load("res://karte/innen/" + n + ".glb"))
	for n: String in karte.gross.haeuser:
		if kacheln.any(func(k: Dictionary) -> bool: return (karte.scheiben._mitte(karte.gross.haeuser[n]) as Vector2).distance_to(Vector2(k.x, k.z)) < 130.0):
			karte.gross._einbauen(n)
	await _bereit()
	var geladen := Time.get_ticks_msec() / 1000.0
	var rand := PackedVector2Array()
	for q in karte.stadt.plan.rand:
		rand.append(Vector2(q[0], q[1]))
	# Erst grob: Wie hoch liegen die Dächer? Weiter als NAH_AM_DACH von ihnen weg kann niemand hinunterfallen
	var hoch := {}
	var kandidaten: Array[Vector3] = []
	var stellen := 0
	for k: Dictionary in kacheln:
		for i in range(roundi((k.x - 50.0) / G), roundi((k.x + 50.0) / G), WEITE):
			for j in range(roundi((k.z - 50.0) / G), roundi((k.z + 50.0) / G), WEITE):
				var in_kachel: bool = absf(i * G - k.x) <= 40.0 and absf(j * G - k.z) <= 40.0
				if not in_kachel and (i % (WEITE * 2) != 0 or j % (WEITE * 2) != 0):
					continue
				strahl.from = Vector3(i * G, 90.0, j * G)
				strahl.to = Vector3(i * G, -25.0, j * G)
				var t := raum.intersect_ray(strahl)
				if t.is_empty():
					continue
				if (t.collider as CollisionObject3D).collision_layer == Daecher.EBENE:
					var feld := Vector2i((Vector2(i, j) * G / GROB).floor())
					hoch[feld] = maxf(hoch.get(feld, -INF), t.position.y)
					# Auch niedrige Dächer zwischen höheren Wänden können Gruben sein
					if in_kachel and t.normal.y >= STEIL_DACH and i % (WEITE * 2) == 0 and j % (WEITE * 2) == 0:
						kandidaten.append(t.position)
				elif in_kachel and t.normal.y >= STEIL:
					kandidaten.append(t.position)
	var ringsum := {}
	var weit := ceili(NAH_AM_DACH / GROB)
	for feld: Vector2i in hoch:
		for x in range(-weit, weit + 1):
			for z in range(-weit, weit + 1):
				if Vector2(x, z).length() <= weit:
					ringsum[feld + Vector2i(x, z)] = maxf(ringsum.get(feld + Vector2i(x, z), -INF), hoch[feld])
	for p in kandidaten:
		if ringsum.get(Vector2i((Vector2(p.x, p.z) / GROB).floor()), -INF) < p.y + 0.5:
			continue
		var c := _stelle(Vector2i((Vector2(p.x, p.z) / G).round()), p.y + 0.5)
		if c.z == -999 or gut.has(c) or schlecht.has(c) or not Geometry2D.is_point_in_polygon(Vector2(p.x, p.z), rand):
			continue
		stellen += 1
		if _neben_gut(c) or not _offen(_punkt(c)):
			continue
		var vorher := schlecht.size()
		if not _heraus(c):
			gruben.append({"zellen": schlecht.keys().slice(vorher)})
	var gesucht := Time.get_ticks_msec() / 1000.0
	var liste := []
	while true:
		var neu: Array = gruben.map(func(g: Dictionary) -> Dictionary: return _grube(g.zellen, bauen))
		var mit := neu.filter(func(g: Dictionary) -> bool: return not g.leiter.is_empty())
		liste.append_array(mit)
		if mit.is_empty():
			liste.append_array(neu)
			break
		# Aus mancher Grube kommt man erst heraus, wenn die daneben eine Leiter hat, oder die Leiter hilft nur einem Teil: noch einmal schauen
		for g: Dictionary in mit:
			_leiter_merken(_ort(g.leiter[0]), _ort(g.leiter[2]))
		leitern_nah.clear()
		gruben.clear()
		var alte := schlecht.keys()
		schlecht.clear()
		for c: Vector3i in alte:
			if gut.has(c) or schlecht.has(c) or _neben_gut(c) or not _offen(_punkt(c)):
				continue
			var vorher := schlecht.size()
			if not _heraus(c):
				gruben.append({"zellen": schlecht.keys().slice(vorher)})
	var d := FileAccess.open(ziel, FileAccess.WRITE)
	d.store_string(JSON.stringify(liste))
	d.close()
	var ohne := liste.filter(func(g: Dictionary) -> bool: return g.leiter.is_empty() and g.flaeche >= ECKE)
	for g: Dictionary in liste:
		if g.leiter.is_empty() and g.flaeche < ECKE:
			print("Ecke (%.1f, %.1f, %.1f), %.1f m²: heraus geht es mit F" % [g.ort[0], g.ort[1], g.ort[2], g.flaeche])
	for g: Dictionary in ohne:
		print("Grube ohne Ausgang (%.1f, %.1f, %.1f): %.1f m², %.0f %% unter einem Dach" % [g.ort[0], g.ort[1], g.ort[2], g.flaeche, g.dunkel * 100.0])
	print("Grubensuche Teil %d: %d Stellen, %d Gruben, %d ohne Ausgang, %.0f s (laden %.0f, suchen %.0f)" % [teil, stellen, liste.size(), ohne.size(), Time.get_ticks_msec() / 1000.0, geladen, gesucht - geladen])
	get_tree().quit(1 if ohne.size() > 0 else 0)


## Passt die Figur von oben bis hierher? Durch eine Ritze im Dach sieht ein Strahl den Boden, hindurchfallen kann niemand
func _offen(p: Vector3) -> bool:
	frage.transform.origin = p + Vector3.UP * (HOCH * 0.5 + 40.0)
	frage.motion = Vector3.DOWN * 39.7
	var weit := raum.cast_motion(frage)
	frage.motion = Vector3.ZERO
	return weit[0] > 0.995


## Abkürzung: Zwei Schritte weiter auf gleicher Höhe geht es hinaus, und dazwischen steht nichts
func _neben_gut(c: Vector3i) -> bool:
	if oben.has(c):
		return _dach_neben_gut(c)
	for r: Vector2i in [Vector2i(-1, 0), Vector2i(0, -1), Vector2i(0, 1), Vector2i(1, 0)]:
		for e in [0, -1, 1]:
			var d := c + Vector3i(r.x * WEITE, r.y * WEITE, e)
			if gut.has(d) and absf(fuss[d] - fuss[c]) < 0.4:
				var m := _stelle(Vector2i(c.x, c.y) + r, fuss[c] + 0.6)
				if m.z != -999 and absf(fuss[m] - fuss[c]) < 0.4:
					gut[c] = true
					return true
	return false


## Dasselbe auf einer Dachfläche: bis zu einem Meter weiter, Schritt für Schritt, auch wenn es schräg ist
func _dach_neben_gut(c: Vector3i) -> bool:
	for r: Vector2i in NACHBARN:
		var weg: Array[Vector3i] = [c]
		for s in range(1, WEITE * 2 + 1):
			var h: float = fuss[weg[-1]]
			var d := _stelle(Vector2i(c.x, c.y) + r * s, h + 0.9)
			if d.z == -999 or absf(fuss[d] - h) > 0.75:
				break
			if gut.has(d):
				for w in weg:
					gut[w] = true
				return true
			weg.append(d)
	return false


func _ort(a: Array) -> Vector3:
	return Vector3(a[0], a[1], a[2])


func _grube(zellen: Array, bauen: bool) -> Dictionary:
	var m := Vector2.ZERO
	var flach := {}
	var dunkel := 0
	for c: Vector3i in zellen:
		m += Vector2(c.x, c.y) * G / zellen.size()
		flach[Vector2i(c.x, c.y)] = true
		dunkel += int(_unter_dach(c))
	zellen.sort_custom(func(x: Vector3i, y: Vector3i) -> bool: return (Vector2(x.x, x.y) * G).distance_squared_to(m) < (Vector2(y.x, y.y) * G).distance_squared_to(m))
	var p := _punkt(zellen[0])
	return {"ort": [snappedf(p.x, 0.1), snappedf(p.y, 0.1), snappedf(p.z, 0.1)], "flaeche": snappedf(flach.size() * G * G, 0.1), "dunkel": float(dunkel) / zellen.size(), "leiter": _leiter(zellen) if bauen else []}


## Die niedrigste Stelle, an der eine Leiter aus der Grube auf ein Dach oder eine Mauer führt, von der es weitergeht: [Fuß, Kante, Dachplatz]
func _leiter(zellen: Array) -> Array:
	var wahl := []
	# Nur der Rand der Grube zählt, in großen eine Stichprobe davon
	var innen := {}
	for c: Vector3i in zellen:
		innen[Vector2i(c.x, c.y)] = true
	var rand: Array = zellen.filter(func(c: Vector3i) -> bool: return NACHBARN.any(func(r: Vector2i) -> bool: return not innen.has(Vector2i(c.x, c.y) + r)))
	rand = rand.filter(func(c: Vector3i) -> bool: return rand.size() < 1200 or hash(c) % (rand.size() / 600) == 0)
	for c: Vector3i in rand:
		var h: float = fuss[c]
		for r in 16:
			var hin := Vector2.from_angle(TAU * r / 16.0)
			var kante := Vector3.INF
			for s in range(2, 9):
				var q := Vector2(c.x, c.y) * G + hin * s * G
				strahl.from = Vector3(q.x, h + HOECHSTENS, q.y)
				strahl.to = Vector3(q.x, h - 1.0, q.y)
				var t := raum.intersect_ray(strahl)
				if t.is_empty() or t.position.y < h + 1.0:
					continue
				if not kante.is_finite():
					kante = t.position
				var d := _stelle(Vector2i((q / G).round()), t.position.y + 0.5)
				if d.z != -999 and not schlecht.has(d) and absf(fuss[d] - kante.y) < 1.6:
					wahl.append([kante.y - h + 0.3 * absf(s - 4), c, kante, d])
					break
	wahl.sort_custom(func(x: Array, y: Array) -> bool: return x[0] < y[0])
	for w: Array in wahl:
		if schlecht.has(w[3]):   # dieses Dach führt nur wieder in die Grube
			continue
		var unten := _punkt(w[1])
		var ziel := _punkt(w[3])
		var frei := true
		var hoch := maxf(w[2].y, ziel.y) + 0.15
		var y := unten.y + 0.15
		while y < hoch and frei:
			frei = _frei(Vector3(unten.x, y, unten.z))
			y += 0.4
		if frei and _frei(Vector3(unten.x, hoch, unten.z)) and _heraus(w[3]):
			return [unten, w[2], ziel].map(func(p: Vector3) -> Array: return [snappedf(p.x, 0.01), snappedf(p.y, 0.01), snappedf(p.z, 0.01)])
	return []


func _sammeln(liste: String) -> int:
	var aus := []
	var i := 0
	while FileAccess.file_exists("%s.%d" % [liste, i]):
		for g: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("%s.%d" % [liste, i])):
			if not g.leiter.is_empty() and not aus.any(func(l: Array) -> bool: return _ort(l[0]).distance_to(_ort(g.leiter[0])) < 0.5 and absf(l[2][1] - g.leiter[2][1]) < 1.0):
				aus.append(g.leiter)
		i += 1
	if i == 0:
		return 1
	aus.sort()
	var d := FileAccess.open("res://karte/stadt/leitern.json", FileAccess.WRITE)
	d.store_string("[\n" + ",\n".join(aus.map(func(l: Array) -> String: return JSON.stringify(l))) + "\n]\n")
	d.close()
	print("Leitern: %d" % aus.size())
	return 0
