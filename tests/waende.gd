extends Node
## Sucht doppelte Wände in den begehbaren Häusern. Steht in Gedanken alle 0,9 m in jedem Raum und schaut rundum auf die echten Flächen:
## - "sichtbar": Wand, Balken oder Dach der Stadt steht im Zimmer vor der Zimmerwand
## - "unsichtbar": Kollision der Stadt hält mitten im Zimmer auf, wo nichts zu sehen ist
## - "flackern": eine zweite Fläche liegt genau auf der Zimmerwand
## - "fenster": klares Fenster, vor dem dicht die Wand eines Nachbarn steht
## Auch die großen Gebäude, dort von den Stellen ihres Laufwegs aus.
## Zwei Zimmerwände aufeinander zählen nicht: gleiche Farbe, das sieht niemand. Ein Fund ist erst mit fünf Blicken einer.
## Aufruf: bash werkzeuge/waende.sh [liste.json]   oder ein Teil: godot --headless --path . res://tests/waende.tscn -- ziel.json 0 6 [Haus]

const INNEN := 1 << 10
const STADT := 1 << 11
const SCHRITT := 0.9
const AUGEN: Array[float] = [1.6, 0.5]
const WEIT := 14.0
const GROSS_WEIT := 45.0
const NISCHE := 0.8
const MAUER := 0.4
## So weit muss etwas vor der Zimmerwand stehen, damit es auffällt
const VOR := 0.02
## So viele Blicke müssen etwas treffen. Drei oder vier sind ein Splitter unter 30 cm an einer Dachkante, auf Bildern kaum zu sehen
const MINDEST := 5
## In den großen Sälen schaut man weiter und öfter, drei bis fünf Blicke sind dort nur eine Mauerkante in einer Fensternische (Auditorium, Rathaus, Reitstall, 3 bis 18 cm)
const MINDEST_GROSS := 6
## So nah vor dem Fenster darf keine fremde Wand stehen
const NAH := 1.0
## Von 25 Blicken durch ein Fenster müssen so viele auf die Wand davor treffen, wie _verdeckt() in karte/werkstatt/geo_in/freiraum.py
const VERDECKT := 13
## Gehört in die Öffnung oder ist weich: keine Wand
const OHNE := ["rahmen", "scheibe", "tuer", "laden", "blumen", "efeu", "spalier", "gardine", "rauch", "vogel", "wirbel", "dampf", "laub", "gras", "schild", "ausleger", "fahne", "baum", "linde", "strauch", "hecke", "beet", "busch", "stein", "pfuetze"]
const DACHTEILE := ["gaube", "zwerch", "schornstein"]

var karte: Karte
var raum: PhysicsDirectSpaceState3D
var frage := PhysicsRayQueryParameters3D.new()
var funde: Array[Dictionary] = []
## Körper -> {"ecken", "namen" je Dreieck oder Liste von [ab Dreieck, Name]}
var daten := {}
var fehlt := 0


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var ziel: String = a[0] if a.size() > 0 else "waende.json"
	var teil := int(a[1]) if a.size() > 2 else 0
	var teile := int(a[2]) if a.size() > 2 else 1
	karte = Karte.new()
	add_child(karte)
	set_process(false)
	karte.set_process(false)
	karte.innen.set_process(false)
	karte.stadt.set_process(false)
	var namen: Array = karte.innen.haeuser.keys()
	namen.sort_custom(func(x: String, y: String) -> bool: return karte.innen.haeuser[x].mitte.x < karte.innen.haeuser[y].mitte.x)
	namen = [a[3]] if a.size() > 3 else _anteil(namen, teil, teile)
	var grosse: Array = karte.gross.haeuser.keys()
	grosse = grosse.filter(func(n: String) -> bool: return grosse.find(n) % teile == teil) if a.size() <= 3 else []
	if a.size() > 3 and karte.gross.haeuser.has(a[3]):
		grosse = namen
		namen = []
	frage.hit_from_inside = false
	for n: String in namen:
		await _haus(n)
	for n: String in grosse:
		await _grosses_haus(n)
	# Ein einzelner Blick durch einen Haarriss ist keine Wand
	funde = funde.filter(func(f: Dictionary) -> bool: return f.zahl >= (MINDEST_GROSS if karte.gross.haeuser.has(f.haus) else MINDEST))
	var zahl := {}
	for f in funde:
		zahl[f.art] = zahl.get(f.art, 0) + 1
		f.ort = [snappedf(f.ort.x, 0.01), snappedf(f.ort.y, 0.01), snappedf(f.ort.z, 0.01)]
		if f.has("auge"):
			f.auge = [snappedf(f.auge.x, 0.01), snappedf(f.auge.y, 0.01), snappedf(f.auge.z, 0.01)]
	var d := FileAccess.open(ziel, FileAccess.WRITE)
	d.store_string(JSON.stringify(funde))
	d.close()
	print("Wandsuche Teil %d: %d Häuser, %d große Gebäude, %s, %.0f s" % [teil, namen.size(), grosse.size(), zahl, Time.get_ticks_msec() / 1000.0])
	get_tree().quit(1 if funde.size() > 0 or fehlt > 0 else 0)


