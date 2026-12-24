extends Node
## Prüft die Fassaden der ganzen Stadt, so wie ein Spieler sie erlebt. Aufruf über werkzeuge/fassaden.sh.
## Zuerst läuft die Prüfung vom Startpunkt und den Gehwegen aus alles ab, wohin man zu Fuß kommt. Nur von dort
## wird geschaut, aus Augenhöhe und auch schräg nach oben. Gemeldet werden:
##   loch     Wand fehlt, man sieht ins oder durchs Haus        dach     Dach von unten offen, man sieht den Himmel
##   spalt    wie loch, aber schmaler als etwa 30 cm            luecke   man läuft durch eine sichtbare Wand
##   schwebt  Bauteil ohne Wand dahinter                        schild   Schild verschwindet in einer Wand
##   steckt   Ausleger ragt in eine Nachbarwand
## Ergebnis: Liste in der Konsole und als JSON (erstes Argument), Innenstadt zuerst.
## Die Umgebungsvariable FASSADEN_TEIL ("2/4") verteilt das Schauen auf mehrere Prozesse. Teil 0 prüft auch den Rest
## und sammelt am Ende die Dateien der anderen ein.

## Ebenen: 1 Kollision der Karte, 2 Wände nur Vorderseite, 3 Wände beidseitig, 4 Füllteile (Fenster usw.)
const E_KOL := 1
const E_VORN := 2
const E_BEIDE := 4
const E_FUELL := 8

## Bauteile, die Öffnungen in der Wand schließen
const FUELLER := ["fenster", "fensterstein", "tuer", "laden", "auslage", "portal", "rundfenster",
	"bogentuer", "hoftor", "reittor", "gotik", "kellerfenster", "torblatt_rund", "torblatt_spitz",
	"erker", "zwerch", "gaube", "rosette", "scheibe", "schauscheibe",
	"fensterrahmen", "steinrahmen", "auslagerahmen", "tuerrahmen", "tuerblatt"]
## Offene Fenster und Türen begehbarer Häuser: Hineinsehen ist dort richtig
const OFFEN := ["scheibe", "schauscheibe", "fensterrahmen", "steinrahmen", "auslagerahmen", "tuerrahmen", "tuerblatt"]
## Bauteile, die an einer Wand hängen müssen
const AN_WAND := ["fenster", "fensterstein", "tuer", "laden", "auslage", "portal", "kellerfenster",
	"wandlampe", "ausleger", "zunftarm", "markise", "tafel", "aushang", "rundfenster", "bogentuer",
	"putzloch", "rosette", "erker", "z_schild", "z_brezel", "z_buch", "z_schere", "z_schluessel",
	"z_stiefel", "z_traube", "z_uhr", "fensterrahmen", "steinrahmen", "auslagerahmen", "tuerrahmen"]
## Schilder, die von der Wand abstehen
const AUSLEGER := ["ausleger", "zunftarm", "markise", "z_schild", "z_brezel", "z_buch", "z_schere",
	"z_schluessel", "z_stiefel", "z_traube", "z_uhr"]
const NICHT_WAND := ["boden", "bodensaum", "schilder2", "strschild"]
const AUGE := 1.7
## Blicke je Standort: [Neigung in Grad, Anzahl Richtungen]
const BLICKE := [[-10.0, 24], [-3.0, 30], [4.0, 36], [11.0, 36], [19.0, 32], [28.0, 28], [39.0, 22], [52.0, 16], [66.0, 8]]
const WEIT := 30.0
## Ab so vielen Metern hinter der sichtbaren Wand zählt es als Durchlaufen (Türnischen sind flacher)
const DURCH := 0.15
## Raster zum Ablaufen in Metern, geschaut wird aus jedem zweiten Feld
const ZELLE := 2.0
## So hoch springt der Spieler (SPRUNG in spiel/spieler.gd: 4,6 m/s, also gut 1 m)
const SPRUNG := 1.0
const ARTEN := ["loch", "luecke", "schild", "schwebt", "steckt", "dach", "spalt"]
## Innenstadt innerhalb des Walls als x, z (gleiche Grenze wie ALT in karte/werkstatt/geo_in/basis.py, dort y = -z)
const INNENSTADT := [[-215, -415], [-320, -330], [-400, -180], [-440, -60], [-450, 40], [-425, 130], [-340, 235],
	[-215, 320], [-60, 368], [110, 368], [320, 375], [400, 290], [440, 150], [500, 20], [520, -60], [480, -190],
	[440, -300], [400, -440], [300, -560], [180, -580], [60, -520], [-30, -540], [-130, -480]]

