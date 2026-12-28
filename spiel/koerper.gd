class_name Koerper
extends Node3D
## Die sichtbare Spielfigur: Skelett, Bewegungen und die Hände an der Waffe.
## Benutzt vom eigenen Spieler (spieler.gd) und von Mitspielern im Netz (mitspieler.gd), damit sich alle gleich bewegen.
## Die Bewegungen stecken in spieler.glb und werden mit Godots AnimationTree überblendet. Hier steht nur, wann welche läuft.

## Ein Fuß setzt auf oder die Figur landet. weit sagt, wie viele Meter weit man das hört
signal aufgetreten(weit: float)

## Tempo in m/s zwischen Gehen und Rennen
const LANGSAM := 2.0
const RENNEN := 7.5
## So schnell geht man geduckt
const HOCKEN := 1.7
## So viele Meter weit hört man die Schritte beim langsamen Gehen, Laufen und Rennen, dazwischen gleitend. Und geduckt.
const HOERWEITE := [[2.0, 8.0], [5.0, 25.0], [7.5, 45.0]]
const HOERWEITE_GEDUCKT := 3.0
## Höhe von Scheitel und Augen in Metern: ganz klein in der Hocke, im Hockgang und kniend beim Zielen
const KLEIN := {"hocken": Vector2(0.88, 0.72), "hockgang": Vector2(1.16, 1.0), "knien": Vector2(1.33, 1.19)}
## So viele Meter schafft ein Doppelschritt in jeder Gangart. Daraus ergibt sich, wie schnell die Beine laufen müssen
const WEITE := {"Gehen": 1.29, "Rennen": 2.83, "Sprint": 4.0, "Hockgang": 1.3}
## Wie lange ein Kunststück dauert, in Sekunden. Danach richten sich Spieler und Mitspieler.
const DAUER := {"fenster": 0.9, "abrollen": 0.8, "aussteigen": 1.5}
const UMFALLEN := 0.8
## So lange steht die Figur, bis sie sich die Waffe lässig über die Schulter wirft
const GEDULD := 6.0
## Im Schatten der Häuser wäre die dunkle Kleidung sonst fast schwarz
const HELLER := Color(1.35, 1.35, 1.35)
const ORDNER := "res://figuren/spieler/"
## Figur zu jeder Farbe in Netz.FARBEN, passend zur Weste: türkis, gelb, rot, violett
const FIGUR := [1, 3, 2, 4]
## Jede Bewegung liegt über den vorigen, was weiter hinten steht, verdeckt sie
const SCHICHTEN := ["Gehen", "Rennen", "Sprint", "Hockgang", "Hocken", "Knien", "Zielen", "Laessig", "Schultern", "Oberkoerper", "Fallen", "Fenster", "Abrollen", "Aussteigen", "Umfallen"]
const KUNST := ["fenster", "abrollen", "aussteigen"]
const RUECKEN := ["Spine", "Chest", "UpperChest"]
const ARME := ["LeftUpperArm", "LeftLowerArm", "LeftHand", "RightUpperArm", "RightLowerArm", "RightHand"]
## Lage der Waffe in der rechten Hand, in allen Bewegungen gleich (spielfigur_neu/LIESMICH.md)
const IN_DER_HAND := Transform3D(Vector3(1.0507, -0.3848, -0.0485), Vector3(-0.0223, -0.1997, 1.1018), Vector3(-0.3872, -1.0327, -0.1950), Vector3(0.0030, 0.1701, 0.0528))

## Die Gans unter dem linken Arm, gemessen von der Brust, und in der Ego-Ansicht von der Kamera. Und wo die Hand an ihr liegt, von ihren Füßen gemessen
const GANS := Vector3(0.21, -0.55, 0.03)
const GANS_DREH := Vector3(-0.12, PI - 0.06, 0.0)
const GANS_EGO := Transform3D(Vector3(0.9801, 0.0, -0.1987), Vector3(0.0, 1.0, 0.0), Vector3(0.1987, 0.0, 0.9801), Vector3(-0.34, -0.84, -0.48))
const HAND_GANS := Vector3(-0.175, 0.20, -0.13)

