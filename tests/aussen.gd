extends "res://tests/waende.gd"
## Fehlt nach einem Neubau der Kacheln außen etwas? Vergleicht zwei Ordner mit Kacheln (jeder mit stadt.json und kacheln/) rund um jedes begehbare Haus:
## Jede Fläche, die nur im alten Ordner steht, wird in Punkte geteilt. Gemeldet wird, was man dort von oben oder von der Seite aus sehen konnte.
## Aufruf: bash werkzeuge/aussen.sh alt neu   oder ein Teil: godot --headless --path . res://tests/aussen.tscn -- alt neu 0 8 [Haus]

const ABSTAND := 0.2
const HOCH := 60.0
## Zimmerwände verdecken auch, sonst sähe man durch die Fensteröffnungen in jedes Haus hinein
const ZIMMER := 1 << 12

var plan := {}


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	karte = Karte.new()
	add_child(karte)
	for k: Node in [self, karte, karte.innen, karte.stadt]:
		k.set_process(false)
	for o: String in [a[0], a[1]]:
		plan[o] = {}
		for k: Dictionary in JSON.parse_string(FileAccess.get_file_as_string(o + "/stadt.json")).kacheln:
			plan[o][k.n] = k
	var namen: Array = karte.innen.haeuser.keys()
	namen = [a[4]] if a.size() > 4 else namen.filter(func(n: String) -> bool: return namen.find(n) % int(a[3]) == int(a[2]))
	frage.hit_from_inside = false
	var schlecht := 0
	for n: String in namen:
		schlecht += await _vergleichen(n, a[0], a[1])
	print("Außenvergleich Teil %s: %d Häuser, %d Stellen fehlen außen" % [a[2], namen.size(), schlecht])
	get_tree().quit(1 if schlecht else 0)


func _vergleichen(n: String, alt: String, neu: String) -> int:
	var h: Dictionary = karte.innen.haeuser[n]
	var kasten := AABB(Vector3(h.umriss[0].x, h.unten - 1.0, h.umriss[0].y), Vector3.ZERO)
	for q: Vector2 in h.umriss:
		kasten = kasten.expand(Vector3(q.x, h.oben + 6.0, q.y))
	kasten = kasten.grow(3.0)
	daten.clear()
	var netze := [_sammeln(alt, kasten), _sammeln(neu, kasten)]
	var zimmer: Array[Node3D] = []
	for m: String in karte.innen.haeuser:
		if Array(karte.innen.haeuser[m].umriss).any(func(q: Vector2) -> bool: return kasten.has_point(Vector3(q.x, kasten.get_center().y, q.y))):
			zimmer.append((load("res://karte/innen/%s.glb" % m) as PackedScene).instantiate())
			add_child(zimmer[-1])
	var koerper := [_koerper(INNEN, netze[0]), _koerper(STADT, netze[1]), _koerper(ZIMMER, _netze(zimmer, kasten))]
	for k in zimmer:
		k.free()
	for i in 2:
		await get_tree().physics_frame
	raum = karte.get_world_3d().direct_space_state
	var da := {}
	var e: PackedVector3Array = netze[1].ecken
	for t in range(0, e.size(), 3):
		da[_schluessel(e, t)] = true
	e = netze[0].ecken
	var orte := {}
	for t in range(0, e.size(), 3):
		if da.has(_schluessel(e, t)):
			continue
		var n_ := (e[t + 2] - e[t]).cross(e[t + 1] - e[t]).normalized()
		if n_ == Vector3.ZERO:
			continue
		var teile := clampi(ceili(maxf(e[t].distance_to(e[t + 1]), maxf(e[t].distance_to(e[t + 2]), e[t + 1].distance_to(e[t + 2]))) / ABSTAND), 1, 60)
		for i in teile:
			for j in teile - i:
				var p := e[t] + (e[t + 1] - e[t]) * ((i + 0.33) / teile) + (e[t + 2] - e[t]) * ((j + 0.33) / teile)
				if not kasten.has_point(p) or _treffer(p + n_ * 0.03, p - n_ * 0.03, STADT):
					continue
				var frei := _von_aussen(p + n_ * 0.01, n_)
				if frei == Vector3.ZERO:
					continue
				var name_: String = _name(netze[0].namen, t / 3)[1]
				var k := "%s %s" % [name_, Vector3i((p / 1.5).round())]
				if not orte.has(k):
					orte[k] = [0, p, name_, frei]
				orte[k][0] += 1
	for k: Node in koerper:
		k.free()
	var liste := orte.values().filter(func(o: Array) -> bool: return o[0] >= 3)
	liste.sort_custom(func(x: Array, y: Array) -> bool: return x[0] > y[0])
	for o: Array in liste.slice(0, 6):
		print("Fehlt außen %s: %s bei %s, %d Punkte, zu sehen aus %s" % [n, o[2], o[1].snappedf(0.1), o[0], o[3].snappedf(0.1)])
	return liste.size()


