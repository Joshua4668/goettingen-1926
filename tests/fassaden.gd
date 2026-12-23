extends Node
## Prüft die Fassaden der ganzen Stadt. Aufruf über werkzeuge/fassaden.sh.
## Findet: Löcher (man sieht von der Straße in ein Haus), begehbare Lücken (Wand sichtbar, aber keine
## Kollision), schwebende Bauteile (Fenster, Türen, Schilder ohne Wand dahinter) und Schilder, die in
## einer anderen Wand stecken. Ergebnis: Liste in der Konsole und als JSON (erstes Argument).

## Ebenen: 1 Kollision der Karte, 2 Wände nur Vorderseite, 3 Wände beidseitig, 4 Füllteile (Fenster usw.)
const E_KOL := 1
const E_VORN := 2
const E_BEIDE := 4
const E_FUELL := 8

## Bauteile, die Öffnungen in der Wand schließen
const FUELLER := ["fenster", "fensterstein", "tuer", "laden", "auslage", "portal", "rundfenster",
	"bogentuer", "hoftor", "reittor", "gotik", "kellerfenster", "torblatt_rund", "torblatt_spitz",
	"erker", "zwerch", "gaube", "rosette"]
## Bauteile, die an einer Wand hängen müssen
const AN_WAND := ["fenster", "fensterstein", "tuer", "laden", "auslage", "portal", "kellerfenster",
	"wandlampe", "ausleger", "zunftarm", "markise", "tafel", "aushang", "rundfenster", "bogentuer",
	"putzloch", "rosette", "erker", "z_schild", "z_brezel", "z_buch", "z_schere", "z_schluessel",
	"z_stiefel", "z_traube", "z_uhr"]
## Schilder, die von der Wand abstehen
const AUSLEGER := ["ausleger", "zunftarm", "markise", "z_schild", "z_brezel", "z_buch", "z_schere",
	"z_schluessel", "z_stiefel", "z_traube", "z_uhr"]
const NICHT_WAND := ["boden", "bodensaum", "schilder2", "strschild"]
const HOEHEN := [1.0, 3.5, 6.5]

var kisten := {}
var befunde: Array = []
var orte := {}


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var ziel: String = a[0] if a.size() > 0 else ""
	var nur := Vector3.ZERO
	var umkreis := 1.0e9
	if a.size() > 2:
		nur = Vector3(float(a[1]), 0.0, float(a[2]))
		umkreis = float(a[3]) if a.size() > 3 else 120.0
	orte = JSON.parse_string(FileAccess.get_file_as_string("res://karte/stadt/orte.json"))
	_kisten_lesen()
	var plan: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://karte/stadt/stadt.json"))
	var t0 := Time.get_ticks_msec()
	var schilder: Array = []
	for k: Dictionary in plan.kacheln:
		if Vector2(k.x - nur.x, k.z - nur.z).length() > umkreis + 80.0:
			continue
		schilder.append_array(_kachel_laden(k))
	_markt_laden()
	print("Geladen in %d s" % ((Time.get_ticks_msec() - t0) / 1000))
	for i in 4:
		await get_tree().physics_frame
	_loecher_und_luecken(nur, umkreis)
	print("Löcher und Lücken geprüft")
	await get_tree().physics_frame
	_bauteile(nur, umkreis)
	_schilder(schilder, nur, umkreis)
	_ausgeben(ziel)
	get_tree().quit()


## Begrenzungsquader jedes Bauteils aus module.glb
func _kisten_lesen() -> void:
	var szene := (load("res://karte/stadt/module.glb") as PackedScene).instantiate()
	for mi: MeshInstance3D in szene.find_children("*", "MeshInstance3D", true, false):
		var n := String(mi.name)
		var teil := n.left(n.rfind("_"))
		var b := mi.mesh.get_aabb()
		kisten[teil] = kisten[teil].merge(b) if kisten.has(teil) else b
	szene.free()


func _koerper(ebene: int, flaechen: PackedVector3Array, beidseitig: bool, mat := "") -> void:
	if flaechen.is_empty():
		return
	var form := ConcavePolygonShape3D.new()
	form.backface_collision = beidseitig
	form.set_faces(flaechen)
	var k := StaticBody3D.new()
	k.collision_layer = ebene
	k.collision_mask = 0
	k.set_meta("mat", mat)
	var c := CollisionShape3D.new()
	c.shape = form
	k.add_child(c)
	add_child(k)


