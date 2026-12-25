class_name Farbkugeln
extends Node3D
## Alle fliegenden Farbkugeln. schuss() lässt eine los, trifft sie etwas, meldet getroffen() Ort und Richtung der Fläche.
## Beide arbeiten nur mit einfachen Werten, damit sie später im Mehrspieler auch übers Netz gehen.

signal getroffen(ort: Vector3, normale: Vector3, farbe: Color, start: int)
## Statt einer Wand wurde ein Mitspieler getroffen
signal figur_getroffen(wer: Mitspieler, ort: Vector3, normale: Vector3, start: int)
## Die Kugel ist durch eine heile Fensterscheibe geflogen, nur bei eigenen Kugeln
signal scheibe_getroffen(nr: int, ort: Vector3, richtung: Vector3)

## Tempo in m/s, bewusst so langsam, dass man die Kugel fliegen sieht
const TEMPO := 80.0
## Die Kugel fällt kaum, damit man über die ganze Straße dorthin trifft, wohin man zielt
const SCHWERE := 1.5
const WEITE := 250.0
const HOECHSTENS := 48
## So weit fliegt eine Kugel noch durch ein Haus, dessen Zimmer gerade nicht geladen sind
const IM_LEEREN := 9.0
## So hohe Kästen sind keine Häuser, sondern die unsichtbare Grenze der Stadt
const GRENZE_HOCH := 60.0

## Nur die eigenen Kugeln suchen nach Mitspielern. Ob fremde treffen, sagt der Rechner ihres Schützen.
var trifft_figuren := false
## Körper, durch die Kugeln hindurchfliegen: der eigene Spieler und die Grenze der Stadt
var ausgenommen: Array[RID] = []
var _kugeln: Array[Dictionary] = []
var _naechste := 0


func _ready() -> void:
	var form := SphereMesh.new()
	form.radius = 0.035
	form.height = 0.07
	form.radial_segments = 10
	form.rings = 5
	for i in HOECHSTENS:
		var stoff := StandardMaterial3D.new()
		stoff.roughness = 0.2
		var bild := MeshInstance3D.new()
		bild.mesh = form
		bild.material_override = stoff
		bild.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		bild.visible = false
		add_child(bild)
		var spur := Trail3D.new()
		spur.width = 0.05
		spur.lifetime = 0.07
		spur.emitting = false
		var breite := Curve.new()
		breite.add_point(Vector2(0.0, 1.0))
		breite.add_point(Vector2(1.0, 0.0))
		spur.width_curve = breite
		bild.add_child(spur)
		_kugeln.append({"bild": bild, "stoff": stoff, "spur": spur, "fliegt": false})


## Ein Schuss. Die Startzahl legt die Streuung fest: Mit denselben Werten fliegt die Kugel auf jedem Rechner gleich.
func schuss(ort: Vector3, richtung: Vector3, farbe: Color, start: int, streuung := 0.0) -> void:
	var k := _kugeln[_naechste]
	_naechste = (_naechste + 1) % HOECHSTENS
	k.fliegt = true
	k.ort = ort
	k.vorher = ort
	k.tempo = streuen(richtung, start, streuung) * TEMPO
	k.farbe = farbe
	k.start = start
	k.weg = 0.0
	k.weite = WEITE
	k.stoff.albedo_color = farbe
	k.bild.global_position = ort
	k.bild.visible = true
	k.spur.color = Color(farbe, 0.6)
	k.spur.clear()
	k.spur.emitting = true


## Lenkt die Richtung zufällig um höchstens so viele Grad ab
static func streuen(richtung: Vector3, start: int, grad: float) -> Vector3:
	var r := richtung.normalized()
	if grad <= 0.0:
		return r
	var zufall := RandomNumberGenerator.new()
	zufall.seed = start
	var quer := r.cross(Vector3.UP if absf(r.y) < 0.9 else Vector3.RIGHT).normalized()
	quer = quer.rotated(r, zufall.randf() * TAU)
	return r.rotated(quer, deg_to_rad(grad) * sqrt(zufall.randf()))


## Wie viele Kugeln gerade in der Luft sind
func anzahl() -> int:
	return _kugeln.reduce(func(n: int, k: Dictionary) -> int: return n + int(k.fliegt), 0)


func _physics_process(delta: float) -> void:
	for k in _kugeln:
		if not k.fliegt:
			continue
		var von: Vector3 = k.ort
		k.tempo += Vector3.DOWN * SCHWERE * delta
		var nach: Vector3 = von + k.tempo * delta
		# Der Strahl vom alten zum neuen Ort findet auch dünne Wände
		var durch: Array[int] = []
		var treffer := strahl(von, nach, trifft_figuren, durch)
		for nr in Scheiben.hier.gekreuzt(von, nach if treffer.is_empty() else treffer.position):
			if not durch.has(nr):
				durch.append(nr)
		for nr in durch:
			var scheibe := Scheiben.hier.ort(nr)
			if trifft_figuren and not Scheiben.hier.kaputt.has(nr):
				scheibe_getroffen.emit(nr, _auf_scheibe(von, nach, scheibe), k.tempo)
			if not Scheiben.hier.eingerichtet(nr):
				k.weite = minf(k.weite, k.weg + von.distance_to(scheibe) + IM_LEEREN)
		k.vorher = von
		k.ort = nach
		k.weg += von.distance_to(nach)
		if not treffer.is_empty():
			_ende(k)
			var wer := (treffer.collider as Node).get_parent() as Mitspieler
			if wer:
				figur_getroffen.emit(wer, treffer.position, treffer.normal, k.start)
				continue
			getroffen.emit(treffer.position, treffer.normal, k.farbe, k.start)
		elif k.weg > k.weite:
			_ende(k)


## Punkt der Flugbahn, der der Mitte der Scheibe am nächsten ist
func _auf_scheibe(von: Vector3, nach: Vector3, mitte: Vector3) -> Vector3:
	return Geometry3D.get_closest_point_to_segment(mitte, von, nach)


## Was liegt zwischen zwei Punkten? Leer, wenn nichts da ist. Der eigene Spieler und die Grenze der Stadt zählen nicht, Mitspieler nur auf Wunsch.
## Fensterscheiben halten nichts auf, ihre Nummern landen in durch.
func strahl(von: Vector3, nach: Vector3, figuren := false, durch: Array[int] = []) -> Dictionary:
	var frage := PhysicsRayQueryParameters3D.create(von, nach)
	frage.exclude = ausgenommen
	if not figuren:
		frage.collision_mask &= ~Mitspieler.EBENE_TREFFER
	var t := Scheiben.strahl(get_world_3d().direct_space_state, frage, durch)
	if t.is_empty() or not _ist_grenze(t):
		return t
	ausgenommen.append(t.rid)
	return strahl(von, nach, figuren, durch)


func _ist_grenze(t: Dictionary) -> bool:
	var koerper := t.collider as StaticBody3D
	if koerper == null:
		return false
	var form := koerper.shape_owner_get_shape(koerper.shape_find_owner(t.shape), 0) as BoxShape3D
	return form != null and form.size.y > GRENZE_HOCH


func _ende(k: Dictionary) -> void:
	k.fliegt = false
	k.bild.visible = false
	k.spur.emitting = false


func _process(_delta: float) -> void:
	var anteil := Engine.get_physics_interpolation_fraction()
	for k in _kugeln:
		if k.fliegt:
			k.bild.global_position = (k.vorher as Vector3).lerp(k.ort, anteil)
