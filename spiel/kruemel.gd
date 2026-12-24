class_name Kruemel
extends MultiMeshInstance3D
## Farbtropfen und feiner Sprühnebel, die beim Treffer wegspritzen, kurz liegen bleiben und verschwinden.
## Alles hat die Farbe der Kugel, damit es auf Putz, Holz, Glas und Pflaster gleich gut passt.

const HOECHSTENS := 320
const DAUER := 2.2
const TROPFEN := 5
const NEBEL := 9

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
	stoff.roughness = 0.35
	var form := SphereMesh.new()
	form.radius = 0.5
	form.height = 1.0
	form.radial_segments = 10
	form.rings = 5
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


## Tropfen und Nebel an einer Trefferstelle. boden ist die Höhe, auf der sie liegen bleiben.
func spritzen(ort: Vector3, normale: Vector3, farbe: Color, start: int, boden: float) -> void:
	var zufall := RandomNumberGenerator.new()
	zufall.seed = start
	for i in TROPFEN + NEBEL:
		var tropfen := i < TROPFEN
		var n := _naechster
		_naechster = (n + 1) % HOECHSTENS
		var wirr := Vector3(zufall.randfn(), zufall.randfn(), zufall.randfn()) * (0.9 if tropfen else 1.3)
		_ort[n] = ort + normale * 0.03
		_tempo[n] = normale * zufall.randf_range(0.8, 2.6) + wirr + Vector3.UP * zufall.randf_range(0.2, 1.4)
		_rest[n] = DAUER * (zufall.randf_range(0.6, 1.0) if tropfen else zufall.randf_range(0.2, 0.45))
		_groesse[n] = zufall.randf_range(0.016, 0.032) if tropfen else zufall.randf_range(0.005, 0.011)
		_boden[n] = boden + _groesse[n] * 0.2
		multimesh.set_instance_color(n, farbe.lightened(zufall.randf_range(0.12, 0.32)))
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
		var g := _groesse[n] * clampf(_rest[n] / 0.4, 0.0001, 1.0)
		# Am Boden liegt der Tropfen flach, im Flug zieht er sich in die Länge
		var lage := Basis.from_scale(Vector3(g * 1.5, g * 0.35, g * 1.5))
		if _ort[n].y > _boden[n]:
			_tempo[n] += Vector3.DOWN * 9.8 * delta
			_ort[n] += _tempo[n] * delta
			_ort[n].y = maxf(_ort[n].y, _boden[n])
			var schnell := _tempo[n].length()
			if schnell > 0.1:
				var y := _tempo[n] / schnell
				var x := y.cross(Vector3.RIGHT if absf(y.x) < 0.8 else Vector3.BACK).normalized()
				var lang := 1.0 + minf(schnell * 0.35, 1.6)
				lage = Basis(x * g * 0.85, y * g * lang, x.cross(y) * g * 0.85)
		multimesh.set_instance_transform(n, Transform3D(lage, _ort[n]))
	visible = _lebt
