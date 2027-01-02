extends Node
## Sucht Innenhöfe, in die man nur durch einen Sprung aus dem Fenster kommt.
## Springt in Gedanken aus jedem zerbrechlichen Fenster der begehbaren Häuser und großen Gebäude und läuft vom Landeplatz aus über die echte
## Kollision weiter, mit offenen Haustüren und durch begehbare Häuser hindurch, bis zur nächsten Straße. Jeder Schritt muss in beide Richtungen gehen,
## sonst zählt er erst im zweiten Durchgang: Dann kommt man zwar heraus, aber nicht hinein.
## Wer auf einem Dach landet, muss von dort irgendwie zur Straße kommen: laufen, klettern, herunterspringen oder eine Leiter nehmen.
## Liegt ein Landeplatz unter einem Dach, führt das Fenster in ein zugemauertes Nachbarhaus. Das wird getrennt gezählt (art "haus").
## Alle Stellen, in die man von den Dächern fallen kann, sucht tests/gruben.gd mit denselben Schritten.
## Fenster aus karte/innen/kein_sprung.json zählen nicht, dort kommt niemand hinaus. Mit ALLE_FENSTER=1 doch, daraus macht werkzeuge/kein_sprung.sh die Liste neu.
## Aufruf: bash werkzeuge/hoefe.sh [liste.json]   oder ein Teil: godot --headless --path . res://tests/hoefe.tscn -- ziel.json 0 4

const G := 0.2
## Halbmesser wie die Spielfigur, einen Hauch schlanker, damit das Raster nicht klemmt
const DICK := 0.31
const HOCH := 1.8
## Höhe eines Sprungs: 4,6² / (2 * 9,8) = 1,08 m
const SPRUNG := 1.05
const STEIL := 0.669
## Dasselbe auf Dächern, 62 Grad wie in spieler.gd
const STEIL_DACH := 0.469
## So nah an der Straßenachse gilt man als draußen
const STRASSE := 1.6
## Größer wird kein Hof. Wer so weit läuft, ohne eine Straße zu finden, wird trotzdem gemeldet
const GRENZE := 60000
## Stoffe der Dachhaut in den Kacheln
const DACH := ["ziegel", "schiefer", "neutral"]
const NACHBARN: Array[Vector2i] = [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1), Vector2i(1, 1), Vector2i(1, -1), Vector2i(-1, 1), Vector2i(-1, -1)]
## Schritt der Flugbahn in Sekunden, Fallbeschleunigung und der Schwung der echten Spielfigur
const TAKT := 0.04
const SCHWER := 9.8
const FIGUR := preload("res://spiel/spieler.gd")

