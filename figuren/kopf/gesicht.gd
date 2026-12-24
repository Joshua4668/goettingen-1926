class_name Gesicht
extends Node3D
## Kopf der Spielfigur mit Mimik. Blinzelt und schaut von selbst, spielt auf Wunsch die Aufnahmen
## aus mimik.json ab. Ursprung = Kopfgelenk, Blick nach +Z, 1 Einheit = 1 Meter.

const ORDNER := "res://figuren/kopf/"
const RUHE := "1 Ruhe und Blick"

## Name der laufenden Aufnahme, leer = nur Blinzeln und Blicke
var aufnahme := ""
var bild := 0.0
var schleife := false
## Steht die Figur, läuft ab und zu die Aufnahme "Ruhe und Blick"
var steht := false
var _ruhe_in := 3.0
var _daten := {}
var _formen := {}
var _werte := {}
var _haut: ShaderMaterial
var _mund: Array[StandardMaterial3D] = []
var _augen: Array[Node3D] = []
var _blinzeln := 2.0
var _blick := Vector2.ZERO
var _blick_ziel := Vector2.ZERO
var _blick_takt := 1.0


func _ready() -> void:
	var kopf: Node3D = (load(ORDNER + "kopf.glb") as PackedScene).instantiate()
	add_child(kopf)
	var stoffe := _stoffe()
	for n in kopf.find_children("*", "MeshInstance3D", true, false):
		var m := n as MeshInstance3D
		for i in m.mesh.get_surface_count():
			var stoff := m.mesh.surface_get_material(i)
			if stoff and stoffe.has(stoff.resource_name):
				m.set_surface_override_material(i, stoffe[stoff.resource_name])
		for i in m.get_blend_shape_count():
			var f := str(m.mesh.get_blend_shape_name(i))
			if not _formen.has(f):
				_formen[f] = []
			_formen[f].append([m, i])
		if m.name != "Gesicht":
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_augen = [kopf.find_child("Auge_L", true, false), kopf.find_child("Auge_R", true, false)]
	var datei := FileAccess.get_file_as_string(ORDNER + "mimik.json")
	_daten = JSON.parse_string(datei)


## Aufnahme abspielen: "1 Ruhe und Blick", "2 Lachen", "3 Starke Gefuehle" oder "4 Sprechen"
func spielen(name_: String, immer_wieder := false) -> void:
	aufnahme = name_ if _daten["aufnahmen"].has(name_) else ""
	schleife = immer_wieder
	bild = 0.0


## Eine einzelne Form setzen, zum Beispiel form("JawOpen", 0.4). Namen wie bei Apples ARKit.
func form(name_: String, wert: float) -> void:
	if is_equal_approx(_werte.get(name_, 0.0), wert):
		return
	_werte[name_] = wert
	for z in _formen.get(name_, []):
		(z[0] as MeshInstance3D).set_blend_shape_value(z[1], wert)


func wert(name_: String) -> float:
	return _werte.get(name_, 0.0)


func _process(delta: float) -> void:
	if not steht:
		_ruhe_in = 3.0
		if aufnahme == RUHE:
			aufnahme = ""
	elif aufnahme == "":
		_ruhe_in -= delta
		if _ruhe_in < 0.0:
			_ruhe_in = randf_range(4.0, 9.0)
			spielen(RUHE)
	if aufnahme != "":
		_abspielen(delta)
	else:
		_von_selbst(delta)
	_ausgleichen()


func _abspielen(delta: float) -> void:
	var a: Array = _daten["aufnahmen"][aufnahme]
	var formen: Array = _daten["formen"]
	bild += delta * float(_daten["bilder_pro_sekunde"])
	if bild >= a.size() - 1:
		if not schleife:
			aufnahme = ""
			return
		bild = 0.0
	var i := int(bild)
	var t := bild - i
	for k in formen.size():
		form(formen[k], lerpf(a[i][k], a[i + 1][k], t))
	var g := formen.size()
	for k in 3:
		var o := g + k * 4
		var q := Quaternion(a[i][o + 1], a[i][o + 2], a[i][o + 3], a[i][o]).normalized()
		var r := Quaternion(a[i + 1][o + 1], a[i + 1][o + 2], a[i + 1][o + 3], a[i + 1][o]).normalized()
		var n: Node3D = self if k == 0 else _augen[k - 1]
		n.quaternion = q.slerp(r, t)