var kachelordner := "res://karte/stadt/kacheln/"
var kisten := {}
var befunde: Array = []
var orte := {}
var rand := PackedVector2Array()
var altstadt := PackedVector2Array()
var felder := {}  # Vector2i -> Standpunkte im Feld (einer je Stockwerk)
var erreicht := {}  # Vector2i -> erreichte Standpunkte
var herkunft := {}  # Standpunkt -> der Standpunkt davor
var koerper_frage := PhysicsShapeQueryParameters3D.new()
var strahl_frage := PhysicsRayQueryParameters3D.new()
var teil := 0
var teile := 1
var saat := 0  # andere Zahl, andere Blicke: zeigt, wie stark der Zufall die Zahl der Löcher bewegt
var raum: PhysicsDirectSpaceState3D  # für viele tausend Strahlen je Sekunde wiederverwendet


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var ziel: String = a[0] if a.size() > 0 else ""
	if OS.has_environment("FASSADEN_TEIL"):
		teil = int(OS.get_environment("FASSADEN_TEIL").get_slice("/", 0))
		teile = int(OS.get_environment("FASSADEN_TEIL").get_slice("/", 1))
	if OS.has_environment("FASSADEN_SAAT"):
		saat = int(OS.get_environment("FASSADEN_SAAT"))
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
	for r: Array in plan.rand:
		rand.append(Vector2(r[0], r[1]))
	for r: Array in INNENSTADT:
		altstadt.append(Vector2(r[0], r[1]))
	_ablaufen(nur, umkreis)
	print("Abgelaufen nach %d s" % ((Time.get_ticks_msec() - t0) / 1000))
	if teil == 0:
		_luecken()
		_bauteile(nur, umkreis)
		_schilder(schilder, nur, umkreis)
		print("Lücken, Bauteile und Schilder geprüft nach %d s" % ((Time.get_ticks_msec() - t0) / 1000))
	_loecher()
	print("Löcher geprüft nach %d s" % ((Time.get_ticks_msec() - t0) / 1000))
	if teil > 0:
		var datei := FileAccess.open(ziel + ".teil%d.neu" % teil, FileAccess.WRITE)
		datei.store_var(befunde)
		datei.close()
		DirAccess.rename_absolute(ziel + ".teil%d.neu" % teil, ziel + ".teil%d" % teil)
		get_tree().quit()
		return
	for i in range(1, teile):
		if not await _einsammeln(ziel + ".teil%d" % i):
			print("FEHLER: Teil %d von %d fehlt, das Ergebnis wäre unvollständig." % [i, teile])
			get_tree().quit(1)
			return
	_ausgeben(ziel)
	get_tree().quit()


## Holt die Befunde eines anderen Prozesses, wartet höchstens fünf Minuten darauf.
func _einsammeln(pfad: String) -> bool:
	for i in 600:
		if FileAccess.file_exists(pfad):
			var datei := FileAccess.open(pfad, FileAccess.READ)
			befunde.append_array(datei.get_var())
			datei.close()
			DirAccess.remove_absolute(pfad)
			return true
		await get_tree().create_timer(0.5).timeout
	return false


## Begrenzungsquader jedes Bauteils aus module.glb
func _kisten_lesen() -> void:
	for datei in ["res://karte/stadt/module.glb", "res://karte/innen/module.glb"]:
		var szene := (load(datei) as PackedScene).instantiate()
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


## Gibt [Flächen je Material, Schilderflächen, Boden] zurück.
func _wandflaechen(wurzel: Node3D) -> Array:
	var wand := {}
	var extra := {"schilder2": PackedVector3Array(), "boden": PackedVector3Array()}
	for mi: MeshInstance3D in wurzel.find_children("*", "MeshInstance3D", true, false):
		var n := String(mi.name)
		if (n in NICHT_WAND and not extra.has(n)) or n.begins_with("deko_"):
			continue
		var tf := mi.global_transform
		for s in mi.mesh.get_surface_count():
			var arr := mi.mesh.surface_get_arrays(s)
			var v: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
			var idx: PackedInt32Array = arr[Mesh.ARRAY_INDEX]
			var topf := extra if extra.has(n) else wand
			var ziel: PackedVector3Array = topf.get(n, PackedVector3Array())
			if idx.is_empty():
				for p in v:
					ziel.append(tf * p)
			else:
				for i in idx:
					ziel.append(tf * v[i])
			topf[n] = ziel
	return [wand, extra.schilder2, extra.boden]