## Ein zusammenhängendes Stück Stadt, für jeden Prozess etwa gleich viel Wohnfläche
func _anteil(namen: Array, teil: int, teile: int) -> Array:
	var bis := [0.0]
	for n: String in namen:
		var h: Dictionary = karte.innen.haeuser[n]
		var q := 0.0
		for i in h.umriss.size():
			q += h.umriss[i].cross(h.umriss[(i + 1) % h.umriss.size()]) * 0.5
		bis.append(bis[-1] + absf(q) * h.boden.size() + 150.0)
	return range(namen.size()).filter(func(i: int) -> bool: return int((bis[i] + bis[i + 1]) * 0.5 / bis[-1] * teile) == teil).map(func(i: int) -> String: return namen[i])


func _haus(n: String) -> void:
	var h: Dictionary = karte.innen.haeuser[n]
	var mitte := Vector3(h.mitte.x, 0.0, h.mitte.y)
	karte.stadt.sofort(mitte, h.weite + 62.0)
	if not karte.innen._kacheln_da(h):
		fehlt += 1
		print("Wandsuche: Kacheln fehlen für ", n)
		return
	karte.innen._einbauen(n, load("res://karte/innen/" + n + ".glb"))
	var wurzel: Node3D = karte.innen.da[n].wurzel
	var kasten := AABB(Vector3(h.umriss[0].x, h.unten - 1.0, h.umriss[0].y), Vector3(0, h.oben - h.unten + 1.0, 0))
	for q: Vector2 in h.umriss:
		kasten = kasten.expand(Vector3(q.x, h.unten, q.y))
	kasten = kasten.grow(1.6)
	daten.clear()
	var z := _netze([wurzel], kasten)
	_holz(n, h, kasten, z)
	var innen := _koerper(INNEN, z)
	var s := _netze(karte.stadt.aktiv.values(), kasten)
	_bauteile(h, kasten, s)
	var stadt := _koerper(STADT, s)
	for i in 2:
		await get_tree().physics_frame
	raum = karte.get_world_3d().direct_space_state
	for d: Dictionary in h.dach:
		if karte.innen.dachteil(d).is_empty():
			_fund(n, 0, "sichtbar", Vector3(d.ort[0], d.ort[1], d.ort[2]), Vector3.ZERO, "%s nicht gefunden" % d.typ, Vector3.UP, 0.0)
			funde[-1].zahl = MINDEST
	_schauen(n, h, wurzel)
	_fenster(n)
	innen.free()
	stadt.free()
	karte.innen._ausbauen(n)
	await get_tree().process_frame


