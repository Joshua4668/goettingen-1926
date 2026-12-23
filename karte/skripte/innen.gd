extends Node3D
## Begehbare Häuser: lädt Räume und Möbel, sobald man in die Nähe kommt, dazu Haustüren, klare Scheiben und Lampen.
## Die Daten kommen aus der Werkstatt (karte/werkstatt/geo_in/innen.py) und liegen in karte/innen.

const PFAD := "res://karte/innen/"
const LADEN := 36.0
const WEG := 48.0
## Ebene 2: nur was im Haus steht, damit die Zimmerlampen nicht durch die Wand auf die Straße leuchten
const EBENE := 2
const TUERWEITE := 1.9
const OFFEN := deg_to_rad(88.0)
const MIT_SCHATTEN := [
	"schrank", "buffet", "regal", "ladenregal", "theke", "kachelofen", "herd", "bett", "ehebett", "sofa",
	"sessel", "tisch", "rundtisch", "schreibtisch", "stuhl", "kommode", "truhe", "standuhr", "balken", "brett"
]

var stadt: Node3D
var haeuser := {}
var da := {}
var wartend := {}
## Laufende Zuschnitte: [Nummer, was danach zu tun ist]
var auftraege := []
var takt := 0.0
var abend := 0.0


func _ready() -> void:
	haeuser = JSON.parse_string(FileAccess.get_file_as_string(PFAD + "haeuser.json"))
	for n in haeuser:
		var u := PackedVector2Array()
		for q in haeuser[n].umriss:
			u.append(Vector2(q[0], q[1]))
		haeuser[n].umriss = u


func _exit_tree() -> void:
	for a in auftraege:
		WorkerThreadPool.wait_for_task_completion(a[0])


func _abstand(h: Dictionary, p: Vector3) -> float:
	var hier := Vector2(p.x, p.z)
	if Geometry2D.is_point_in_polygon(hier, h.umriss):
		return 0.0
	var d := INF
	for i in h.umriss.size():
		var auf := Geometry2D.get_closest_point_to_segment(hier, h.umriss[i], h.umriss[(i + 1) % h.umriss.size()])
		d = minf(d, hier.distance_to(auf))
	return d


## Lädt die Häuser rund um diesen Punkt sofort, ihre Kachel muss schon stehen.
func sofort(p: Vector3) -> void:
	for n in haeuser:
		if not da.has(n) and stadt.bauteile.has(haeuser[n].tueren[0].kachel) and _abstand(haeuser[n], p) < LADEN:
			_einbauen(n, load(PFAD + n + ".glb"))


func _process(delta: float) -> void:
	_tueren_drehen(delta)
	if not auftraege.is_empty() and WorkerThreadPool.is_task_completed(auftraege[0][0]):
		var a: Array = auftraege.pop_front()
		WorkerThreadPool.wait_for_task_completion(a[0])
		a[1].call()
	for n in wartend.keys():
		if ResourceLoader.load_threaded_get_status(PFAD + n + ".glb") == ResourceLoader.THREAD_LOAD_LOADED:
			wartend.erase(n)
			_einbauen(n, ResourceLoader.load_threaded_get(PFAD + n + ".glb"))
			break
	takt -= delta
	if takt > 0.0 or stadt.spieler == null:
		return
	takt = 0.3
	for n in haeuser:
		var d := _abstand(haeuser[n], stadt.spieler.global_position)
		if da.has(n):
			if d > WEG or not stadt.bauteile.has(haeuser[n].tueren[0].kachel):
				_ausbauen(n)
		elif d < LADEN and not wartend.has(n) and stadt.bauteile.has(haeuser[n].tueren[0].kachel):
			wartend[n] = true
			ResourceLoader.load_threaded_request(PFAD + n + ".glb")


func _einbauen(n: String, szene: PackedScene) -> void:
	var h: Dictionary = haeuser[n]
	if da.has(n) or not stadt.bauteile.has(h.tueren[0].kachel):
		return
	var w := szene.instantiate()
	Materialien.anwenden(w)
	add_child(w)
	for mi: MeshInstance3D in w.find_children("*", "MeshInstance3D", true, false):
		mi.layers = 1 | EBENE
		# Dachschalung und Decken zeigen nach unten, sollen die Sonne von oben aber trotzdem abhalten
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
	for form: CollisionShape3D in w.find_children("*", "CollisionShape3D", true, false):
		(form.shape as ConcavePolygonShape3D).backface_collision = true
	var haus := {"wurzel": w, "tueren": [], "lichter": [], "versteckt": []}
	da[n] = haus
	var datei := FileAccess.open(PFAD + n + ".bin", FileAccess.READ)
	for eintrag in h.m:
		var anzahl := int(eintrag[1])
		var mi: MultiMeshInstance3D = stadt.multimesh(w, eintrag[0], anzahl, datei.get_buffer(anzahl * 64).to_float32_array(), 0.0, 0.0)
		mi.layers = 1 | EBENE
		if eintrag[0] not in MIT_SCHATTEN:
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_scheiben(h, haus)
	for t in h.tueren:
		_tuer(t, haus)
	for d in h.dach:
		_dachaufbau(d, h.tueren[0].kachel, haus)
	for l in h.lampen:
		var licht := OmniLight3D.new()
		licht.light_cull_mask = EBENE
		licht.position = Vector3(l[0], l[1], l[2])
		licht.omni_range = sqrt(l[4]) * 0.9 + 2.2
		licht.light_specular = 0.2
		w.add_child(licht)
		haus.lichter.append(licht)
	_lampen(haus)


