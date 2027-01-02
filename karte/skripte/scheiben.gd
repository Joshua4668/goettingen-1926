class_name Scheiben
extends Node3D
## Fensterscheiben der begehbaren Häuser und der großen Gebäude: finden, zerbrechen, wieder heil machen und hinaussteigen.
## Jede Scheibe hat eine feste Nummer, die auf allen Rechnern gleich ist. In den Öffnungen liegt unsichtbare Kollision,
## deshalb gehen Strahlen für Kugeln durch strahl(), das an einer Scheibe einfach dahinter weitermacht.

## So weit sieht man durch eine zerbrochene Scheibe ins Zimmer, heile sind ab 18 m gemalt
const FERN := 120.0
## Tiefe der Öffnung vor und hinter der Scheibe in Metern, so dick sind die dicksten Mauern
const VORN := 0.52
const HINTEN := 0.72
## So viel dicker sind die Mauern der großen Gebäude
const DICKER := 0.62
## Kleiner darf eine Öffnung nicht sein, sonst passt niemand hindurch: Breite, Höhe
const DURCH := Vector2(0.66, 0.85)
## So hoch über dem Fußboden darf die Unterkante höchstens liegen
const BANK := 1.25
## In den hohen Sälen der großen Gebäude darf man klettern
const BANK_GROSS := 1.6
## Sekunden, bis die Splitter weg sind
const SPLITTER := 6.0
## Fenster, aus denen man trotz fester Dächer in einem geschlossenen Nachbarhaus landen würde, zum Beispiel dicht unter dessen Traufe.
## Hinausschauen und hinausschießen geht, hinausspringen nicht. Mitte der Scheiben je Haus, erzeugt von werkzeuge/kein_sprung.sh
const KEIN_SPRUNG := "res://karte/innen/kein_sprung.json"
const RAHMEN := {"scheibe": ["fensterrahmen", "steinrahmen", "kreuzrahmen"], "schauscheibe": ["auslagerahmen"], "rundscheibe": ["rundrahmen"]}
## Innenseite des Rahmens in Anteilen des Fensters, wie OEFF in karte/werkstatt/geo_in/innen.py
const GLAS := {"scheibe": Rect2(-0.455, 0.04, 0.91, 0.92), "schauscheibe": Rect2(-0.47, 0.035, 0.94, 0.93), "rundscheibe": Rect2(-0.47, 0.02, 0.94, 0.965)}
## Bogenansatz der Rundbogenfenster in Anteilen der Höhe, wie in karte/werkstatt/geo_in/grossfenster.py
const BOGEN := 0.776

## Die Scheiben der laufenden Stadt, für alle Strahlen im Spiel
static var hier: Scheiben

var stadt: Node3D
var innen: Node3D
## Große Gebäude, siehe grossbau.gd. Ihre Nummern kommen nach denen der kleinen Häuser.
var gross: Node3D
## Nummern aller zerbrochenen Scheiben
var kaputt := {}

var _namen: Array = []
var _liste := {}
var _kein_sprung := {}
var _glas := ShaderMaterial.new()


func _enter_tree() -> void:
	hier = self


func _exit_tree() -> void:
	if hier == self:
		hier = null


func _ready() -> void:
	_namen = innen.haeuser.keys()
	if FileAccess.file_exists(KEIN_SPRUNG):
		_kein_sprung = JSON.parse_string(FileAccess.get_file_as_string(KEIN_SPRUNG))
	if gross:
		_namen.append_array(gross.haeuser.keys().filter(func(n: String) -> bool: return not gross.haeuser[n].scheiben.is_empty()))
	_glas.shader = load("res://karte/shader/splitter.gdshader")
	for arten: Array in RAHMEN.values():
		for typ: String in arten:
			stadt.teile[typ + "_leer"] = _ohne_sprossen(stadt.teile[typ], typ == "rundrahmen")


## Daten eines Hauses, egal ob klein oder groß
func _haus(n: String) -> Dictionary:
	return innen.haeuser[n] if innen.haeuser.has(n) else gross.haeuser[n]


## Das eingerichtete Haus mit seinen Scheiben, leer solange es nicht geladen ist
func _da(n: String) -> Dictionary:
	if innen.haeuser.has(n):
		return innen.da.get(n, {})
	return gross.da[n].fenster if gross.da.has(n) else {}


