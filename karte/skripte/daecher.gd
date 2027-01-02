class_name Daecher
extends RefCounted
## Feste Dächer: eine glatte, unsichtbare Fläche knapp über den Ziegeln, auf der man laufen kann, dazu Gauben, Zwerchhäuser und Schornsteine.
## Sie liegt auf einer eigenen Ebene. Wer nur den Boden sucht (Passanten, Kutsche, Gans, Startplätze), fragt Ebene 1 und merkt von den Dächern nichts.
## Die Flächen kommen aus der Werkstatt (karte/werkstatt/geo_in/dachfest.py) und liegen für die ganze Stadt in einer Datei.

const PFAD := "res://karte/stadt/daecher.bin"
const EBENE := 1 << 4
## Alles, was trägt: Straßen, Wände und Dächer
const FEST := 1 | EBENE

## Kachelname -> [Stelle in der Datei, Zahl der Ecken, Zahl der Dreiecke]
var liste := {}
## Kachelname -> weitere Kacheln, deren Dächer mit ihr kommen, siehe zuordnen()
var dazu := {}
var _datei: FileAccess


func _init() -> void:
	_datei = FileAccess.open(PFAD, FileAccess.READ)
	if _datei == null or _datei.get_buffer(4).get_string_from_ascii() != "DACH":
		push_error("Dachdatei fehlt oder ist kaputt: " + PFAD)
		return
	var kopf := _datei.get_buffer(_datei.get_32() * 16).to_int32_array()
	var stelle := _datei.get_position()
	for i in range(0, kopf.size(), 4):
		liste["k_%d_%d" % [kopf[i], kopf[i + 1]]] = [stelle, kopf[i + 2], kopf[i + 3]]
		stelle += ceili((kopf[i + 2] * 12 + kopf[i + 3] * 6) / 4.0) * 4


## Liegt auf einer Kachel nur ein Teil eines großen Gebäudes, gibt es sie in der Stadt nicht: Ihre Dächer kommen mit der nächsten.
func zuordnen(kacheln: Array) -> void:
	var da := {}
	for k: Dictionary in kacheln:
		if not k.has("haus"):
			da[k.n] = Vector2(k.x, k.z)
	for n: String in liste:
		if da.has(n) or da.is_empty():
			continue
		var t := n.split("_")
		var m := Vector2(int(t[1]) + 0.5, -int(t[2]) - 0.5) * 80.0
		var beste: String = da.keys()[0]
		for d: String in da:
			if m.distance_squared_to(da[d]) < m.distance_squared_to(da[beste]):
				beste = d
		dazu.get_or_add(beste, []).append(n)


## Ecken aller Dreiecke einer Kachel, je drei gehören zusammen
func flaechen(kachel: String) -> PackedVector3Array:
	var aus := PackedVector3Array()
	if not liste.has(kachel):
		return aus
	_datei.seek(liste[kachel][0])
	var ecken := _datei.get_buffer(liste[kachel][1] * 12).to_vector3_array()
	var nummern := _datei.get_buffer(liste[kachel][2] * 6)
	@warning_ignore("integer_division")
	aus.resize(nummern.size() / 2)
	for i in aus.size():
		aus[i] = ecken[nummern.decode_u16(i * 2)]
	return aus


## Stellt die Dächer einer Kachel auf, sie verschwinden mit ihr
func aufstellen(kachel: String, wurzel: Node3D) -> void:
	var f := flaechen(kachel)
	for n: String in dazu.get(kachel, []):
		f.append_array(flaechen(n))
	if f.is_empty():
		return
	var form := ConcavePolygonShape3D.new()
	form.set_faces(f)
	var k := CollisionShape3D.new()
	k.shape = form
	var koerper := StaticBody3D.new()
	koerper.name = "daecher"
	koerper.collision_layer = EBENE
	koerper.collision_mask = 0
	koerper.add_child(k)
	wurzel.add_child(koerper)


## Ist das Nächste unter diesem Punkt ein Dach? In einem Zimmer ist es der Fußboden.
static func darunter(raum: PhysicsDirectSpaceState3D, p: Vector3, tief := 30.0, ohne: Array[RID] = []) -> bool:
	var t := raum.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3.UP * 0.3, p + Vector3.DOWN * tief, FEST, ohne))
	return not t.is_empty() and ((t.collider as CollisionObject3D).collision_layer & EBENE) != 0
