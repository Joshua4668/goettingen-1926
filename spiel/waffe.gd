class_name Waffe
extends Node3D
## Alte Maschinenpistole mit Trommelmagazin, die nur Farbe verschießt. Kind des Spielers.
## Kümmert sich um Abzug, Zielen, Haltung und Fadenkreuz. Den Schuss selbst meldet sie nur, siehe welt.gd.

signal geschossen(ort: Vector3, richtung: Vector3, farbe: Color, start: int, streuung: float)
## Klick, Trommel raus, Trommel rein, Durchladen. Die Namen stehen in klang.gd.
signal geraeusch(name_: String)

## Sekunden zwischen zwei Schüssen
const TAKT := 0.1
## Schuss in einer Trommel. Trommeln hat man beliebig viele, das Wechseln kostet nur Zeit.
const TROMMEL := 50
const LADEZEIT := 2.45
## Wann beim Nachladen was zu hören ist, in Sekunden
const LADETON := {"trommel_raus": 0.40, "trommel_rein": 1.45, "spannen": 1.87}
## Streuung in Grad: beim ersten Schuss und nach langem Dauerfeuer
const STREUUNG := Vector2(0.7, 3.0)
const STREUUNG_ZIEL := Vector2(0.1, 0.9)
const BLICK_ZIEL := 42.0
const WEITE := 250.0
## Zimmerlampen beleuchten nur diese Render-Ebene, siehe karte/skripte/innen.gd
const EBENE_ZIMMER := 2
## Nur auf dieser Render-Ebene wirkt das schwache Licht an der Kamera. Ohne es wäre die Waffe im Gegenlicht und nachts ein schwarzer Klotz.
const EBENE_EGO := 1 << 10
const LICHT := 0.11
## Das Modell mit Händen baut spiel/werkstatt/waffe.py, diese Maße müssen dazu passen. Ursprung ist der hintere Griff, der Lauf zeigt nach -z.
const MODELL := preload("res://spiel/waffe.glb")
## Höhe von Kimme und Korn über dem Griff
const VISIER := 0.117
const MUENDUNG := Vector3(0.0, 0.078, -0.482)
const GRIFF := Vector3(0.0, -0.03, 0.072)
const GRIFF_VORN := Vector3(0.0, -0.02, -0.260)
## Weg der linken Hand vom vorderen Griff zum Rand der Trommel und zum Spannknopf
const ZUR_TROMMEL := Vector3(-0.065, -0.077, 0.157)
const ZUM_KNOPF := Vector3(-0.025, 0.118, 0.190)
## Lage vor der Kamera, aus der Hüfte und beim Zielen
const LAGE_HUEFTE := Vector3(0.15, -0.21, -0.40)
const LAGE_ZIEL := Vector3(0.0, -VISIER, -0.31)

## Haut und Ärmel in der Ego-Ansicht, passend zur Figur jeder Farbe in Netz.FARBEN
const HAENDE := [["daa187", "473e38"], ["daa187", "606363"], ["daa187", "6f4d38"], ["8f5f57", "313343"]]

var spieler: CharacterBody3D
var farbe := Color("0fa3b1")
var abzug := false
var zielt := false
## Wie weit die Waffe am Auge ist und wie heiß sie ist, beides 0 bis 1
var zielen := 0.0
var hitze := 0.0
var schuesse := 0
var magazin := TROMMEL
var laedt := false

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
var _licht: OmniLight3D
var _ebenen := 0
## Sekunden seit Beginn des Nachladens, unter null zögert die Hand noch
var _lade := 0.0
## Bewegliche Teile der Waffe vor der Kamera und der in der Hand
var _teile: Array[Dictionary] = []


func _ready() -> void:
	_vorn = MODELL.instantiate()
	spieler.kamera.add_child(_vorn)
	_vorn.position = LAGE_HUEFTE
	for m: GeometryInstance3D in _vorn.find_children("*", "GeometryInstance3D", true, false):
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_licht = OmniLight3D.new()
	_licht.light_color = Color(0.80, 0.88, 1.0)
	_licht.omni_range = 1.6
	_licht.light_cull_mask = EBENE_EGO
	_licht.position = Vector3(-0.30, 0.30, 0.10)
	spieler.kamera.add_child(_licht)
	_hand = fuer_figur()
	spieler.figur.add_child(_hand)
	for w: Node3D in [_vorn, _hand]:
		_wolke.append(farbwolke(w, farbe))
		_teile.append({"trommel": w.get_node("Trommel"), "knopf": w.get_node("Spanner"), "hand": w.get_node_or_null("HandL")})
	_haende_faerben()
	var ebene := CanvasLayer.new()
	add_child(ebene)
	_kreuz = Control.new()
	_kreuz.set_anchors_preset(Control.PRESET_FULL_RECT)
	_kreuz.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_kreuz.draw.connect(_kreuz_malen)
	ebene.add_child(_kreuz)


## Die Waffe, wie sie eine Figur in den Händen trägt. Hände und Ärmel im Modell gehören nur zur Ego-Ansicht, von außen greift die Figur selbst zu.
static func fuer_figur() -> Node3D:
	var w: Node3D = MODELL.instantiate()
	w.get_node("HandL").free()
	w.get_node("HandR").free()
	return w