func _waende(f: Dictionary, name: String) -> void:
	for mat: String in f:
		_koerper(E_VORN, f[mat], false, name + ":" + mat)
		_koerper(E_BEIDE, f[mat], true, name + ":" + mat)


func _kachel_szene(n: String) -> Node3D:
	return (load("res://karte/stadt/kacheln/%s.glb" % n) as PackedScene).instantiate()


func _kachel_laden(k: Dictionary) -> Array:
	var w := _kachel_szene(k.n)
	add_child(w)
	for b: StaticBody3D in w.find_children("*", "StaticBody3D", true, false):
		b.collision_layer = E_KOL
	var f := _wandflaechen(w)
	_waende(f[0], k.n)
	_koerper(E_FUELL, f[2], true, k.n + ":boden")
	for mi: MeshInstance3D in w.find_children("*", "MeshInstance3D", true, false):
		mi.queue_free()
	var fueller := PackedVector3Array()
	var offen := PackedVector3Array()
	var datei := FileAccess.open(kachelordner + "%s.bin" % k.n, FileAccess.READ)
	var teile: Array = []
	var tueren := PackedVector3Array()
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
			if typ in OFFEN:
				_quader(offen, tf, kisten[typ])
			elif typ in FUELLER or (typ == "stein" and _ist_block(tf, kisten[typ])):
				_quader(fueller, tf, kisten[typ])
			if typ == "tuerblatt":  # Haustüren begehbarer Häuser sind zu, bis der Spieler sie öffnet (innen.gd)
				_quader(tueren, tf, kisten[typ])
			if typ in AN_WAND:
				teile.append([typ, tf])
	_koerper(E_FUELL, fueller, true, k.n + ":bauteile")
	_koerper(E_FUELL, offen, true, k.n + ":offen")
	_koerper(E_KOL, tueren, true, k.n + ":haustueren")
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


## Steinblöcke ab 1 x 1 m bilden Erker und Vorbauten, kleinere sind Gesimse und Sockel.
func _ist_block(tf: Transform3D, b: AABB) -> bool:
	var g := [b.size.x * tf.basis.x.length(), b.size.y * tf.basis.y.length(), b.size.z * tf.basis.z.length()]
	g.sort()
	return g[1] >= 1.0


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
	if raum == null:
		raum = get_viewport().get_world_3d().direct_space_state
		strahl_frage.hit_back_faces = true
	strahl_frage.from = von
	strahl_frage.to = nach
	strahl_frage.collision_mask = maske
	strahl_frage.hit_from_inside = von_innen
	return raum.intersect_ray(strahl_frage)


## Begehbare Höhen an einer Stelle: Kollisionsflächen, auf denen man stehen kann, mit Kopffreiheit,
## höchstens 4 m über dem Gelände (keine Dächer).
func _stockwerke(x: float, z: float) -> Array[float]:
	var aus: Array[float] = []
	var oben := 60.0
	var liste: Array[float] = []
	for i in 6:
		var t := _strahl(Vector3(x, oben, z), Vector3(x, -40, z), E_KOL)
		if not t:
			break
		if t.normal.y > 0.7:
			liste.append(t.position.y)
		oben = t.position.y - 0.05
	for y: float in liste:
		if y <= liste[-1] + 4.0 and not _strahl(Vector3(x, y + 0.1, z), Vector3(x, y + 2.0, z), E_KOL, true):
			aus.append(y)
	return aus


## Im Haus: über dem Kopf ein Dach und rundum mehrere Wände, beides von innen gesehen
func _im_haus(p: Vector3) -> bool:
	if not _rueckseite_zuerst(p + Vector3.UP, p + Vector3.UP * 60.0):
		return false
	var innen := 0
	for r in 8:
		var w := TAU * r / 8.0
		if _rueckseite_zuerst(p + Vector3.UP, p + Vector3(sin(w) * 40.0, 1.0, cos(w) * 40.0)):
			innen += 1
	return innen >= 3


