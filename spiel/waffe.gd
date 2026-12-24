class_name Waffe
extends Node3D
## Alte Maschinenpistole mit Trommelmagazin, die nur Farbe verschießt. Kind des Spielers.
## Kümmert sich um Abzug, Zielen, Haltung und Fadenkreuz. Den Schuss selbst meldet sie nur, siehe welt.gd.

signal geschossen(ort: Vector3, richtung: Vector3, farbe: Color, start: int, streuung: float)

## Sekunden zwischen zwei Schüssen
const TAKT := 0.1
## Streuung in Grad: beim ersten Schuss und nach langem Dauerfeuer
const STREUUNG := Vector2(0.7, 3.0)
const STREUUNG_ZIEL := Vector2(0.1, 0.9)
const BLICK_ZIEL := 42.0
const WEITE := 250.0
## Zimmerlampen beleuchten nur diese Render-Ebene, siehe karte/skripte/innen.gd
const EBENE_ZIMMER := 2
## Höhe von Kimme und Korn über dem Griff
const VISIER := 0.125
const MUENDUNG := Vector3(0.0, 0.075, -0.475)
const GRIFF_VORN := Vector3(0.0, -0.01, -0.245)
## Lage vor der Kamera, aus der Hüfte und beim Zielen
const LAGE_HUEFTE := Vector3(0.15, -0.21, -0.40)
const LAGE_ZIEL := Vector3(0.0, -VISIER, -0.31)

var spieler: CharacterBody3D
var farbe := Color("0fa3b1")
var abzug := false
var zielt := false
## Wie weit die Waffe am Auge ist und wie heiß sie ist, beides 0 bis 1
var zielen := 0.0
var hitze := 0.0
var schuesse := 0

var _vorn: Node3D     # vor der Kamera, für die Ego-Ansicht
var _hand: Node3D     # in den Händen der Figur
var _wolke: Array[MeshInstance3D] = []
var _kreuz: Control
var _klick := false
var _warten := 0.0
var _seit_schuss := 10.0
var _stoss := 0.0
var _heben := 0.0
var _wand := 0.0
var _wippen := 0.0
var _im_zimmer := false


func _ready() -> void:
	_vorn = modell()
	_haende(_vorn)
	spieler.kamera.add_child(_vorn)
	_vorn.position = LAGE_HUEFTE
	for m: GeometryInstance3D in _vorn.find_children("*", "GeometryInstance3D", true, false):
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_hand = modell()
	spieler.figur.add_child(_hand)
	for w: Node3D in [_vorn, _hand]:
		_wolke.append(_farbwolke(w))
	var ebene := CanvasLayer.new()
	add_child(ebene)
	_kreuz = Control.new()
	_kreuz.set_anchors_preset(Control.PRESET_FULL_RECT)
	_kreuz.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_kreuz.draw.connect(_kreuz_malen)
	ebene.add_child(_kreuz)


func _maus_gefangen() -> bool:
	return Input.mouse_mode == Input.MOUSE_MODE_CAPTURED


## Godot fragt Kinder vor ihren Eltern. Beim Klick, der die Maus erst einfängt, ist sie hier also noch frei, und es fällt kein Schuss.
func _unhandled_input(event: InputEvent) -> void:
	if not event is InputEventMouseButton or (event.pressed and not _maus_gefangen()):
		return
	if event.button_index == MOUSE_BUTTON_LEFT:
		abzug = event.pressed
		_klick = _klick or event.pressed
	elif event.button_index == MOUSE_BUTTON_RIGHT:
		zielt = event.pressed


func _notification(was: int) -> void:
	if was == NOTIFICATION_APPLICATION_FOCUS_OUT:
		loslassen()


func loslassen() -> void:
	abzug = false
	zielt = false
	_klick = false


func _physics_process(delta: float) -> void:
	_seit_schuss += delta
	_warten = maxf(_warten - delta, 0.0)
	if (abzug or _klick) and _warten < 0.001:
		_klick = false
		_warten = TAKT
		_schiessen()
	elif _seit_schuss > TAKT * 1.5:
		hitze = maxf(hitze - delta * 2.5, 0.0)


func streuung() -> float:
	var s := STREUUNG_ZIEL if zielen > 0.8 else STREUUNG
	return lerpf(s.x, s.y, hitze)


