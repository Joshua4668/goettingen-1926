extends Node3D
## Große begehbare Gebäude: Aula, Auditorium, Kirchen, Rathaus und andere.
## Gebaut in Blender (karte/werkstatt/gross), das Licht ist schon ausgerechnet. Deshalb gibt es hier keine Lampen und keine Schatten.
## Gezeichnet wird nur, wo die Kamera steht, und was man von dort sieht. Hat der Raum keine echten Fenster und sind alle Türen zu, wird die Stadt nicht gezeichnet.
## Echte Fenster stehen in fenster.json (karte/werkstatt/geo_in/grossfenster.py). Klare Scheiben und Bruch macht scheiben.gd wie bei den kleinen Häusern.

const PFAD := "res://karte/innen/gross/"
const LADEN := 45.0
const WEG := 65.0
const TUERWEITE := 2.6
const OFFEN := deg_to_rad(96.0)
## Von außen sieht man durch eine offene Tür so weit hinein
const EINBLICK := 30.0
## Bogenansatz der gemalten Türen im Bauteil: darunter tauscht das Spiel gegen echte Flügel, das Bogenfeld darüber bleibt
const BOGEN := {"bogentuer": 2.42, "reittor": 3.9, "torblatt_spitz": 0.5, "torblatt_rund": 0.56}

var stadt: Node3D
## Orte aller offenen Haustüren, gehört karte.gd
var offene: Array[Vector3] = []
var umland: Node3D
var markt: Node3D
var scheiben: Scheiben
var haeuser := {}
var da := {}
var wartend := {}
var takt := 0.0
var _stoffe := {}
var _rahmennetze := {}


func _ready() -> void:
	var orte: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(PFAD + "orte.json"))
	var fenster := {}
	if FileAccess.file_exists(PFAD + "fenster.json"):
		fenster = JSON.parse_string(FileAccess.get_file_as_string(PFAD + "fenster.json"))
	for n: String in orte:
		if not ResourceLoader.exists(PFAD + n + ".glb"):
			continue
		var h: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(PFAD + n + ".json"))
		var o: Dictionary = orte[n]
		var rechts := Vector3(o.e1[0], 0.0, o.e1[1]).normalized()
		h.lage = Transform3D(Basis(rechts, Vector3.UP, rechts.cross(Vector3.UP)), Vector3(o.o[0], o.o[1], o.o[2]))
		h.umkehr = h.lage.affine_inverse()
		h.ort = o
		h.mitte = Vector2.ZERO
		h.weite = 0.0
		var alle := PackedVector2Array()
		for u in h.umrisse:
			var ring := PackedVector2Array()
			for p in u.ring:
				ring.append(Vector2(p[0], p[1]))
			u.ring = ring
			alle.append_array(ring)
		for p in alle:
			h.mitte += p / alle.size()
		for p in alle:
			h.weite = maxf(h.weite, h.mitte.distance_to(p))
		haeuser[n] = h
		_fensterliste(h, fenster.get(n, []))
		_riegeln(h)


## Ordnet die echten Fenster so, wie scheiben.gd und innen.gd sie von den kleinen Häusern kennen
func _fensterliste(h: Dictionary, liste: Array) -> void:
	h.fenster = liste
	h.scheiben = {}
	h.kacheln = []
	h.hell = {}   # Raumgruppen mit echten Fenstern
	var m := _welt(h, h.mitte.x, h.mitte.y, 0.0)
	h.weltmitte = Vector2(m.x, m.z)
	for f: Dictionary in liste:
		h.scheiben.get_or_add(f.kachel, {}).get_or_add(f.art, []).append(int(f.i))
		h.hell[f.gruppe] = true
	h.kacheln = h.scheiben.keys()