var karte: Karte
var raum: PhysicsDirectSpaceState3D
var strahl := PhysicsRayQueryParameters3D.new()
var frage := PhysicsShapeQueryParameters3D.new()
var netz: Array[PackedVector2Array] = []
## Stelle im Raster (x, z, Stockwerk zu 0,5 m) -> genaue Höhe der Füße
var fuss := {}
## Stelle -> Nummer des zusammenhängenden Gebiets
var gebiet := {}
## Gebiet -> {"strasse": bool, "zahl": int}
var gebiete: Array[Dictionary] = []
var nah := {}
var dach := StaticBody3D.new()
## Stellen auf einem Dach
var oben := {}
## Stellen, von denen man zur Straße kommt, und solche, von denen es keinen Weg gibt, auch nicht mit einem Sturz
var gut := {}
var schlecht := {}
## Rasterplatz -> Leitern, die dort beginnen: [Fuß, Dachplatz]
var leitern := {}
var leitern_nah := {}


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var ziel: String = a[0] if a.size() > 0 else "hoefe.json"
	if ziel == "kein_sprung":
		get_tree().quit(_kein_sprung(a[1]))
		return
	var teil := int(a[1]) if a.size() > 2 else 0
	var teile := int(a[2]) if a.size() > 2 else 1
	_stadt()
	# Nach Westen und Osten geordnet, damit ein Teil ein zusammenhängendes Stück Stadt ist
	var namen: Array = karte.scheiben._namen.duplicate()
	var lage := {}
	for n: String in namen:
		lage[n] = karte.scheiben._mitte(karte.scheiben._haus(n))
	namen.sort_custom(func(x: String, y: String) -> bool: return lage[x].x < lage[y].x)
	@warning_ignore("integer_division")
	namen = namen.slice(namen.size() * teil / teile, namen.size() * (teil + 1) / teile)
	for n: String in namen:
		karte.stadt.sofort(Vector3(lage[n].x, 0.0, lage[n].y), 125.0)
	for n: String in karte.innen.haeuser:
		for m: String in namen:
			if (karte.innen.haeuser[n].mitte as Vector2).distance_to(lage[m]) < 60.0 and karte.innen._kacheln_da(karte.innen.haeuser[n]):
				karte.innen._einbauen(n, load("res://karte/innen/" + n + ".glb"))
				break
	for n: String in karte.gross.haeuser:
		for m: String in namen:
			if (karte.scheiben._mitte(karte.gross.haeuser[n]) as Vector2).distance_to(lage[m]) < 80.0:
				karte.gross._einbauen(n)
				break
	await _bereit()
	var hoefe := {}
	var fenster := 0
	var wege := 0
	for n: String in namen:
		for f: Dictionary in karte.scheiben.fenster(n):
			if f.breite < Scheiben.DURCH.x or f.hoehe < Scheiben.DURCH.y:
				continue
			fenster += 1
			var orte := _landen(n, f)
			wege += int(not orte.is_empty())
			for c: Vector3i in orte:
				if (oben.has(c) or not leitern.is_empty()) and _heraus(c):
					continue
				var g := _gebiet(c)
				if gebiete[g].strasse:
					continue
				if not hoefe.has(g):
					hoefe[g] = {"fenster": {}, "ort": _punkt(c)}
				hoefe[g].fenster.get_or_add(n, {})[f.nr] = [snappedf(f.mitte.x, 0.01), snappedf(f.mitte.y, 0.01), snappedf(f.mitte.z, 0.01)]
	var liste := []
	for g: int in hoefe:
		liste.append(_beschreiben(g, hoefe[g]))
	var zahl := {"hof": 0, "haus": 0, "podest": 0}
	for h: Dictionary in liste:
		zahl[h.art] += 1
		if h.art == "hof":
			print("Hof (%.1f, %.1f): %.0f m², %s, Fenster %s" % [h.ort[0], h.ort[2], h.flaeche, "man kommt nur heraus" if h.heraus else "kein Weg heraus", h.haeuser])
	var d := FileAccess.open(ziel, FileAccess.WRITE)
	d.store_string(JSON.stringify({"hoefe": liste, "fenster": fenster, "sprung": wege, "haeuser": namen.size()}))
	d.close()
	print("Hofsuche Teil %d: %d Häuser, %d Fenster, aus %d kann man springen, %d Höfe, %d Nachbarhäuser, %.0f s" % [teil, namen.size(), fenster, wege, zahl.hof, zahl.haus, Time.get_ticks_msec() / 1000.0])
	get_tree().quit(1 if zahl.hof > 0 else 0)


## Die ganze Stadt mit offenen Haustüren, noch ohne Kacheln
func _stadt() -> void:
	karte = Karte.new()
	add_child(karte)
	for h: Dictionary in karte.innen.haeuser.values():
		for t in h.tueren:
			karte._offene.append(Vector3(t.ort[0], t.ort[1], t.ort[2]))
	for h: Dictionary in karte.gross.haeuser.values():
		for t in h.tueren:
			karte._offene.append(karte.gross._welt(h, t.a, t.b, t.z))
	for linien: Array in karte.stadt.plan.strassen.values():
		for l: Array in linien:
			var p := PackedVector2Array()
			for q in l:
				p.append(Vector2(q[0], q[1]))
			netz.append(p)
	for l: Array in karte.leitern.liste:
		_leiter_merken(l[0], l[2])


