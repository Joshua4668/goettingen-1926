class_name Kutsche
extends Node3D
## Droschke in der Farbe eines Spielers. Steht neben dem Startplatz, auf dem er gerade angefangen hat, siehe paintball.gd.
## Das Modell baut spiel/werkstatt/kutsche.py, das Pferd davor spiel/werkstatt/pferd.py.

const MODELL := preload("res://spiel/kutsche.glb")
const PFERD := preload("res://spiel/pferd.glb")
const FELL := preload("res://spiel/pferd.gdshader")
const FARBE := preload("res://spiel/kutsche.gdshader")
const BILD := "res://spiel/bilder/kutsche_%s.webp"
## Gemalte Stoffe: Rauheit, Metall, Helligkeit, Farbe der abgestoßenen Kanten und wie stark sie zu sehen sind
const STOFFE := {
	"lack": [0.42, 0.0, 1.0, Color(0.62, 0.42, 0.26), 0.75], "schwarz": [0.55, 0.0, 2.4, Color(0.50, 0.34, 0.22), 0.6],
	"dach": [0.8, 0.0, 2.2, Color(0.42, 0.37, 0.34), 0.5], "sitz": [0.6, 0.0, 1.1, Color(0.80, 0.52, 0.36), 0.4],
	"holz": [0.8, 0.0, 0.95, Color(0.86, 0.66, 0.44), 0.55], "bretter": [0.85, 0.0, 1.1, Color(0.7, 0.55, 0.4), 0.4],
	"metall": [0.5, 0.3, 1.25, Color(0.62, 0.62, 0.66), 0.7], "messing": [0.38, 0.45, 1.25, Color(1.0, 0.82, 0.46), 0.7],
	"polster": [0.85, 0.0, 1.0, Color(0.7, 0.2, 0.2), 0.0]
}
## So weit steht die Mitte der Kutsche neben dem Startplatz
const NEBEN := 2.0
## Wo man drinnen sitzt und wo der Tritt ist, für die rechte Tür
const SITZ := Vector3(0.0, 0.62, 0.12)
const TRITT := Vector3(0.85, 0.36, 0.0)
## Räder, Kasten, Bock und Pferd als Kästen für die Kollision: Mitte und Größe
const FEST: Array[Array] = [
	[Vector3(0.0, 1.38, 0.09), Vector3(1.36, 1.68, 1.82)], [Vector3(0.0, 1.06, -1.04), Vector3(1.04, 0.70, 0.54)],
	[Vector3(0.0, 0.98, -1.62), Vector3(1.0, 0.56, 0.64)],
	[Vector3(-0.80, 0.60, 0.95), Vector3(0.24, 1.20, 1.18)], [Vector3(0.80, 0.60, 0.95), Vector3(0.24, 1.20, 1.18)],
	[Vector3(-0.80, 0.45, -1.28), Vector3(0.22, 0.90, 0.90)], [Vector3(0.80, 0.45, -1.28), Vector3(0.22, 0.90, 0.90)],
	[Vector3(0.0, 0.80, -3.06), Vector3(0.74, 1.60, 1.80)], [Vector3(0.0, 1.45, -4.30), Vector3(0.40, 1.10, 0.76)]
]
const HINTEN := 0.95
const VORN := -1.28

var farbe := Color.WHITE

var _koerper := StaticBody3D.new()
var _tueren := {}
var _ablauf: Tween
var _steht := false
var _takt := 0.0


func _ready() -> void:
	var w := MODELL.instantiate()
	add_child(w)
	for m: MeshInstance3D in w.find_children("*", "MeshInstance3D", true, false):
		for i in m.mesh.get_surface_count():
			m.set_surface_override_material(i, _stoff(m.mesh.surface_get_material(i).resource_name))
	var pferd := PFERD.instantiate()
	add_child(pferd)
	var fell := ShaderMaterial.new()
	fell.shader = FELL
	fell.set_shader_parameter("bild", load(BILD.replace("kutsche_%s", "pferd")))
	for m: MeshInstance3D in pferd.find_children("*", "MeshInstance3D", true, false):
		m.material_override = fell
	for n: String in ["TuerL", "TuerR"]:
		_tueren[n] = w.find_child(n, true, false)
	for f in FEST:
		var form := BoxShape3D.new()
		form.size = f[1]
		var k := CollisionShape3D.new()
		k.shape = form
		k.position = f[0]
		_koerper.add_child(k)
	add_child(_koerper)
	_weg(true)