## Unsichtbare Sperre in jeder Haustür. Sie gilt, bis das Haus geladen ist: vorher ist dahinter noch kein Boden.
func _riegeln(h: Dictionary) -> void:
	var koerper := StaticBody3D.new()
	koerper.name = "riegel"
	koerper.transform = h.lage
	add_child(koerper)
	h.riegel = []
	for t in h.tueren:
		var form := BoxShape3D.new()
		form.size = Vector3(t.w, t.h, 0.12)
		var riegel := CollisionShape3D.new()
		riegel.shape = form
		riegel.position = Vector3(t.a, t.z + t.h * 0.5, -t.b)
		koerper.add_child(riegel)
		h.riegel.append(riegel)


## Weltpunkt in Hausmaßen: x = a (rechts), y = b (hinein), z = Höhe
func _innen(h: Dictionary, p: Vector3) -> Vector3:
	var q: Vector3 = h.umkehr * p
	return Vector3(q.x, -q.z, q.y)


func _welt(h: Dictionary, a: float, b: float, z: float) -> Vector3:
	return h.lage * Vector3(a, z, -b)


func _abstand(h: Dictionary, p: Vector3) -> float:
	var q := _innen(h, p)
	return maxf(0.0, Vector2(q.x, q.y).distance_to(h.mitte) - h.weite)


func _dateien(n: String) -> Array:
	var l := [PFAD + n + ".glb"]
	for g in haeuser[n].gruppen:
		for zeit in ["tag", "tag_ton", "nacht", "nacht_ton"]:
			l.append(PFAD + "%s_%s_%s.webp" % [n, g.name, zeit])
	return l


## Lädt die Gebäude rund um diesen Punkt sofort.
func sofort(p: Vector3) -> void:
	takt = 1.0   # erst nach dem Sprung der Figur wieder nach Entfernung aufräumen
	for n in haeuser:
		if not da.has(n) and _abstand(haeuser[n], p) < LADEN:
			wartend.erase(n)
			_einbauen(n)


func _process(delta: float) -> void:
	_tueren_drehen(delta)
	_blick()
	for n in wartend.keys():
		if wartend[n].all(func(f: String) -> bool: return ResourceLoader.load_threaded_get_status(f) != ResourceLoader.THREAD_LOAD_IN_PROGRESS):
			wartend.erase(n)
			_einbauen(n)
			break
	takt -= delta
	if takt > 0.0 or stadt.spieler == null:
		return
	takt = 0.3
	for n in haeuser:
		var d := _abstand(haeuser[n], stadt.spieler.global_position)
		if da.has(n):
			if d > WEG:
				_ausbauen(n)
			else:
				if da[n].versteckt.is_empty():
					_tuer_draussen(n)
				_fenster_ein(n)
		elif d < LADEN and not wartend.has(n):
			wartend[n] = _dateien(n)
			for f in wartend[n]:
				ResourceLoader.load_threaded_request(f)


func stoff(n: String, haus: String) -> Material:
	var d: Dictionary = _stoffdaten(haus).get(n, {})
	var m := ShaderMaterial.new()
	var art: String = d.get("art", "")
	m.shader = load("res://karte/shader/%s.gdshader" % {"": "innenlicht", "fenster": "innenleucht", "lampe": "innenleucht", "strahl": "lichtstrahl"}[art])
	if d.has("bild"):
		m.set_shader_parameter("farbe", load("res://" + d.bild))
	m.set_shader_parameter("gross", load("res://karte/material/gras.png"))
	for k in ["meter", "kraft", "glanz", "metall", "unruhe", "hell", "staerke"]:
		if d.has(k):
			m.set_shader_parameter(k, d[k])
	if art == "lampe":
		m.set_shader_parameter("ist_lampe", true)
	return m


func _stoffdaten(haus: String) -> Dictionary:
	if not _stoffe.has(haus):
		var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(PFAD + "stoffe.json"))
		if FileAccess.file_exists(PFAD + "stoffe_%s.json" % haus):
			d.merge(JSON.parse_string(FileAccess.get_file_as_string(PFAD + "stoffe_%s.json" % haus)), true)
		_stoffe[haus] = d
	return _stoffe[haus]