## Sparren, Deckenbalken und geschlossene Innenläden verdecken, was dahinter liegt
func _holz(n: String, h: Dictionary, kasten: AABB, s: Dictionary) -> void:
	var datei := FileAccess.open("res://karte/innen/%s.bin" % n, FileAccess.READ)
	for e: Array in h.m:
		var puffer := datei.get_buffer(int(e[1]) * 64).to_float32_array()
		if e[0] not in ["brett", "balken"]:
			continue
		var faces: PackedVector3Array = karte.stadt.teile[e[0]].get_faces()
		@warning_ignore("integer_division")
		for i in puffer.size() / 16:
			s.namen.append([s.ecken.size() / 3, e[0]])
			var p: PackedVector3Array = karte.innen._lage(puffer, i) * faces
			for t in range(0, p.size(), 3):
				_dreieck(s.ecken, p[t], p[t + 1], p[t + 2], kasten)


## Große Gebäude: dieselben Blicke, aber von den Stellen des Laufwegs aus, der durch alle Räume führt
func _grosses_haus(n: String) -> void:
	var h: Dictionary = karte.gross.haeuser[n]
	var mitte: Vector3 = karte.gross._welt(h, h.mitte.x, h.mitte.y, 0.0)
	karte.stadt.sofort(Vector3(mitte.x, 0.0, mitte.z), h.weite + 62.0)
	if not karte.innen._kacheln_da(h):
		fehlt += 1
		print("Wandsuche: Kacheln fehlen für ", n)
		return
	karte.gross._einbauen(n)
	var kasten := AABB(mitte, Vector3.ZERO).grow(h.weite + 1.0)
	kasten.position.y = mitte.y - 2.0
	kasten.size.y = 45.0
	daten.clear()
	var innen := _koerper(INNEN, _netze([karte.gross.da[n].wurzel], kasten))
	# Die eigene Außenhülle blendet stadt.gd _huellen() aus, sobald man drinnen ist
	var aktiv: Array = karte.stadt.aktiv.keys().filter(func(k: String) -> bool: return k != "h_" + n).map(func(k: String) -> Node3D: return karte.stadt.aktiv[k])
	var s := _netze(aktiv + ([karte.gross.markt] if karte.gross.markt else []), kasten)   # das Umland ist ausgeblendet, wo echte Kacheln stehen
	_bauteile(h, kasten, s, "h_" + n)
	var stadt := _koerper(STADT, s)
	for i in 2:
		await get_tree().physics_frame
	raum = karte.get_world_3d().direct_space_state
	var fest := PhysicsRayQueryParameters3D.new()
	fest.collision_mask = 1
	fest.hit_back_faces = false
	var eigene: Array[RID] = []
	for k: CollisionObject3D in karte.gross.find_children("*", "CollisionObject3D", true, false):
		eigene.append(k.get_rid())
	fest.exclude = eigene
	var richtungen := _richtungen()
	var weit := 99.0
	for i in range(1, h.weg.size()):
		var a := Vector3(h.weg[i - 1][0], h.weg[i - 1][1], h.weg[i - 1][2])
		var e := Vector3(h.weg[i][0], h.weg[i][1], h.weg[i][2])
		var teile := maxi(1, ceili(a.distance_to(e) / 0.3))
		for j in teile:
			var q := a.lerp(e, float(j) / teile)
			weit += a.distance_to(e) / teile
			if weit < SCHRITT or q.y < 0.3:
				continue
			weit = 0.0
			for hoch in AUGEN:
				var auge: Vector3 = karte.gross._welt(h, q.x, q.y, q.z + hoch)
				if not karte.gross._im_haus(h, auge):
					continue
				for r in richtungen:
					_blick(n, h, int(q.z), auge, r, fest, GROSS_WEIT)
	innen.free()
	stadt.free()
	karte.gross._ausbauen(n)
	await get_tree().process_frame