## Gibt [Flächen je Material, Schilderflächen] zurück.
func _wandflaechen(wurzel: Node3D) -> Array:
	var wand := {}
	var schild := PackedVector3Array()
	for mi: MeshInstance3D in wurzel.find_children("*", "MeshInstance3D", true, false):
		var n := String(mi.name)
		if n in NICHT_WAND and n != "schilder2":
			continue
		var tf := mi.global_transform
		for s in mi.mesh.get_surface_count():
			var arr := mi.mesh.surface_get_arrays(s)
			var v: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
			var idx: PackedInt32Array = arr[Mesh.ARRAY_INDEX]
			if n != "schilder2" and not wand.has(n):
				wand[n] = PackedVector3Array()
			var ziel: PackedVector3Array = schild if n == "schilder2" else wand[n]
			if idx.is_empty():
				for p in v:
					ziel.append(tf * p)
			else:
				for i in idx:
					ziel.append(tf * v[i])
			if n == "schilder2":
				schild = ziel
			else:
				wand[n] = ziel
	return [wand, schild]


func _waende(f: Dictionary, name: String) -> void:
	for mat: String in f:
		_koerper(E_VORN, f[mat], false, name + ":" + mat)
		_koerper(E_BEIDE, f[mat], true, name + ":" + mat)


func _kachel_laden(k: Dictionary) -> Array:
	var w: Node3D = (load("res://karte/stadt/kacheln/%s.glb" % k.n) as PackedScene).instantiate()
	add_child(w)
	for b: StaticBody3D in w.find_children("*", "StaticBody3D", true, false):
		b.collision_layer = E_KOL
	var f := _wandflaechen(w)
	_waende(f[0], k.n)
	for mi: MeshInstance3D in w.find_children("*", "MeshInstance3D", true, false):
		mi.queue_free()
	var fueller := PackedVector3Array()
	var datei := FileAccess.open("res://karte/stadt/kacheln/%s.bin" % k.n, FileAccess.READ)
	var teile: Array = []
	for eintrag in k.m:
		var typ: String = eintrag[0]
		var puffer := datei.get_buffer(int(eintrag[1]) * 64).to_float32_array()
		if not kisten.has(typ):
			continue
		for i in range(0, puffer.size(), 16):
			var tf := Transform3D(
				Basis(
					Vector3(puffer[i], puffer[i + 4], puffer[i + 8]),
					Vector3(puffer[i + 1], puffer[i + 5], puffer[i + 9]),
					Vector3(puffer[i + 2], puffer[i + 6], puffer[i + 10])
				),
				Vector3(puffer[i + 3], puffer[i + 7], puffer[i + 11])
			)
			if typ in FUELLER:
				_quader(fueller, tf, kisten[typ])
			if typ in AN_WAND:
				teile.append([typ, tf])
	_koerper(E_FUELL, fueller, true, k.n + ":bauteile")
	_teile_merken(teile)
	return _schilder_trennen(f[1])


var alle_teile: Array = []


func _teile_merken(t: Array) -> void:
	alle_teile.append_array(t)


func _markt_laden() -> void:
	var m: Node3D = (load("res://karte/stadt/markt.glb") as PackedScene).instantiate()
	add_child(m)
	m.position = Vector3(47.3, 0.05, 5.2)
	m.rotation.y = PI / 2.0
	for b: StaticBody3D in m.find_children("*", "StaticBody3D", true, false):
		b.collision_layer = E_KOL
	var f := _wandflaechen(m)
	_waende(f[0], "markt")
	for mi: MeshInstance3D in m.find_children("*", "MeshInstance3D", true, false):
		mi.queue_free()


func _quader(ziel: PackedVector3Array, tf: Transform3D, b: AABB) -> void:
	var e: Array[Vector3] = []
	for i in 8:
		e.append(tf * b.get_endpoint(i))
	# Endpunkte: Bit 0 = x, Bit 1 = y, Bit 2 = z
	for f in [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]:
		ziel.append_array([e[f[0]], e[f[1]], e[f[2]], e[f[0]], e[f[2]], e[f[3]]])


## Zerlegt die Schilderflächen einer Kachel in einzelne Schilder (zusammenhängende Dreiecke).
func _schilder_trennen(f: PackedVector3Array) -> Array:
	var n := f.size() / 3
	var eltern := PackedInt32Array()
	eltern.resize(n)
	for i in n:
		eltern[i] = i
	var punkt := {}
	for i in n:
		for j in 3:
			var key := (f[i * 3 + j] * 50.0).round()
			if punkt.has(key):
				_vereinen(eltern, i, punkt[key])
			else:
				punkt[key] = i
	var gruppen := {}
	for i in n:
		var r := _wurzel(eltern, i)
		if not gruppen.has(r):
			gruppen[r] = PackedVector3Array()
		gruppen[r].append_array([f[i * 3], f[i * 3 + 1], f[i * 3 + 2]])
	return gruppen.values()