## Der Spieler als Kapsel, unten 45 cm frei, damit Stufen und Bordsteine nicht stören.
func _koerper_an(p: Vector3, weg := Vector3.ZERO) -> PhysicsShapeQueryParameters3D:
	if koerper_frage.shape == null:
		var form := CapsuleShape3D.new()
		form.radius = 0.3
		form.height = 1.3
		koerper_frage.shape = form
		koerper_frage.collision_mask = E_KOL
	koerper_frage.transform = Transform3D(Basis.IDENTITY, p + Vector3.UP * 1.1)
	koerper_frage.motion = weg
	return koerper_frage


func _passt(p: Vector3) -> bool:
	if not raum.intersect_shape(_koerper_an(p), 1).is_empty():
		return false
	# Kollisionsflächen gelten nur von vorn. Wer genau in einer Wand oder dicht dahinter steht, passt auch nicht.
	for r in 8:
		var w := TAU * r / 8.0
		var r3 := Vector3(sin(w) * 0.3, 0, cos(w) * 0.3)
		if _strahl(p + Vector3.UP * 1.2 - r3, p + Vector3.UP * 1.2 + r3, E_KOL):
			return false
	return true


## Wie weit kommt der Körper auf diesem Weg? 0..1. Der Start muss frei sein (_passt).
func _kommt(p: Vector3, weg: Vector3) -> float:
	# Streift der Körper am Start etwas, übersieht cast_motion den Rest derselben Kachel. Der Strahl nicht.
	if _strahl(p + Vector3.UP * 1.2, p + Vector3.UP * 1.2 + weg, E_KOL):
		return 0.0
	return raum.cast_motion(_koerper_an(p, weg))[0]


## Standpunkte in einem Feld. Ist die Mitte verstellt, rückt der Punkt etwas zur Seite (enge Gassen).
func _feld(f: Vector2i) -> Array:
	if felder.has(f):
		return felder[f]
	var aus: Array = []
	var m := Vector2(f) * ZELLE
	if Geometry2D.is_point_in_polygon(m, rand):
		for v: Vector2 in [Vector2.ZERO, Vector2(0.6, 0), Vector2(-0.6, 0), Vector2(0, 0.6), Vector2(0, -0.6)]:
			for y in _stockwerke(m.x + v.x, m.y + v.y):
				var p := Vector3(m.x + v.x, y, m.y + v.y)
				if _passt(p):
					aus.append(p)
			if not aus.is_empty():
				break
	felder[f] = aus
	return aus


func _merken(f: Vector2i, p: Vector3) -> bool:
	if not erreicht.has(f):
		erreicht[f] = []
	if p in erreicht[f]:
		return false
	erreicht[f].append(p)
	return true


## Führt der Boden ohne Absatz über Sprunghöhe hinauf? Hänge und Treppen ja, Schuppendächer nein.
func _steigbar(p: Vector3, q: Vector3) -> bool:
	var vorher := p.y
	for i in range(1, 9):
		var m := p.lerp(q, i / 8.0)
		var t := _strahl(Vector3(m.x, q.y + 0.5, m.z), Vector3(m.x, p.y - 2.0, m.z), E_KOL)
		if not t or t.position.y > vorher + SPRUNG:
			return false
		vorher = t.position.y
	return true