## Dreiecke aller festen Netze unter diesen Knoten, die den Kasten berühren: {"ecken", "namen": [[erstes Dreieck, Name], ...]}
func _netze(knoten: Array, kasten: AABB) -> Dictionary:
	var ecken := PackedVector3Array()
	var namen := []
	for w: Node3D in knoten:
		for mi: MeshInstance3D in w.find_children("*", "MeshInstance3D", true, false):
			if not (mi.global_transform * mi.get_aabb()).intersects(kasten):
				continue
			for i in mi.mesh.get_surface_count():
				var stoff := mi.mesh.surface_get_material(i)
				var name_: String = stoff.resource_name if stoff else "?"
				if name_ in ["bodensaum", "boden"]:
					continue
				var f := mi.mesh.surface_get_arrays(i)
				var p: PackedVector3Array = mi.global_transform * (f[Mesh.ARRAY_VERTEX] as PackedVector3Array)
				var ix: PackedInt32Array = f[Mesh.ARRAY_INDEX]
				@warning_ignore("integer_division")
				namen.append([ecken.size() / 3, name_])
				for t in range(0, ix.size(), 3):
					_dreieck(ecken, p[ix[t]], p[ix[t + 1]], p[ix[t + 2]], kasten)
	return {"ecken": ecken, "namen": namen}


func _dreieck(ecken: PackedVector3Array, a: Vector3, b: Vector3, c: Vector3, k: AABB) -> void:
	var e := k.end
	if minf(a.x, minf(b.x, c.x)) > e.x or maxf(a.x, maxf(b.x, c.x)) < k.position.x or minf(a.z, minf(b.z, c.z)) > e.z or maxf(a.z, maxf(b.z, c.z)) < k.position.z or maxf(a.y, maxf(b.y, c.y)) < k.position.y:
		return
	ecken.append(a)
	ecken.append(b)
	ecken.append(c)


## Balken, Gauben, Schornsteine: aus den .bin-Dateien der Kacheln, denn ein MultiMesh lässt sich ohne Bildschirm nicht lesen
func _bauteile(h: Dictionary, kasten: AABB, s: Dictionary, ohne := "") -> void:
	for k: Dictionary in karte.stadt.plan.kacheln:
		if k.n == ohne or not karte.stadt.aktiv.has(k.n):
			continue
		var datei := FileAccess.open("res://karte/stadt/kacheln/%s.bin" % k.n, FileAccess.READ)
		for e: Array in k.m:
			var typ: String = e[0]
			var puffer := datei.get_buffer(int(e[1]) * 64).to_float32_array()
			if OHNE.any(func(o: String) -> bool: return typ.contains(o)) or not karte.stadt.teile.has(typ):
				continue
			var netz: Mesh = karte.stadt.teile[typ]
			var faces := PackedVector3Array()
			for i in range(0, puffer.size(), 16):
				var o := Vector3(puffer[i + 3], puffer[i + 7], puffer[i + 11])
				if not kasten.grow(3.0).has_point(o):
					continue
				var lage: Transform3D = karte.innen._lage(puffer, i / 16)
				if not (lage * netz.get_aabb()).intersects(kasten):
					continue
				if faces.is_empty():
					faces = netz.get_faces()
				var schnitt := Plane()
				if typ in DACHTEILE:   # im Haus schneidet innen.gd sie unter der Dachhaut ab
					for d: Dictionary in h.get("dach", []):
						if d.typ == typ and o.distance_to(Vector3(d.ort[0], d.ort[1], d.ort[2])) < 0.5:
							var nn := Vector3(d.n[0], d.n[1], d.n[2])
							schnitt = Plane(nn, nn.dot(o) - float(d.s) - 0.12)
				@warning_ignore("integer_division")
				s.namen.append([s.ecken.size() / 3, typ, schnitt])
				var p: PackedVector3Array = lage * faces
				for t in range(0, p.size(), 3):
					_dreieck(s.ecken, p[t], p[t + 1], p[t + 2], kasten)