## Körperteile zum Anhängen und Nachmessen: Rumpf und Kopf
var teile := {}
## Wie weit die Figur nach einem Sprung noch in den Knien steckt, 1 bis 0
var landung := 0.0
## Getroffen und am Boden
var liegt := false
## Wo die Gans ist, wenn die Figur sie trägt, setzt unterm_arm()
var gans := Transform3D.IDENTITY
## Welche der vier Figuren es ist, 1 bis 4
var figur := 0
var _modell: Node3D
var _skelett: Skeleton3D
var _haut: MeshInstance3D
var _baum := AnimationTree.new()
var _knochen := {}
var _laenge := {}
var _flecken: Array[Decal] = []
## Wie stark jede Schicht gerade wirkt und bei welcher Sekunde sie steht
var _staerke := {}
var _zeit := {}
var _kunst := ""
var _anteil := 0.0
var _v := 0.0
var _schritt := 0.0
var _neigung := 0.0
var _dreh := PI
var _uhr := 0.0
var _still := 0.0
var _heben := 0.0
## Wie weit die Figur in der Hocke ist, 0 bis 1
var _hocke := 0.0
var _gefallen := 0.0
## Drehung von Rücken und Armen, wie die Bewegung sie vorgibt, bevor sie sich zum Ziel drehen
var _vorgabe := {}
## Beim Zielen geradeaus: Drehung der Brust und Lage der linken Hand an der Waffe
static var _brust := Basis.IDENTITY
static var _links := Transform3D.IDENTITY
static var _gemessen := false
static var _stoffe := {}


func _init() -> void:
	_modell = (load(ORDNER + "spieler.glb") as PackedScene).instantiate()
	add_child(_modell)
	rotation.y = PI
	_skelett = _modell.find_child("Skeleton3D", true, false)
	_haut = _modell.find_child("Koerper", true, false)
	for i in _skelett.get_bone_count():
		_knochen[_skelett.get_bone_name(i)] = i
	for t: Array in [["Rumpf", "Chest"], ["Kopf", "Head"]]:
		var halter := BoneAttachment3D.new()
		halter.name = t[0]
		_skelett.add_child(halter)
		halter.bone_name = t[1]
		teile[t[0]] = halter
	_baum_bauen()
	hemd()


func _baum_bauen() -> void:
	var spieler: AnimationPlayer = _modell.find_child("AnimationPlayer", true, false)
	var plan := AnimationNodeBlendTree.new()
	_schicht(plan, spieler, "Stehen", "Stehen")
	var unten := "Zeit_Stehen"
	for s: String in SCHICHTEN:
		_schicht(plan, spieler, s, "Zielen" if s == "Oberkoerper" else s)
		var misch := AnimationNodeBlend2.new()
		if s == "Oberkoerper":
			# Beim Laufen und Zielen kommen nur Rücken, Kopf und Arme vom Zielen
			misch.filter_enabled = true
			for i in _skelett.get_bone_count():
				if _unter(i, _knochen["Spine"]):
					misch.set_filter_path(NodePath("%s:%s" % [_modell.get_path_to(_skelett), _skelett.get_bone_name(i)]), true)
		plan.add_node("Misch_" + s, misch)
		plan.connect_node("Misch_" + s, 0, unten)
		plan.connect_node("Misch_" + s, 1, "Zeit_" + s)
		unten = "Misch_" + s
		_staerke[s] = 0.0
	plan.connect_node("output", 0, unten)
	_baum.tree_root = plan
	_baum.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	_modell.add_child(_baum)
	_baum.anim_player = _baum.get_path_to(spieler)
	_baum.active = true