## Läuft von Startpunkt und Gehwegen aus alles ab, wohin man zu Fuß oder mit einem Sprung über Zäune kommt.
func _ablaufen(nur: Vector3, umkreis: float) -> void:
	var schlange: Array = []
	var weg_felder := {}
	var ketten: Array = JSON.parse_string(FileAccess.get_file_as_string("res://karte/stadt/wege.json")).ketten
	ketten.push_front([[Karte.START.x, 0.0, Karte.START.z]])
	for kette: Array in ketten:
		for q: Array in kette:
			var f := Vector2i((Vector2(q[0], q[2]) / ZELLE).round())
			if Vector2(q[0] - nur.x, q[2] - nur.z).length() < umkreis and not weg_felder.has(f):
				weg_felder[f] = true
				for p: Vector3 in _feld(f):
					if (kette.size() == 1 or absf(p.y - q[1]) < 1.0) and not _im_haus(p) and _merken(f, p):
						schlange.append([f, p])
	var im_haus := {}
	var i := 0
	while i < schlange.size():
		var f: Vector2i = schlange[i][0]
		var p: Vector3 = schlange[i][1]
		i += 1
		for dx in [-1, 0, 1]:
			for dz in [-1, 0, 1]:
				var g := f + Vector2i(dx, dz)
				if g == f or (Vector2(g) * ZELLE - Vector2(nur.x, nur.z)).length() > umkreis:
					continue
				for q: Vector3 in _feld(g):
					if absf(q.y - p.y) > 2.2 or (erreicht.has(g) and q in erreicht[g]) or im_haus.has(q):
						continue
					if _kommt(p, q - p) < 0.999 and (not _passt(p + Vector3.UP * 0.6) or _kommt(p + Vector3.UP * 0.6, q - p) < 0.999):
						continue
					if q.y - p.y > 0.5 and not _steigbar(p, q):
						continue
					if _im_haus(q):
						im_haus[q] = true
						# Unter niedrigen Schuppendächern am Hang passt niemand durch, da ragt der Kopf aus dem Dach
						var dach := _strahl(q + Vector3.UP * 0.2, q + Vector3.UP * 1.8, E_BEIDE)
						_melden("luecke", q + Vector3.UP * 1.4, "Man läuft durch ein niedriges Dach" if dach else "Man kommt ins Haus hinein", p, (q - p).normalized())
					elif _merken(g, q):
						schlange.append([g, q])
						herkunft[q] = p
	print("Erreichbar: %d Standpunkte" % schlange.size())


## Trifft der Strahl zuerst die Rückseite einer Fläche, also von innen?
func _rueckseite_zuerst(von: Vector3, bis: Vector3) -> bool:
	var alle := _strahl(von, bis, E_BEIDE)
	if not alle:
		return false
	var vorn := _strahl(von, bis, E_VORN)
	return not vorn or von.distance_to(vorn.position) > von.distance_to(alle.position) + 0.05


## Dünne, beidseitig gezeichnete Teile sind keine Löcher.
func _ohne_rueckseite(mat: String) -> bool:
	for w in ["brunnen_blatt", "stoff", "tuch", "laub", "glas", "metall", "bronze", "schilder"]:
		if w in mat:
			return true
	return false


func _was(t: Dictionary) -> String:
	return String(t.collider.get_meta("mat", "")) if t and t.collider else ""


func _melden(art: String, p: Vector3, text: String, von := Vector3.INF, lauf := Vector3.ZERO) -> void:
	if von == Vector3.INF:
		von = p
	befunde.append({"art": art, "p": p, "text": text, "von": von, "lauf": lauf})


## Sieht man auf diesem Strahl ins Haus? Gibt den Treffer zurück, sonst {}. Entweder ist es die Rückseite einer
## Wand (liegt gleich dahinter eine Vorderseite, fällt es im Spiel nicht auf) oder etwas, das im Haus steht.
func _blick(von: Vector3, richt: Vector3, weit: float) -> Dictionary:
	var t := _strahl(von, von + richt * weit, E_BEIDE | E_FUELL)
	if not t or _was(t).ends_with(":offen"):
		return {}
	if t.collider.collision_layer == E_BEIDE:
		if _ohne_rueckseite(_was(t)):
			return {}
		if not _strahl(t.position - richt * 0.05, t.position + richt * 0.5, E_VORN | E_FUELL):
			return t
	if richt.y < 0.3 and _im_haus(t.position - richt * 0.4 - Vector3.UP * 0.9):
		return t
	return {}