func _koerper(ebene: int, netz: Dictionary) -> StaticBody3D:
	var k := StaticBody3D.new()
	k.collision_layer = ebene
	k.collision_mask = 0
	if not netz.ecken.is_empty():
		var form := ConcavePolygonShape3D.new()
		form.backface_collision = true
		form.set_faces(netz.ecken)
		var c := CollisionShape3D.new()
		c.shape = form
		k.add_child(c)
	add_child(k)
	daten[k] = netz
	return k


## Strahl auf diese Ebene, nur Vorderseiten. Gibt Ort, Richtung der Fläche, Abstand und Name zurück
func _strahl(von: Vector3, nach: Vector3, ebene: int) -> Dictionary:
	frage.collision_mask = ebene
	frage.to = nach
	frage.from = von
	var hin := (nach - von).normalized()
	for i in 12:
		var t := raum.intersect_ray(frage)
		if t.is_empty():
			return {}
		var netz: Dictionary = daten[t.collider]
		var nr: int = t.face_index
		var e: PackedVector3Array = netz.ecken
		var n := (e[nr * 3 + 2] - e[nr * 3]).cross(e[nr * 3 + 1] - e[nr * 3]).normalized()
		var name_ := _name(netz.namen, nr)
		var ab: bool = name_.size() > 2 and name_[2] != Plane() and not (name_[2] as Plane).is_point_over(t.position)
		if n.dot(hin) < -0.02 and not ab:
			return {"ort": t.position, "n": n, "weit": von.distance_to(t.position), "name": name_[1], "teil": name_.size() > 2}
		frage.from = t.position + hin * 0.002
	return {}


func _name(namen: Array, nr: int) -> Array:
	var lo := 0
	var hi := namen.size() - 1
	while lo < hi:
		@warning_ignore("integer_division")
		var m := (lo + hi + 1) / 2
		if namen[m][0] <= nr:
			lo = m
		else:
			hi = m - 1
	return namen[lo]


## Geht dieser Blick durch ein Fenster oder eine Haustür?
func _hinaus(h: Dictionary, von: Vector3, nach: Vector3) -> bool:
	if not karte.scheiben.gekreuzt(von, nach).is_empty():
		return true
	if h.has("umrisse"):
		var ziel: Vector3 = karte.gross._innen(h, nach)
		return h.tueren.any(func(t: Dictionary) -> bool: return Vector2(ziel.x - t.a, ziel.y - t.b).length() < t.w * 0.5 + 0.4 and ziel.z > t.z - 0.3 and ziel.z < t.z + t.h + 0.3)
	for t: Dictionary in h.tueren:
		var o := Vector3(t.ort[0], t.ort[1], t.ort[2])
		var aus := Vector3(t.aus[0], 0.0, t.aus[1])
		for tief: float in [0.0, -0.25]:
			var a := (von - o).dot(aus) - tief
			var b := (nach - o).dot(aus) - tief
			if a * b < 0.0:
				var q := von.lerp(nach, a / (a - b)) - o
				if absf(q.dot(aus.cross(Vector3.UP))) < 0.75 and q.y > -0.3 and q.y < 2.9:
					return true
	return false


func _richtungen() -> Array[Vector3]:
	var aus: Array[Vector3] = []
	for hoch: float in [-0.5, -0.15, 0.0, 0.2, 0.6, 1.4]:
		for i in 20:
			aus.append(Vector3(cos((i + hoch) * TAU / 20.0), hoch, sin((i + hoch) * TAU / 20.0)).normalized())
	return aus