## Namen aller Häuser, deren Scheiben gerade eingebaut sind
func _alle_da() -> Array:
	return _namen.filter(func(n: String) -> bool: return not _da(n).is_empty())


## Mitte im Grundriss der Welt. Große Gebäude rechnen sonst in Hausmaßen.
func _mitte(h: Dictionary) -> Vector2:
	return h.get("weltmitte", h.mitte)


## Gibt es diese Nummer? Auch für Häuser, die gerade nicht geladen sind
func gibt_es(nr: int) -> bool:
	@warning_ignore("integer_division")
	var haus := nr / 1000
	if nr < 0 or haus >= _namen.size():
		return false
	var zahl := 0
	for arten: Dictionary in _haus(_namen[haus]).scheiben.values():
		for liste: Array in arten.values():
			zahl += liste.size()
	return nr % 1000 < zahl


## Alle Scheiben eines Hauses, leer solange seine Kacheln nicht geladen sind. Reihenfolge wie in innen.gd _scheiben()
func fenster(n: String) -> Array:
	if _liste.has(n):
		return _liste[n]
	var h: Dictionary = _haus(n)
	if not innen._kacheln_da(h):
		return []
	var liste := []
	for art: String in GLAS:
		var stelle := 0
		for kachel: String in h.scheiben:
			for i in h.scheiben[kachel].get(art, []):
				var lage: Transform3D = innen._lage(stadt.bauteile[kachel][art].puffer, int(i))
				var glas: Rect2 = GLAS[art]
				var unten := lage * Vector3(0.0, glas.position.y, 0.0)
				var oben := lage * Vector3(0.0, glas.end.y, 0.0)
				liste.append({
					"nr": _namen.find(n) * 1000 + liste.size(), "haus": n, "art": art, "kachel": kachel, "stelle": stelle, "i": int(i),
					"lage": lage, "zurueck": lage.affine_inverse(), "aus": lage.basis.z.normalized(), "quer": lage.basis.x.normalized(),
					"mitte": (unten + oben) * 0.5, "breite": lage.basis.x.length() * glas.size.x, "hoehe": oben.y - unten.y, "springen": _darf_springen(n, (unten + oben) * 0.5)
				})
				stelle += 1
	_liste[n] = liste
	return liste


func _darf_springen(n: String, mitte: Vector3) -> bool:
	return not _kein_sprung.get(n, []).any(func(q: Array) -> bool: return mitte.distance_to(Vector3(q[0], q[1], q[2])) < 0.2)


func _finden(nr: int) -> Dictionary:
	@warning_ignore("integer_division")
	var liste := fenster(_namen[nr / 1000])
	return liste[nr % 1000] if nr % 1000 < liste.size() else {}


## Nummer der Scheibe, in deren Öffnung dieser Punkt liegt, sonst -1. Die Fläche dort muss wie die Scheibe stehen,
## sonst flögen Kugeln auch durch den Tisch vor dem Fenster.
func bei(p: Vector3, normale: Vector3) -> int:
	var flach := Vector2(p.x, p.z)
	for n: String in _namen:
		var h: Dictionary = _haus(n)
		if flach.distance_squared_to(_mitte(h)) > (h.weite + 0.6) * (h.weite + 0.6):
			continue
		var hinten := HINTEN + (0.0 if innen.haeuser.has(n) else DICKER)
		for f: Dictionary in fenster(n):
			var tief: float = (p - f.mitte).dot(f.aus)
			if tief < VORN and tief > -hinten and absf(normale.dot(f.aus)) > 0.85:
				var q: Vector3 = f.zurueck * p
				if (GLAS[f.art] as Rect2).has_point(Vector2(q.x, q.y)):
					return f.nr
	return -1


## Scheiben geladener Häuser, die eine kurze Strecke kreuzt. Manche Fenster haben innen keine Wand, an der ein Strahl sie bemerkt.
func gekreuzt(von: Vector3, nach: Vector3) -> Array[int]:
	var nummern: Array[int] = []
	var flach := Vector2(von.x, von.z)
	for n: String in _alle_da():
		var h: Dictionary = _haus(n)
		if flach.distance_to(_mitte(h)) > h.weite + von.distance_to(nach):
			continue
		for f: Dictionary in fenster(n):
			var a: float = (von - f.mitte).dot(f.aus)
			var b: float = (nach - f.mitte).dot(f.aus)
			if a * b < 0.0:
				var q: Vector3 = f.zurueck * von.lerp(nach, a / (a - b))
				if (GLAS[f.art] as Rect2).has_point(Vector2(q.x, q.y)):
					nummern.append(f.nr)
	return nummern