func _wurzel(e: PackedInt32Array, i: int) -> int:
	while e[i] != i:
		e[i] = e[e[i]]
		i = e[i]
	return i


func _vereinen(e: PackedInt32Array, a: int, b: int) -> void:
	e[_wurzel(e, a)] = _wurzel(e, b)


func _strahl(von: Vector3, nach: Vector3, maske: int, von_innen := false) -> Dictionary:
	var q := PhysicsRayQueryParameters3D.create(von, nach, maske)
	q.hit_back_faces = true
	q.hit_from_inside = von_innen
	return get_viewport().get_world_3d().direct_space_state.intersect_ray(q)


func minf_(a: Array[Vector3], i: int) -> float:
	var m := INF
	for p in a:
		m = minf(m, p[i])
	return m


func maxf_(a: Array[Vector3], i: int) -> float:
	var m := -INF
	for p in a:
		m = maxf(m, p[i])
	return m


## Begehbare Höhen an einer Stelle: Kollisionsflächen, auf denen man stehen kann, mit Kopffreiheit,
## höchstens 4 m über dem Gelände (keine Dächer).
func _stockwerke(x: float, z: float) -> Array[float]:
	var aus: Array[float] = []
	var oben := 60.0
	var gelaende := NAN
	var liste: Array[float] = []
	for i in 6:
		var t := _strahl(Vector3(x, oben, z), Vector3(x, -40, z), E_KOL)
		if not t:
			break
		if t.normal.y > 0.7:
			liste.append(t.position.y)
		oben = t.position.y - 0.05
	if liste.is_empty():
		return aus
	gelaende = liste[-1]
	for y: float in liste:
		if y > gelaende + 4.0:
			continue
		if _strahl(Vector3(x, y + 0.1, z), Vector3(x, y + 2.0, z), E_KOL, true):
			continue
		# Ringsum von innen gesehene Wände: Punkt liegt im Haus
		var innen := 0
		for r in 8:
			var w := TAU * r / 8.0
			var m := Vector3(x, y + 1.0, z)
			if _rueckseite_zuerst(m, m + Vector3(sin(w), 0, cos(w)) * 40.0):
				innen += 1
		if innen >= 5:
			continue
		# Unter einem Dach, von innen gesehen: Punkt liegt im Haus, nicht prüfen
		if _rueckseite_zuerst(Vector3(x, y + 2.0, z), Vector3(x, y + 60.0, z)):
			continue
		aus.append(y)
	return aus


## Trifft der Strahl zuerst die Rückseite einer Fläche, also von innen?
func _rueckseite_zuerst(von: Vector3, bis: Vector3) -> bool:
	var alle := _strahl(von, bis, E_BEIDE)
	if not alle:
		return false
	var vorn := _strahl(von, bis, E_VORN)
	return not vorn or von.distance_to(vorn.position) > von.distance_to(alle.position) + 0.05


func _boden(x: float, z: float) -> float:
	var t := _strahl(Vector3(x, 80, z), Vector3(x, -40, z), E_KOL)
	return t.position.y if t else NAN


## Dünne, beidseitig gezeichnete Teile sind keine Löcher.
func _ohne_rueckseite(mat: String) -> bool:
	for w in ["brunnen_blatt", "stoff", "tuch", "laub", "glas", "metall", "bronze", "schilder"]:
		if w in mat:
			return true
	return false


func _was(t: Dictionary) -> String:
	return String(t.collider.get_meta("mat", "")) if t and t.collider else ""


func _melden(art: String, p: Vector3, text: String, von := Vector3.INF) -> void:
	if von == Vector3.INF:
		von = p
	befunde.append({"art": art, "p": p, "text": text, "von": von})