func _schauen(n: String, h: Dictionary, wurzel: Node3D) -> void:
	var richtungen := _richtungen()
	var eigene: Array[RID] = []
	for k: CollisionObject3D in wurzel.find_children("*", "CollisionObject3D", true, false):
		eigene.append(k.get_rid())
	var fest := PhysicsRayQueryParameters3D.new()
	fest.collision_mask = 1
	fest.exclude = eigene
	fest.hit_back_faces = false
	var u := Rect2(h.umriss[0], Vector2.ZERO)
	for q: Vector2 in h.umriss:
		u = u.expand(q)
	for stock in h.boden.size():
		var boden: float = h.boden[stock]
		var x := u.position.x + 0.45
		while x < u.end.x:
			var z := u.position.y + 0.45
			while z < u.end.y:
				var xz := Vector2(x, z)
				z += SCHRITT
				if not Geometry2D.is_point_in_polygon(xz, h.umriss):
					continue
				var fuss := _strahl(Vector3(x, boden + 1.5, xz.y), Vector3(x, boden - 0.3, xz.y), INNEN)
				if fuss.is_empty() or absf(fuss.ort.y - boden) > 0.12 or fuss.n.y < 0.9:
					continue
				for hoch in AUGEN:
					var auge: Vector3 = fuss.ort + Vector3.UP * hoch
					# Steht das Auge frei, nicht hinter einer Schräge?
					if not _platz(auge, fuss.ort):
						continue
					for r in richtungen:
						_blick(n, h, stock, auge, r, fest)
			x += SCHRITT


## Passt hier ein Kopf hin? Nicht in der Wand, nicht in einem Fenster
func _platz(auge: Vector3, fuss: Vector3) -> bool:
	frage.collision_mask = INNEN
	for i in 9:
		frage.from = auge
		frage.to = auge + Vector3(cos(i * TAU / 8.0), 0.0, sin(i * TAU / 8.0)) * 0.24 if i < 8 else fuss + Vector3.UP * 0.05
		if not raum.intersect_ray(frage).is_empty():
			return false
	# Ohne Decke darüber steht man an der Traufe schon über dem Dach
	return not _strahl(auge, auge + Vector3.UP * 9.0, INNEN).is_empty()


func _in_der_mauer(h: Dictionary, p: Vector3) -> bool:
	var q := Vector2(p.x, p.z)
	for i in h.umriss.size():
		if q.distance_to(Geometry2D.get_closest_point_to_segment(q, h.umriss[i], h.umriss[(i + 1) % h.umriss.size()])) < MAUER:
			return true
	return false


## Liegt hier gleich daneben eine sichtbare Wand? Dann steht die Kollision nur ein wenig über ihre Ecke hinaus
## (an zwei Mauerecken auf der Empore der Synagoge 28 cm je Seite, über Eck 40)
func _an_der_wand(p: Vector3, weit: float) -> bool:
	var kugel := SphereShape3D.new()
	kugel.radius = weit
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = kugel
	q.transform.origin = p
	q.collision_mask = INNEN
	return not raum.intersect_shape(q, 1).is_empty()


func _im_haus(h: Dictionary, p: Vector3) -> bool:
	if h.has("umrisse"):
		var q: Vector3 = karte.gross._innen(h, p)
		return h.umrisse.any(func(u: Dictionary) -> bool: return Geometry2D.is_point_in_polygon(Vector2(q.x, q.y), u.ring))
	return Geometry2D.is_point_in_polygon(Vector2(p.x, p.z), h.umriss)


