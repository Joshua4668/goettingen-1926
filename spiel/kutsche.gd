class_name Kutsche
extends Node3D
## Droschke in der Farbe eines Spielers. Steht neben dem Startplatz, auf dem er gerade angefangen hat, siehe paintball.gd.
## Das Modell baut spiel/werkstatt/kutsche.py.

const MODELL := preload("res://spiel/kutsche.glb")
## So weit steht die Mitte der Kutsche neben dem Startplatz
const NEBEN := 2.0
## Wo man drinnen sitzt und wo der Tritt ist, für die rechte Tür
const SITZ := Vector3(0.0, 0.62, 0.12)
const TRITT := Vector3(0.85, 0.36, 0.0)
## Räder, Kasten und Bock als Kästen für die Kollision: Mitte und Größe
const FEST: Array[Array] = [
	[Vector3(0.0, 1.33, 0.09), Vector3(1.32, 1.56, 1.62)], [Vector3(0.0, 1.10, -1.02), Vector3(1.0, 0.62, 0.54)],
	[Vector3(0.0, 0.95, -1.60), Vector3(0.94, 0.45, 0.60)],
	[Vector3(-0.80, 0.55, 0.80), Vector3(0.20, 1.10, 1.10)], [Vector3(0.80, 0.55, 0.80), Vector3(0.20, 1.10, 1.10)],
	[Vector3(-0.80, 0.45, -1.28), Vector3(0.20, 0.90, 0.90)], [Vector3(0.80, 0.45, -1.28), Vector3(0.20, 0.90, 0.90)]
]
const HINTEN := 0.80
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


## Lack in Spielerfarbe, der Rest mit denselben gemalten Bildern wie die Stadt
func _stoff(name_: String) -> Material:
	var m := StandardMaterial3D.new()
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	m.metallic_specular = 0.4
	var bild := ""
	match name_:
		"lack":
			m.albedo_color = farbe.darkened(0.12)
			m.roughness = 0.32
			m.clearcoat_enabled = true
			m.clearcoat = 0.5
			m.clearcoat_roughness = 0.15
		"schwarz":
			m.albedo_color = Color(0.075, 0.065, 0.07)
			m.roughness = 0.35
		"messing":
			m.albedo_color = Color(0.86, 0.64, 0.28)
			m.metallic = 0.7
			m.roughness = 0.32
		"metall":
			m.albedo_color = Color(0.20, 0.19, 0.20)
			m.metallic = 0.5
			m.roughness = 0.5
		"holz":
			m.albedo_color = Color(0.72, 0.50, 0.32)
			bild = "holz"
		"polster":
			m.albedo_color = Color(0.60, 0.13, 0.14)
			m.roughness = 0.85
			bild = "stoff"
		"leder":
			m.albedo_color = Color(0.27, 0.17, 0.11)
			m.roughness = 0.55
		"glas":
			m.albedo_color = Color(0.72, 0.84, 0.86, 0.22)
			m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			m.roughness = 0.08
		"licht":
			m.albedo_color = Color(1.0, 0.85, 0.6)
			m.emission_enabled = true
			m.emission = Color(1.0, 0.72, 0.40)
			m.emission_energy_multiplier = 1.6
	if bild != "":
		m.albedo_texture = load(Materialien.PFAD % bild)
		m.normal_enabled = true
		m.normal_scale = 0.6
		m.normal_texture = load(Materialien.PFAD % (bild + "_n"))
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
