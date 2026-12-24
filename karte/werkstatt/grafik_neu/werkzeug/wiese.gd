extends Node3D
## Echte Halme und Wildblumen rund um die Kamera. Liest wiese.bin (siehe wiesenkarte.py).
## Alle Felder teilen sich wenige fertige Halmhaufen, der Shader stellt sie auf den Boden. Beim Laufen werden nur Felder umgesetzt,
## wenige je Bild. Die Karten der nächsten Kacheln liest ein Nebenlauf, bevor sie gebraucht werden.

const FELD := 8.0
const WEIT_BLUMEN := 46.0
const HALME := 8          # Halme je Haufen
const KARTEN := 2.4       # mögliche Blumenplätze je Quadratmeter
const VORLAUF := 30.0     # so viele Meter früher werden Kacheln geladen
const JE_BILD := 3        # neue Felder je Bild, sie entstehen am äußeren Rand und sind dort noch unsichtbar
const STUFEN := [0.0, 8.0, 12.0, 17.0, 23.0, 28.0]

var ordner := "res://karte/stadt"
var bilder := "res://karte/material"
var folgt: Node3D         # Spielfigur, vor ihr weichen die Halme aus
var mit_rasen := false
var weit := 34.0          # so weit reichen die Halme
var haufen := 14          # Halmhaufen je Quadratmeter ganz nah
var dauer := 0            # längste eigene Rechenzeit je Bild in Mikrosekunden, nur zum Messen
var _anfang := 0
var _punkte := 160
var _meter := 80.0
var _kacheln := {}
var _stoffe := {}
var _felder := {}
var _frei := []
var _haufen := []
var _blumen: Array[MultiMesh] = []
var _zuletzt := Vector3.INF
var _wartend := []        # neue Felder, nächstes zuletzt
var _laeuft := {}         # Kachelname -> [Auftrag, Ergebnis]
var _geladen := {}


func bild(p: String, name_: String) -> Texture2D:
	return load(p + "/" + name_)


func _ready() -> void:
	var datei := FileAccess.open(ordner + "/wiese.bin", FileAccess.READ)
	var laenge := datei.get_32()
	var kopf: Dictionary = JSON.parse_string(datei.get_buffer(laenge).get_string_from_utf8())
	_anfang = 4 + laenge
	_punkte = int(kopf.raster)
	_meter = kopf.meter
	for k in kopf.kacheln:
		_kacheln[Vector2i(roundi(k.x / _meter), roundi(k.z / _meter))] = k
	var zufall := RandomNumberGenerator.new()
	zufall.seed = 1926
	var nah := _halme(zufall, true)
	var fern := _halme(zufall, false)
	for v in 2:
		var alle := _verteilen(zufall, int(FELD * FELD * haufen))
		var stufen := []
		for i in STUFEN.size():
			var anteil := pow(clampf(1.0 - (STUFEN[i] - 4.0) / (weit - 4.0), 0.0, 1.0), 1.4)
			stufen.append(_streuen(nah if i < 2 else fern, alle.slice(0, int(ceil(alle.size() / 16 * anteil)) * 16)))
		_haufen.append(stufen)
	var karte := _karte()
	for v in 3:
		_blumen.append(_streuen(karte, _verteilen(zufall, int(FELD * FELD * KARTEN))))


## Zufällige Plätze in einem Feld, nach Rang geordnet: Wer hinten steht, verschwindet in der Ferne zuerst.
func _verteilen(zufall: RandomNumberGenerator, n: int) -> PackedFloat32Array:
	var b := PackedFloat32Array()
	b.resize(n * 16)
	for i in n:
		var a := zufall.randf() * TAU
		var o := i * 16
		b[o] = cos(a)
		b[o + 2] = sin(a)
		b[o + 3] = (zufall.randf() - 0.5) * FELD
		b[o + 5] = 1.0
		b[o + 8] = -sin(a)
		b[o + 10] = cos(a)
		b[o + 11] = (zufall.randf() - 0.5) * FELD
		b[o + 12] = float(i) / n
		b[o + 13] = zufall.randf()
		b[o + 14] = zufall.randf()
		b[o + 15] = zufall.randf()
	return b


func _streuen(netz: Mesh, puffer: PackedFloat32Array) -> MultiMesh:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = netz
	mm.instance_count = puffer.size() / 16
	mm.buffer = puffer
	return mm