func _schiessen() -> void:
	var ziel := zielpunkt()
	var auge: Vector3 = spieler.kopf.global_position
	var blick: Vector3 = -spieler.kamera.global_basis.z
	var waffe := _vorn if spieler.nur_schatten else _hand
	var ort := waffe.global_transform * MUENDUNG
	# Steckt der Lauf in einer Wand, startet die Kugel am Auge, sonst käme sie auf der anderen Seite heraus
	if not _strahl(auge, ort).is_empty():
		ort = auge
	var richtung := ziel - ort
	if richtung.dot(blick) < 0.4:
		richtung = blick
	# Die Startzahl ist zufällig, damit nicht jede Salve gleich aussieht. Sie geht mit jedem Schuss mit.
	geschossen.emit(ort, richtung.normalized(), farbe, randi(), streuung())
	schuesse += 1
	hitze = minf(hitze + 0.09, 1.0)
	_seit_schuss = 0.0
	_stoss = 1.0
	for w in _wolke:
		w.visible = true
		w.rotation.z = randf() * TAU


## Worauf die Bildmitte zeigt. Was zwischen Kamera und Figur liegt, zählt nicht.
func zielpunkt() -> Vector3:
	var von: Vector3 = spieler.kamera.global_position
	var blick: Vector3 = -spieler.kamera.global_basis.z
	var anfang := von + blick * maxf(0.0, (spieler.kopf.global_position - von).dot(blick))
	var ende := von + blick * WEITE
	var t := _strahl(anfang, ende)
	return ende if t.is_empty() else t.position


func _strahl(von: Vector3, nach: Vector3) -> Dictionary:
	var frage := PhysicsRayQueryParameters3D.create(von, nach)
	frage.exclude = [spieler.get_rid()]
	return get_world_3d().direct_space_state.intersect_ray(frage)


func _process(delta: float) -> void:
	if not _maus_gefangen() and DisplayServer.get_name() != "headless":
		loslassen()
	spieler.visier = BLICK_ZIEL if zielt else 0.0
	spieler.anschlag = zielt or abzug or _seit_schuss < 1.2
	# Erst wenn die Kamera im Kopf angekommen ist, geht die Waffe ans Auge
	zielen = move_toward(zielen, 1.0 if zielt and spieler.nur_schatten else 0.0, delta / 0.16)
	_heben = move_toward(_heben, 1.0 if spieler.anschlag else 0.0, delta / 0.12)
	_stoss = lerpf(_stoss, 0.0, 1.0 - exp(-22.0 * delta))
	for w in _wolke:
		w.visible = _seit_schuss < 0.045
	_vorn.visible = spieler.nur_schatten
	if _im_zimmer != spieler.drinnen:
		_im_zimmer = spieler.drinnen
		for m: GeometryInstance3D in _vorn.find_children("*", "GeometryInstance3D", true, false):
			m.layers = Kleckse.EBENE_FIGUREN | (EBENE_ZIMMER if _im_zimmer else 0)
	if _vorn.visible:
		_vor_der_kamera(delta)
	_in_den_haenden()
	_kreuz.visible = _maus_gefangen() and zielen < 0.5
	_kreuz.queue_redraw()


func _vor_der_kamera(delta: float) -> void:
	var z := smoothstep(0.0, 1.0, zielen)
	var tempo := Vector2(spieler.velocity.x, spieler.velocity.z).length()
	_wippen += delta * tempo * 2.2
	var weg := minf(tempo / 5.0, 1.2) * (1.0 - z * 0.85) * float(spieler.is_on_floor())
	var kamera: Camera3D = spieler.kamera
	# Dicht vor einer Wand wird die Waffe zurückgezogen, damit der Lauf nicht hineinragt
	var t := _strahl(kamera.global_position, kamera.global_position - kamera.global_basis.z * 0.95)
	var nah := 0.0 if t.is_empty() else 0.95 - kamera.global_position.distance_to(t.position)
	_wand = lerpf(_wand, nah, 1.0 - exp(-18.0 * delta))
	_vorn.position = LAGE_HUEFTE.lerp(LAGE_ZIEL, z) + Vector3(
		sin(_wippen) * 0.012 * weg, -absf(cos(_wippen)) * 0.012 * weg, _stoss * lerpf(0.045, 0.022, z) + minf(_wand, 0.45))
	# Beim Rennen hängt sie quer vor dem Körper
	var quer := 1.0 - _heben if spieler.rennt else 0.0
	_vorn.rotation = Vector3(_stoss * lerpf(0.05, 0.006, z) - quer * 0.25, quer * 0.7 + (1.0 - z) * 0.04, quer * 0.3)