func _schicht(plan: AnimationNodeBlendTree, spieler: AnimationPlayer, name_: String, bewegung: String) -> void:
	var a := AnimationNodeAnimation.new()
	a.animation = bewegung
	plan.add_node("Film_" + name_, a)
	plan.add_node("Zeit_" + name_, AnimationNodeTimeSeek.new())
	plan.connect_node("Zeit_" + name_, 0, "Film_" + name_)
	_laenge[name_] = spieler.get_animation(bewegung).length
	_zeit[name_] = 0.0


func _unter(i: int, oben: int) -> bool:
	while i >= 0:
		if i == oben:
			return true
		i = _skelett.get_bone_parent(i)
	return false


func _ready() -> void:
	if not _gemessen:
		_gemessen = true
		_staerke["Zielen"] = 1.0
		_abspielen()
		_brust = _lage("UpperChest").basis.orthonormalized()
		_links = (_lage("RightHand") * IN_DER_HAND).affine_inverse() * _lage("LeftHand")
		_staerke["Zielen"] = 0.0
	_abspielen()


## Die Figur in der Farbe des Spielers. Ohne Angabe die erste.
func hemd(farbe := Color.TRANSPARENT) -> void:
	var nr: int = FIGUR[maxi(Netz.FARBEN.find(farbe), 0)]
	if nr == figur:
		return
	figur = nr
	if not _stoffe.has(nr):
		var stoff: BaseMaterial3D = _haut.mesh.surface_get_material(0).duplicate()
		# Mit Glanz spiegelt der Stoff das Umgebungslicht (SDFGI) und schimmert an Hose und Futter weißlich
		stoff.metallic_specular = 0.0
		stoff.albedo_color = HELLER
		if nr > 1:
			stoff.albedo_texture = load(ORDNER + "spieler_farbe_%d.jpg" % nr)
		_stoffe[nr] = stoff
	_haut.set_surface_override_material(0, _stoffe[nr])
	_haut.set_blend_shape_value(_haut.find_blend_shape_by_name("Bart"), 1.0 if nr == 2 else 0.0)


## Fällt getroffen nach hinten um
func umfallen() -> void:
	if not liegt:
		liegt = true
		_gefallen = 0.0


## Steht wieder, sauber und sofort
func aufstehen() -> void:
	for d in _flecken:
		if is_instance_valid(d):
			d.queue_free()
	_flecken.clear()
	liegt = false
	_staerke["Umfallen"] = 0.0


## Durchs Fenster springen, fallen, abrollen oder aus der Kutsche steigen, jedes Bild nach bewegen() aufrufen.
## anteil geht von 0 bis 1, name_ "" hört auf. Zu sehen ist es beim nächsten bewegen().
func kunststueck(name_: String, anteil := 0.0) -> void:
	if name_ != _kunst:
		if _kunst == "fenster":
			# Die Bewegung endet genau in der Haltung, in der das Fallen anfängt
			_staerke["Fallen"] = 1.0
			_zeit["Fallen"] = 0.0
		elif name_ == "abrollen":
			aufgetreten.emit(HOERWEITE[2][1])
		elif _kunst == "abrollen":
			_schritt = 0.0
	_kunst = name_
	_anteil = anteil


## Farbfleck auf der Kleidung, bleibt bis zum Aufstehen oder höchstens acht Sekunden
func bekleckern(ort: Vector3, normale: Vector3, farbe: Color) -> void:
	var d := Decal.new()
	d.texture_albedo = load(Kleckse.BILDER + "klecks_%d.png" % (Kleckse.WAND + randi() % Kleckse.BODEN))
	d.modulate = farbe
	d.cull_mask = Kleckse.EBENE_FIGUREN
	d.size = Vector3(0.42, 0.5, 0.42)
	d.upper_fade = 0.05
	d.lower_fade = 0.05
	teile["Rumpf"].add_child(d)
	d.global_transform = Transform3D(Kleckse.ausrichten(normale), ort)
	_flecken.append(d)
	if _flecken.size() > 6:
		var alt: Variant = _flecken.pop_front()
		if is_instance_valid(alt):
			alt.queue_free()
	d.create_tween().tween_callback(d.queue_free).set_delay(8.0)