func _von_selbst(delta: float) -> void:
	var weich := 1.0 - exp(-8.0 * delta)
	quaternion = quaternion.slerp(Quaternion.IDENTITY, weich)
	for f in _werte.keys():
		if not f.begins_with("EyeBlink") and not f.begins_with("Ausgleich") and absf(_werte[f]) > 0.0:
			form(f, lerpf(_werte[f], 0.0, weich) if absf(_werte[f]) > 0.002 else 0.0)
	# Blinzeln: schnell zu, etwas langsamer auf
	_blinzeln -= delta
	if _blinzeln < -0.28:
		_blinzeln = randf_range(1.8, 5.5)
	var zu := 0.0
	if _blinzeln < 0.0:
		zu = smoothstep(0.0, 0.09, -_blinzeln) * (1.0 - smoothstep(0.12, 0.28, -_blinzeln))
	form("EyeBlinkLeft", 0.88 * zu)
	form("EyeBlinkRight", 0.88 * zu)
	# Kleine Blickwechsel
	_blick_takt -= delta
	if _blick_takt < 0.0:
		_blick_takt = randf_range(0.7, 3.0)
		_blick_ziel = Vector2(randf_range(-0.12, 0.12), randf_range(-0.05, 0.05))
	_blick = _blick.lerp(_blick_ziel, 1.0 - exp(-28.0 * delta))
	for a in _augen:
		a.rotation = Vector3(_blick.y, _blick.x, 0.0)


## Was in Blender Treiber erledigen: Lidbogen beim Blinzeln und Falten
func _ausgleichen() -> void:
	for s in [["EyeBlinkRight", "Ausgleich_Lid_Rechts"], ["EyeBlinkLeft", "Ausgleich_Lid_Links"]]:
		var x := clampf(wert(s[0]) / 0.88, 0.0, 1.0)
		form(s[1], 4.0 * x * (1.0 - x))
	# Bei geschlossenem Mund kommt kein Licht hinein, sonst blitzen die Zähne zwischen den Lippen durch
	var offen := clampf(3.0 * (wert("JawOpen") - wert("MouthClose"))
		+ 1.2 * (wert("MouthSmileLeft") + wert("MouthLowerDownLeft") + wert("MouthUpperUpLeft")), 0.0, 1.0)
	_haut.set_shader_parameter("mund_offen", offen)
	for m in _mund:
		var h := lerpf(0.12, 1.0, offen)
		m.albedo_color = Color(h, h, h) if m != _mund[3] else Color(0.36 * h, 0.14 * h, 0.13 * h)
		m.metallic_specular = 0.4 * offen
	var stirn := wert("BrowOuterUpLeft") + wert("BrowOuterUpRight")
	_haut.set_shader_parameter("stark", Vector4(
		0.75 * (wert("MouthSmileLeft") + wert("MouthSmileRight")),
		0.46 * (wert("BrowDownLeft") + wert("BrowDownRight")) + 0.16 * (wert("NoseSneerLeft") + wert("NoseSneerRight")),
		0.36 * (wert("BrowInnerUp") + stirn),
		0.85 * (wert("EyeBlinkLeft") + wert("EyeBlinkRight")) + 0.20 * wert("BrowInnerUp") + 0.16 * stirn))


func _stoffe() -> Dictionary:
	_haut = ShaderMaterial.new()
	_haut.shader = load(ORDNER + "haut.gdshader")
	_haut.set_shader_parameter("haut", load(ORDNER + "haut.png"))
	_haut.set_shader_parameter("falten", load(ORDNER + "falten.png"))
	var haare := ShaderMaterial.new()
	haare.shader = load(ORDNER + "haare.gdshader")
	var auge := _stoff(Color(0.76, 0.76, 0.76).linear_to_srgb(), 0.08)
	auge.albedo_texture = load(ORDNER + "auge.png")
	var wimpern := _stoff(Color(0.030, 0.019, 0.013).linear_to_srgb(), 0.8)
	wimpern.cull_mode = BaseMaterial3D.CULL_DISABLED
	var farbig := func(rauh: float) -> StandardMaterial3D:
		var m := _stoff(Color.WHITE, rauh)
		m.vertex_color_use_as_albedo = true
		return m
	var schatten_shader := ShaderMaterial.new()
	schatten_shader.shader = load(ORDNER + "lidschatten.gdshader")
	_mund = [farbig.call(0.4), farbig.call(0.5), farbig.call(0.8), _stoff(Color.BLACK, 0.5)]
	return {
		"Haut": _haut,
		"Mundinneres": _mund[3],
		"Auge": auge,
		"Augenweiss": farbig.call(0.3),
		"Augenwinkel": _stoff(Color(0.50, 0.20, 0.165).linear_to_srgb(), 0.35),
		"Lidschatten": schatten_shader,
		"Wimpern": wimpern,
		"Zaehne": _mund[0],
		"Zahnfleisch": _mund[1],
		"Zunge": _mund[2],
		"Haare": haare,
	}


func _stoff(farbe: Color, rauh: float) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = farbe
	m.roughness = rauh
	return m