func _loecher() -> void:
	var bloecke := {}
	var fertig := {}
	# Aus jedem Feld von 4 m schaut immer derselbe Punkt mit denselben Blicken, egal was sich anderswo in der Stadt
	# ändert. Sonst träfen die Strahlen nach jedem Umbau andere Stellen und die Zahlen wären nicht vergleichbar.
	for f: Vector2i in erreicht:
		var b := Vector2i(floori(f.x / 2.0), floori(f.y / 2.0))
		for p: Vector3 in erreicht[f]:
			var schluessel := Vector3i(b.x, roundi(p.y / 3.0), b.y)
			if not bloecke.has(schluessel) or p < bloecke[schluessel]:
				bloecke[schluessel] = p
	if teil == 0:
		print("Schaut aus %d Punkten" % bloecke.size())
	var reihe := bloecke.keys()
	reihe.sort()
	for schluessel: Vector3i in reihe:
		var p: Vector3 = bloecke[schluessel]
		var von := p + Vector3.UP * AUGE
		# Teil 0 hat mehr zu tun und schaut deshalb nur aus halb so vielen Punkten wie die anderen
		if teile > 1 and (posmod(hash(schluessel), 2 * teile - 1) + 1) / 2 != teil:
			continue
		var versatz := float(posmod(hash([schluessel, saat]), 1000)) / 1000.0
		for blick: Array in BLICKE:
			var neigung := deg_to_rad(blick[0])
			for r in int(blick[1]):
				# Jeder Standort schaut etwas versetzt, so bleibt zwischen den Strahlen keine feste Lücke
				var w := TAU * (r + versatz) / float(blick[1])
				var richt := Vector3(sin(w) * cos(neigung), sin(neigung), cos(w) * cos(neigung))
				var t := _blick(von, richt, WEIT)
				if not t:
					continue
				var mat := _was(t)
				var ist_dach := mat.get_slice(":", 1) in ["ziegel", "schiefer", "neutral"]  # neutral: Flachdächer
				var wo: Vector3 = _oeffnung(von, richt, t.position)
				if ist_dach and wo.distance_to(t.position) < 2.5:
					wo = t.position
				elif ist_dach:
					ist_dach = false  # durch eine offene Wand von innen gegen das Dach gesehen
				var stelle := Vector3i((wo / 3.0).floor())
				var art: String = fertig.get(stelle, "")
				if art == "":
					# Wie groß ist das Loch? Acht Blicke rund um die Öffnung, 15 cm daneben
					var rechts := richt.cross(Vector3.UP).normalized()
					var hoch := rechts.cross(richt)
					var offen := 0
					for k in 8:
						var ziel: Vector3 = wo + (rechts * cos(TAU * k / 8.0) + hoch * sin(TAU * k / 8.0)) * 0.15
						if _blick(von, (ziel - von).normalized(), WEIT):
							offen += 1
					art = "spalt" if offen < 4 else ("dach" if ist_dach else "loch")
					if art != "spalt":
						fertig[stelle] = art
				_melden(art, wo, {"loch": "Wand fehlt, man sieht ins Haus (%s)", "spalt": "Schmaler Spalt (%s)",
					"dach": "Dach von unten offen (%s)"}[art] % mat, p)


## Wo tritt der Blick ins Haus ein? Der erste Punkt auf dem Strahl, der im Haus liegt, sonst der Treffer selbst.
func _oeffnung(von: Vector3, richt: Vector3, treffer: Vector3) -> Vector3:
	var d := von.distance_to(treffer)
	var s := 0.5
	while s < d:
		if _im_haus(von + richt * s - Vector3.UP):
			return von + richt * (s - 0.25)
		s += 0.5
	return treffer


## Läuft an jeder sichtbaren Wand in Reichweite gegen die Wand. Kommt der Körper hindurch, fehlt die Kollision.
func _luecken() -> void:
	var gesehen := {}
	for f: Vector2i in erreicht:
		for p: Vector3 in erreicht[f]:
			for r in 16:
				var w := TAU * r / 16.0 + 0.05
				var auge := p + Vector3.UP * 1.4
				var t := _strahl(auge, auge + Vector3(sin(w), 0, cos(w)) * ZELLE * 1.3, E_VORN | E_FUELL)
				# Fenster und Türen (Füllteile) haben nie Kollision, es zählt die Wand daneben
				if not t or t.collider.collision_layer != E_VORN or absf(t.normal.y) > 0.3 or gesehen.has(Vector3i((t.position * 2.0).round())):
					continue
				gesehen[Vector3i((t.position * 2.0).round())] = true
				var n := Vector3(t.normal.x, 0, t.normal.z).normalized()
				if n.dot(auge - t.position) < 0.0:
					n = -n
				var vor: Vector3 = t.position + n * 0.7
				var boden := _strahl(vor, vor + Vector3.DOWN * 3.0, E_KOL)
				if not boden:
					continue
				vor.y = boden.position.y
				# Nur richtige Wände: in Kniehöhe und Brusthöhe zu sehen
				var tief := 0.0
				for h: float in [0.6, 1.4]:
					var v := _strahl(vor + Vector3.UP * h, vor + Vector3.UP * h - n * 1.1, E_VORN | E_FUELL)
					tief = maxf(tief, vor.distance_to(v.position - Vector3.UP * h) if v else 99.0)
				if tief > 1.2 or not _passt(vor):
					continue
				var weit := tief + 1.0
				# Auch knapp links und rechts daneben, sonst zählt jede Hausecke, an der man nur vorbeirutscht
				var hinein := INF
				for q: float in [0.0, -0.2, 0.2]:
					var start := vor + n.cross(Vector3.UP) * q
					hinein = minf(hinein, _kommt(start, -n * weit) * weit - tief if _passt(start) else -1.0)
				if hinein > DURCH:
					_melden("luecke", t.position, "Wand ohne Kollision, man läuft %.1f m hinein (%s)" % [hinein, _was(t)], p, -n)