func _einbauen(n: String) -> void:
	var h: Dictionary = haeuser[n]
	if da.has(n):
		return
	var w: Node3D = (load(PFAD + n + ".glb") as PackedScene).instantiate()
	w.transform = h.lage
	add_child(w)
	var haus := {"wurzel": w, "gruppen": {}, "tueren": [], "versteckt": [], "rahmen": [], "tuerstoffe": [], "von_innen": false, "fenster": {}}
	da[n] = haus
	for g in h.gruppen:
		haus.gruppen[g.name] = []
		var licht := {"tag": "tag", "tag_ton": "tag_ton", "lampen": "nacht", "lampen_ton": "nacht_ton"}
		for k: String in licht:
			licht[k] = load(PFAD + "%s_%s_%s.webp" % [n, g.name, licht[k]])
		var stoffe := {}
		for mi: MeshInstance3D in w.find_children("*", "MeshInstance3D", true, false):
			var name_: String = String(mi.name)
			if name_ != g.name and name_ != g.name + "__leucht":
				continue
			mi.visible = false
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			haus.gruppen[g.name].append(mi)
			for i in mi.mesh.get_surface_count():
				var s: String = mi.mesh.surface_get_material(i).resource_name
				if not stoffe.has(s):
					stoffe[s] = stoff(s, n)
					for k: String in licht:
						stoffe[s].set_shader_parameter(k, licht[k])
				mi.set_surface_override_material(i, stoffe[s])
	for form: CollisionShape3D in w.find_children("*", "CollisionShape3D", true, false):
		(form.shape as ConcavePolygonShape3D).backface_collision = true
	for i in h.tueren.size():
		_tuer(h, haus, w, i)
		h.riegel[i].disabled = true
	_tuer_draussen(n)
	_fremde_tuer(n, false)
	_innenscheiben_weg(h, w)
	_fenster_ein(n)


## Klare Scheiben einsetzen, sobald die Kacheln der Fassade stehen
func _fenster_ein(n: String) -> void:
	var h: Dictionary = haeuser[n]
	if h.fenster.is_empty() or scheiben == null or not da[n].fenster.is_empty() or not scheiben.innen._kacheln_da(h):
		return
	var aussen := Node3D.new()   # nicht unter dem Haus, das ist gedreht, die Scheiben stehen in Weltmaßen
	add_child(aussen)
	da[n].fenster = {"wurzel": aussen, "scheiben": {}, "kaputt": {}, "versteckt": []}
	scheiben.innen._scheiben(h, da[n].fenster)
	scheiben.haus_da(n, da[n].fenster)


func _fenster_aus(n: String) -> void:
	var f: Dictionary = da[n].fenster
	if f.is_empty():
		return
	for v: Array in f.versteckt:
		if is_instance_valid(v[0]):
			(v[0] as MultiMesh).set_instance_transform(v[1], v[2])
	f.wurzel.queue_free()


## Die hellen, undurchsichtigen Scheiben des Innenraums fallen dort weg, wo jetzt ein echtes Fenster ist
func _innenscheiben_weg(h: Dictionary, w: Node3D) -> void:
	for g: String in h.hell:
		var mi: MeshInstance3D = w.find_child(g + "__leucht", true, false)
		if mi == null:
			continue
		var netz := ArrayMesh.new()
		var stoffe: Array[Material] = []
		for s in mi.mesh.get_surface_count():
			var felder := mi.mesh.surface_get_arrays(s)
			if mi.mesh.surface_get_material(s).resource_name == "scheibe":
				var p: PackedVector3Array = felder[Mesh.ARRAY_VERTEX]
				var ix: PackedInt32Array = felder[Mesh.ARRAY_INDEX]
				var bleibt := PackedInt32Array()
				for i in range(0, ix.size(), 3):
					var m := (p[ix[i]] + p[ix[i + 1]] + p[ix[i + 2]]) / 3.0
					if not h.fenster.any(func(f: Dictionary) -> bool: return _davor(f, m)):
						bleibt.append_array([ix[i], ix[i + 1], ix[i + 2]])
				if bleibt.is_empty():
					continue
				felder[Mesh.ARRAY_INDEX] = bleibt
			netz.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, felder)
			netz.surface_set_material(netz.get_surface_count() - 1, mi.mesh.surface_get_material(s))
			stoffe.append(mi.get_surface_override_material(s))
		mi.mesh = netz
		for s in stoffe.size():
			mi.set_surface_override_material(s, stoffe[s])