## Halb durchsichtig, solange man nach dem Neustart geschützt ist
func durchsichtig(an: bool) -> void:
	for m: GeometryInstance3D in find_children("*", "GeometryInstance3D", true, false):
		m.transparency = 0.55 if an else 0.0


func landen(tempo: float) -> void:
	landung = clampf(tempo / 9.0, 0.0, 1.0)
	# Kleine Hüpfer vom Bordstein hört man nicht
	if tempo > 2.5:
		aufgetreten.emit(remap(minf(tempo, 9.0), 2.5, 9.0, 12.0, HOERWEITE[2][1]))


## Wie viele Meter weit man einen Schritt bei diesem Tempo hört
static func hoerweite(v: float, geduckt: bool) -> float:
	if geduckt:
		return HOERWEITE_GEDUCKT
	var weit: float = HOERWEITE[0][1]
	for i in 2:
		weit = lerpf(weit, HOERWEITE[i + 1][1], clampf(inverse_lerp(HOERWEITE[i][0], HOERWEITE[i + 1][0], v), 0.0, 1.0))
	return weit


## Scheitel (x) und Augen (y) über den Füßen, solange die Figur hockt. hoch heißt, sie zielt über die Deckung.
static func geduckt(v: float, hoch: bool) -> Vector2:
	return KLEIN.knien if hoch else (KLEIN.hocken as Vector2).lerp(KLEIN.hockgang, smoothstep(0.0, 0.9, v))


## Ort und Drehung eines Knochens in der Welt, Namen wie in Godots SkeletonProfileHumanoid
func knochen(name_: String) -> Transform3D:
	return _skelett.global_transform * _lage(name_)


## Ein Bild weiter: v ist das Tempo über den Boden in m/s
func bewegen(v: float, am_boden: bool, rueckwaerts: bool, delta: float, hockt := false) -> void:
	if delta <= 0.0:
		return
	# In Kurven legt sich die Figur hinein, je schneller desto mehr
	var kurve := angle_difference(_dreh, rotation.y) / delta * v
	_dreh = rotation.y
	_neigung = lerpf(_neigung, clampf(-kurve * 0.008, -0.22, 0.22) if am_boden and _kunst == "" and not liegt else 0.0, 1.0 - exp(-8.0 * delta))
	_modell.rotation.z = _neigung
	landung = move_toward(landung, 0.0, delta * 3.5)
	_uhr += delta
	_v = lerpf(_v, v, 1.0 - exp(-14.0 * delta))
	# Alle Gangarten setzen den linken Fuß im selben Augenblick auf, deshalb haben sie eine gemeinsame Uhr
	var renn := smoothstep(1.6, 4.2, _v)
	var sprint := smoothstep(4.6, RENNEN - 0.2, _v)
	var weite := lerpf(lerpf(WEITE.Gehen, WEITE.Rennen, renn), WEITE.Sprint, sprint)
	_hocke = move_toward(_hocke, float(hockt and am_boden and _kunst == "" and not liegt), delta / 0.2)
	weite = lerpf(weite, WEITE.Hockgang, _hocke)
	# Der linke Fuß setzt bei 0 auf, der rechte bei der Hälfte
	var vorher := floori(_schritt * 2.0)
	_schritt = fposmod(_schritt + delta * v / weite * (-1.0 if rueckwaerts else 1.0), 1.0)
	if floori(_schritt * 2.0) != vorher and v > 0.4 and am_boden and _kunst == "" and not liegt:
		aufgetreten.emit(hoerweite(v, hockt))
	var geht := smoothstep(0.0, 0.9, _v)
	_staerke["Gehen"] = geht
	_staerke["Rennen"] = renn
	_staerke["Sprint"] = sprint
	for g: String in WEITE:
		_zeit[g] = _schritt * _laenge[g]
	_zeit["Stehen"] = fmod(_uhr, _laenge["Stehen"])
	_zeit["Zielen"] = fmod(_uhr, _laenge["Zielen"])
	_zeit["Hocken"] = fmod(_uhr, _laenge["Hocken"])
	_zeit["Knien"] = fmod(_uhr, _laenge["Knien"])
	_staerke["Hockgang"] = _hocke
	_staerke["Hocken"] = _hocke * (1.0 - geht)
	_staerke["Knien"] = _hocke * _heben * (1.0 - geht)
	_zeit["Oberkoerper"] = _zeit["Zielen"]
	# Im Stand zielt der ganze Körper, im Laufen nur der Oberkörper
	_staerke["Oberkoerper"] = _heben
	_staerke["Zielen"] = _heben * (1.0 - geht) * (1.0 - _hocke)
	_ausruhen(v < 0.1 and am_boden and _heben <= 0.0 and _hocke <= 0.0 and _kunst == "" and not liegt, delta)
	_kunst_mischen(am_boden, delta)
	_abspielen()
	if landung > 0.0 and _hocke < 1.0 and _kunst == "" and not liegt:
		_einfedern(0.24 * smoothstep(0.0, 1.0, landung) * (1.0 - _hocke))
	for n: String in RUECKEN + ARME:
		_vorgabe[n] = _skelett.get_bone_pose_rotation(_knochen[n])


