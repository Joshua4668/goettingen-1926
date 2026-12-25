class_name Koerper
extends Node3D
## Die sichtbare Spielfigur: Körperteile, Gesicht, Schritte und Haltung der Waffe.
## Benutzt vom eigenen Spieler (spieler.gd) und von Mitspielern im Netz (mitspieler.gd), damit sich alle gleich bewegen.

## Tempo in m/s zwischen Gehen und Rennen
const LANGSAM := 2.0
const RENNEN := 7.5
## Länge der Beine von der Hüfte bis zur Sohle, daraus ergibt sich, wie schnell sie schwingen müssen
const BEIN := 0.88
## Wie eckig die Beine schwingen: je größer, desto gleichmäßiger zieht der stehende Fuß nach hinten
const ZUG := 0.8
## So sind Hemd und Ärmel in student.glb gefärbt
const HEMD := Color("decaa4")

var teile := {}
var gesicht: Gesicht
## Wie weit die Figur nach einem Sprung noch in den Knien steckt, 1 bis 0
var landung := 0.0
## Getroffen und am Boden
var liegt := false
## Wie lange ein Kunststück dauert, in Sekunden. Danach richten sich Spieler und Mitspieler.
const DAUER := {"fenster": 0.9, "abrollen": 0.8, "aussteigen": 1.5}
var _kunst := false
var _modell: Node3D
var _kippen: Tween
var _flecken: Array[Decal] = []
var _huefte := 0.0
var _schritt := 0.0
var _neigung := 0.0
var _dreh := PI
## Netz mit der ursprünglichen Hemdfarbe je Körperteil
var _hemden := {}


func _init() -> void:
	_modell = (load("res://figuren/student.glb") as PackedScene).instantiate()
	add_child(_modell)
	rotation.y = PI
	for n in ["Rumpf", "Kopf", "Arm_L", "Arm_R", "Ellbogen_L", "Ellbogen_R", "Bein_L", "Bein_R", "Knie_L", "Knie_R"]:
		teile[n] = _modell.find_child(n, true, false)
	_huefte = teile["Rumpf"].position.y
	for m: MeshInstance3D in _modell.find_children("*_stoff", "MeshInstance3D", true, false):
		_hemden[m] = m.mesh
	gesicht = Gesicht.new()
	teile["Kopf"].add_child(gesicht)


## Hemd in der Farbe des Spielers. Ohne Angabe wieder wie im Modell.
func hemd(farbe := HEMD) -> void:
	for m: MeshInstance3D in _hemden:
		m.mesh = _hemden[m] if farbe == HEMD else _gefaerbt(_hemden[m], farbe)


func _gefaerbt(netz: ArrayMesh, farbe: Color) -> ArrayMesh:
	var neu := ArrayMesh.new()
	for i in netz.get_surface_count():
		var a := netz.surface_get_arrays(i)
		var farben: PackedColorArray = a[Mesh.ARRAY_COLOR]
		for k in farben.size():
			if absf(farben[k].r - HEMD.r) + absf(farben[k].g - HEMD.g) + absf(farben[k].b - HEMD.b) < 0.03:
				farben[k] = farbe.srgb_to_linear()
		a[Mesh.ARRAY_COLOR] = farben
		neu.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		neu.surface_set_material(i, netz.surface_get_material(i))
	return neu


## Fällt getroffen nach hinten um. Ein Skelett gibt es nicht, deshalb kippt die ganze Figur.
func umfallen() -> void:
	if not liegt:
		liegt = true
		_kippe(-1.5, 0.12, 0.75, Tween.TRANS_BOUNCE)


## Steht wieder, sauber und sofort
func aufstehen() -> void:
	for d in _flecken:
		if is_instance_valid(d):
			d.queue_free()
	_flecken.clear()
	if liegt:
		liegt = false
		_kippe(0.0, 0.0, 0.01, Tween.TRANS_LINEAR)


func _kippe(winkel: float, hoehe: float, dauer: float, art: Tween.TransitionType) -> void:
	if _kippen:
		_kippen.kill()
	_kippen = create_tween().set_parallel().set_trans(art).set_ease(Tween.EASE_OUT)
	_kippen.tween_property(_modell, "rotation:x", winkel, dauer)
	_kippen.tween_property(_modell, "position:y", hoehe, dauer)