## Gehört dieser Punkt (Maße des Modells) zur Innenscheibe dieses Fensters?
func _davor(f: Dictionary, p: Vector3) -> bool:
	var q := Vector3(p.x, -p.z, p.y) - Vector3(f.innen[0], f.innen[1], f.innen[2])
	return Vector2(q.x, q.y).length() < f.b * 0.5 + 0.03 and q.z > -0.03 and q.z < f.h + 0.03


## Raumgruppen, in die man von draußen durch ein Fenster sieht
func _durchs_fenster(n: String, auge: Vector3) -> Dictionary:
	var hier := {}
	if da[n].fenster.is_empty() or _abstand(haeuser[n], auge) > Scheiben.FERN:
		return hier
	for f: Dictionary in scheiben.fenster(n):
		var hin: Vector3 = auge - f.mitte
		var vorn := hin.dot(f.aus)
		var klar: float = Scheiben.FERN if scheiben.kaputt.has(f.nr) else scheiben.innen.KLAR + 0.8
		if vorn > scheiben.innen.FLACH * hin.length() and hin.length() < klar:
			hier[_gruppe(n, f)] = true
	return hier


## Raumgruppe hinter einer Scheibe. Reihenfolge wie in scheiben.gd: nach Art, dann nach Kachel
func _gruppe(n: String, f: Dictionary) -> String:
	var h: Dictionary = haeuser[n]
	if not h.has("gruppe_von"):
		h.gruppe_von = {}
		for e: Dictionary in h.fenster:
			h.gruppe_von["%s %s %d" % [e.art, e.kachel, int(e.i)]] = e.gruppe
	return h.gruppe_von["%s %s %d" % [f.art, f.kachel, f.i]]


func _tuer(h: Dictionary, haus: Dictionary, w: Node3D, i: int) -> void:
	var t: Dictionary = h.tueren[i]
	var fluegel := []
	for k in int(t.n):
		var blatt: MeshInstance3D = w.find_child("tuer_%d_%d" % [i, k], true, false)
		for f in blatt.mesh.get_surface_count():
			var name_ := blatt.mesh.surface_get_material(f).resource_name
			var m := StandardMaterial3D.new()
			m.vertex_color_use_as_albedo = true
			m.roughness = 0.6 if name_ != "gold" else 0.35
			m.metallic = 0.0 if name_ != "gold" else 0.5
			var bild: String = _stoffdaten("").get(name_, {}).get("bild", "")
			if bild != "":
				m.albedo_texture = load("res://" + bild)
			var innen := stoff(name_, "")
			innen.set_shader_parameter("tag", _fest(Color(1.0, 1.0, 1.0, 0.27)))
			innen.set_shader_parameter("tag_ton", _fest(Color(1.0, 0.93, 0.79)))
			innen.set_shader_parameter("lampen", _fest(Color(1.0, 1.0, 1.0, 0.24)))
			innen.set_shader_parameter("lampen_ton", _fest(Color(1.0, 0.69, 0.42)))
			haus.tuerstoffe.append([blatt, f, m, innen])
			blatt.set_surface_override_material(f, m)
		fluegel.append(blatt)
	var koerper := StaticBody3D.new()
	haus.wurzel.add_child(koerper)
	var form := BoxShape3D.new()
	form.size = Vector3(t.w, t.h, 0.12)
	var sperre := CollisionShape3D.new()
	sperre.shape = form
	sperre.position = Vector3(t.a, t.z + t.h * 0.5, -t.b)
	koerper.add_child(sperre)
	var ort := _welt(h, t.a, t.b, t.z)
	sperre.disabled = Karte.ist_dabei(offene, ort)
	haus.tueren.append({
		"ort": ort, "aus": -(h.lage.basis * Vector3(0, 0, -1)), "fluegel": fluegel, "sperre": sperre, "offen": sperre.disabled, "winkel": 0.0
	})


