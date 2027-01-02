extends CharacterBody3D
## Spieler zu Fuß, mit V zwischen Ego- und Verfolgerkamera umschaltbar.

## Tempo in m/s: normal und mit zweimal W. Im Haus und beim Zielen ist bei IM_HAUS Schluss, geduckt bei Koerper.HOCKEN.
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
## Höhe der Augen über den Füßen
const AUGE := 1.68
## In der Hocke bleibt die Verfolgerkamera so hoch, damit man über seine Deckung schauen kann
const AUGE_VERFOLGER := 1.25
const ABSTAND := 3.4
## So steil darf der Boden sein, auf dem man läuft, in Grad: auf der Straße und auf Dächern. Die meisten Ziegeldächer haben 45 bis 55.
const STEIL := 48.0
const STEIL_DACH := 62.0

## Schneller Aufprall in m/s, ab dem man sich abrollt, das sind gut zwei Meter Fall
const ABROLLEN := 6.8
## Schneller fallend rudert die Figur mit den Armen
const TIEF := 5.5
## Tempo beim Abrollen und beim Absprung aus dem Fenster
const ROLLTEMPO := 5.5
const ABSPRUNG := 2.6
## Nach dem Fenster zieht es die Figur so viel stärker nach unten als sonst. Mit normaler Schwerkraft wirkt der Sprung lahm (Joshua).
const STURZ := 2.0

## Dafür ist die Bewegung am Fenster gemacht: Höhe der Fensterbank über den Füßen. Andere Höhen gleicht der Weg aus.
const BANKHOEHE := 0.83

## Tempo auf einer Leiter in m/s
const KLETTERN := 2.4

## So weit dreht man beim Aussteigen den Kopf zur Tür
const AUSBLICK := 1.15

## Der Sprung hat die Scheibe erreicht
signal scheibe_beruehrt(nr: int, ort: Vector3, richtung: Vector3)

var figur: Koerper
var kopf: Node3D
var arm: SpringArm3D
var kamera: Camera3D
var ego := false
## Solange das Menü offen ist, hört die Figur nicht auf Tasten und Maus
var gesperrt := false
## Vor dem Start und nach einem Treffer: umschauen ja, laufen und schießen nein. Setzt paintball.gd
var fest := false
## Hat die Gans in den Armen: keine Waffe, und Rennen geht nur so schnell
var traegt := false
const RENNEN_GANS := 6.4
## Läuft gerade ein Kunststück? "fenster", "abrollen", "aussteigen" oder "klettern", sonst leer. Solange hört die Figur auf keine Taste.
var kunst := ""
var kunst_zeit := 0.0
var _sprung := {}
var _fallzeit := 0.0
## Fällt gerade aus einem Fenster
var _stuerzt := false
## Im Haus ist es für die Verfolgerkamera zu eng, dort gilt immer die Ego-Ansicht
var drinnen := false
## Hat ein Dach unter den Füßen
var auf_dach := false
var start := Vector3.ZERO
var abstand := ABSTAND
var nur_schatten := false
## Will rennen: ab zweimal W, bis W losgelassen wird. Zielen und Schleichen bremsen nur, danach geht es gleich weiter
var rennt := false
var letztes_w := -DOPPELT
## Blickwinkel beim Zielen, setzt die Waffe. 0 heißt: es wird nicht gezielt
var visier := 0.0
## Waffe im Anschlag: Der Körper bleibt dem Ziel zugewandt. Setzt die Waffe
var anschlag := false
var rueckwaerts := false
## Geduckt schleichen, solange Shift gehalten wird. Zum Zielen und Schießen kommt die Figur von selbst höher.
var hockt := false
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
	floor_max_angle = deg_to_rad(STEIL)
	collision_mask = Daecher.FEST
	floor_snap_length = 0.4

	figur = Koerper.new()
	add_child(figur)

	kopf = Node3D.new()
	kopf.position.y = AUGE
	add_child(kopf)
	arm = SpringArm3D.new()
	var kugel := SphereShape3D.new()
	kugel.radius = 0.2
	arm.shape = kugel
	arm.margin = 0.05
	arm.collision_mask = Daecher.FEST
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
	elif event is InputEventPanGesture:   # zwei Finger auf dem Trackpad (Mac). Godot 4.8 meldet jede Geste doppelt
		abstand = clampf(abstand + event.delta.y * 0.005, 1.8, 6.0)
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
	return not figur.liegt and (kunst == "aussteigen" or ego or drinnen or visier > 0.0)