## Durchs Fenster quetschen, fallen, abrollen oder aus der Kutsche steigen, jedes Bild nach bewegen() aufrufen. anteil geht von 0 bis 1, name_ "" hört auf.
func kunststueck(name_: String, anteil := 0.0) -> void:
	if liegt or (name_ == "" and not _kunst):
		return
	_kunst = true
	if name_ == "" or name_ == "fallen":
		# Aus der Hocke wieder strecken
		_modell.position = _modell.position.lerp(Vector3.ZERO, 0.16)
		_modell.rotation = Vector3(0.0, lerpf(_modell.rotation.y, 0.0, 0.16), 0.0)
		if name_ == "" and _modell.position.length() < 0.004:
			_modell.transform = Transform3D.IDENTITY
			_kunst = false
	if name_ == "fallen":
		for s: String in ["L", "R"]:
			var z := sin(anteil * TAU + (0.0 if s == "L" else 2.0)) * 0.25
			teile["Bein_" + s].rotation.x = -0.55 + z
			teile["Knie_" + s].rotation.x = 0.95 - z
			teile["Arm_" + s].rotation.x = -0.9 - z
		return
	if name_ == "":
		return
	# Zusammengekauert: w sagt, wie sehr
	var w := smoothstep(0.0, 0.25, anteil)
	if name_ == "abrollen":
		w *= 1.0 - smoothstep(0.78, 1.0, anteil)
	elif name_ == "aussteigen":
		w = 1.0 - smoothstep(0.35, 0.7, anteil)
	for s: String in ["L", "R"]:
		teile["Bein_" + s].rotation.x = lerpf(teile["Bein_" + s].rotation.x, -2.1, w)
		teile["Knie_" + s].rotation.x = lerpf(teile["Knie_" + s].rotation.x, 2.3, w)
	teile["Rumpf"].rotation.x = lerpf(teile["Rumpf"].rotation.x, 0.65, w)
	if name_ != "abrollen":
		# Die Beine sind angezogen, der Körper sitzt also tiefer
		_modell.position = Vector3(0.0, -0.48 * w, 0.0)
		_modell.rotation = Vector3(0.0, 0.55 * w if name_ == "fenster" else 0.0, 0.0)
	else:
		var dreh := TAU * smoothstep(0.04, 0.88, anteil)
		var mitte := Vector3(0.0, 1.0, 0.12)
		_modell.rotation = Vector3(dreh, 0.0, 0.0)
		_modell.position = (Vector3(0.0, 0.50, 0.0) - Basis(Vector3.RIGHT, dreh) * mitte) * w


## Farbfleck auf der Kleidung, bleibt bis zum Aufstehen oder höchstens acht Sekunden
func bekleckern(ort: Vector3, normale: Vector3, farbe: Color) -> void:
	var d := Decal.new()
	d.texture_albedo = load(Kleckse.BILDER + "klecks_%d.png" % (Kleckse.WAND + randi() % Kleckse.BODEN))
	d.modulate = farbe
	d.cull_mask = Kleckse.EBENE_FIGUREN
	d.size = Vector3(0.42, 0.5, 0.42)
	d.upper_fade = 0.05
	d.lower_fade = 0.05
	teile["Rumpf"].add_child(d)
	d.global_transform = Transform3D(Kleckse.ausrichten(normale), ort)
	_flecken.append(d)
	if _flecken.size() > 6:
		var alt: Variant = _flecken.pop_front()
		if is_instance_valid(alt):
			alt.queue_free()
	d.create_tween().tween_callback(d.queue_free).set_delay(8.0)


## Halb durchsichtig, solange man nach dem Neustart geschützt ist
func durchsichtig(an: bool) -> void:
	for m: GeometryInstance3D in find_children("*", "GeometryInstance3D", true, false):
		m.transparency = 0.55 if an else 0.0


func landen(tempo: float) -> void:
	landung = clampf(tempo / 9.0, 0.0, 1.0)


func _drehen(teil: String, winkel: float, k: float) -> void:
	var n: Node3D = teile[teil]
	if n:
		n.rotation.x = lerpf(n.rotation.x, winkel, k)