## Wer eine Weile steht, wirft sich die Waffe über die Schulter
func _ausruhen(steht: bool, delta: float) -> void:
	_still = _still + delta if steht else 0.0
	var wurf := _still - GEDULD
	if wurf >= _laenge["Schultern"]:
		_staerke["Laessig"] = 1.0
		_zeit["Laessig"] = fmod(wurf - _laenge["Schultern"], _laenge["Laessig"])
		_staerke["Schultern"] = 0.0
	elif wurf > 0.0:
		_staerke["Schultern"] = minf(wurf / 0.25, 1.0)
		_zeit["Schultern"] = wurf
	else:
		for s: String in ["Laessig", "Schultern"]:
			_staerke[s] = move_toward(_staerke[s], 0.0, delta / 0.22)


## Überblendet zwischen Laufen, Fallen und den Kunststücken
func _kunst_mischen(am_boden: bool, delta: float) -> void:
	var luft := 1.0 if _kunst == "fallen" else 0.7 if not am_boden and _kunst == "" else 0.0
	if _staerke["Fallen"] < 0.01:
		_zeit["Fallen"] = 0.0
	# Beim Aufkommen bleibt das Fallen darunter liegen, bis das Abrollen ganz da ist
	if luft == 0.0 and _kunst == "abrollen" and _staerke["Abrollen"] < 1.0:
		luft = _staerke["Fallen"]
	# Aus dem Fenster heraus ist sie schon in der Haltung, vom Bordstein aus soll man fast nichts sehen
	luft = maxf(luft, _staerke["Fallen"]) if not am_boden and _kunst != "aussteigen" else luft
	_staerke["Fallen"] = move_toward(_staerke["Fallen"], luft, delta / (0.3 if luft > 0.0 else 0.12))
	_zeit["Fallen"] = fmod(_zeit["Fallen"] + delta, _laenge["Fallen"])
	for k: String in KUNST:
		var s := k.capitalize()
		# Das Aussteigen beginnt in der Kutsche schon im Sitzen
		_staerke[s] = move_toward(_staerke[s], float(k == _kunst), 1.0 if k == "aussteigen" and k == _kunst else delta / 0.09)
		if k == _kunst:
			_zeit[s] = _anteil * _laenge[s]
	if liegt:
		_gefallen += delta
		_zeit["Umfallen"] = minf(_gefallen / UMFALLEN, 1.0) * _laenge["Umfallen"]
		_staerke["Umfallen"] = move_toward(_staerke["Umfallen"], 1.0, delta / 0.08)