func _blick(n: String, h: Dictionary, stock: int, auge: Vector3, r: Vector3, fest: PhysicsRayQueryParameters3D, reicht := WEIT) -> void:
	var w := _strahl(auge, auge + r * reicht, INNEN)
	var ende: float = w.weit if not w.is_empty() else reicht
	var s := _strahl(auge, auge + r * ende, STADT)
	# Ohne Zimmerwand dahinter geht der Blick durch eine Öffnung: Dort zählt nicht, was in der Mauer selbst liegt, etwa Laibung und Bettzeug auf der Fensterbank
	var offen := w.is_empty() and not s.is_empty() and (h.has("umrisse") or _in_der_mauer(h, s.ort))
	if not s.is_empty() and not offen and ende - s.weit > VOR and _im_haus(h, s.ort) and not _hinaus(h, auge, s.ort):
		_fund(n, stock, "sichtbar", s.ort, auge, s.name, s.n, ende - s.weit)
	fest.from = auge
	fest.to = auge + r * maxf(0.01, ende - 0.08)
	var k := raum.intersect_ray(fest)
	# Ohne Zimmerwand dahinter schaut man zu einer Öffnung hinaus, dort hält die Fensterscheibe auf. Die Fensternischen der großen Gebäude sind zu.
	if not w.is_empty() and not k.is_empty() and absf(k.normal.y) < 0.7 and _im_haus(h, k.position) and (s.is_empty() or s.weit > auge.distance_to(k.position) + 0.05) \
		and ende - auge.distance_to(k.position) > (NISCHE if h.has("umrisse") else 0.0) and not _an_der_wand(k.position, 0.45 if h.has("umrisse") else 0.15) and not _hinaus(h, auge, k.position):
		_fund(n, stock, "unsichtbar", k.position, auge, "", k.normal, ende - auge.distance_to(k.position))
	if w.is_empty() or w.name != "innenwand":
		return
	# Von vorn und knapp dahinter: liegt dort eine zweite Fläche?
	var f := _strahl(w.ort - w.n * 0.0004, w.ort - w.n * 0.004, INNEN | STADT)
	if not f.is_empty() and f.name not in ["innenwand", "brett"] and f.n.dot(w.n) > 0.98:
		_fund(n, stock, "flackern", w.ort, auge, f.name, w.n, f.weit)


## Treffer derselben Wand zusammenfassen: gleiche Art, gleiche Ebene, höchstens 2,5 m auseinander
func _fund(n: String, stock: int, art: String, ort: Vector3, auge: Vector3, was: String, nn: Vector3, tief: float) -> void:
	for f in funde:
		if f.haus == n and f.art == art and f.was == was and f.stock == stock and absf((ort - f.ort).dot(nn)) < 0.25 and ort.distance_to(f.ort) < 2.5:
			f.zahl += 1
			f.tief = maxf(f.tief, tief)
			if absf(ort.distance_to(auge) - 2.5) < absf((f.ort as Vector3).distance_to(f.auge) - 2.5):   # von hier sieht man es auf einem Bild am besten
				f.ort = ort
				f.auge = auge
				f.n = [snappedf(nn.x, 0.01), snappedf(nn.y, 0.01), snappedf(nn.z, 0.01)]
			return
	funde.append({"haus": n, "stock": stock, "art": art, "ort": ort, "auge": auge, "was": was, "zahl": 1, "tief": tief, "n": [snappedf(nn.x, 0.01), snappedf(nn.y, 0.01), snappedf(nn.z, 0.01)]})


## Steht dicht vor einer klaren Scheibe eine Wand oder ein Dach? Karren, Markisen und Rinnen davor stören nicht
func _fenster(n: String) -> void:
	for f: Dictionary in karte.scheiben.fenster(n):
		var zu := 0
		var nah := INF
		var wer := ""
		for i in 5:
			for j in 5:
				var p: Vector3 = f.mitte + f.quer * f.breite * (i - 2) * 0.22 + Vector3.UP * f.hoehe * (j - 2) * 0.22
				var t := _strahl(p + f.aus * 0.02, p + f.aus * NAH, STADT)
				if not t.is_empty() and (not t.teil or t.name in DACHTEILE or t.name.begins_with("erker")):
					zu += 1
					if t.weit < nah:
						nah = t.weit
						wer = t.name
		if zu >= VERDECKT:
			funde.append({"haus": n, "stock": -1, "art": "fenster", "ort": f.mitte, "auge": f.mitte - f.aus * 1.5, "was": wer, "zahl": zu, "tief": nah, "nr": f.nr, "n": [snappedf(f.aus.x, 0.01), 0.0, snappedf(f.aus.z, 0.01)]})