func _leiter_merken(unten: Vector3, hinauf: Vector3) -> void:
	leitern.get_or_add(Vector2i((Vector2(unten.x, unten.z) / G).round()), []).append([unten, hinauf])


## Alles geladen: Strahlen und Körper für die Suche
func _bereit() -> void:
	_daecher()
	for i in 3:
		await get_tree().physics_frame
	raum = karte.get_world_3d().direct_space_state
	strahl.collision_mask = Daecher.FEST
	frage.collision_mask = Daecher.FEST
	var form := CapsuleShape3D.new()
	form.radius = DICK
	form.height = HOCH
	frage.shape = form


## Macht aus den Listen aller Teile karte/innen/kein_sprung.json, siehe werkzeuge/kein_sprung.sh
func _kein_sprung(liste: String) -> int:
	var aus := {}
	var zahl := 0
	var i := 0
	while FileAccess.file_exists("%s.%d" % [liste, i]):
		for h: Dictionary in JSON.parse_string(FileAccess.get_file_as_string("%s.%d" % [liste, i])).hoefe:
			for n: String in h.stellen if h.art == "haus" else {}:
				for ort: Array in h.stellen[n].values():
					if not aus.get_or_add(n, []).has(ort):
						aus[n].append(ort)
						zahl += 1
		i += 1
	if i == 0:
		return 1
	for n: String in aus:
		aus[n].sort()
	aus.sort()
	var d := FileAccess.open(Scheiben.KEIN_SPRUNG, FileAccess.WRITE)
	d.store_string(JSON.stringify(aus, "", false).replace("],\"", "],\n\"") + "\n")
	d.close()
	print("Kein Sprung: %d Fenster in %d Häusern" % [zahl, aus.size()])
	return 0


## Legt Kollision auf alle Dächer, nur für die Strahlen dieser Suche (Ebene 10)
func _daecher() -> void:
	dach.collision_layer = 1 << 9
	dach.collision_mask = 0
	add_child(dach)
	for w: Node3D in karte.stadt.aktiv.values():
		for mi: MeshInstance3D in w.find_children("*", "MeshInstance3D", true, false):
			var ecken := PackedVector3Array()
			for s in mi.mesh.get_surface_count():
				if mi.mesh.surface_get_material(s) == null or not mi.mesh.surface_get_material(s).resource_name in DACH:
					continue
				var felder := mi.mesh.surface_get_arrays(s)
				for i: int in felder[Mesh.ARRAY_INDEX]:
					ecken.append(felder[Mesh.ARRAY_VERTEX][i])
			if ecken.is_empty():
				continue
			var form := ConcavePolygonShape3D.new()
			form.backface_collision = true
			form.set_faces(ecken)
			var k := CollisionShape3D.new()
			k.shape = form
			dach.add_child(k)
			k.global_transform = mi.global_transform


## Liegt diese Stelle unter einem Dach?
func _unter_dach(c: Vector3i) -> bool:
	var p := _punkt(c) + Vector3.UP * 0.5
	var hoch := PhysicsRayQueryParameters3D.create(p, p + Vector3.UP * 60.0, 1 << 9)
	return not raum.intersect_ray(hoch).is_empty()


func _punkt(c: Vector3i) -> Vector3:
	return Vector3(c.x * G, fuss[c], c.y * G)