## Die Figur hat kein Skelett: Waffe hinstellen, dann Ober- und Unterarme so drehen, dass die Hände daran liegen
func _in_den_haenden() -> void:
	var rumpf: Node3D = spieler.teile["Rumpf"]
	var b := Basis(Vector3.UP, spieler.kopf.rotation.y) * Basis(Vector3.RIGHT, clampf(spieler.kopf.rotation.x, -1.1, 1.0))
	var schulter := rumpf.global_transform * Vector3(0.0, 0.50, 0.0)
	var hoch := lerpf(-0.17, -0.10, zielen)
	var anschlag := Transform3D(b, schulter + b * Vector3(0.10, hoch, -0.21 + _stoss * 0.04))
	# In Ruhe liegt die Waffe schräg vor dem Bauch
	var f: Basis = spieler.figur.global_basis * Basis(Vector3.UP, PI)
	var ruhe := Transform3D(f * Basis.from_euler(Vector3(-0.45, 0.75, 0.0)), schulter + f * Vector3(0.13, -0.31, -0.19))
	_hand.global_transform = ruhe.interpolate_with(anschlag, smoothstep(0.0, 1.0, _heben))
	_arm("R", _hand.global_transform * Vector3(0.0, -0.03, 0.045))
	_arm("L", _hand.global_transform * (GRIFF_VORN + Vector3(0.0, 0.0, 0.02)))


func _arm(seite: String, hand: Vector3) -> void:
	var oben: Node3D = spieler.teile["Arm_" + seite]
	var unten: Node3D = spieler.teile["Ellbogen_" + seite]
	if oben == null or unten == null:
		return
	var a := unten.position.length()
	var u := 0.27
	var weg := hand - oben.global_position
	var l := clampf(weg.length(), 0.08, a + u - 0.002)
	var r := weg.normalized()
	var aussen: Vector3 = spieler.figur.global_basis.x * (0.5 if seite == "L" else -0.5)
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


func _kreuz_malen() -> void:
	var m := _kreuz.size * 0.5
	# So weit offen, wie die Kugeln gerade streuen
	var luecke := 5.0 + _kreuz.size.y * 0.5 * tan(deg_to_rad(streuung())) / tan(deg_to_rad(spieler.kamera.fov * 0.5))
	for schatten in [true, false]:
		var f := Color(0.1, 0.07, 0.05, 0.55) if schatten else Color(1.0, 0.97, 0.88, 0.95)
		var dick := 4.0 if schatten else 2.0
		for r: Vector2 in [Vector2.UP, Vector2.DOWN, Vector2.LEFT, Vector2.RIGHT]:
			_kreuz.draw_line(m + r * (luecke - float(schatten)), m + r * (luecke + 8.0 + float(schatten)), f, dick)
		_kreuz.draw_circle(m, dick * 0.6, f)


# --- Aussehen, grob aus einfachen Formen. Ursprung ist der hintere Griff, der Lauf zeigt nach -z. ---