## Mitte der Scheibe, INF wenn ihre Kachel nicht geladen ist
func ort(nr: int) -> Vector3:
	var f := _finden(nr)
	return Vector3.INF if f.is_empty() else f.mitte


## Steht das Haus dieser Scheibe mit Zimmern da, oder nur seine Fassade?
func eingerichtet(nr: int) -> bool:
	@warning_ignore("integer_division")
	return not _da(_namen[nr / 1000]).is_empty()


## Wie intersect_ray, aber Fensteröffnungen halten nichts auf. In durch landen die Nummern der Scheiben unterwegs.
## Mit nur_kaputte halten heile Scheiben auf.
static func strahl(raum: PhysicsDirectSpaceState3D, frage: PhysicsRayQueryParameters3D, durch: Array[int] = [], nur_kaputte := false) -> Dictionary:
	var weg := (frage.to - frage.from).normalized()
	for i in 12:
		var t := raum.intersect_ray(frage)
		if t.is_empty() or hier == null or not (t.collider as CollisionObject3D).collision_layer & 1:
			return t
		var nr := hier.bei(t.position, t.normal)
		if nr < 0 or (nur_kaputte and not hier.kaputt.has(nr)):
			return t
		if not durch.has(nr):
			durch.append(nr)
		frage.from = t.position + weg * 0.01
		if (frage.to - frage.from).dot(weg) <= 0.0:
			return {}
	return {}


## Zerbricht eine Scheibe. ort und richtung sind Treffer und Flug der Kugel, ohne sie gibt es keine Splitter.
func brechen(nr: int, ort_ := Vector3.INF, richtung := Vector3.ZERO) -> void:
	if kaputt.has(nr) or not gibt_es(nr):
		return
	kaputt[nr] = true
	var f := _finden(nr)
	if f.is_empty():
		return
	_luecken(f.haus)
	if not _da(f.haus).is_empty():
		_oeffnen(f, _da(f.haus))
	if ort_.is_finite():
		_splittern(f, ort_, richtung)


func heilen(nr: int) -> void:
	if not kaputt.erase(nr):
		return
	var f := _finden(nr)
	if f.is_empty():
		return
	_luecken(f.haus)
	if not _da(f.haus).is_empty():
		_schliessen(f, _da(f.haus))


## Ein Haus wurde eingerichtet, siehe innen.gd
func haus_da(n: String, haus: Dictionary) -> void:
	for f: Dictionary in fenster(n):
		if kaputt.has(f.nr):
			_oeffnen(f, haus)
	_luecken(n)


## Merkt im Haus, durch welche Öffnungen man von weit hineinsieht
func _luecken(n: String) -> void:
	var h: Dictionary = _haus(n)
	if not innen.haeuser.has(n):
		return   # große Gebäude fragen in grossbau.gd selbst nach kaputten Scheiben
	var luecken := {}
	for f: Dictionary in fenster(n):
		if not kaputt.has(f.nr):
			continue
		var beste := Vector3.INF
		for r: Array in h.raeume:
			for o: Array in r[2]:
				var p := Vector3(o[0], o[1], o[2])
				if int(o[5]) != 1 and p.distance_squared_to(f.mitte) < beste.distance_squared_to(f.mitte):
					beste = p
		luecken[beste] = true
	h.luecken = luecken
	innen.takt = 0.0