## Von den Gehwegen aus in alle Richtungen: Rückseite zuerst getroffen = Loch,
## Wand getroffen, Kollision aber nicht = begehbare Lücke.
func _loecher_und_luecken(nur: Vector3, umkreis: float) -> void:
	var ketten: Array = JSON.parse_string(FileAccess.get_file_as_string("res://karte/stadt/wege.json")).ketten
	var punkte: Array[Vector3] = []
	for kette: Array in ketten:
		for i in range(0, kette.size(), 2):
			var p := Vector3(kette[i][0], kette[i][1], kette[i][2])
			if Vector2(p.x - nur.x, p.z - nur.z).length() < umkreis:
				punkte.append(p)
	# Dazu ein Raster über alle begehbaren Flächen, auch erhöhte wie Rampen und Treppen
	var raster: Array[Vector3] = []
	for x in range(int(minf_(punkte, 0)) - 20, int(maxf_(punkte, 0)) + 20, 4):
		for z in range(int(minf_(punkte, 2)) - 20, int(maxf_(punkte, 2)) + 20, 4):
			if Vector2(x - nur.x, z - nur.z).length() > umkreis:
				continue
			for y0: float in _stockwerke(float(x), float(z)):
				raster.append(Vector3(x, y0, z))
	print("Prüfpunkte: %d auf Gehwegen, %d im Raster" % [punkte.size(), raster.size()])
	for p in punkte:
		p.y = _boden(p.x, p.z)
	punkte.append_array(raster)
	for p in punkte:
		var y0 := p.y
		if is_nan(y0):
			continue
		for r in 24:
			var w := TAU * r / 24.0 + 0.11
			var richt := Vector3(sin(w), 0, cos(w))
			for h: float in HOEHEN:
				var von := Vector3(p.x, y0 + h, p.z)
				var bis := von + richt * 30.0
				var alle := _strahl(von, bis, E_BEIDE | E_FUELL)
				if not alle:
					continue
				var vorn := _strahl(von, bis, E_VORN | E_FUELL)
				var d_alle := von.distance_to(alle.position)
				var d_vorn: float = von.distance_to(vorn.position) if vorn else 999.0
				if d_alle < d_vorn - 0.05 and d_alle > 0.3 and not _ohne_rueckseite(_was(alle)):
					_melden("loch", alle.position, "Man sieht ins Haus (Höhe %.1f m, %s)" % [h, _was(alle)], von)
				elif h < 2.0 and vorn and d_vorn < 12.0 and absf(vorn.normal.y) < 0.3:
					vorn = _strahl(von, bis, E_VORN)
					if not vorn or von.distance_to(vorn.position) > 12.0:
						continue
					d_vorn = von.distance_to(vorn.position)
					var kol := _strahl(von, bis, E_KOL)
					var d_kol: float = von.distance_to(kol.position) if kol else 999.0
					# Nur echte Hauswände: auch 3 m höher steht die Wand an fast derselben Stelle.
					var oben := _strahl(von + Vector3.UP * 3.0, bis + Vector3.UP * 3.0, E_BEIDE | E_FUELL)
					var hoch: bool = oben and absf(von.distance_to(oben.position - Vector3.UP * 3.0) - d_vorn) < 0.8
					if hoch and d_kol > d_vorn + 1.0:
						_melden("luecke", vorn.position, "Wand ohne Kollision, man läuft hinein (%s)" % _was(vorn), von)


## Fenster, Türen, Schilder: steht hinter ihnen eine Wand?
func _bauteile(nur: Vector3, umkreis: float) -> void:
	for t: Array in alle_teile:
		var typ: String = t[0]
		var tf: Transform3D = t[1]
		var o := tf.origin
		if Vector2(o.x - nur.x, o.z - nur.z).length() > umkreis:
			continue
		var b: AABB = kisten[typ]
		var mitte := tf * b.get_center()
		var beste := 999.0
		var normale := Vector3.ZERO
		for j in 2:
			var achse: Vector3 = tf.basis.x if j == 0 else tf.basis.z
			var halb: float = (b.size.x if j == 0 else b.size.z) * achse.length() * 0.5
			var a := Vector3(achse.x, 0, achse.z).normalized()
			for s in [-1.0, 1.0]:
				var richt: Vector3 = a * s
				var hit := _strahl(mitte - richt * 0.3, mitte + richt * (halb + 0.6), E_BEIDE)
				if hit:
					var d: float = (hit.position - mitte).dot(richt) - halb
					if d < beste:
						beste = d
						normale = -richt
		var haengt := typ.begins_with("z_")  # Zunftzeichen hängen am Arm, nicht an der Wand
		if beste > 0.35 and not haengt:
			_melden("schwebt", mitte, "%s ohne Wand dahinter" % typ)
			continue
		if haengt:
			normale = Vector3.ZERO
		if typ in AUSLEGER:
			# Ragt das Schild außerhalb der eigenen Wand in eine andere hinein?
			var form := BoxShape3D.new()
			var g := b.size * Vector3(tf.basis.x.length(), tf.basis.y.length(), tf.basis.z.length())
			form.size = (g - Vector3.ONE * 0.12).max(Vector3.ONE * 0.02)
			var q := PhysicsShapeQueryParameters3D.new()
			q.shape = form
			q.transform = Transform3D(tf.basis.orthonormalized(), mitte + normale * 0.3)
			q.collision_mask = E_VORN
			var raum := get_viewport().get_world_3d().direct_space_state
			if not raum.intersect_shape(q, 1).is_empty():
				_melden("steckt", mitte, "%s steckt in einer Wand (%s)" % [typ, _was(raum.intersect_shape(q, 1)[0])])