## Gemalte Oberflächen, der Lack nimmt die Farbe des Spielers an
func _stoff(name_: String) -> Material:
	if STOFFE.has(name_):
		var w: Array = STOFFE[name_]
		var g := ShaderMaterial.new()
		g.shader = FARBE
		g.set_shader_parameter("bild", load(BILD % name_))
		g.set_shader_parameter("relief", load(BILD % (name_ + "_n")))
		g.set_shader_parameter("schlamm", load(BILD % "schlamm"))
		g.set_shader_parameter("rauheit", w[0])
		g.set_shader_parameter("metall", w[1])
		g.set_shader_parameter("hell", w[2])
		g.set_shader_parameter("kantenfarbe", w[3])
		g.set_shader_parameter("kanten", w[4])
		g.set_shader_parameter("lackiert", name_ == "lack")
		g.set_shader_parameter("lack", farbe)
		return g
	if name_ in ["laternenglas", "laternenscheibe"]:   # Kerzen wie in den Laternen der Stadt, hier brennen sie auch am Tag
		var kerze := Materialien.hol(name_).duplicate() as ShaderMaterial
		kerze.set_shader_parameter("an", 1.0)
		return kerze
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.72, 0.84, 0.86, 0.22)
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.roughness = 0.08
	return m


## Ort und Drehung neben einem Startplatz, noch ohne Höhe. platz ist ein Eintrag aus Paintball.PLAETZE.
static func lage(platz: Array) -> Transform3D:
	var p: Vector2 = platz[0]
	var d := ((platz[1] as Vector2) - p).normalized()
	var b := Basis(Vector3.UP, atan2(-d.x, -d.y))
	return Transform3D(b, Vector3(p.x, 0.0, p.y) + b.x * NEBEN * (platz[2] as float))


## Fährt an einem Startplatz vor. Sichtbar wird sie, sobald dort Boden geladen ist.
func vorfahren(platz: Array) -> void:
	_weg(true)
	transform = lage(platz)
	_takt = 0.0
	_aufsetzen()


func _weg(weg: bool) -> void:
	_steht = not weg
	visible = not weg
	_koerper.collision_layer = 0 if weg else 1
	# Darum laufen die Passanten herum
	if weg:
		remove_from_group("kutschen")
	else:
		add_to_group("kutschen")


func _physics_process(delta: float) -> void:
	if _steht:
		return
	_takt -= delta
	if _takt <= 0.0:
		_takt = 0.25
		_aufsetzen()


## Setzt die Räder auf die Straße
func _aufsetzen() -> void:
	# Andere Kutschen zählen nicht als Boden, auch keine, die gerade wegfährt
	var ohne: Array[RID] = [_koerper.get_rid()]
	for k: Node in get_tree().get_nodes_in_group("kutschen"):
		ohne.append((k as Kutsche)._koerper.get_rid())
	var hoehen: Array[float] = []
	for z: float in [HINTEN, VORN]:
		for x: float in [-0.8, 0.8]:
			var o := Transform3D(Basis(Vector3.UP, rotation.y), Vector3(position.x, 0.0, position.z)) * Vector3(x, 0.0, z)
			var t := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(o + Vector3.UP * 60.0, o + Vector3.DOWN * 30.0, 1, ohne))
			if t.is_empty():
				return
			hoehen.append(t.position.y)
	var hinten := (hoehen[0] + hoehen[1]) * 0.5
	var vorn := (hoehen[2] + hoehen[3]) * 0.5
	var steigung := (vorn - hinten) / (HINTEN - VORN)
	rotation = Vector3(atan(steigung), rotation.y, 0.0)
	position.y = hinten + steigung * HINTEN
	_weg(false)


## Tür auf der Seite des Spielers auf und nach dem Aussteigen wieder zu. seite 1 ist rechts, -1 links.
func oeffnen(seite: float) -> void:
	for t: Node3D in _tueren.values():
		t.rotation.y = 0.0
	if _ablauf:
		_ablauf.kill()
	var tuer: Node3D = _tueren["TuerR" if seite > 0.0 else "TuerL"]
	_ablauf = create_tween().set_trans(Tween.TRANS_SINE)
	_ablauf.tween_property(tuer, "rotation:y", 1.35 * seite, 0.35)
	_ablauf.tween_interval(1.3)
	_ablauf.tween_property(tuer, "rotation:y", 0.0, 0.5)
