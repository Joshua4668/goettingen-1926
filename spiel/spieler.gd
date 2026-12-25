extends CharacterBody3D
## Spieler zu Fuß, mit V zwischen Ego- und Verfolgerkamera umschaltbar.

## Tempo in m/s: mit Strg, normal, mit zweimal W. Im Haus ist bei IM_HAUS Schluss.
const LANGSAM := Koerper.LANGSAM
const LAUFEN := 5.0
const RENNEN := Koerper.RENNEN
const IM_HAUS := 3.5
## Blickwinkel der Kamera, beim Rennen weiter
const BLICK := 68.0
const BLICK_RENNEN := 76.0
## Höchstens so viele Millisekunden zwischen zwei Mal W, damit die Figur rennt
const DOPPELT := 300
const SPRUNG := 4.6
const MAUS := 0.0022
const ABSTAND := 3.4

var figur: Koerper
var teile := {}
var kopf: Node3D
var arm: SpringArm3D
var kamera: Camera3D
var ego := false
## Solange das Menü offen ist, hört die Figur nicht auf Tasten und Maus
var gesperrt := false
## Vor dem Start und nach einem Treffer: umschauen ja, laufen und schießen nein. Setzt paintball.gd
var fest := false
## Im Haus ist es für die Verfolgerkamera zu eng, dort gilt immer die Ego-Ansicht
var drinnen := false
var start := Vector3.ZERO
var abstand := ABSTAND
var nur_schatten := false
var rennt := false
var letztes_w := -DOPPELT
## Blickwinkel beim Zielen, setzt die Waffe. 0 heißt: es wird nicht gezielt
var visier := 0.0
## Waffe im Anschlag: Der Körper bleibt dem Ziel zugewandt. Setzt die Waffe
var anschlag := false
var rueckwaerts := false
var fall := 0.0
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

	figur = Koerper.new()
	add_child(figur)
	teile = figur.teile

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
	kamera.fov = BLICK
	kamera.near = 0.06
	kamera.far = 6000.0  # bis zum Hainberg, siehe karte/skripte/umland.gd
	arm.add_child(kamera)
	kamera.make_current()
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _unhandled_input(event: InputEvent) -> void:
	if gesperrt:
		return
	if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		# Durchs Visier dreht die Maus feiner
		var maus := MAUS * minf(1.0, kamera.fov / BLICK)
		kopf.rotation.y -= event.relative.x * maus
		kopf.rotation.x = clampf(kopf.rotation.x - event.relative.y * maus, -1.35, 1.35)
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


## Kamera im Kopf: Ego-Ansicht, im Haus und beim Blick durchs Visier
func im_kopf() -> bool:
	return not figur.liegt and (ego or drinnen or visier > 0.0)


func _taste(k: Key) -> bool:
	return not gesperrt and not fest and Input.is_physical_key_pressed(k)


func _achse(minus: Key, plus: Key) -> float:
	return float(_taste(plus)) - float(_taste(minus))


func _physics_process(delta: float) -> void:
	var eingabe := Vector3(_achse(KEY_A, KEY_D), 0.0, _achse(KEY_W, KEY_S))
	var richtung := eingabe.normalized().rotated(Vector3.UP, kopf.rotation.y)
	# Gerannt wird, bis W losgelassen wird
	if not _taste(KEY_W) or visier > 0.0:
		rennt = false
	var tempo := LANGSAM if _taste(KEY_CTRL) else RENNEN if rennt else LAUFEN
	if drinnen or visier > 0.0:
		tempo = minf(tempo, IM_HAUS)
	var ziel := richtung * tempo
	var zug := 12.0 if is_on_floor() else 3.0
	velocity.x = lerpf(velocity.x, ziel.x, 1.0 - exp(-zug * delta))
	velocity.z = lerpf(velocity.z, ziel.z, 1.0 - exp(-zug * delta))
	if is_on_floor():
		if _taste(KEY_SPACE):
			velocity.y = SPRUNG
	else:
		velocity.y -= schwerkraft * delta
	var in_der_luft := not is_on_floor()
	if in_der_luft:
		fall = -velocity.y
	var ort := global_position
	move_and_slide()
	# Steckt die Figur durch Rundung einen Hauch im Boden, lässt Godot sie nicht weiter: ein wenig anheben
	if is_on_floor() and not is_on_wall() and Vector2(velocity.x, velocity.z).length() > 0.5 and ort.distance_to(global_position) < 0.0005:
		global_position.y += 0.003
	if in_der_luft and is_on_floor():
		figur.landen(fall)
	if global_position.y < -25.0:
		global_position = start
		velocity = Vector3.ZERO

	# Die Figur schaut nach +Z, deshalb atan2(x, z)
	var blick := kopf.rotation.y + PI
	rueckwaerts = false
	if richtung.length() > 0.1:
		var wohin := atan2(richtung.x, richtung.z)
		if im_kopf() or anschlag:
			# Der Körper dreht sich in die Laufrichtung, rückwärts laufen die Beine rückwärts
			var seite := angle_difference(blick, wohin)
			rueckwaerts = absf(seite) > PI * 0.6
			blick += angle_difference(0.0, seite + PI) if rueckwaerts else seite
		else:
			blick = wohin
	if anschlag:
		blick = kopf.rotation.y + PI + clampf(angle_difference(kopf.rotation.y + PI, blick), -0.7, 0.7)
	if im_kopf() or anschlag or richtung.length() > 0.1:
		figur.rotation.y = lerp_angle(figur.rotation.y, blick, 1.0 - exp(-12.0 * delta))
	figur.bewegen(Vector2(velocity.x, velocity.z).length(), is_on_floor(), rueckwaerts, delta)


func _process(delta: float) -> void:
	var k := 1.0 - exp(-9.0 * delta)
	# Beim Rennen weitet sich der Blick und die Kamera fällt etwas zurück, beim Zielen bestimmt das Visier
	var eile := smoothstep(LAUFEN, RENNEN, Vector2(velocity.x, velocity.z).length())
	kamera.fov = lerpf(kamera.fov, visier if visier > 0.0 else lerpf(BLICK, BLICK_RENNEN, eile), 1.0 - exp(-(16.0 if visier > 0.0 else 6.0) * delta))
	kamera.position.y = -0.10 * figur.landung
	if visier > 0.0:
		k = 1.0 - exp(-20.0 * delta)
	arm.spring_length = lerpf(arm.spring_length, 0.0 if im_kopf() else abstand + 0.35 * eile, k)
	arm.position.x = lerpf(arm.position.x, 0.0 if im_kopf() else 0.45, k)
	if im_kopf() and arm.spring_length < 0.02:
		arm.spring_length = 0.0
	var verstecken := arm.get_hit_length() < 0.7
	if verstecken != nur_schatten:
		nur_schatten = verstecken
		for m in figur.find_children("*", "GeometryInstance3D", true, false):
			# Haare und Wimpern werfen sonst keinen Schatten, das soll danach wieder so sein
			if not m.has_meta("schatten"):
				m.set_meta("schatten", m.cast_shadow)
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY if verstecken else m.get_meta("schatten")