func _ausbauen(n: String) -> void:
	var haus: Dictionary = da[n]
	for v in haus.versteckt:
		if is_instance_valid(v[0]):
			(v[0] as MultiMesh).set_instance_transform(v[1], v[2])
	haus.wurzel.queue_free()
	da.erase(n)


## Lage aus den geladenen Daten, denn ein MultiMesh zurückzulesen bremst und geht ohne Bildschirm gar nicht
func _lage(puffer: PackedFloat32Array, i: int) -> Transform3D:
	var p := puffer.slice(i * 16, i * 16 + 12)
	return Transform3D(
		Vector3(p[0], p[4], p[8]), Vector3(p[1], p[5], p[9]), Vector3(p[2], p[6], p[10]), Vector3(p[3], p[7], p[11])
	)


## Nimmt ein Bauteil aus der Kachel heraus und gibt seine Lage zurück.
func _herausnehmen(kachel: String, typ: String, i: int, haus: Dictionary) -> Transform3D:
	var mm: MultiMesh = stadt.bauteile[kachel][typ].mm
	var lage := _lage(stadt.bauteile[kachel][typ].puffer, i)
	haus.versteckt.append([mm, i, lage])
	mm.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), lage.origin))
	return lage


## Die gemalten Scheiben der Kachel gegen solche tauschen, die von nahem klar werden
func _scheiben(h: Dictionary, haus: Dictionary) -> void:
	var lagen: Array[Transform3D] = []
	for kachel in h.scheiben:
		for i in h.scheiben[kachel]:
			lagen.append(_herausnehmen(kachel, "scheibe", int(i), haus))
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = stadt.teile["scheibe"]
	mm.instance_count = lagen.size()
	for i in lagen.size():
		mm.set_instance_transform(i, lagen[i])
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	mi.material_override = Materialien.hol("scheibe")
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	haus.wurzel.add_child(mi)


func _tuer(t: Dictionary, haus: Dictionary) -> void:
	var angel := Node3D.new()
	haus.wurzel.add_child(angel)
	var lage := _herausnehmen(t.kachel, "tuerblatt", int(t.i), haus)
	angel.transform = lage
	# ein MultiMesh mit einem einzigen Stück, damit die Türfarbe des Hauses erhalten bleibt
	var daten := PackedFloat32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0])
	daten.append_array(stadt.bauteile[t.kachel]["tuerblatt"].puffer.slice(int(t.i) * 16 + 12, int(t.i) * 16 + 16))
	var blatt: MultiMeshInstance3D = stadt.multimesh(angel, "tuerblatt", 1, daten, 0.0, 0.0)
	blatt.layers = 1 | EBENE
	var koerper := StaticBody3D.new()
	haus.wurzel.add_child(koerper)
	koerper.transform = lage.orthonormalized()
	var masse := lage.basis.get_scale()
	var form := BoxShape3D.new()
	form.size = Vector3(1.08 * masse.x, 2.0 * masse.y, 0.08)
	var k := CollisionShape3D.new()
	k.shape = form
	k.position = Vector3(0.54 * masse.x, 1.1 * masse.y, 0.02)
	koerper.add_child(k)
	haus.tueren.append({
		"ort": Vector3(t.ort[0], t.ort[1], t.ort[2]), "blatt": blatt, "sperre": k, "offen": false, "winkel": 0.0
	})


## Gauben, Zwerchhaus und Schornstein stecken von außen tief im Dach. Unter der Dachhaut wird abgeschnitten.
func _dachaufbau(d: Dictionary, kachel: String, haus: Dictionary) -> void:
	if not stadt.bauteile[kachel].has(d.typ):
		return
	var ort := Vector3(d.ort[0], d.ort[1], d.ort[2])
	var puffer: PackedFloat32Array = stadt.bauteile[kachel][d.typ].puffer
	var i := -1
	var weite := 0.5
	for j in puffer.size() / 16:
		var o := Vector3(puffer[j * 16 + 3], puffer[j * 16 + 7], puffer[j * 16 + 11])
		if o.distance_to(ort) < weite:
			weite = o.distance_to(ort)
			i = j
	if i < 0:
		return
	var lage := _lage(puffer, i)
	var n := Vector3(d.n[0], d.n[1], d.n[2])
	# Ebene 12 cm unter der Dachhaut, in den Maßen des Bauteils
	var eben := Plane(lage.basis.transposed() * n, 0.0)
	var laenge := eben.normal.length()
	eben = Plane(eben.normal / laenge, (float(d.s) * -1.0 - 0.12) / laenge)
	var vorn := -INF if d.typ == "schornstein" else 0.22 / lage.basis.z.length()
	# Das Schneiden dauert einige Millisekunden, deshalb nebenher. Bis dahin bleibt das ganze Bauteil stehen.
	var fertig := []
	var auftrag := WorkerThreadPool.add_task(func(): fertig.append(_schneiden(stadt.teile[d.typ], eben, vorn)))
	auftraege.append([auftrag, _dachaufbau_tauschen.bind(fertig, kachel, d.typ, i, haus)])