## Einfarbiges Lichtbild für die Türflügel, sie bewegen sich und haben kein eigenes
func _fest(c: Color) -> Texture2D:
	var b := Image.create(1, 1, false, Image.FORMAT_RGBA8)
	b.fill(c)
	return ImageTexture.create_from_image(b)


## Die gemalten Türen in der Fassade verschwinden, solange die echten da sind
func _tuer_draussen(n: String) -> void:
	for t in haeuser[n].ort.tueren:
		for v in t.get("module", []):
			var kachel: Dictionary = stadt.bauteile.get(v[0], {})
			if not kachel.has(v[1]):
				continue
			var puffer: PackedFloat32Array = kachel[v[1]].puffer
			for i in puffer.size() / 16:
				var o := Vector3(puffer[i * 16 + 3], puffer[i * 16 + 7], puffer[i * 16 + 11])
				if o.distance_to(Vector3(v[2][0], v[2][1], v[2][2])) < 0.3:
					var p := puffer.slice(i * 16, i * 16 + 16)
					var lage := Transform3D(Vector3(p[0], p[4], p[8]), Vector3(p[1], p[5], p[9]), Vector3(p[2], p[6], p[10]), o)
					kachel[v[1]].mm.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), o))
					da[n].versteckt.append([kachel[v[1]].mm, i, lage])
					_rahmen(n, v[1], kachel[v[1]].mm, p)


## Rahmen und Bogenfeld der gemalten Tür bleiben stehen, nur die Flügel darunter gehen weg
func _rahmen(n: String, typ: String, vorlage: MultiMesh, puffer: PackedFloat32Array) -> void:
	if not _rahmennetze.has(typ):
		var netz := ArrayMesh.new()
		var ganz: ArrayMesh = stadt.teile[typ]
		for i in ganz.get_surface_count():
			var felder := ganz.surface_get_arrays(i)
			if ganz.surface_get_material(i) != Materialien.hol("stein"):
				if not BOGEN.has(typ):
					continue
				var punkte: PackedVector3Array = felder[Mesh.ARRAY_VERTEX]
				for k in punkte.size():
					punkte[k].y = maxf(punkte[k].y, BOGEN[typ])
				felder[Mesh.ARRAY_VERTEX] = punkte
			netz.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, felder)
			netz.surface_set_material(netz.get_surface_count() - 1, ganz.surface_get_material(i))
		_rahmennetze[typ] = netz
	if _rahmennetze[typ].get_surface_count() == 0:
		return
	var mm := MultiMesh.new()
	mm.transform_format = vorlage.transform_format
	mm.use_colors = vorlage.use_colors
	mm.use_custom_data = vorlage.use_custom_data
	mm.mesh = _rahmennetze[typ]
	mm.instance_count = 1
	mm.buffer = puffer
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	stadt.add_child(mi)
	da[n].rahmen.append(mi)


## Türblatt des Rathauses, es gehört zum Markt und nicht zu den Kacheln
func _fremde_tuer(n: String, sichtbar: bool) -> void:
	if n == "rathaus" and markt:
		for mi in markt.find_children("rathaustuer_*", "MeshInstance3D", true, false):
			mi.visible = sichtbar