## Nimmt Scheibe und Sprossen heraus, am Rand bleiben Zacken stehen
func _oeffnen(f: Dictionary, haus: Dictionary) -> void:
	if haus.kaputt.has(f.nr):
		return
	var weg := Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), f.mitte)
	(haus.scheiben[f.art] as MultiMesh).set_instance_transform(f.stelle, weg)
	var rest := Node3D.new()
	haus.wurzel.add_child(rest)
	var versteckt := []
	for typ: String in RAHMEN[f.art]:
		var teil: Dictionary = stadt.bauteile[f.kachel].get(typ, {})
		if teil.is_empty():
			continue
		var puffer: PackedFloat32Array = teil.puffer
		var o: Vector3 = f.lage.origin
		for i in puffer.size() / 16:
			if absf(puffer[i * 16 + 3] - o.x) + absf(puffer[i * 16 + 7] - o.y) + absf(puffer[i * 16 + 11] - o.z) > 0.01:
				continue
			for mm: MultiMesh in ([teil.mm, teil.fern] if teil.has("fern") else [teil.mm]):
				versteckt.append([mm, i, innen._lage(puffer, i)])
				mm.set_instance_transform(i, weg)
			var leer: MultiMeshInstance3D = stadt.multimesh(rest, typ + "_leer", 1, puffer.slice(i * 16, i * 16 + 16), 0.0, 0.0)
			leer.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	haus.versteckt.append_array(versteckt)
	var zacken := MeshInstance3D.new()
	zacken.mesh = _zacken(f)
	zacken.material_override = _glas
	zacken.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	zacken.transform = _gerade(f)
	rest.add_child(zacken)
	haus.kaputt[f.nr] = {"rest": rest, "versteckt": versteckt}


func _schliessen(f: Dictionary, haus: Dictionary) -> void:
	if not haus.kaputt.has(f.nr):
		return
	(haus.scheiben[f.art] as MultiMesh).set_instance_transform(f.stelle, f.lage)
	for v: Array in haus.kaputt[f.nr].versteckt:
		if is_instance_valid(v[0]):
			(v[0] as MultiMesh).set_instance_transform(v[1], v[2])
		haus.versteckt.erase(v)
	haus.kaputt[f.nr].rest.queue_free()
	haus.kaputt.erase(f.nr)


## Lage ohne Verzerrung, Ursprung in der Mitte der Scheibe
func _gerade(f: Dictionary) -> Transform3D:
	return Transform3D(Basis(f.quer, Vector3.UP, (f.quer as Vector3).cross(Vector3.UP)), f.mitte)


## Ein Rahmen ohne die Sprossen in der Mitte: Alles fällt weg, was den äußeren Rand nicht berührt.
## Ein Rundbogen besteht aus vielen kurzen Stücken, dort fallen die Teile weg, die senkrecht in der Mitte stehen oder quer hinüberreichen.
func _ohne_sprossen(netz: ArrayMesh, rund: bool) -> ArrayMesh:
	var neu := ArrayMesh.new()
	for s in netz.get_surface_count():
		var a := netz.surface_get_arrays(s)
		var p: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
		var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX]
		# Punkte am selben Ort gehören zusammen, Dreiecke verbinden sie zu Teilen
		var netze := AStar3D.new()
		var gleich := {}
		var punkt := PackedInt32Array()
		for q in p:
			punkt.append(gleich.get_or_add(Vector3i((q * 2000.0).round()), gleich.size()))
		for k: int in gleich.values():
			netze.add_point(k, Vector3.ZERO)
		for t in range(0, ix.size(), 3):
			for j in 2:
				if punkt[ix[t + j]] != punkt[ix[t + j + 1]]:
					netze.connect_points(punkt[ix[t + j]], punkt[ix[t + j + 1]])
		var teil := {}
		for k: int in gleich.values():
			if teil.has(k):
				continue
			var offen: Array[int] = [k]
			teil[k] = k
			while not offen.is_empty():
				for m in netze.get_point_connections(offen.pop_back()):
					if not teil.has(m):
						teil[m] = k
						offen.append(m)
		var rand := {}
		var kasten := {}
		for i in ix:
			var k: int = teil[punkt[i]]
			kasten[k] = (kasten[k] as AABB).expand(p[i]) if kasten.has(k) else AABB(p[i], Vector3.ZERO)
			if not rund and (absf(p[i].x) > 0.49 or p[i].y < 0.005):
				rand[k] = true
		if rund:
			for k: int in kasten:
				var b: AABB = kasten[k]
				var mitte := b.position.x > -0.1 and b.end.x < 0.1 and b.position.y < 0.5
				var quer := b.position.x < -0.4 and b.end.x > 0.4 and b.position.y > 0.02
				if not mitte and not quer:
					rand[k] = true
		var bleibt := PackedInt32Array()
		for i in ix:
			if rand.has(teil[punkt[i]]):
				bleibt.append(i)
		if bleibt.is_empty():
			continue
		a[Mesh.ARRAY_INDEX] = bleibt
		neu.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		neu.surface_set_material(neu.get_surface_count() - 1, netz.surface_get_material(s))
	return neu