func _dachaufbau_tauschen(fertig: Array, kachel: String, typ: String, i: int, haus: Dictionary) -> void:
	if not is_instance_valid(haus.wurzel) or haus.wurzel.is_queued_for_deletion() or not stadt.bauteile.has(kachel):
		return
	var puffer: PackedFloat32Array = stadt.bauteile[kachel][typ].puffer
	var farbe := Color(puffer[i * 16 + 12], puffer[i * 16 + 13], puffer[i * 16 + 14])
	var lage := _herausnehmen(kachel, typ, i, haus)
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = fertig[0]
	mm.instance_count = 1
	mm.set_instance_transform(0, lage)
	mm.set_instance_color(0, farbe)
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	haus.wurzel.add_child(mi)


## Behält alles über der Ebene und die vorderen Zentimeter, die vor der Hauswand hängen.
func _schneiden(netz: ArrayMesh, eben: Plane, vorn: float) -> ArrayMesh:
	var neu := ArrayMesh.new()
	for f in netz.get_surface_count():
		var alt := netz.surface_get_arrays(f)
		var p: PackedVector3Array = alt[Mesh.ARRAY_VERTEX]
		var ix: PackedInt32Array = alt[Mesh.ARRAY_INDEX]
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for t in range(0, ix.size(), 3):
			var ecken := []
			var hoehe := []
			var alle_vorn := true
			for j in 3:
				var v := ix[t + j]
				ecken.append([
					p[v], alt[Mesh.ARRAY_NORMAL][v], alt[Mesh.ARRAY_TEX_UV][v] if alt[Mesh.ARRAY_TEX_UV] else Vector2.ZERO,
					alt[Mesh.ARRAY_COLOR][v] if alt[Mesh.ARRAY_COLOR] else Color.WHITE
				])
				hoehe.append(eben.distance_to(p[v]))
				alle_vorn = alle_vorn and -p[v].z < vorn
			var aus := []
			for j in 3:
				var q := (j + 1) % 3
				if alle_vorn or hoehe[j] >= 0.0:
					aus.append(ecken[j])
				if not alle_vorn and (hoehe[j] >= 0.0) != (hoehe[q] >= 0.0):
					var a: float = hoehe[j] / (hoehe[j] - hoehe[q])
					aus.append([
						ecken[j][0].lerp(ecken[q][0], a), ecken[j][1].lerp(ecken[q][1], a),
						ecken[j][2].lerp(ecken[q][2], a), ecken[j][3].lerp(ecken[q][3], a)
					])
			for j in range(1, aus.size() - 1):
				for e in [aus[0], aus[j], aus[j + 1]]:
					st.set_normal(e[1])
					st.set_uv(e[2])
					st.set_color(e[3])
					st.add_vertex(e[0])
		var fertig := st.commit()
		if fertig.get_surface_count() > 0:
			neu.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, fertig.surface_get_arrays(0))
			neu.surface_set_material(neu.get_surface_count() - 1, netz.surface_get_material(f))
	return neu


func _tueren_drehen(delta: float) -> void:
	for n in da:
		for t in da[n].tueren:
			var ziel := OFFEN if t.offen else 0.0
			if is_equal_approx(t.winkel, ziel):
				continue
			t.winkel = move_toward(t.winkel, ziel, delta * maxf(0.4, 4.0 * sin(PI * clampf(t.winkel / OFFEN, 0.06, 0.94))))
			t.blatt.rotation.y = t.winkel


## Nächste Haustür in Reichweite, leer wenn keine da ist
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


func tuer_bewegen(p: Vector3) -> void:
	var t := tuer_bei(p)
	if t.is_empty():
		return
	t.offen = not t.offen
	t.sperre.disabled = t.offen


func drinnen(p: Vector3) -> bool:
	for n in da:
		var h: Dictionary = haeuser[n]
		if p.y > h.unten - 0.4 and p.y < h.oben and Geometry2D.is_point_in_polygon(Vector2(p.x, p.z), h.umriss):
			return true
	return false


func abend_setzen(wert: float) -> void:
	abend = wert
	for n in da:
		_lampen(da[n])


## Tagsüber ein schwaches Licht, das die Helligkeit aus den Fenstern im Raum verteilt, abends die Lampe
func _lampen(haus: Dictionary) -> void:
	for l: OmniLight3D in haus.lichter:
		l.light_color = Color(1.0, 0.95, 0.86).lerp(Color(1.0, 0.72, 0.42), abend)
		l.light_energy = lerpf(0.55, 1.5, abend)
		l.omni_attenuation = lerpf(0.6, 1.1, abend)
