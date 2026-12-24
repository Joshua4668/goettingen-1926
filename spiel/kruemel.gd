class_name Kruemel
extends MultiMeshInstance3D
## Putzkrümel und Farbtropfen, die beim Treffer von der Wand springen, kurz liegen bleiben und verschwinden.

const HOECHSTENS := 260
const DAUER := 2.2
const PUTZ := [Color("cfc4ad"), Color("a89880"), Color("8a6a55")]

var _ort := PackedVector3Array()
var _tempo := PackedVector3Array()
var _rest := PackedFloat32Array()
var _boden := PackedFloat32Array()
var _groesse := PackedFloat32Array()
var _naechster := 0
var _lebt := false


func _ready() -> void:
	var stoff := StandardMaterial3D.new()
	stoff.vertex_color_use_as_albedo = true
	stoff.vertex_color_is_srgb = true
	stoff.roughness = 0.7
	var form := SphereMesh.new()
	form.radius = 0.5
	form.height = 1.0
	form.radial_segments = 5
	form.rings = 2
	form.material = stoff
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.use_colors = true
	multimesh.mesh = form
	multimesh.instance_count = HOECHSTENS
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	custom_aabb = AABB(Vector3(-2000, -50, -2000), Vector3(4000, 300, 4000))
	_ort.resize(HOECHSTENS)
	_tempo.resize(HOECHSTENS)
	_rest.resize(HOECHSTENS)
	_boden.resize(HOECHSTENS)
	_groesse.resize(HOECHSTENS)
	visible = false


## Tropfen und Krümel an einer Trefferstelle. boden ist die Höhe, auf der sie liegen bleiben.
func spritzen(ort: Vector3, normale: Vector3, farbe: Color, start: int, boden: float) -> void:
	var zufall := RandomNumberGenerator.new()
	zufall.seed = start
	for i in 11:
		var tropfen := i < 6
		var n := _naechster
		_naechster = (n + 1) % HOECHSTENS
		var wirr := Vector3(zufall.randfn(), zufall.randfn(), zufall.randfn()) * (0.9 if tropfen else 0.6)
		_ort[n] = ort + normale * 0.03
		_tempo[n] = normale * zufall.randf_range(0.8, 2.6) + wirr + Vector3.UP * zufall.randf_range(0.2, 1.4)
		_rest[n] = DAUER * zufall.randf_range(0.6, 1.0)
		_groesse[n] = zufall.randf_range(0.012, 0.026) if tropfen else zufall.randf_range(0.014, 0.038)
		_boden[n] = boden + _groesse[n] * 0.4
		multimesh.set_instance_color(n, farbe if tropfen else PUTZ[zufall.randi() % PUTZ.size()])
	_lebt = true
	visible = true


func _process(delta: float) -> void:
	if not _lebt:
		return
	_lebt = false
	for n in HOECHSTENS:
		if _rest[n] <= 0.0:
			multimesh.set_instance_transform(n, Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), _ort[n]))
			continue
		_lebt = true
		_rest[n] -= delta
		if _ort[n].y > _boden[n]:
			_tempo[n] += Vector3.DOWN * 9.8 * delta
			_ort[n] += _tempo[n] * delta
			_ort[n].y = maxf(_ort[n].y, _boden[n])
		var g := _groesse[n] * clampf(_rest[n] / 0.4, 0.0001, 1.0)
		multimesh.set_instance_transform(n, Transform3D(Basis.from_scale(Vector3(g, g * 0.75, g * 1.2)), _ort[n]))
	visible = _lebt