static func modell() -> Node3D:
	var w := Node3D.new()
	var stahl := _stoff(Color("6c727b"), 0.45, 0.35)
	var dunkel := _stoff(Color("44474e"), 0.55, 0.25)
	var holz := _stoff(Color("94562f"), 0.6, 0.0)
	var messing := _stoff(Color("c79d50"), 0.4, 0.4)
	_kasten(w, stahl, Vector3(0.044, 0.064, 0.27), Vector3(0.0, 0.066, -0.045))
	_kasten(w, dunkel, Vector3(0.034, 0.010, 0.22), Vector3(0.0, 0.102, -0.05))
	# Lauf mit Kühlrippen und Mündung
	_rohr(w, stahl, 0.012, 0.30, Vector3(0.0, 0.075, -0.32))
	for i in 9:
		_rohr(w, stahl, 0.020, 0.005, Vector3(0.0, 0.075, -0.195 - i * 0.014))
	_rohr(w, dunkel, 0.018, 0.055, Vector3(0.0, 0.075, -0.447))
	# Trommel
	_rohr(w, stahl, 0.090, 0.050, Vector3(0.0, -0.040, -0.125))
	_rohr(w, dunkel, 0.074, 0.056, Vector3(0.0, -0.040, -0.125))
	_rohr(w, messing, 0.020, 0.064, Vector3(0.0, -0.040, -0.125))
	# Griffe, Abzugbügel und Schaft
	_kasten(w, holz, Vector3(0.032, 0.105, 0.042), Vector3(0.0, -0.012, 0.050), 0.28)
	_kasten(w, holz, Vector3(0.034, 0.030, 0.11), Vector3(0.0, 0.040, -0.235))
	_kasten(w, holz, Vector3(0.032, 0.090, 0.036), GRIFF_VORN, -0.18)
	_kasten(w, dunkel, Vector3(0.008, 0.005, 0.055), Vector3(0.0, 0.004, 0.005))
	_kasten(w, dunkel, Vector3(0.006, 0.026, 0.006), Vector3(0.0, 0.020, 0.010), -0.2)
	_kasten(w, holz, Vector3(0.036, 0.050, 0.10), Vector3(0.0, 0.052, 0.130), 0.16)
	_kasten(w, holz, Vector3(0.038, 0.085, 0.15), Vector3(0.0, 0.026, 0.235), 0.20)
	_kasten(w, dunkel, Vector3(0.039, 0.090, 0.008), Vector3(0.0, 0.010, 0.312), 0.20)
	# Kimme: Ring zum Hindurchschauen, Korn: Stift vor der Mündung
	_kasten(w, dunkel, Vector3(0.012, 0.014, 0.008), Vector3(0.0, 0.104, 0.065))
	var ring := TorusMesh.new()
	ring.inner_radius = 0.0125
	ring.outer_radius = 0.0165
	ring.rings = 32
	ring.ring_segments = 8
	_teil(w, ring, dunkel, Vector3(0.0, VISIER, 0.065)).rotation.x = PI / 2.0
	_kasten(w, dunkel, Vector3(0.004, 0.032, 0.010), Vector3(0.0, VISIER - 0.016, -0.440))
	_kasten(w, messing, Vector3(0.0045, 0.005, 0.0105), Vector3(0.0, VISIER - 0.0025, -0.440))
	return w


## Hemdsärmel und Hände für die Ego-Ansicht
static func _haende(w: Node3D) -> void:
	var haut := _stoff(Color(0.86, 0.63, 0.53), 0.7, 0.0)
	var hemd := _stoff(Color(0.94, 0.90, 0.82), 0.8, 0.0)
	for h in [[Vector3(0.0, -0.025, 0.055), Vector3(0.10, -0.26, 0.36)], [GRIFF_VORN + Vector3(0.0, -0.015, 0.0), Vector3(-0.24, -0.27, 0.12)]]:
		var hand: Vector3 = h[0]
		var faust := SphereMesh.new()
		faust.radius = 0.5
		faust.height = 1.0
		_teil(w, faust, haut, hand).scale = Vector3(0.062, 0.078, 0.072)
		var r: Vector3 = (h[1] as Vector3) - hand
		for a in [[haut, 0.024, 0.10, 0.07], [hemd, 0.040, 0.32, 0.27]]:
			var rohr := CylinderMesh.new()
			rohr.top_radius = a[1]
			rohr.bottom_radius = a[1] * 1.15
			rohr.height = a[2]
			var t := _teil(w, rohr, a[0], hand + r.normalized() * float(a[3]))
			t.basis = Basis(Quaternion(Vector3.DOWN, r.normalized()))


func _farbwolke(w: Node3D) -> MeshInstance3D:
	var stoff := _stoff(Color(farbe, 0.4), 0.9, 0.0)
	stoff.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	var form := SphereMesh.new()
	form.radius = 0.5
	form.height = 1.0
	form.radial_segments = 8
	form.rings = 4
	var t := _teil(w, form, stoff, MUENDUNG + Vector3(0.0, 0.0, -0.045))
	t.scale = Vector3(0.05, 0.065, 0.10)
	t.visible = false
	t.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return t


static func _stoff(f: Color, rau: float, metall: float) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = f
	m.roughness = rau
	m.metallic = metall
	return m


static func _teil(w: Node3D, form: Mesh, stoff: Material, ort: Vector3) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = form
	m.material_override = stoff
	m.position = ort
	w.add_child(m)
	return m


static func _kasten(w: Node3D, stoff: Material, masse: Vector3, ort: Vector3, kippen := 0.0) -> void:
	var form := BoxMesh.new()
	form.size = masse
	_teil(w, form, stoff, ort).rotation.x = kippen


## Zylinder längs zum Lauf
static func _rohr(w: Node3D, stoff: Material, radius: float, laenge: float, ort: Vector3) -> void:
	var form := CylinderMesh.new()
	form.top_radius = radius
	form.bottom_radius = radius
	form.height = laenge
	form.radial_segments = 24
	form.rings = 1
	_teil(w, form, stoff, ort).rotation.x = PI / 2.0