func _abspielen() -> void:
	_baum.set("parameters/Zeit_Stehen/seek_request", _zeit["Stehen"])
	for s: String in SCHICHTEN:
		_baum.set("parameters/Misch_%s/blend_amount" % s, _staerke[s])
		if _staerke[s] > 0.0:
			_baum.set("parameters/Zeit_%s/seek_request" % s, _zeit[s])
	_baum.advance(0.0)


## Die Hüfte sinkt, die Füße bleiben, wo sie sind
func _einfedern(tief: float) -> void:
	var fuesse := [_lage("LeftFoot"), _lage("RightFoot")]
	var h: int = _knochen["Hips"]
	_skelett.set_bone_pose_position(h, _skelett.get_bone_pose_position(h) + Vector3.DOWN * tief)
	_glied("LeftUpperLeg", "LeftLowerLeg", "LeftFoot", fuesse[0])
	_glied("RightUpperLeg", "RightLowerLeg", "RightFoot", fuesse[1])


## Hält die Waffe und dreht Rücken und Arme zum Ziel. Jedes Bild nach bewegen() aufrufen.
## blick ist die Drehung des Kopfes, heben 0 = wie die Bewegung sie trägt und 1 = im Anschlag, weg_hand der Weg der linken Hand beim Nachladen.
func waffe_halten(waffe: Node3D, blick: Vector3, heben: float, _zielen := 0.0, stoss := 0.0, weg_hand := Vector3.ZERO) -> void:
	# Wer umfällt, hält die Waffe nur noch fest
	_heben = 0.0 if liegt else heben
	for n: String in _vorgabe:
		_skelett.set_bone_pose_rotation(_knochen[n], _vorgabe[n])
	var h := smoothstep(0.0, 1.0, _heben)
	var ziel := Basis.IDENTITY
	if h > 0.0:
		ziel = _skelett.global_basis.orthonormalized().inverse() * Basis(Vector3.UP, blick.y) * Basis(Vector3.RIGHT, clampf(blick.x, -1.1, 1.0))
		_ruecken_drehen(ziel * Basis(Vector3.UP, PI) * _brust, h)
	var w := _lage("RightHand") * IN_DER_HAND
	if h > 0.0:
		# Der Lauf zeigt genau zum Ziel, gedreht wird um den Griff
		var griff := w * Waffe.GRIFF
		var gross := w.basis.get_scale().x
		w.basis = Basis(w.basis.get_rotation_quaternion().slerp(ziel.get_rotation_quaternion(), h)).scaled(Vector3.ONE * gross)
		w.origin = griff - w.basis * Waffe.GRIFF + ziel.z * 0.04 * stoss * h
		_glied("RightUpperArm", "RightLowerArm", "RightHand", w * IN_DER_HAND.affine_inverse())
		var links := w * _links
		links.origin += w.basis * weg_hand
		_glied("LeftUpperArm", "LeftLowerArm", "LeftHand", _lage("LeftHand").interpolate_with(links, h))
	waffe.global_transform = _skelett.global_transform * w