## Alle Stellen, an denen man nach dem Sprung aus diesem Fenster stehen kann
func _landen(n: String, f: Dictionary) -> Dictionary:
	var h: Dictionary = karte.scheiben._haus(n)
	if not f.springen and OS.get_environment("ALLE_FENSTER") == "":
		return {}
	var unten: float = f.mitte.y - f.hoehe * 0.5
	if karte.innen.haeuser.has(n):
		var geht := false
		for b: float in h.boden:
			geht = geht or (unten - b > -0.3 and unten - b < Scheiben.BANK)
		if not geht:
			return {}
	var orte := {}
	var frei: float = maxf(0.0, f.breite * 0.5 - 0.36)
	for seite: float in ([0.0] if frei < 0.25 else [-frei, 0.0, frei]):
		var bank: Vector3 = f.mitte + f.quer * seite
		bank.y = unten
		var p: Vector3 = karte.scheiben._draussen(bank, f.aus)
		if not p.is_finite():
			continue
		# Flugbahn wie in spieler.gd: Aus oberen Stockwerken trägt der Schwung bis 7 m weit. Wer bremst, landet irgendwo davor.
		var q := p + Vector3.UP * 0.1
		var fall := 1.0
		var gesehen := {}
		for i in 60:
			for dx in [0, 1]:
				for dz in [0, 1]:
					var xz := Vector2i(floori(q.x / G) + dx, floori(q.z / G) + dz)
					if gesehen.has(xz):
						continue
					gesehen[xz] = true
					var c := _stelle(xz, q.y + 0.2)
					if c.z != -999 and not karte.drinnen(_punkt(c) + Vector3.UP * 0.5):
						orte[c] = true
			fall += SCHWER * FIGUR.STURZ * TAKT
			var r := q + (f.aus as Vector3) * FIGUR.ABSPRUNG * TAKT + Vector3.DOWN * fall * TAKT
			if not _frei(r):
				break
			q = r
	return orte


func _frei(p: Vector3) -> bool:
	frage.transform.origin = p + Vector3.UP * HOCH * 0.5
	return raum.intersect_shape(frage, 1).is_empty()


## Boden unter dieser Rasterstelle, von oben gesehen ab dieser Höhe. z = -999: dort kann niemand stehen
func _stelle(xz: Vector2i, ab: float) -> Vector3i:
	strahl.from = Vector3(xz.x * G, ab, xz.y * G)
	strahl.to = strahl.from + Vector3.DOWN * 30.0
	var t := raum.intersect_ray(strahl)
	var auf_dach: bool = not t.is_empty() and (t.collider as CollisionObject3D).collision_layer == Daecher.EBENE
	if t.is_empty() or t.normal.y < (STEIL_DACH if auf_dach else STEIL):
		return Vector3i(xz.x, xz.y, -999)
	var c := Vector3i(xz.x, xz.y, roundi(t.position.y / 0.5))
	for e in [0, -1, 1]:
		var d := c + Vector3i(0, 0, e)
		if fuss.has(d) and absf(fuss[d] - t.position.y) < 0.3:
			return d
	# Am Hang und auf Stufen berührt der runde Fuß den Boden neben der Mitte
	for hub: float in [DICK / t.normal.y - DICK + 0.03, 0.2]:
		if _frei(t.position + Vector3.UP * hub):
			fuss[c] = t.position.y
			if auf_dach:
				oben[c] = true
			return c
	return Vector3i(xz.x, xz.y, -999)


## Wohin kommt man von hier mit einem Schritt oder einem Sprung? Mit sturz auch tief hinunter
func _schritte(c: Vector3i, sturz: bool) -> Array[Vector3i]:
	var aus: Array[Vector3i] = []
	var h: float = fuss[c]
	for r in NACHBARN:
		var xz := Vector2i(c.x, c.y) + r
		var d := _stelle(xz, h + SPRUNG)
		if d.z != -999 and absf(fuss[d] - h) <= SPRUNG:
			aus.append(d)
			continue
		if d.z != -999 and sturz and fuss[d] < h and _frei(Vector3(xz.x * G, h + 0.1, xz.y * G)) and _faellt(xz, h + 0.1, fuss[d]):
			aus.append(d)
			continue
		# Etwas im Weg: darüber springen, hochkant geradeaus
		var oben := Vector3(c.x * G, h + SPRUNG, c.y * G)
		if not _frei(oben):
			continue
		for weit in range(1, 9):
			var xz2 := Vector2i(c.x, c.y) + r * weit
			if not _frei(Vector3(xz2.x * G, h + SPRUNG, xz2.y * G)):
				break
			var e := _stelle(xz2, h + SPRUNG)
			if weit > 1 and e.z != -999 and (absf(fuss[e] - h) <= SPRUNG or sturz and _faellt(xz2, h + SPRUNG, fuss[e])):
				aus.append(e)
				break
	if sturz:
		for l: Array in leitern.get(Vector2i(c.x, c.y), []):
			var d := _stelle(Vector2i((Vector2(l[1].x, l[1].z) / G).round()), l[1].y + 0.5)
			if d.z != -999 and absf(h - l[0].y) < 0.6:
				aus.append(d)
	return aus