func _schluessel(e: PackedVector3Array, t: int) -> Vector3i:
	return Vector3i(((e[t] + e[t + 1] + e[t + 2]) * 400.0).round())


func _treffer(von: Vector3, nach: Vector3, ebene: int) -> bool:
	frage.collision_mask = ebene
	frage.from = von
	frage.to = nach
	return not raum.intersect_ray(frage).is_empty()


## Aus welcher Richtung sieht man den Punkt von weitem? Null, wenn ihn ringsum etwas verdeckt. Ein einzelner freier Blick reicht nicht, der geht
## durch ein Fenster: Ein Viertel der Richtungen vor der Fläche muss frei sein.
func _von_aussen(p: Vector3, n: Vector3) -> Vector3:
	var frei := Vector3.ZERO
	var zahl := 0
	var alle := 0
	for hoch: float in [0.0, 0.5, 1.5, 6.0]:
		for i in 12:
			var r := Vector3(cos(i * TAU / 12.0), hoch, sin(i * TAU / 12.0)).normalized()
			if r.dot(n) > 0.15:
				alle += 1
				if not _treffer(p, p + r * HOCH, INNEN | ZIMMER):
					zahl += 1
					frei = r
	return frei if zahl > 2 and zahl * 4 >= alle else Vector3.ZERO


## Alle Flächen der Kacheln aus diesem Ordner im Kasten, mit Bauteilen
func _sammeln(ordner: String, kasten: AABB) -> Dictionary:
	var s := {"ecken": PackedVector3Array(), "namen": []}
	for x in range(floori(kasten.position.x / 80.0), floori(kasten.end.x / 80.0) + 1):
		for z in range(floori(-kasten.end.z / 80.0), floori(-kasten.position.z / 80.0) + 1):
			var k := "k_%d_%d" % [x, z]
			if not plan[ordner].has(k):
				continue
			var gltf := GLTFDocument.new()
			var stand := GLTFState.new()
			if gltf.append_from_file("%s/kacheln/%s.glb" % [ordner, k], stand) != OK:
				fehlt += 1
				continue
			var szene := gltf.generate_scene(stand)
			add_child(szene)
			var t := _netze([szene], kasten)
			szene.free()
			@warning_ignore("integer_division")
			var ab: int = s.ecken.size() / 3
			s.ecken.append_array(t.ecken)
			s.namen.append_array(t.namen.map(func(q: Array) -> Array: return [q[0] + ab, q[1]]))
			_teile(ordner, plan[ordner][k], kasten, s)
	return s


func _teile(ordner: String, k: Dictionary, kasten: AABB, s: Dictionary) -> void:
	var datei := FileAccess.open("%s/kacheln/%s.bin" % [ordner, k.n], FileAccess.READ)
	for e: Array in k.m:
		var puffer := datei.get_buffer(int(e[1]) * 64).to_float32_array()
		if not karte.stadt.teile.has(e[0]):
			continue
		var netz: Mesh = karte.stadt.teile[e[0]]
		var ecken := PackedVector3Array()
		@warning_ignore("integer_division")
		for i in puffer.size() / 16:
			var lage: Transform3D = karte.innen._lage(puffer, i)
			if not (lage * netz.get_aabb()).intersects(kasten):
				continue
			if ecken.is_empty():
				ecken = netz.get_faces()
			@warning_ignore("integer_division")
			s.namen.append([s.ecken.size() / 3, e[0]])
			var p: PackedVector3Array = lage * ecken
			for t in range(0, p.size(), 3):
				_dreieck(s.ecken, p[t], p[t + 1], p[t + 2], kasten)
