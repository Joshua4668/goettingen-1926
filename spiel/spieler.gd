extends CharacterBody3D
## Spieler zu Fuß, mit V zwischen Ego- und Verfolgerkamera umschaltbar.

const GEHEN := 2.6
const RENNEN := 6.0
## Höchstens so viele Millisekunden zwischen zwei Mal W, damit die Figur rennt
const DOPPELT := 300
const SPRUNG := 4.6
const MAUS := 0.0022
const ABSTAND := 3.4

var figur: Node3D
var teile := {}
var gesicht: Gesicht
var kopf: Node3D
var arm: SpringArm3D
var kamera: Camera3D
var ego := false
## Im Haus ist es für die Verfolgerkamera zu eng, dort gilt immer die Ego-Ansicht
var drinnen := false
var start := Vector3.ZERO
var abstand := ABSTAND
var schritt := 0.0
var nur_schatten := false
var rennt := false
var letztes_w := -DOPPELT
var schwerkraft: float = ProjectSettings.get_setting("physics/3d/default_gravity")


func _ready() -> void:
	var form := CapsuleShape3D.new()
	form.radius = 0.32
	form.height = 1.8
	var koll := CollisionShape3D.new()
	koll.shape = form
	koll.position.y = 0.9
	add_child(koll)
	floor_max_angle = deg_to_rad(48.0)
	floor_snap_length = 0.4

	figur = (load("res://figuren/student.glb") as PackedScene).instantiate()
	add_child(figur)
	figur.rotation.y = PI
	for n in ["Rumpf", "Kopf", "Arm_L", "Arm_R", "Ellbogen_L", "Ellbogen_R", "Bein_L", "Bein_R", "Knie_L", "Knie_R"]:
		teile[n] = figur.find_child(n, true, false)
	gesicht = Gesicht.new()
	teile["Kopf"].add_child(gesicht)

	kopf = Node3D.new()
	kopf.position.y = 1.68
	add_child(kopf)
	arm = SpringArm3D.new()
	var kugel := SphereShape3D.new()
	kugel.radius = 0.2
	arm.shape = kugel
	arm.margin = 0.05
	arm.add_excluded_object(get_rid())
	kopf.add_child(arm)
	kamera = Camera3D.new()
	kamera.fov = 68.0
	kamera.near = 0.06
	kamera.far = 6000.0  # bis zum Hainberg, siehe karte/skripte/umland.gd
	arm.add_child(kamera)
	kamera.make_current()
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		kopf.rotation.y -= event.relative.x * MAUS
		kopf.rotation.x = clampf(kopf.rotation.x - event.relative.y * MAUS, -1.35, 1.35)
	elif event is InputEventMouseButton and event.pressed:
		if Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
			Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
		elif event.button_index == MOUSE_BUTTON_WHEEL_UP:
			abstand = maxf(1.8, abstand - 0.3)
		elif event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			abstand = minf(6.0, abstand + 0.3)
	elif event is InputEventKey and event.pressed and not event.echo:
		if event.physical_keycode == KEY_W:
			var jetzt := Time.get_ticks_msec()
			rennt = jetzt - letztes_w < DOPPELT
			letztes_w = jetzt
		elif event.physical_keycode == KEY_V:
			ego = not ego
		elif event.physical_keycode == KEY_ESCAPE:
			Input.mouse_mode = Input.MOUSE_MODE_VISIBLE


func _achse(minus: Key, plus: Key) -> float:
	return float(Input.is_physical_key_pressed(plus)) - float(Input.is_physical_key_pressed(minus))


func _physics_process(delta: float) -> void:
	var eingabe := Vector3(_achse(KEY_A, KEY_D), 0.0, _achse(KEY_W, KEY_S))
	var richtung := eingabe.normalized().rotated(Vector3.UP, kopf.rotation.y)
	# Gerannt wird, bis W losgelassen wird
	if not Input.is_physical_key_pressed(KEY_W):
		rennt = false
	var tempo := RENNEN if rennt else GEHEN
	var ziel := richtung * tempo
	var zug := 12.0 if is_on_floor() else 3.0
	velocity.x = lerpf(velocity.x, ziel.x, 1.0 - exp(-zug * delta))
	velocity.z = lerpf(velocity.z, ziel.z, 1.0 - exp(-zug * delta))
	if is_on_floor():
		if Input.is_physical_key_pressed(KEY_SPACE):
			velocity.y = SPRUNG
	else:
		velocity.y -= schwerkraft * delta
	move_and_slide()
	if global_position.y < -25.0:
		global_position = start
		velocity = Vector3.ZERO

	# Die Figur schaut nach +Z, deshalb atan2(x, z)
	if ego or drinnen:
		figur.rotation.y = kopf.rotation.y + PI
	elif richtung.length() > 0.1:
		figur.rotation.y = lerp_angle(figur.rotation.y, atan2(richtung.x, richtung.z), 1.0 - exp(-10.0 * delta))
	_animieren(delta)


func _process(delta: float) -> void:
	var k := 1.0 - exp(-9.0 * delta)
	arm.spring_length = lerpf(arm.spring_length, 0.0 if ego or drinnen else abstand, k)
	arm.position.x = lerpf(arm.position.x, 0.0 if ego or drinnen else 0.45, k)
	if (ego or drinnen) and arm.spring_length < 0.02:
		arm.spring_length = 0.0
	var verstecken := arm.get_hit_length() < 0.7
	if verstecken != nur_schatten:
		nur_schatten = verstecken
		for m in figur.find_children("*", "GeometryInstance3D", true, false):
			# Haare und Wimpern werfen sonst keinen Schatten, das soll danach wieder so sein
			if not m.has_meta("schatten"):
				m.set_meta("schatten", m.cast_shadow)
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY if verstecken else m.get_meta("schatten")


func _drehen(teil: String, winkel: float, k: float) -> void:
	var n: Node3D = teile[teil]
	if n:
		n.rotation.x = lerpf(n.rotation.x, winkel, k)


func _animieren(delta: float) -> void:
	var v := Vector2(velocity.x, velocity.z).length()
	var k := 1.0 - exp(-16.0 * delta)
	var staerke := clampf(v / GEHEN, 0.0, 1.0)
	gesicht.steht = v < 0.1
	var renn := clampf((v - GEHEN) / (RENNEN - GEHEN), 0.0, 1.0)
	schritt = fmod(schritt + delta * lerpf(5.6, 9.6, renn) * signf(v) * maxf(staerke, 0.2), TAU)
	var s := sin(schritt)
	var weite := lerpf(0.50, 0.85, renn) * staerke
	if not is_on_floor():
		_drehen("Bein_L", -0.5, k)
		_drehen("Bein_R", 0.25, k)
		_drehen("Knie_L", 0.9, k)
		_drehen("Knie_R", 0.6, k)
		return
	# Negativer Winkel schwingt nach vorn
	_drehen("Bein_L", -s * weite, k)
	_drehen("Bein_R", s * weite, k)
	_drehen("Knie_L", maxf(0.0, cos(schritt)) * weite * 1.5, k)
	_drehen("Knie_R", maxf(0.0, -cos(schritt)) * weite * 1.5, k)
	_drehen("Arm_L", s * weite * 0.8, k)
	_drehen("Arm_R", -s * weite * 0.8, k)
	_drehen("Ellbogen_L", -lerpf(0.15, 1.3, renn), k)
	_drehen("Ellbogen_R", -lerpf(0.15, 1.3, renn), k)
	_drehen("Rumpf", renn * 0.14, k)