## Farbe der Kugeln und des Nebels vor der Mündung
func faerben(neu: Color) -> void:
	farbe = neu
	for w in _wolke:
		(w.material_override as StandardMaterial3D).albedo_color = Color(neu, 0.4)
	_haende_faerben()


func _haende_faerben() -> void:
	var farben: Array = HAENDE[maxi(Netz.FARBEN.find(farbe), 0)]
	for n: String in ["HandL", "HandR"]:
		var hand: MeshInstance3D = _vorn.get_node(n)
		for i in 2:
			var stoff: BaseMaterial3D = hand.mesh.surface_get_material(i).duplicate()
			stoff.albedo_color = Color(farben[i])
			hand.set_surface_override_material(i, stoff)


func _maus_gefangen() -> bool:
	return Input.mouse_mode == Input.MOUSE_MODE_CAPTURED


## Godot fragt Kinder vor ihren Eltern. Beim Klick, der die Maus erst einfängt, ist sie hier also noch frei, und es fällt kein Schuss.
func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.physical_keycode == KEY_R and event.pressed and not event.echo and _maus_gefangen():
		nachladen()
	# Auf dem Trackpad lassen sich nicht zwei Maustasten zugleich halten, deshalb zielt auf dem Mac auch Q
	if event is InputEventKey and event.physical_keycode == KEY_Q and not event.echo and (_maus_gefangen() or not event.pressed) and OS.has_feature("macos"):
		zielt = event.pressed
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
	if spieler.fest or spieler.traegt or spieler.kunst != "":
		_klick = false
		return
	if laedt:
		_klick = false
		_laden(delta)
	elif (abzug or _klick) and _warten < 0.001:
		_klick = false
		if magazin > 0:
			_warten = TAKT
			_schiessen()
		else:
			geraeusch.emit("leer")
			nachladen(0.3)
	elif _seit_schuss > TAKT * 1.5:
		hitze = maxf(hitze - delta * 2.5, 0.0)


## Neue Trommel einsetzen, auf Wunsch mit R oder von selbst, wenn die alte leer ist
func nachladen(zoegern := 0.0) -> void:
	if laedt or magazin == TROMMEL:
		return
	laedt = true
	_lade = -zoegern


## Volle Trommel nach einem Neustart
func voll() -> void:
	laedt = false
	magazin = TROMMEL
	hitze = 0.0


func _laden(delta: float) -> void:
	var vorher := _lade
	_lade += delta
	for ton: String in LADETON:
		if vorher < LADETON[ton] and _lade >= LADETON[ton]:
			geraeusch.emit(ton)
	if _lade >= LADEZEIT:
		laedt = false
		magazin = TROMMEL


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
	magazin = maxi(magazin - 1, 0)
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


## Gezielt wird durch Fensterscheiben hindurch. Mit nur_kaputte halten heile Scheiben auf.
func _strahl(von: Vector3, nach: Vector3, nur_kaputte := false) -> Dictionary:
	var frage := PhysicsRayQueryParameters3D.create(von, nach)
	frage.exclude = [spieler.get_rid()]
	return Scheiben.strahl(get_world_3d().direct_space_state, frage, [], nur_kaputte)


func _process(delta: float) -> void:
	if not _maus_gefangen() and DisplayServer.get_name() != "headless":
		loslassen()
	# Beim Nachladen kommt die Waffe vom Auge herunter
	var visiert: bool = zielt and not laedt and not spieler.fest and not spieler.traegt and spieler.kunst == ""
	spieler.visier = BLICK_ZIEL if visiert else 0.0
	# In der Hocke lädt man unten nach, zum Schießen kommt man hoch
	var bereit: bool = zielt or abzug or _seit_schuss < 1.2
	spieler.anschlag = not spieler.fest and not spieler.traegt and spieler.kunst == "" and (bereit and not laedt if spieler.hockt else bereit or laedt)
	# Erst wenn die Kamera im Kopf angekommen ist, geht die Waffe ans Auge
	zielen = move_toward(zielen, 1.0 if visiert and spieler.nur_schatten else 0.0, delta / 0.16)
	_heben = move_toward(_heben, 1.0 if spieler.anschlag else 0.0, delta / 0.12)
	_stoss = lerpf(_stoss, 0.0, 1.0 - exp(-22.0 * delta))
	for w in _wolke:
		w.visible = _seit_schuss < 0.045
	_vorn.visible = spieler.nur_schatten and not spieler.traegt
	_hand.visible = not spieler.traegt
	_licht.visible = _vorn.visible
	# Nachts ist das ganze Bild stärker belichtet, das Licht an der Waffe soll dabei nicht mitwachsen
	var umwelt := get_world_3d().environment
	_licht.light_energy = LICHT / (umwelt.tonemap_exposure if umwelt else 1.0)
	var ebenen := Kleckse.EBENE_FIGUREN | EBENE_EGO | (EBENE_ZIMMER if spieler.drinnen else 0)
	if _ebenen != ebenen:
		_ebenen = ebenen
		for m: GeometryInstance3D in _vorn.find_children("*", "GeometryInstance3D", true, false):
			m.layers = ebenen
	for t in _teile:
		_teile_stellen(t)
	if _vorn.visible:
		_vor_der_kamera(delta)
	spieler.figur.waffe_halten(_hand, spieler.kopf.rotation, _heben, zielen, _stoss, _weg_hand())
	if spieler.traegt:
		spieler.figur.unterm_arm()
	_kreuz.visible = _maus_gefangen() and zielen < 0.5 and not spieler.traegt
	_kreuz.queue_redraw()


