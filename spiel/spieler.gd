extends CharacterBody3D
## Spieler zu Fuß, mit V zwischen Ego- und Verfolgerkamera umschaltbar.

## Tempo in m/s: mit Strg, normal, mit zweimal W. Im Haus ist bei IM_HAUS Schluss.
const LANGSAM := 2.0
const LAUFEN := 5.0
const RENNEN := 7.5
const IM_HAUS := 3.5
## Länge der Beine von der Hüfte bis zur Sohle, daraus ergibt sich, wie schnell sie schwingen müssen
const BEIN := 0.88
## Wie eckig die Beine schwingen: je größer, desto gleichmäßiger zieht der stehende Fuß nach hinten
const ZUG := 0.8
## Blickwinkel der Kamera, beim Rennen weiter
const BLICK := 68.0
const BLICK_RENNEN := 76.0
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
## Blickwinkel beim Zielen, setzt die Waffe. 0 heißt: es wird nicht gezielt
var visier := 0.0
## Waffe im Anschlag: Der Körper bleibt dem Ziel zugewandt. Setzt die Waffe
var anschlag := false
var rueckwaerts := false
var landung := 0.0
var neigung := 0.0
var fall := 0.0
var huefte := 0.0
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
	huefte = teile["Rumpf"].position.y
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
	kamera.fov = BLICK
	kamera.near = 0.06
	kamera.far = 6000.0  # bis zum Hainberg, siehe karte/skripte/umland.gd
	arm.add_child(kamera)
	kamera.make_current()
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _unhandled_input(event: InputEvent) -> void:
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
	return ego or drinnen or visier > 0.0


func _achse(minus: Key, plus: Key) -> float:
	return float(Input.is_physical_key_pressed(plus)) - float(Input.is_physical_key_pressed(minus))


func _physics_process(delta: float) -> void:
	var eingabe := Vector3(_achse(KEY_A, KEY_D), 0.0, _achse(KEY_W, KEY_S))
	var richtung := eingabe.normalized().rotated(Vector3.UP, kopf.rotation.y)
	# Gerannt wird, bis W losgelassen wird
	if not Input.is_physical_key_pressed(KEY_W) or visier > 0.0:
		rennt = false
	var tempo := LANGSAM if Input.is_physical_key_pressed(KEY_CTRL) else RENNEN if rennt else LAUFEN
	if drinnen or visier > 0.0:
		tempo = minf(tempo, IM_HAUS)
	var ziel := richtung * tempo
	var zug := 12.0 if is_on_floor() else 3.0
	velocity.x = lerpf(velocity.x, ziel.x, 1.0 - exp(-zug * delta))
	velocity.z = lerpf(velocity.z, ziel.z, 1.0 - exp(-zug * delta))
	if is_on_floor():
		if Input.is_physical_key_pressed(KEY_SPACE):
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
		landung = clampf(fall / 9.0, 0.0, 1.0)
	if global_position.y < -25.0:
		global_position = start
		velocity = Vector3.ZERO

	# Die Figur schaut nach +Z, deshalb atan2(x, z)
	var vorher := figur.rotation.y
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
	# In Kurven legt sich die Figur hinein, je schneller desto mehr
	var kurve := angle_difference(vorher, figur.rotation.y) / delta * Vector2(velocity.x, velocity.z).length()
	neigung = lerpf(neigung, clampf(-kurve * 0.008, -0.22, 0.22), 1.0 - exp(-8.0 * delta))
	_animieren(delta)


func _process(delta: float) -> void:
	var k := 1.0 - exp(-9.0 * delta)
	# Beim Rennen weitet sich der Blick und die Kamera fällt etwas zurück, beim Zielen bestimmt das Visier
	var eile := smoothstep(LAUFEN, RENNEN, Vector2(velocity.x, velocity.z).length())
	kamera.fov = lerpf(kamera.fov, visier if visier > 0.0 else lerpf(BLICK, BLICK_RENNEN, eile), 1.0 - exp(-(16.0 if visier > 0.0 else 6.0) * delta))
	kamera.position.y = -0.10 * landung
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


func _drehen(teil: String, winkel: float, k: float) -> void:
	var n: Node3D = teile[teil]
	if n:
		n.rotation.x = lerpf(n.rotation.x, winkel, k)


func _animieren(delta: float) -> void:
	var v := Vector2(velocity.x, velocity.z).length()
	var k := 1.0 - exp(-16.0 * delta)
	gesicht.steht = v < 0.1
	landung = move_toward(landung, 0.0, delta * 3.5)
	var rumpf: Node3D = teile["Rumpf"]
	# 0 = gehen, 1 = rennen
	var renn := clampf((v - LANGSAM) / (RENNEN - LANGSAM), 0.0, 1.0)
	var weite := lerpf(0.42, 1.0, renn) * clampf(v / LANGSAM, 0.0, 1.0)
	# Die Beine schwingen genau so schnell, dass der stehende Fuß am Boden bleibt
	var takt := v * asin(ZUG) / (ZUG * BEIN * maxf(weite, 0.12))
	schritt = fposmod(schritt + delta * takt * (-1.0 if rueckwaerts else 1.0), TAU)
	if not is_on_floor():
		_drehen("Bein_L", -0.9, k)
		_drehen("Bein_R", 0.35, k)
		_drehen("Knie_L", 1.2, k)
		_drehen("Knie_R", 0.7, k)
		_drehen("Arm_L", 0.5, k)
		_drehen("Arm_R", -0.7, k)
		rumpf.position.y = lerpf(rumpf.position.y, huefte, k)
		return
	var s := asin(ZUG * sin(schritt)) / asin(ZUG)
	var c := cos(schritt) * (-1.0 if rueckwaerts else 1.0)
	var vor := (0.04 + renn * 0.20) * minf(v, 1.0) * (-0.5 if rueckwaerts else 1.0)
	var hocke := landung * 0.7
	# Negativer Winkel schwingt nach vorn. Die Beine hängen am Rumpf und gleichen dessen Vorlage aus
	_drehen("Bein_L", -s * weite - vor - hocke, 1.0)
	_drehen("Bein_R", s * weite - vor - hocke, 1.0)
	_drehen("Knie_L", maxf(0.0, c) * weite * lerpf(1.3, 1.7, renn) + hocke * 2.0, 1.0)
	_drehen("Knie_R", maxf(0.0, -c) * weite * lerpf(1.3, 1.7, renn) + hocke * 2.0, 1.0)
	_drehen("Arm_L", s * weite * 0.85, k)
	_drehen("Arm_R", -s * weite * 0.85, k)
	_drehen("Ellbogen_L", -lerpf(0.15, 1.5, renn) + s * weite * 0.25, k)
	_drehen("Ellbogen_R", -lerpf(0.15, 1.5, renn) - s * weite * 0.25, k)
	_drehen("Rumpf", vor, k)
	rumpf.rotation.y = lerpf(rumpf.rotation.y, s * weite * 0.10, k)
	rumpf.rotation.z = neigung
	# Beim Gehen sinkt die Hüfte bei weitem Schritt, beim Rennen hebt der Körper dabei ab
	var hoch := lerpf(-0.07, 0.06, renn) * s * s * minf(v, 1.0) - BEIN * (1.0 - cos(hocke))
	rumpf.position.y = lerpf(rumpf.position.y, huefte + hoch, k)