func _taste(k: Key) -> bool:
	return not gesperrt and not fest and Input.is_physical_key_pressed(k)


func _achse(minus: Key, plus: Key) -> float:
	return float(_taste(plus)) - float(_taste(minus))


## Springt aus einem Fenster, a kommt von karte.ausstieg()
func hinausspringen(a: Dictionary) -> void:
	if fest or kunst != "" or a.is_empty():
		return
	_sprung = a.duplicate()
	_sprung.von = global_position
	# Draußen hängen die Füße so weit unter der Bank wie in der Bewegung, aber nie im Boden
	var ende: Vector3 = a.draussen
	ende.y = a.bank.y - BANKHOEHE
	var frage := PhysicsRayQueryParameters3D.create(a.draussen + Vector3.UP * 0.3, ende, Daecher.FEST, [get_rid()])
	var t := get_world_3d().direct_space_state.intersect_ray(frage)
	if t:
		ende.y = t.position.y + 0.02
	_sprung.ende = ende
	kunst = "fenster"
	hockt = false
	kunst_zeit = 0.0
	rennt = false


## Steigt aus der Kutsche: vom Sitz über den Tritt auf die Straße. seite 1 heißt, die Tür liegt rechts.
func aussteigen(sitz: Vector3, tritt: Vector3, ziel: Vector3, seite: float) -> void:
	_sprung = {"von": sitz, "tritt": tritt, "ziel": ziel, "seite": seite, "dreh": 1.0}
	kunst = "aussteigen"
	hockt = false
	kunst_zeit = 0.0
	kopf.rotation.y -= seite * AUSBLICK
	global_position = sitz
	figur.rotation.y = kopf.rotation.y + PI


func _aus_der_kutsche(delta: float) -> void:
	kunst_zeit += delta
	var t := kunst_zeit / Koerper.DAUER.aussteigen as float
	if t < 0.65:
		global_position = (_sprung.von as Vector3).lerp(_sprung.tritt, smoothstep(0.25, 0.65, t))
		global_position.y = lerpf(_sprung.von.y, _sprung.tritt.y, smoothstep(0.45, 0.65, t))
	else:
		var a := smoothstep(0.65, 1.0, t)
		global_position = (_sprung.tritt as Vector3).lerp(_sprung.ziel, a)
	# Erst schaut man zur Tür hinaus, dann die Straße entlang. Die Maus darf dabei mitdrehen.
	var dreh := 1.0 - smoothstep(0.45, 0.95, t)
	kopf.rotation.y += _sprung.seite * AUSBLICK * (_sprung.dreh - dreh)
	_sprung.dreh = dreh
	velocity = Vector3.ZERO
	figur.rotation.y = lerp_angle(figur.rotation.y, kopf.rotation.y + PI, 1.0 - exp(-10.0 * delta))
	figur.bewegen(1.2 if t > 0.3 else 0.0, true, false, delta)
	figur.kunststueck("aussteigen", minf(t, 1.0))
	if t >= 1.0:
		kunst = ""
		fall = 0.0


## Klettert eine Leiter hinauf, l kommt von karte.leiter()
func hochklettern(l: Array) -> void:
	if fest or kunst != "" or l.is_empty():
		return
	var hin: Vector3 = (l[1] - l[0]) * Vector3(1, 0, 1)
	hin = hin.normalized()
	_sprung = {"von": global_position, "fuss": l[0], "kante": (l[1] as Vector3) - hin * 0.35 + Vector3.UP * 0.1, "ziel": (l[2] as Vector3) + Vector3.UP * 0.1, "hin": hin}
	kunst = "klettern"
	hockt = false
	kunst_zeit = 0.0
	rennt = false