## Flache Schilder auf den Wänden: verschwinden Teile davon hinter einer anderen Wand?
func _schilder(gruppen: Array, nur: Vector3, umkreis: float) -> void:
	for f: PackedVector3Array in gruppen:
		var mitte := Vector3.ZERO
		for p in f:
			mitte += p
		mitte /= f.size()
		if Vector2(mitte.x - nur.x, mitte.z - nur.z).length() > umkreis:
			continue
		var n := (f[1] - f[0]).cross(f[2] - f[0]).normalized()
		n = Vector3(n.x, 0, n.z).normalized()
		if n.length() < 0.5:
			continue
		# Die eigene Wand liegt auf der Seite, auf der in wenigen Zentimetern eine Wand kommt.
		var h1 := _strahl(mitte + n * 0.01, mitte + n * 0.4, E_BEIDE)
		var h2 := _strahl(mitte - n * 0.01, mitte - n * 0.4, E_BEIDE)
		var d1: float = mitte.distance_to(h1.position) if h1 else 9.0
		var d2: float = mitte.distance_to(h2.position) if h2 else 9.0
		var aussen := -n if d1 < d2 else n
		var verdeckt := 0
		for i in range(0, f.size(), 3):
			var p := (f[i] + f[i + 1] + f[i + 2]) / 3.0
			if _strahl(p + aussen * 0.005, p + aussen * 0.5, E_BEIDE):
				verdeckt += 1
		if verdeckt >= 2 and float(verdeckt) / (f.size() / 3) > 0.15:
			_melden("schild", mitte, "Schild zu %d%% in einer Wand" % int(100.0 * verdeckt / (f.size() / 3)))


func _ort(p: Vector3) -> String:
	var bester := ""
	var d := 60.0
	for n: String in orte:
		var f: Array = orte[n].fassade
		var e := Vector2(p.x - f[0], p.z - f[1]).length()
		if e < d:
			d = e
			bester = n
	return bester


## Fasst Treffer, die nahe beieinander liegen, zu einer Stelle zusammen.
func _ausgeben(ziel: String) -> void:
	var stellen := {}
	for b: Dictionary in befunde:
		var p: Vector3 = b.p
		var key := "%s|%d|%d" % [b.art, floori(p.x / 3.0), floori(p.z / 3.0)]
		if not stellen.has(key):
			stellen[key] = {"art": b.art, "p": p, "text": b.text, "n": 0, "von": b.von}
		stellen[key].n += 1
	var liste: Array = stellen.values()
	liste.sort_custom(func(x, y): return x.n > y.n)
	var zahl := {}
	var aus: Array = []
	for s: Dictionary in liste:
		zahl[s.art] = zahl.get(s.art, 0) + 1
		var p: Vector3 = s.p
		var ort := _ort(p)
		var v: Vector3 = s.von
		aus.append({"art": s.art, "x": snappedf(p.x, 0.1), "y": snappedf(p.y, 0.1), "z": snappedf(p.z, 0.1),
			"treffer": s.n, "text": s.text, "ort": ort,
			"foto": "%.1f,%.1f,%.1f,%.1f" % [v.x, v.z, p.x, p.z]})
	print("FASSADEN: ", zahl)
	for art: String in zahl:
		print(art, ":")
		for s: Dictionary in aus.filter(func(x): return x.art == art).slice(0, 12):
			print("  %4d× bei %7.1f, %5.1f, %7.1f  %s  %s" % [s.treffer, s.x, s.y, s.z, s.text, s.ort])
	if ziel != "":
		var datei := FileAccess.open(ziel, FileAccess.WRITE)
		datei.store_string(JSON.stringify({"zahl": zahl, "stellen": aus}, "\t"))
		print("Liste: ", ziel)
