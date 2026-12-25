class_name Kleckse
extends Node3D
## Flache Farbkleckse mit kleiner Delle, wo eine Kugel getroffen hat. Es sind nur Aufkleber (Decal), das Haus bleibt unverändert.

## Mit den Lampen zusammen darf Godot höchstens 512 Aufkleber im Bild haben
const HOECHSTENS := 300
## Trifft man fast dieselbe Stelle noch einmal, ersetzt der neue Klecks den alten, sonst stapeln sie sich
const DICHT := 0.07
## Auf dieser Render-Ebene liegen Figuren und Waffen. Dort haftet keine Farbe, sonst liefe sie über jeden, der vor dem Klecks steht.
const EBENE_FIGUREN := 1 << 9
const BILDER := "res://spiel/bilder/"
const WAND := 3
const BODEN := 2

var _liste: Array[Dictionary] = []
var _bild := {}


func _ready() -> void:
	for n in WAND + BODEN:
		for art in ["", "_n"]:
			_bild["klecks_%d%s" % [n, art]] = load(BILDER + "klecks_%d%s.png" % [n, art])
	_bild.orm = load(BILDER + "klecks_orm.png")


## Nimmt eine Figur oder Waffe von den Aufklebern aus
static func schuetzen(knoten: Node) -> void:
	for m: GeometryInstance3D in knoten.find_children("*", "GeometryInstance3D", true, false):
		m.layers = EBENE_FIGUREN


## Setzt einen Klecks. Die Startzahl bestimmt Form, Größe und Drehung, damit er überall gleich aussieht.
func klecks(ort: Vector3, normale: Vector3, farbe: Color, start: int) -> void:
	var zufall := RandomNumberGenerator.new()
	zufall.seed = start
	var an_wand := absf(normale.y) < 0.6
	var eintrag := _freier(ort)
	eintrag.ort = ort
	# Das Bild liegt in der Ebene x, z des Aufklebers, z ist im Bild unten: An der Wand laufen die Nasen nach unten
	var dreh := zufall.randf_range(-0.12, 0.12) if an_wand else zufall.randf() * TAU
	var lage := Transform3D(ausrichten(normale).rotated(normale, dreh), ort)
	var form := zufall.randi() % WAND if an_wand else WAND + zufall.randi() % BODEN
	var groesse := zufall.randf_range(0.50, 0.72)
	var fleck: Decal = eintrag.fleck
	fleck.global_transform = lage
	fleck.size = Vector3(groesse, 0.4, groesse)
	fleck.modulate = farbe
	fleck.texture_albedo = _bild["klecks_%d" % form]
	fleck.texture_normal = _bild["klecks_%d_n" % form]


## Wie viele Kleckse es gerade gibt
func anzahl() -> int:
	return _liste.size()


## Entfernt alle Kleckse rund um einen Ort, zum Beispiel auf einer Kutsche, die wegfährt
func abwischen(ort: Vector3, umkreis: float) -> void:
	for i in range(_liste.size() - 1, -1, -1):
		if (_liste[i].ort as Vector3).distance_to(ort) < umkreis:
			_liste[i].fleck.queue_free()
			_liste.remove_at(i)


func leeren() -> void:
	for e in _liste:
		e.fleck.queue_free()
	_liste.clear()


func _freier(ort: Vector3) -> Dictionary:
	# Die Liste ist nach Alter sortiert, der älteste Klecks steht vorn
	var eintrag := {}
	for i in _liste.size():
		if (_liste[i].ort as Vector3).distance_squared_to(ort) < DICHT * DICHT:
			eintrag = _liste.pop_at(i)
			break
	if eintrag.is_empty() and _liste.size() >= HOECHSTENS:
		eintrag = _liste.pop_front()
	if eintrag.is_empty():
		eintrag = {"fleck": _aufkleber()}
	_liste.append(eintrag)
	return eintrag


func _aufkleber() -> Decal:
	var d := Decal.new()
	d.texture_orm = _bild.orm
	d.cull_mask = 1  # Haus und Boden
	d.normal_fade = 0.75
	d.upper_fade = 0.02
	d.lower_fade = 0.02
	d.distance_fade_enabled = true
	d.distance_fade_begin = 70.0
	d.distance_fade_length = 20.0
	add_child(d)
	return d


## y zeigt aus der Fläche heraus, z an Wänden nach unten
static func ausrichten(normale: Vector3) -> Basis:
	var y := normale.normalized()
	var z := Vector3.DOWN - y * Vector3.DOWN.dot(y)
	if z.length_squared() < 0.01:
		z = Vector3.BACK - y * Vector3.BACK.dot(y)
	z = z.normalized()
	return Basis(y.cross(z), y, z)