## Erst an den Fuß der Leiter, dann hinauf, zuletzt über die Kante aufs Dach
func _die_leiter_hinauf(delta: float) -> void:
	kunst_zeit += delta
	var t := kunst_zeit - 0.2
	var hoch: float = (_sprung.kante as Vector3).distance_to(_sprung.fuss) / KLETTERN
	if t < 0.0:
		global_position = (_sprung.von as Vector3).lerp(_sprung.fuss, smoothstep(-0.2, 0.0, t))
	elif t < hoch:
		global_position = (_sprung.fuss as Vector3).lerp(_sprung.kante, t / hoch)
	else:
		global_position = (_sprung.kante as Vector3).lerp(_sprung.ziel, minf((t - hoch) / 0.4, 1.0))
	velocity = Vector3.ZERO
	figur.rotation.y = lerp_angle(figur.rotation.y, atan2(_sprung.hin.x, _sprung.hin.z), 1.0 - exp(-14.0 * delta))
	figur.bewegen(KLETTERN, true, false, delta)
	figur.kunststueck("")
	if t >= hoch + 0.4:
		kunst = ""
		fall = 0.0


## Bricht ein Kunststück ab, zum Beispiel beim Neustart
func aufhoeren() -> void:
	kunst = ""
	hockt = false
	fall = 0.0
	_stuerzt = false
	figur.kunststueck("")


## Auf die Fensterbank, hindurch und hinaus. Die Öffnung ist für die Kollision zu, deshalb wird die Figur geführt.
func _durchs_fenster(delta: float) -> void:
	kunst_zeit += delta
	var t := kunst_zeit / Koerper.DAUER.fenster as float
	var aus: Vector3 = _sprung.aus
	var bank: Vector3 = _sprung.bank
	if not _sprung.has("durch") and t > 0.27:
		_sprung.durch = true
		scheibe_beruehrt.emit(_sprung.nr, bank + Vector3.UP * 0.55, aus)
	# Bei der Hälfte ist die Figur genau im Fenster. Hochziehen und Ducken stecken in der Bewegung.
	var ende: Vector3 = _sprung.ende
	var weit := (ende - bank).dot(aus)
	var ort := bank + aus * (1.2 * (t - 0.5) if t < 0.5 else weit * minf(2.0 * t - 1.0, 1.0))
	ort = (_sprung.von as Vector3).lerp(ort, smoothstep(0.0, 0.3, t))
	ort.y = lerpf(_sprung.von.y, bank.y - BANKHOEHE, smoothstep(0.1, 0.36, t))
	ort.y = lerpf(ort.y, ende.y, smoothstep(0.65, 1.0, t))
	global_position = ort
	velocity = aus * ABSPRUNG
	figur.rotation.y = lerp_angle(figur.rotation.y, atan2(aus.x, aus.z), 1.0 - exp(-14.0 * delta))
	figur.bewegen(0.0, true, false, delta)
	figur.kunststueck("fenster", minf(t, 1.0))
	if t >= 1.0:
		kunst = ""
		fall = 0.0
		velocity = aus * ABSPRUNG + Vector3.DOWN
		_stuerzt = true


## Auf Dächern geht es steiler hinauf als auf der Straße, und bergauf so schnell wie bergab
func _dach_pruefen() -> void:
	auf_dach = Daecher.darunter(get_world_3d().direct_space_state, global_position, 1.5, [get_rid()])
	floor_max_angle = deg_to_rad(STEIL_DACH if auf_dach else STEIL)
	floor_constant_speed = auf_dach