func _vor_der_kamera(delta: float) -> void:
	var z := smoothstep(0.0, 1.0, zielen)
	var tempo := Vector2(spieler.velocity.x, spieler.velocity.z).length()
	_wippen += delta * tempo * 2.2
	var weg := minf(tempo / 5.0, 1.2) * (1.0 - z * 0.85) * float(spieler.is_on_floor())
	var kamera: Camera3D = spieler.kamera
	# Dicht vor einer Wand wird die Waffe zurückgezogen, damit der Lauf nicht hineinragt
	var t := _strahl(kamera.global_position, kamera.global_position - kamera.global_basis.z * 0.95, true)
	var nah := 0.0 if t.is_empty() else 0.95 - kamera.global_position.distance_to(t.position)
	_wand = lerpf(_wand, nah, 1.0 - exp(-18.0 * delta))
	_vorn.position = LAGE_HUEFTE.lerp(LAGE_ZIEL, z) + Vector3(
		sin(_wippen) * 0.012 * weg, -absf(cos(_wippen)) * 0.012 * weg, _stoss * lerpf(0.045, 0.022, z) + minf(_wand, 0.45))
	# Beim Rennen hängt sie quer vor dem Körper
	var quer := 1.0 - _heben if spieler.rennt else 0.0
	_vorn.rotation = Vector3(_stoss * lerpf(0.05, 0.006, z) - quer * 0.25, quer * 0.7 + (1.0 - z) * 0.04, quer * 0.3)
	# Beim Nachladen kippt sie nach links, damit man die Trommel sieht
	var kippen := _phase(0.0, 0.3) - _phase(2.1, LADEZEIT)
	_vorn.position += Vector3(-0.05, 0.08, 0.0) * kippen
	_vorn.rotation += Vector3(0.20, -0.20, -0.40) * kippen


## Wie weit ein Abschnitt des Nachladens ist, 0 bis 1
func _phase(von: float, bis: float) -> float:
	return smoothstep(von, bis, _lade) if laedt else 0.0


func _weg_trommel() -> Vector3:
	var weg := _phase(0.44, 0.85) - _phase(1.12, 1.55)
	return Vector3(-0.10 * weg * weg, -0.45 * weg, 0.0)


## Nach hinten gezogen beim Durchladen, bei jedem Schuss zuckt er kurz
func _weg_knopf() -> Vector3:
	return Vector3(0.0, 0.0, maxf(0.05 * (_phase(1.93, 2.01) - _phase(2.11, 2.15)), 0.035 * _stoss))


## Wohin sich die linke Hand vom vorderen Griff aus bewegt
func _weg_hand() -> Vector3:
	var an_trommel := _phase(0.10, 0.36) - _phase(1.60, 1.86)
	var am_knopf := _phase(1.60, 1.86) - _phase(2.15, LADEZEIT)
	return ZUR_TROMMEL * an_trommel + _weg_trommel() + ZUM_KNOPF * am_knopf + _weg_knopf() * am_knopf + Vector3(-0.10, 0.0, 0.0) * an_trommel * am_knopf * 4.0


func _teile_stellen(t: Dictionary) -> void:
	t.trommel.position = _weg_trommel()
	t.knopf.position = _weg_knopf()
	if t.hand:
		var am_knopf := _phase(1.60, 1.86) - _phase(2.15, LADEZEIT)
		# Der Arm soll immer von unten ins Bild kommen, nicht quer davor
		var b := Basis(Vector3.UP, -0.3 * am_knopf) * Basis(Vector3.RIGHT, -0.6 * am_knopf) * Basis(Vector3.BACK, 0.7 * (_phase(0.10, 0.36) - _phase(1.60, 1.86)) + 1.2 * am_knopf)
		t.hand.transform = Transform3D(b, GRIFF_VORN + _weg_hand() - b * GRIFF_VORN)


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


## Kurzer Farbnebel vor der Mündung
static func farbwolke(w: Node3D, farbe_: Color) -> MeshInstance3D:
	var stoff := StandardMaterial3D.new()
	stoff.albedo_color = Color(farbe_, 0.4)
	stoff.roughness = 0.9
	stoff.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	var form := SphereMesh.new()
	form.radius = 0.5
	form.height = 1.0
	form.radial_segments = 8
	form.rings = 4
	var t := MeshInstance3D.new()
	t.mesh = form
	t.material_override = stoff
	t.position = MUENDUNG + Vector3(0.0, 0.0, -0.045)
	t.scale = Vector3(0.05, 0.065, 0.10)
	t.visible = false
	t.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	w.add_child(t)
	return t
