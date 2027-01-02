class_name Leitern
extends Node3D
## Leitern in abgeschlossenen Höfen und Lichtschächten: Wer vom Dach hineinfällt, kommt über sie wieder hinauf.
## Wo sie stehen, sucht werkzeuge/gruben.sh und schreibt es in karte/stadt/leitern.json.

const DATEI := "res://karte/stadt/leitern.json"
## Maße des gemalten Bauteils "leiter": Länge, Neigung und Abstand des Fußes von seiner Mitte
const LANG := 3.7
const SCHIEF := deg_to_rad(15.0)
const FUSS := 0.95
## So weit ragt sie über die Dachkante
const DRUEBER := 0.7
## So nah muss man am Fuß stehen
const NAH := 1.1

var stadt: Node3D
## Je Leiter [Platz zum Stehen davor, Dachkante, Platz oben auf dem Dach]
var liste: Array[Array] = []


func _init() -> void:
	if not FileAccess.file_exists(DATEI):
		return
	for l: Array in JSON.parse_string(FileAccess.get_file_as_string(DATEI)):
		liste.append(l.map(func(q: Array) -> Vector3: return Vector3(q[0], q[1], q[2])))


func _ready() -> void:
	for l in liste:
		_aufstellen(l[0], l[1])


## Hohe Dächer brauchen mehrere Stücke übereinander
func _aufstellen(unten: Vector3, kante: Vector3) -> void:
	var hin := Vector3(kante.x - unten.x, 0.0, kante.z - unten.z)
	var weit := hin.length()
	hin = hin.normalized()
	var fuss := unten + hin * minf(0.35, weit * 0.5)
	var weg := kante - fuss
	var lang := weg.length() + DRUEBER
	var stuecke := ceili(lang / (LANG * 1.1))
	var gerade := Basis(Vector3.RIGHT, SCHIEF)
	var lage := Basis(Vector3.UP.cross(-hin), Vector3.UP, -hin) * Basis(Vector3.RIGHT, -atan2(Vector2(weg.x, weg.z).length(), weg.y)) * Basis.from_scale(Vector3(1.0, lang / stuecke / LANG, 1.0)) * gerade
	var puffer := PackedFloat32Array()
	for i in stuecke:
		var o := fuss + weg.normalized() * lang * i / stuecke - lage * Vector3(0.0, 0.0, FUSS)
		puffer.append_array([lage.x.x, lage.y.x, lage.z.x, o.x, lage.x.y, lage.y.y, lage.z.y, o.y, lage.x.z, lage.y.z, lage.z.z, o.z, 1.0, 1.0, 1.0, 1.0])
	stadt.multimesh(self, "leiter", stuecke, puffer, 0.0, 130.0)


## Leiter in Reichweite: [Fuß, Kante, oben], leer wenn keine da ist
func bei(p: Vector3) -> Array:
	for l in liste:
		if p.distance_squared_to(l[0]) < NAH * NAH:
			return l
	return []