func _halme(zufall: RandomNumberGenerator, fein: bool) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := 0
	for i in HALME:
		var a := i * 2.39996
		var r := 0.20 * sqrt((i + 0.5) / HALME)
		var p := Vector3(cos(a) * r, 0.0, sin(a) * r) + Vector3(zufall.randf_range(-0.05, 0.05), 0.0, zufall.randf_range(-0.05, 0.05))
		var z := Vector2(zufall.randf(), zufall.randf())
		var ecken := [Vector2(-0.6, 0), Vector2(0.6, 0), Vector2(-0.8, 0.45), Vector2(0.8, 0.45), Vector2(0, 1)] if fein else [Vector2(-1, 0), Vector2(1, 0), Vector2(0, 1)]
		for e in ecken:
			st.set_normal(Vector3.UP)
			st.set_uv(e)
			st.set_uv2(z)
			st.add_vertex(p)
		for k in ([0, 1, 2, 1, 3, 2, 2, 3, 4] if fein else [0, 1, 2]):
			st.add_index(n + k)
		n += ecken.size()
	return st.commit()


func _karte() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 2:
		# nicht gekreuzt, sondern versetzt, sonst sieht jede Stelle wie ein Blumenstrauß aus
		var x := Vector3(1, 0, 0) if i == 0 else Vector3(0.42, 0, 0.91)
		var m := Vector3(0.2, 0, -0.65) if i == 0 else Vector3(-0.5, 0, 0.6)
		for e in [Vector2(0, 0), Vector2(1, 0), Vector2(0, 1), Vector2(1, 1)]:
			st.set_normal(x)   # Breitenrichtung der Karte, der Shader dreht sie etwas zur Kamera
			st.set_uv(e)
			st.add_vertex(m + Vector3.UP * e.y)
		for k in [0, 1, 2, 1, 3, 2]:
			st.add_index(i * 4 + k)
	return st.commit()


## Karten einer Kachel lesen, läuft auch im Nebenlauf
func _lesen(k: Dictionary) -> Array:
	var datei := FileAccess.open(ordner + "/wiese.bin", FileAccess.READ)
	datei.seek(_anfang + int(k.o))
	var m := _punkte + 1
	var roh := datei.get_buffer(int(k.l)).decompress(m * m * 5, FileAccess.COMPRESSION_DEFLATE)
	return [Image.create_from_data(m, m, false, Image.FORMAT_RH, roh.slice(0, m * m * 2)), Image.create_from_data(m, m, false, Image.FORMAT_RGB8, roh.slice(m * m * 2))]


func _vorladen(k: Dictionary) -> void:
	var platz := [0, null]
	_laeuft[k.n] = platz
	platz[0] = WorkerThreadPool.add_task(func() -> void: platz[1] = _lesen(k), true, "Wiese")   # vorrangig: Unter den nachrangigen Aufgaben können die Zuschnitte aus innen.gd alle Plätze belegen und auf den Hauptfaden warten, dann steht das Spiel


## Die beiden Stoffe einer Kachel (Halme, Blumen). Leer, solange der Nebenlauf noch liest.
func _stoff(k: Dictionary, sofort: bool) -> Array:
	if _stoffe.has(k.n):
		return _stoffe[k.n]
	var karten: Array
	if _laeuft.has(k.n):
		var platz: Array = _laeuft[k.n]
		if not sofort and not WorkerThreadPool.is_task_completed(platz[0]):
			return []
		WorkerThreadPool.wait_for_task_completion(platz[0])
		karten = platz[1]
		_laeuft.erase(k.n)
	elif sofort:
		karten = _lesen(k)
	else:
		_vorladen(k)
		return []
	var h := ImageTexture.create_from_image(karten[0])
	var r := ImageTexture.create_from_image(karten[1])
	var paar := []
	for b in 2:
		var s := ShaderMaterial.new()
		s.shader = _shader(b == 1)
		s.set_shader_parameter("hoehe", h)
		s.set_shader_parameter("karte", r)
		s.set_shader_parameter("lage", Vector4(k.x, k.z, k.h, _meter))
		s.set_shader_parameter("punkte", float(_punkte))
		s.set_shader_parameter("gras", _bilder("gras"))
		s.set_shader_parameter("mit_rasen", 1.0 if mit_rasen else 0.0)
		if mit_rasen:
			s.set_shader_parameter("rasen", _bilder("rasen"))
		s.set_shader_parameter("weit", WEIT_BLUMEN if b == 1 else weit)
		if b == 1:
			s.set_shader_parameter("bild", _bilder("wiese"))
		paar.append(s)
	_stoffe[k.n] = paar
	return paar


func _bilder(n: String) -> Texture2D:
	if not _geladen.has(n):
		_geladen[n] = bild(bilder, n + ".png")
	return _geladen[n]


func _shader(blumen: bool) -> Shader:
	if not _geladen.has(blumen):
		var s := Shader.new()
		var c := FileAccess.get_file_as_string(ordner + "/werkzeug/wiese.gdshader")
		s.code = c.replace("//#define BLUMEN", "#define BLUMEN") if blumen else c
		_geladen[blumen] = s
	return _geladen[blumen]