## Sitzt ein Fenster oder eine Tür in einer Wand oder einem Erker? Dann steht links und rechts daneben etwas.
func _in_wand(tf: Transform3D, b: AABB) -> bool:
	for quer: Vector3 in [Vector3.RIGHT, Vector3.BACK]:
		var tief := (tf.basis * (Vector3.BACK if quer == Vector3.RIGHT else Vector3.RIGHT)).normalized()
		var neben := 0
		for s: float in [-1.0, 1.0]:
			var p := tf * (b.get_center() + quer * s * (b.size.dot(quer) * 0.5)) + (tf.basis * quer).normalized() * s * 0.15
			if _strahl(p - tief, p + tief, E_BEIDE | E_FUELL):
				neben += 1
		if neben == 2:
			return true
	return false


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
				if not hit and typ not in FUELLER:  # Markise über einem offenen Schaufenster
					hit = _strahl(mitte - richt * 0.3, mitte + richt * (halb + 0.6), E_FUELL)
					if not _was(hit).ends_with(":offen"):
						hit = {}
				if hit:
					var d: float = (hit.position - mitte).dot(richt) - halb
					if d < beste:
						beste = d
						normale = -richt
		var haengt := typ.begins_with("z_")  # Zunftzeichen hängen am Arm, nicht an der Wand
		if beste > 0.35 and not haengt and not (typ in FUELLER and _in_wand(tf, b)):
			_melden("schwebt", mitte, "%s ohne Wand dahinter (%.2f m)" % [typ, beste])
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


## Flache Schilder auf den Wänden: Wie viel davon ist vom besten Standpunkt aus zu sehen?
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
		var beste := 0.0
		var von := Vector3.INF
		for q: Vector3 in _standpunkte(mitte, 14.0):
			var auge := q + Vector3.UP * AUGE
			var schraeg := absf((auge - mitte).normalized().dot(n))
			if schraeg < 0.25:
				continue
			if von == Vector3.INF:
				von = q
			var frei := 0
			for i in range(0, f.size(), 3):
				var p := (f[i] + f[i + 1] + f[i + 2]) / 3.0
				if not _strahl(auge, p + (auge - p).normalized() * 0.03, E_BEIDE):
					frei += 1
			if float(frei) / (f.size() / 3) > beste:
				beste = float(frei) / (f.size() / 3)
				von = q
			if beste > 0.95:
				break
		if beste < 0.75 and von != Vector3.INF:
			_melden("schild", mitte, "Schild zu %d%% von einer Wand verdeckt" % roundi(100.0 * (1.0 - beste)), von)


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


## Erreichte Standpunkte rund um p, die mit etwa 6 m Abstand zuerst
func _standpunkte(p: Vector3, weit: float) -> Array:
	var aus: Array = []
	var m := Vector2i((Vector2(p.x, p.z) / ZELLE).round())
	var k := ceili(weit / ZELLE)
	for dx in range(-k, k + 1):
		for dz in range(-k, k + 1):
			for q: Vector3 in erreicht.get(m + Vector2i(dx, dz), []):
				var d := Vector2(q.x - p.x, q.z - p.z).length()
				if d > 1.0 and d < weit:
					aus.append([absf(d - 6.0), q])
	aus.sort_custom(func(x: Array, y: Array) -> bool: return x[0] < y[0])
	return aus.map(func(x: Array) -> Vector3: return x[1])