## Rand der Scheibe in Metern um ihre Mitte, gegen den Uhrzeigersinn
func _rand(f: Dictionary) -> PackedVector2Array:
	var h := Vector2(f.breite, f.hoehe) * 0.5
	var rand := PackedVector2Array([-h, Vector2(h.x, -h.y)])
	if f.art != "rundscheibe":
		rand.append_array([h, Vector2(-h.x, h.y)])
		return rand
	var glas: Rect2 = GLAS[f.art]
	var ansatz: float = -h.y + f.hoehe * (BOGEN - glas.position.y) / glas.size.y
	for i in 11:
		rand.append(Vector2(cos(PI * i / 10.0) * h.x, ansatz + sin(PI * i / 10.0) * (h.y - ansatz)))
	return rand


## Spitze Glasreste rundum im Rahmen, bei jeder Scheibe anders, aber auf allen Rechnern gleich
func _zacken(f: Dictionary) -> ArrayMesh:
	var zufall := RandomNumberGenerator.new()
	zufall.seed = f.nr
	var st := _netz()
	var ecken := _rand(f)
	for k in ecken.size():
		var a := ecken[k]
		var b := ecken[(k + 1) % ecken.size()]
		var d := (b - a).normalized()
		var hinein := Vector2(-d.y, d.x)
		var x := 0.0
		while x < a.distance_to(b) - 0.03:
			var breit := minf(zufall.randf_range(0.06, 0.20), a.distance_to(b) - x)
			if zufall.randf() < 0.62:
				var spitze := a + d * (x + breit * zufall.randf_range(0.15, 0.85)) + hinein * zufall.randf_range(0.025, 0.11)
				_stueck(st, [a + d * x, a + d * (x + breit), spitze], Vector3.ZERO, 0.0, 0.0)
			x += breit
	return st.commit()


func _netz() -> SurfaceTool:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_custom_format(0, SurfaceTool.CUSTOM_RGBA_FLOAT)
	st.set_custom_format(1, SurfaceTool.CUSTOM_RGBA_FLOAT)
	return st


## Ein Glasstück aus seinen Ecken. Die Flugbahn steckt in den Zusatzdaten und wird im Shader gerechnet.
func _stueck(st: SurfaceTool, ecken: Array, tempo: Vector3, dreh: float, wann: float) -> void:
	var mitte := Vector2.ZERO
	for e: Vector2 in ecken:
		mitte += e / ecken.size()
	for i in range(1, ecken.size() - 1):
		for e: Vector2 in [ecken[0], ecken[i], ecken[i + 1]]:
			st.set_normal(Vector3.BACK)
			st.set_custom(0, Color(mitte.x, mitte.y, dreh, wann))
			st.set_custom(1, Color(tempo.x, tempo.y, tempo.z, 1.0 if tempo != Vector3.ZERO else 0.0))
			st.add_vertex(Vector3(e.x, e.y, 0.0))