## Klemmt die Gans unter den linken Arm, der rechte schwingt frei mit den Beinen. Jedes Bild nach waffe_halten() aufrufen.
func unterm_arm() -> void:
	var vorn := Basis(Vector3.UP, global_rotation.y)
	var raum := _skelett.global_transform
	var brust := (raum * _lage("UpperChest")).origin
	gans = Transform3D(vorn * Basis.from_euler(GANS_DREH), brust + vorn * GANS)
	_hand_legen("Left", gans * HAND_GANS, vorn * Vector3(-0.70, -0.25, 0.67), vorn * Vector3(-0.72, 0.25, -0.65), vorn * Vector3(1.0, 0.25, -0.35))
	# Der freie Arm geht mit dem linken Bein nach vorn
	var schritt := (vorn.inverse() * (raum.basis * (_lage("LeftFoot").origin - _lage("RightFoot").origin))).z
	var schwung := clampf(schritt * 0.45, -0.32, 0.32)
	var schulter := (raum * _lage("RightUpperArm")).origin
	var hand := schulter + vorn * Vector3(-0.08, -0.47 + absf(schwung) * 0.45, 0.05 + schwung)
	_hand_legen("Right", hand, vorn * Vector3(0.05, -1.0, 0.25 + schwung * 1.5), vorn * Vector3.RIGHT, vorn * Vector3(-0.35, 0.0, -1.0))


## Legt eine Hand an einen Ort in der Welt. Die Finger zeigen nach finger, flach ist die Richtung aus der Handfläche, der Ellbogen geht nach ellbogen
func _hand_legen(seite: String, ort: Vector3, finger: Vector3, flach: Vector3, ellbogen: Vector3) -> void:
	var hinein := _skelett.global_transform.affine_inverse()
	finger = finger.normalized()
	var quer := finger.cross(flach).normalized()
	var b := Basis(quer, finger, quer.cross(finger))
	_glied(seite + "UpperArm", seite + "LowerArm", seite + "Hand", Transform3D((hinein.basis * b).orthonormalized(), hinein * ort), hinein.basis * ellbogen)


## Dreht den Oberkörper so, dass die Brust am Ende richtig steht, verteilt auf drei Wirbel
func _ruecken_drehen(brust: Basis, h: float) -> void:
	var vorher := RUECKEN.map(func(n: String) -> Basis: return _lage(n).basis)
	var weg := (brust * (vorher[2] as Basis).inverse()).get_rotation_quaternion()
	for i in 3:
		_drehen(RUECKEN[i], Basis(Quaternion.IDENTITY.slerp(weg, h * (i + 1) / 3.0)) * vorher[i])


func _lage(name_: String) -> Transform3D:
	return _skelett.get_bone_global_pose(_knochen[name_])


## Dreht einen Knochen so, dass er im Raum der Figur die Drehung b hat
func _drehen(name_: String, b: Basis) -> void:
	var i: int = _knochen[name_]
	var oben := _skelett.get_bone_global_pose(_skelett.get_bone_parent(i)).basis
	_skelett.set_bone_pose_rotation(i, (oben.inverse() * b).get_rotation_quaternion())


## Streckt oder beugt einen Arm oder ein Bein, bis Hand oder Fuß bei ziel ist. Ellbogen und Knie bleiben auf ihrer Seite, außer seite sagt, wohin.
func _glied(oben: String, unten: String, ende: String, ziel: Transform3D, seite := Vector3.ZERO) -> void:
	var a := _lage(oben)
	var m := _lage(unten)
	var e := _lage(ende)
	var la := a.origin.distance_to(m.origin)
	var lb := m.origin.distance_to(e.origin)
	var weg := ziel.origin - a.origin
	var l := clampf(weg.length(), absf(la - lb) + 0.01, la + lb - 0.001)
	var r := weg.normalized()
	var pol := seite if seite != Vector3.ZERO else m.origin - a.origin
	pol = (pol - r * pol.dot(r)).normalized()
	var winkel := acos(clampf((la * la + l * l - lb * lb) / (2.0 * la * l), -1.0, 1.0))
	var gelenk := a.origin + (r * cos(winkel) + pol * sin(winkel)) * la
	_drehen(oben, Basis(Quaternion((m.origin - a.origin).normalized(), (gelenk - a.origin).normalized())) * a.basis)
	m = _lage(unten)
	e = _lage(ende)
	_drehen(unten, Basis(Quaternion((e.origin - m.origin).normalized(), (a.origin + r * l - m.origin).normalized())) * m.basis)
	_drehen(ende, ziel.basis)