## Standpunkt, von dem man p am besten sieht
func _kamera(p: Vector3) -> Vector3:
	for q: Vector3 in _standpunkte(p, 14.0):
		var auge := q + Vector3.UP * AUGE
		if not _strahl(auge, p + (auge - p).normalized() * 0.25, E_BEIDE):
			return q
	return Vector3.INF


## Fasst Treffer, die nahe beieinander liegen, zu einer Stelle zusammen.
func _ausgeben(ziel: String) -> void:
	var stellen := {}
	for b: Dictionary in befunde:
		var p: Vector3 = b.p
		var key := "%s|%d|%d" % [b.art, floori(p.x / 3.0), floori(p.z / 3.0)]
		if not stellen.has(key):
			stellen[key] = {"art": b.art, "p": p, "text": b.text, "n": 0, "von": b.von, "lauf": b.lauf}
		stellen[key].n += 1
	# Ein Loch zählt nicht zusätzlich als Spalt
	for key: String in stellen.keys():
		if key.begins_with("spalt|") and (stellen.has("loch" + key.substr(5)) or stellen.has("dach" + key.substr(5))):
			stellen.erase(key)
	var liste: Array = stellen.values()
	var versteckt := 0
	var aus: Array = []
	for s: Dictionary in liste:
		var p: Vector3 = s.p
		var v: Vector3 = s.von
		if v == p:
			v = _kamera(p)
			if v == Vector3.INF:
				if s.art == "schwebt":
					versteckt += 1  # sieht niemand
					continue
				v = p
		aus.append({"art": s.art, "innen": Geometry2D.is_point_in_polygon(Vector2(p.x, p.z), altstadt),
			"x": snappedf(p.x, 0.1), "y": snappedf(p.y, 0.1), "z": snappedf(p.z, 0.1),
			"treffer": s.n, "text": s.text, "ort": _ort(p),
			"foto": "%.1f,%.1f,%.1f,%.1f,%.1f,%.1f" % [v.x, v.z, p.x, p.z, p.y, v.y]})
		if s.lauf != Vector3.ZERO:
			if s.text.begins_with("Man "):
				var weg: Array = [p - Vector3.UP * 1.4, v]
				while weg.size() < 7 and herkunft.has(weg[-1]):
					weg.append(herkunft[weg[-1]])
				weg.reverse()
				aus[-1].weg = weg.map(func(q: Vector3) -> Array: return [snappedf(q.x, 0.01), snappedf(q.y, 0.01), snappedf(q.z, 0.01)])
			aus[-1].lauf = [snappedf(s.lauf.x, 0.01), snappedf(s.lauf.z, 0.01)]  # Richtung, in die man durch die Wand läuft
	aus.sort_custom(func(x: Dictionary, y: Dictionary) -> bool:
		if x.innen != y.innen:
			return x.innen
		if x.art != y.art:
			return ARTEN.find(x.art) < ARTEN.find(y.art)
		return x.treffer > y.treffer)
	var zahl := {"innen": {}, "aussen": {}}
	for s: Dictionary in aus:
		var z: Dictionary = zahl.innen if s.innen else zahl.aussen
		z[s.art] = z.get(s.art, 0) + 1
	print("FASSADEN Innenstadt: ", zahl.innen)
	print("FASSADEN außerhalb: ", zahl.aussen)
	if versteckt:
		print("Dazu %d schwebende Teile, die man von nirgends sieht" % versteckt)
	for art: String in ARTEN:
		var gruppe := aus.filter(func(x: Dictionary) -> bool: return x.art == art)
		if gruppe.is_empty():
			continue
		print(art, ":")
		for s: Dictionary in gruppe.slice(0, 12):
			print("  %4d× bei %7.1f, %5.1f, %7.1f  %s  %s" % [s.treffer, s.x, s.y, s.z, s.text, s.ort])
	if ziel != "":
		var datei := FileAccess.open(ziel, FileAccess.WRITE)
		datei.store_string(JSON.stringify({"zahl": zahl, "stellen": aus}, "\t"))
		print("Liste: ", ziel)