## Ein Bild weiter: v ist das Tempo über den Boden in m/s
func bewegen(v: float, am_boden: bool, rueckwaerts: bool, delta: float) -> void:
	# In Kurven legt sich die Figur hinein, je schneller desto mehr
	var kurve := angle_difference(_dreh, rotation.y) / delta * v
	_dreh = rotation.y
	_neigung = lerpf(_neigung, clampf(-kurve * 0.008, -0.22, 0.22), 1.0 - exp(-8.0 * delta))
	var k := 1.0 - exp(-16.0 * delta)
	gesicht.steht = v < 0.1
	landung = move_toward(landung, 0.0, delta * 3.5)
	var rumpf: Node3D = teile["Rumpf"]
	# 0 = gehen, 1 = rennen
	var renn := clampf((v - LANGSAM) / (RENNEN - LANGSAM), 0.0, 1.0)
	var weite := lerpf(0.42, 1.0, renn) * clampf(v / LANGSAM, 0.0, 1.0)
	# Die Beine schwingen genau so schnell, dass der stehende Fuß am Boden bleibt
	var takt := v * asin(ZUG) / (ZUG * BEIN * maxf(weite, 0.12))
	_schritt = fposmod(_schritt + delta * takt * (-1.0 if rueckwaerts else 1.0), TAU)
	if not am_boden:
		_drehen("Bein_L", -0.9, k)
		_drehen("Bein_R", 0.35, k)
		_drehen("Knie_L", 1.2, k)
		_drehen("Knie_R", 0.7, k)
		_drehen("Arm_L", 0.5, k)
		_drehen("Arm_R", -0.7, k)
		rumpf.position.y = lerpf(rumpf.position.y, _huefte, k)
		return
	var s := asin(ZUG * sin(_schritt)) / asin(ZUG)
	var c := cos(_schritt) * (-1.0 if rueckwaerts else 1.0)
	var vor := (0.04 + renn * 0.20) * minf(v, 1.0) * (-0.5 if rueckwaerts else 1.0)
	var hocke := landung * 0.7
	# Negativer Winkel schwingt nach vorn. Die Beine hängen am Rumpf und gleichen dessen Vorlage aus
	_drehen("Bein_L", -s * weite - vor - hocke, 1.0)
	_drehen("Bein_R", s * weite - vor - hocke, 1.0)
	_drehen("Knie_L", maxf(0.0, c) * weite * lerpf(1.3, 1.7, renn) + hocke * 2.0, 1.0)
	_drehen("Knie_R", maxf(0.0, -c) * weite * lerpf(1.3, 1.7, renn) + hocke * 2.0, 1.0)
	_drehen("Arm_L", s * weite * 0.85, k)
	_drehen("Arm_R", -s * weite * 0.85, k)
	_drehen("Ellbogen_L", -lerpf(0.15, 1.5, renn) + s * weite * 0.25, k)
	_drehen("Ellbogen_R", -lerpf(0.15, 1.5, renn) - s * weite * 0.25, k)
	_drehen("Rumpf", vor, k)
	rumpf.rotation.y = lerpf(rumpf.rotation.y, s * weite * 0.10, k)
	rumpf.rotation.z = _neigung
	# Beim Gehen sinkt die Hüfte bei weitem Schritt, beim Rennen hebt der Körper dabei ab
	var hoch := lerpf(-0.07, 0.06, renn) * s * s * minf(v, 1.0) - BEIN * (1.0 - cos(hocke))
	rumpf.position.y = lerpf(rumpf.position.y, _huefte + hoch, k)


## Die Figur hat kein Skelett: Waffe hinstellen, dann Ober- und Unterarme so drehen, dass die Hände daran liegen.
## blick ist die Drehung des Kopfes, heben 0 = vor dem Bauch und 1 = im Anschlag, weg_hand der Weg der linken Hand beim Nachladen.
func waffe_halten(waffe: Node3D, blick: Vector3, heben: float, zielen := 0.0, stoss := 0.0, weg_hand := Vector3.ZERO) -> void:
	var rumpf: Node3D = teile["Rumpf"]
	var b := Basis(Vector3.UP, blick.y) * Basis(Vector3.RIGHT, clampf(blick.x, -1.1, 1.0))
	var schulter := rumpf.global_transform * Vector3(0.0, 0.50, 0.0)
	var hoch := lerpf(-0.17, -0.10, zielen)
	var anschlag := Transform3D(b, schulter + b * Vector3(0.10, hoch, -0.21 + stoss * 0.04))
	# In Ruhe liegt die Waffe schräg vor dem Bauch
	var f: Basis = _modell.global_basis * Basis(Vector3.UP, PI)
	var ruhe := Transform3D(f * Basis.from_euler(Vector3(-0.45, 0.75, 0.0)), schulter + f * Vector3(0.13, -0.31, -0.19))
	waffe.global_transform = ruhe.interpolate_with(anschlag, smoothstep(0.0, 1.0, heben))
	_arm("R", waffe.global_transform * Waffe.GRIFF)
	_arm("L", waffe.global_transform * (Waffe.GRIFF_VORN + Vector3(0.0, 0.0, 0.02) + weg_hand))


func _arm(seite: String, hand: Vector3) -> void:
	var oben: Node3D = teile["Arm_" + seite]
	var unten: Node3D = teile["Ellbogen_" + seite]
	if oben == null or unten == null:
		return
	var a := unten.position.length()
	var u := 0.27
	var weg := hand - oben.global_position
	var l := clampf(weg.length(), 0.08, a + u - 0.002)
	var r := weg.normalized()
	var aussen: Vector3 = global_basis.x * (0.5 if seite == "L" else -0.5)
	var pol := Vector3.DOWN + aussen
	pol = (pol - r * pol.dot(r)).normalized()
	var winkel := acos(clampf((a * a + l * l - u * u) / (2.0 * a * l), -1.0, 1.0))
	var ellbogen := oben.global_position + (r * cos(winkel) + pol * sin(winkel)) * a
	oben.global_basis = _knochen(ellbogen - oben.global_position, pol)
	unten.global_basis = _knochen(oben.global_position + r * l - ellbogen, pol)


## Ein Arm hängt nach -y, der Ellbogen zeigt nach hinten (-z)
func _knochen(richtung: Vector3, pol: Vector3) -> Basis:
	var y := -richtung.normalized()
	var x := y.cross(-pol).normalized()
	return Basis(x, y, x.cross(y))