func _physics_process(delta: float) -> void:
	# In der Luft duckt sie sich nicht neu, so richtet Springen auf
	hockt = _taste(KEY_SHIFT) and kunst == "" and (hockt or is_on_floor())
	if kunst == "fenster":
		_durchs_fenster(delta)
		return
	if kunst == "aussteigen":
		_aus_der_kutsche(delta)
		return
	if kunst == "klettern":
		_die_leiter_hinauf(delta)
		return
	var eingabe := Vector3(_achse(KEY_A, KEY_D), 0.0, _achse(KEY_W, KEY_S))
	var richtung := eingabe.normalized().rotated(Vector3.UP, kopf.rotation.y)
	# Gerannt wird, bis W losgelassen wird
	if not _taste(KEY_W):
		rennt = false
	var tempo := (RENNEN_GANS if traegt else RENNEN) if rennt else LAUFEN
	if drinnen or visier > 0.0:
		tempo = minf(tempo, IM_HAUS)
	if hockt:
		tempo = minf(tempo, Koerper.HOCKEN)
	var ziel := richtung * tempo
	if kunst == "abrollen":
		kunst_zeit += delta
		richtung = Vector3(sin(figur.rotation.y), 0.0, cos(figur.rotation.y))
		ziel = richtung * ROLLTEMPO
		if kunst_zeit >= Koerper.DAUER.abrollen or fest:
			kunst = ""
	# Beim Sturz aus dem Fenster behält sie ihren Schwung
	var zug := 12.0 if is_on_floor() else 0.5 if _stuerzt else 3.0
	velocity.x = lerpf(velocity.x, ziel.x, 1.0 - exp(-zug * delta))
	velocity.z = lerpf(velocity.z, ziel.z, 1.0 - exp(-zug * delta))
	if is_on_floor():
		if _taste(KEY_SPACE) and kunst == "":
			velocity.y = SPRUNG
			hockt = false
	else:
		velocity.y -= schwerkraft * (STURZ if _stuerzt else 1.0) * delta
	var in_der_luft := not is_on_floor()
	if in_der_luft:
		# Umgerechnet auf normale Schwerkraft, damit für das Abrollen nur die Höhe zählt
		fall = -velocity.y / (sqrt(STURZ) if _stuerzt else 1.0)
	_dach_pruefen()
	var ort := global_position
	move_and_slide()
	# Steckt die Figur durch Rundung einen Hauch im Boden, lässt Godot sie nicht weiter: ein wenig anheben
	if is_on_floor() and not is_on_wall() and Vector2(velocity.x, velocity.z).length() > 0.5 and ort.distance_to(global_position) < 0.0005:
		global_position.y += 0.003
	# Dasselbe an einer Wand: Sonst klebt sie dort und fällt in der Luft nicht einmal mehr herunter
	elif is_on_wall() and velocity.length() > 0.5 and ort.distance_to(global_position) < 0.0005:
		global_position += get_wall_normal() * 0.003
	if in_der_luft and is_on_floor():
		_stuerzt = false
		if fall > ABROLLEN and not fest:
			kunst = "abrollen"
			kunst_zeit = 0.0
			var flach := Vector3(velocity.x, 0.0, velocity.z)
			if flach.length() > 0.5:
				figur.rotation.y = atan2(flach.x, flach.z)
		else:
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
	if kunst == "" and (im_kopf() or anschlag or richtung.length() > 0.1):
		figur.rotation.y = lerp_angle(figur.rotation.y, blick, 1.0 - exp(-12.0 * delta))
	figur.bewegen(Vector2(velocity.x, velocity.z).length(), is_on_floor(), rueckwaerts, delta, hockt)
	if kunst == "abrollen":
		figur.kunststueck(kunst, kunst_zeit / Koerper.DAUER.abrollen)
	elif not is_on_floor() and velocity.y < -TIEF:
		_fallzeit += delta
		figur.kunststueck("fallen", _fallzeit)
	else:
		figur.kunststueck("")


func _process(delta: float) -> void:
	var k := 1.0 - exp(-9.0 * delta)
	# Beim Rennen weitet sich der Blick und die Kamera fällt etwas zurück, beim Zielen bestimmt das Visier
	var eile := smoothstep(LAUFEN, RENNEN, Vector2(velocity.x, velocity.z).length())
	kamera.fov = lerpf(kamera.fov, visier if visier > 0.0 else lerpf(BLICK, BLICK_RENNEN, eile), 1.0 - exp(-(16.0 if visier > 0.0 else 6.0) * delta))
	kamera.position.y = -0.10 * figur.landung
	# Durchs Fenster und beim Abrollen geht der Kopf hinunter
	var tief := 0.0
	if Koerper.DAUER.has(kunst):
		var t: float = kunst_zeit / Koerper.DAUER[kunst]
		tief = smoothstep(0.0, 0.3, t) * (1.0 - smoothstep(0.75, 1.0, t)) if kunst == "abrollen" else 0.0
		if kunst == "aussteigen":
			tief = 0.7 * (1.0 - smoothstep(0.35, 0.75, t))
	var auge := AUGE
	if hockt and kunst == "":
		auge = Koerper.geduckt(Vector2(velocity.x, velocity.z).length(), anschlag).y if im_kopf() else AUGE_VERFOLGER
	kopf.position.y = lerpf(kopf.position.y, auge - tief * (1.0 if kunst == "abrollen" else 0.85), 1.0 - exp(-18.0 * delta))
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