## Passt die ganze Figur hier hinunter? Durch eine Ritze zwischen zwei Dächern geht nur der Strahl
func _faellt(xz: Vector2i, von: float, bis: float) -> bool:
	if von - bis < 1.5:
		return true
	frage.transform.origin = Vector3(xz.x * G, von + HOCH * 0.5, xz.y * G)
	frage.motion = Vector3.DOWN * (von - bis - 0.6)
	var weit := raum.cast_motion(frage)
	frage.motion = Vector3.ZERO
	return weit[0] > 0.99


## Kommt man von hier irgendwie zur Straße? Mit Springen, Stürzen und Leitern
func _heraus(anfang: Vector3i) -> bool:
	if gut.has(anfang):
		return true
	if schlecht.has(anfang):
		return false
	var von := {anfang: anfang}
	var stapel: Array[Array] = []
	stapel.resize(400)
	stapel[_rang(anfang)] = [anfang]
	var erstes := 0
	while true:
		while erstes < 400 and stapel[erstes].is_empty():
			erstes += 1
		if erstes == 400:
			break
		var c: Vector3i = stapel[erstes].pop_back()
		if gut.has(c) or _zur_strasse(c) < STRASSE and not oben.has(c):
			while true:
				gut[c] = true
				if c == von[c]:
					return true
				c = von[c]
		if schlecht.has(c):
			continue
		for d in _schritte(c, true):
			if von.has(d):
				continue
			von[d] = c
			var k := _rang(d)
			stapel[k].append(d)
			erstes = mini(erstes, k)
	for c: Vector3i in von:
		schlecht[c] = true
	return false


## Was zuerst abgelaufen wird: erst hin zur Straße oder zur nächsten Leiter
func _rang(c: Vector3i) -> int:
	var weit := _zur_strasse(c)
	var feld := Vector2i((Vector2(c.x, c.y) * G / 10.0).floor())
	if not leitern_nah.has(feld):
		var m := (Vector2(feld) + Vector2(0.5, 0.5)) * 10.0
		leitern_nah[feld] = leitern.keys().map(func(k: Vector2i) -> Vector2: return Vector2(k) * G).filter(func(q: Vector2) -> bool: return q.distance_to(m) < 60.0)
	for q: Vector2 in leitern_nah[feld]:
		weit = minf(weit, q.distance_to(Vector2(c.x, c.y) * G))
	return clampi(int(weit * 2.0), 0, 399)


func _zur_strasse(c: Vector3i) -> float:
	var p := Vector2(c.x, c.y) * G
	var feld := Vector2i((p / 10.0).floor())
	if not nah.has(feld):
		var m := (Vector2(feld) + Vector2(0.5, 0.5)) * 10.0
		var alle := []
		var klein := INF
		for l in netz:
			for i in l.size() - 1:
				var d := m.distance_to(Geometry2D.get_closest_point_to_segment(m, l[i], l[i + 1]))
				alle.append([d, l[i], l[i + 1]])
				klein = minf(klein, d)
		nah[feld] = alle.filter(func(s: Array) -> bool: return s[0] < klein + 15.0)
	var beste := INF
	for s: Array in nah[feld]:
		beste = minf(beste, p.distance_squared_to(Geometry2D.get_closest_point_to_segment(p, s[1], s[2])))
	return sqrt(beste)