func _process(_delta: float) -> void:
	var kamera := get_viewport().get_camera_3d()
	if kamera == null:
		return
	var t := Time.get_ticks_usec()
	var auge := kamera.global_position
	if auge.distance_to(_zuletzt) > 1.0:
		var sprung := auge.distance_to(_zuletzt) > 20.0
		_zuletzt = auge
		_ordnen(auge)
		if sprung:
			while not _wartend.is_empty():
				_setzen(_wartend.pop_back(), true)
	for i in JE_BILD:
		if _wartend.is_empty() or not _setzen(_wartend[-1], false):
			break
		_wartend.pop_back()
	var fuss := folgt.global_position if folgt else Vector3(0, -999, 0)
	for n in _stoffe:
		for s in _stoffe[n]:
			s.set_shader_parameter("auge", auge)
			s.set_shader_parameter("figur", fuss)
	dauer = maxi(dauer, Time.get_ticks_usec() - t)


func _ordnen(auge: Vector3) -> void:
	var bleibt := {}
	var kacheln := {}
	_wartend.clear()
	for k in _kacheln.values():
		var dk := Vector2(auge.x - clampf(auge.x, k.x, k.x + _meter), auge.z - clampf(auge.z, k.z, k.z + _meter)).length()
		if dk < WEIT_BLUMEN + VORLAUF:
			kacheln[k.n] = true
			if not _stoffe.has(k.n) and not _laeuft.has(k.n):
				_vorladen(k)
	var r := int(ceil(WEIT_BLUMEN / FELD)) + 1
	var mitte := Vector2i(floori(auge.x / FELD), floori(auge.z / FELD))
	for dz in range(-r, r + 1):
		for dx in range(-r, r + 1):
			var f := mitte + Vector2i(dx, dz)
			var c := Vector2((f.x + 0.5) * FELD, (f.y + 0.5) * FELD)
			if absf(c.x - auge.x) > WEIT_BLUMEN + FELD * 0.5 or absf(c.y - auge.z) > WEIT_BLUMEN + FELD * 0.5:
				continue
			var kk := Vector2i(floori(c.x / _meter), floori(c.y / _meter))
			if not _kacheln.has(kk):
				continue
			var k: Dictionary = _kacheln[kk]
			var hoehen = k.f[int((c.y - k.z) / FELD) * int(_meter / FELD) + int((c.x - k.x) / FELD)]
			if hoehen is float:
				continue
			var kasten := AABB(Vector3(c.x - FELD * 0.5, hoehen[0], c.y - FELD * 0.5), Vector3(FELD, hoehen[1] - hoehen[0], FELD))
			var d := auge.distance_to(auge.clamp(kasten.position, kasten.end))
			if d > WEIT_BLUMEN:
				continue
			bleibt[f] = true
			if _felder.has(f):
				_stufe(_felder[f], f, d)
			else:
				_wartend.append([d, f, k, kasten])
	_wartend.sort_custom(func(a, b): return a[0] > b[0])
	for f in _felder.keys():
		if not bleibt.has(f):
			for m in _felder[f]:
				m.visible = false
			_frei.append(_felder[f])
			_felder.erase(f)
	for n in _stoffe.keys():
		if not kacheln.has(n):
			_stoffe.erase(n)


## Je weiter weg, desto weniger Halme
func _stufe(paar: Array, f: Vector2i, d: float) -> void:
	paar[0].visible = d < weit
	if d >= weit:
		return
	var s := STUFEN.size() - 1
	while d < STUFEN[s]:
		s -= 1
	var mm: MultiMesh = _haufen[absi(f.x * 7 + f.y * 3) % _haufen.size()][s]
	if paar[0].multimesh != mm:
		paar[0].multimesh = mm


func _setzen(neu: Array, sofort: bool) -> bool:
	var f: Vector2i = neu[1]
	var kasten: AABB = neu[3]
	var stoffe := _stoff(neu[2], sofort)
	if stoffe.is_empty():
		return false
	var paar := []
	if _frei.is_empty():
		for i in 2:
			var m := MultiMeshInstance3D.new()
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			add_child(m)
			paar.append(m)
	else:
		paar = _frei.pop_back()
	var z := absi(f.x * 73856093 ^ f.y * 19349663)
	for i in 2:
		var m: MultiMeshInstance3D = paar[i]
		m.transform = Transform3D(Basis(Vector3.UP, (z >> (4 + i)) % 4 * PI * 0.5), Vector3(kasten.position.x + FELD * 0.5, kasten.position.y, kasten.position.z + FELD * 0.5))
		m.custom_aabb = AABB(Vector3(-FELD * 0.5 - 0.3, -0.3, -FELD * 0.5 - 0.3), Vector3(FELD + 0.6, kasten.size.y + 1.0, FELD + 0.6))
		m.material_override = stoffe[i]
		m.visible = true
	paar[1].multimesh = _blumen[(z >> 8) % _blumen.size()]
	_felder[f] = paar
	_stufe(paar, f, neu[0])
	return true


func _exit_tree() -> void:
	for platz in _laeuft.values():
		WorkerThreadPool.wait_for_task_completion(platz[0])
	_laeuft.clear()