## Die Scheibe springt vom Treffer aus in Strahlen und Ringe und fällt in Flugrichtung der Kugel
func _splittern(f: Dictionary, ort_: Vector3, richtung: Vector3) -> void:
	var lage := _gerade(f)
	var h := Vector2(f.breite, f.hoehe) * 0.5
	var q := lage.affine_inverse() * ort_
	var c := Vector2(clampf(q.x, -h.x * 0.9, h.x * 0.9), clampf(q.y, -h.y * 0.9, h.y * 0.9))
	var hin := 1.0 if richtung.dot(lage.basis.z) >= 0.0 else -1.0
	var rand := _rand(f)
	var strahlen := 13
	var winkel: Array[float] = []
	for i in strahlen:
		winkel.append(TAU * (i + randf_range(-0.35, 0.35)) / strahlen)
	winkel.append(winkel[0] + TAU)
	var ringe: Array[float] = [0.0, 0.06, 0.16, 0.32, 0.58, 1.0, 4.0]
	var st := _netz()
	for i in strahlen:
		for r in ringe.size() - 1:
			var a := Vector2.from_angle(winkel[i])
			var b := Vector2.from_angle(winkel[i + 1])
			var schief := randf_range(0.85, 1.15)
			var viereck := PackedVector2Array([c + a * ringe[r], c + a * ringe[r + 1] * schief, c + b * ringe[r + 1], c + b * ringe[r]])
			if r == 0:
				viereck.remove_at(3)
			for teil in Geometry2D.intersect_polygons(viereck, rand):
				var m := Vector2.ZERO
				for e in teil:
					m += e / teil.size()
				var weit := m.distance_to(c)
				var schwung := 3.2 / (1.0 + weit * 3.0)
				var tempo := Vector3((m.x - c.x) * 0.9 + randf_range(-0.3, 0.3), randf_range(-0.2, 0.9), hin * (schwung * randf_range(0.5, 1.2) + 0.35))
				_stueck(st, Array(teil), tempo, randf_range(-11.0, 11.0), weit * 0.12 * randf())
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	mi.material_override = _glas
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)
	mi.global_transform = lage
	mi.custom_aabb = AABB(Vector3(-5, -16, -7), Vector3(10, 19, 14))
	var von := lage.origin + lage.basis.z * hin * 0.8
	var t := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(von, von + Vector3.DOWN * 20.0, Daecher.FEST))
	mi.set_instance_shader_parameter("unten", (t.position.y if t else von.y - 14.0) - lage.origin.y + 0.012)
	var uhr := func(z: float) -> void: mi.set_instance_shader_parameter("zeit", z)
	uhr.call(0.001)
	var ablauf := mi.create_tween()
	ablauf.tween_method(uhr, 0.001, SPLITTER, SPLITTER)
	ablauf.tween_callback(mi.queue_free)


## Kann man hier aus einem Fenster springen? p sind die Füße, blick die Blickrichtung.
## Gibt nr, bank (Punkt auf der Fensterbank), draussen (Füße dahinter) und aus (Richtung hinaus) zurück, oder nichts.
func ausstieg(p: Vector3, blick: Vector3) -> Dictionary:
	var flach := Vector3(blick.x, 0.0, blick.z).normalized()
	for n: String in _alle_da():
		var h: Dictionary = _haus(n)
		if not (innen if innen.haeuser.has(n) else gross)._im_haus(h, p):
			continue
		var nah := 1.35 + (0.0 if innen.haeuser.has(n) else DICKER)
		var hoechstens := BANK if innen.haeuser.has(n) else BANK_GROSS
		for f: Dictionary in fenster(n):
			var hin: Vector3 = f.mitte - p
			var weit: float = hin.dot(f.aus)
			var seite: float = hin.dot(f.quer)
			var hoch: float = hin.y - f.hoehe * 0.5
			if weit < 0.1 or weit > nah or absf(seite) > f.breite * 0.5 + 0.1 or hoch < -0.3 or hoch > hoechstens:
				continue
			if not f.springen or flach.dot(f.aus) < 0.6 or f.breite < DURCH.x or f.hoehe < DURCH.y:
				continue
			# An breiten Schaufenstern geht es dort hinaus, wo man steht
			var frei: float = f.breite * 0.5 - 0.36
			var bank: Vector3 = f.mitte - f.quer * clampf(seite, -frei, frei) if frei > 0.0 else f.mitte
			bank.y = p.y + hoch
			var ziel := _draussen(bank, f.aus)
			if ziel.is_finite():
				return {"nr": f.nr, "bank": bank, "draussen": ziel, "aus": f.aus}
	return {}


## Platz für die Figur vor dem Fenster, INF wenn dort eine Wand oder ein Dach ist oder kein Boden darunter
func _draussen(bank: Vector3, aus: Vector3) -> Vector3:
	var raum := get_world_3d().direct_space_state
	var form := CapsuleShape3D.new()
	form.radius = 0.33
	form.height = 1.2
	var frage := PhysicsShapeQueryParameters3D.new()
	frage.shape = form
	frage.collision_mask = Daecher.FEST
	for weit: float in [0.65, 0.85]:
		var fuss := bank + aus * weit
		frage.transform.origin = fuss + Vector3.UP * 0.65
		if raum.intersect_shape(frage, 1).is_empty():
			var t := raum.intersect_ray(PhysicsRayQueryParameters3D.create(fuss + Vector3.UP * 0.3, fuss + Vector3.DOWN * 25.0, Daecher.FEST))
			if t:
				return fuss
	return Vector3.INF