func _ausbauen(n: String) -> void:
	for mi in da[n].rahmen:
		mi.queue_free()
	_fremde_tuer(n, true)
	for v in da[n].versteckt:
		if is_instance_valid(v[0]):
			(v[0] as MultiMesh).set_instance_transform(v[1], v[2])
	_fenster_aus(n)
	da[n].wurzel.queue_free()
	da.erase(n)
	for riegel: CollisionShape3D in haeuser[n].riegel:
		riegel.disabled = false


func _blick() -> void:
	var kamera := get_viewport().get_camera_3d()
	if kamera == null:
		return
	var auge := kamera.global_position
	var draussen := true
	for n in da:
		var h: Dictionary = haeuser[n]
		var q := _innen(h, auge)
		var offen := false
		for t in da[n].tueren:
			offen = offen or t.offen or t.winkel > 0.01
		var hier := {}
		var drin := _im_haus(h, auge)
		if drin != da[n].von_innen:
			da[n].von_innen = drin
			for v in da[n].tuerstoffe:
				v[0].set_surface_override_material(v[1], v[3] if drin else v[2])
		if drin:
			for g in h.gruppen:
				for z in g.zonen:
					if q.x >= z[0] and q.y >= z[1] and q.z >= z[2] and q.x <= z[3] and q.y <= z[4] and q.z <= z[5]:
						hier[g.name] = true
						for s in g.sieht:
							hier[s] = true
			if hier.is_empty():   # zwischen den Zonen lieber alles zeichnen als nichts
				for g in h.gruppen:
					hier[g.name] = true
			elif not offen and not hier.keys().any(func(g: String) -> bool: return h.hell.has(g)):
				draussen = false
		else:
			if offen and _abstand(h, auge) < EINBLICK:
				hier[h.gruppen[0].name] = true
				for s in h.gruppen[0].sieht:
					hier[s] = true
			var blicke := _durchs_fenster(n, auge)
			for g in h.gruppen:
				if blicke.has(g.name):
					hier[g.name] = true
					for s in g.sieht:
						hier[s] = true
		for g in da[n].gruppen:
			for mi in da[n].gruppen[g]:
				mi.visible = hier.has(g)
	if stadt.visible != draussen:
		stadt.visible = draussen
		if umland:
			umland.visible = draussen
		if markt:
			markt.visible = draussen


func _tueren_drehen(delta: float) -> void:
	for n in da:
		for t in da[n].tueren:
			var ziel := OFFEN if t.offen else 0.0
			if is_equal_approx(t.winkel, ziel):
				continue
			t.winkel = move_toward(t.winkel, ziel, delta * maxf(0.4, 3.0 * sin(PI * clampf(t.winkel / OFFEN, 0.06, 0.94))))
			for k in t.fluegel.size():
				t.fluegel[k].rotation.y = t.winkel * (1.0 if k == 0 else -1.0)


func tuer_bei(p: Vector3) -> Dictionary:
	var beste := {}
	var weite := TUERWEITE
	for n in da:
		for t in da[n].tueren:
			var d: float = p.distance_to(t.ort)
			if d < weite:
				weite = d
				beste = t
	return beste


## Stellt eine Tür, falls ihr Haus gerade geladen ist
func tuer_stellen(ort: Vector3, offen: bool) -> void:
	for n in da:
		for t in da[n].tueren:
			if Karte.ist_dabei([ort], t.ort):
				t.offen = offen
				t.sperre.disabled = offen


func _im_haus(h: Dictionary, p: Vector3) -> bool:
	var q := _innen(h, p)
	for u in h.umrisse:
		if q.z > u.z0 - 0.5 and q.z < u.z1 and Geometry2D.is_point_in_polygon(Vector2(q.x, q.y), u.ring):
			return not Daecher.darunter(get_world_3d().direct_space_state, p)
	return false


func drinnen(p: Vector3) -> bool:
	for n in da:
		if _im_haus(haeuser[n], p):
			return true
	return false