## Gebiet um diese Stelle, zuerst immer dorthin, wo die Straße am nächsten ist
func _gebiet(anfang: Vector3i) -> int:
	if gebiet.has(anfang):
		return gebiet[anfang]
	var g := gebiete.size()
	gebiete.append({"strasse": false, "zahl": 0})
	var s := _laufen(anfang, false, g)
	gebiete[g].strasse = s.strasse
	return g


func _laufen(anfang: Vector3i, sturz: bool, g: int) -> Dictionary:
	var da := {anfang: true}
	var stapel: Array[Array] = []   # Fächer nach Abstand zur Straße, je 0,5 m
	stapel.resize(400)
	stapel[clampi(int(_zur_strasse(anfang) * 2.0), 0, 399)] = [anfang]
	var erstes := 0
	var zahl := 0
	while true:
		while erstes < 400 and (stapel[erstes] == null or stapel[erstes].is_empty()):
			erstes += 1
		if erstes == 400 or zahl > GRENZE:
			break
		var c: Vector3i = stapel[erstes].pop_back()
		zahl += 1
		if _zur_strasse(c) < STRASSE or (gebiet.has(c) and gebiet[c] != g and gebiete[gebiet[c]].strasse):
			if not sturz:
				for d: Vector3i in da:
					gebiet[d] = g
			return {"strasse": true, "da": da}
		for d in _schritte(c, sturz):
			if da.has(d):
				continue
			da[d] = true
			var k := clampi(int(_zur_strasse(d) * 2.0), 0, 399)
			if stapel[k] == null:
				stapel[k] = []
			stapel[k].append(d)
			erstes = mini(erstes, k)
	if not sturz:
		for d: Vector3i in da:
			gebiet[d] = g
	return {"strasse": false, "da": da}


func _beschreiben(g: int, hof: Dictionary) -> Dictionary:
	var zellen: Array[Vector3i] = []
	for c: Vector3i in gebiet:
		if gebiet[c] == g:
			zellen.append(c)
	var m := Vector2.ZERO
	var tief := INF
	var hoch := -INF
	var flach := {}
	var dunkel := 0
	for c in zellen:
		dunkel += int(_unter_dach(c))
		m += Vector2(c.x, c.y) * G / zellen.size()
		tief = minf(tief, fuss[c])
		hoch = maxf(hoch, fuss[c])
		flach[Vector2i(c.x, c.y)] = true
	var heraus: bool = _laufen(zellen[0], true, g).strasse
	# Die Zelle, die der Mitte am nächsten ist: dort steht man sicher im Hof
	zellen.sort_custom(func(x: Vector3i, y: Vector3i) -> bool: return (Vector2(x.x, x.y) * G).distance_squared_to(m) < (Vector2(y.x, y.y) * G).distance_squared_to(m))
	var haeuser := {}
	for n: String in hof.fenster:
		haeuser[n] = hof.fenster[n].size()
	var p := _punkt(zellen[0])
	var art := "haus" if dunkel > zellen.size() * 0.6 else "hof"
	if art == "hof" and heraus and flach.size() * G * G < 6.0:
		art = "podest"   # ein Stand oder Mauerrest, von dem man nur hinunterspringen kann
	return {
		"art": art, "ort": [snappedf(p.x, 0.1), snappedf(p.y, 0.01), snappedf(p.z, 0.1)], "flaeche": snappedf(flach.size() * G * G, 0.1), "tief": snappedf(tief, 0.01), "hoch": snappedf(hoch, 0.01),
		"heraus": heraus, "haeuser": haeuser, "strasse": karte.strasse(p), "offen": snappedf(1.0 - float(dunkel) / zellen.size(), 0.01), "scheiben": hof.fenster.values().map(func(x: Dictionary) -> Array: return x.keys()), "stellen": hof.fenster,
		"zellen": flach.keys().map(func(c: Vector2i) -> Array: return [c.x, c.y])
	}
