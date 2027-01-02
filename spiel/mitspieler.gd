class_name Mitspieler
extends Node3D
## Eine Figur im Netz. Auf dem Rechner ihres Spielers ist sie unsichtbar und liest nur ab, was er tut.
## Bei allen anderen spielt sie das nach, eine Zehntelsekunde später, damit sie auch bei ungleichmäßigem WLAN ruhig läuft.
## Übers Netz schickt das der eingebaute MultiplayerSynchronizer.

## Ein Schuss dieser Figur, zeitgleich mit ihrem Bild
signal geschossen(ort: Vector3)

## Nur Farbkugeln achten auf diese Ebene, Spieler laufen durcheinander hindurch
const EBENE_TREFFER := 1 << 15
## Weiter weg ist die Stadt um den Schützen hier nicht geladen, seine Kugeln flögen durch Wände
const KUGELN_BIS := 180.0
## So oft je Sekunde wird der Stand verschickt
const TAKT := 30.0
## So viele Millisekunden hinkt die Anzeige hinterher. Reicht für ein verlorenes und ein verspätetes Paket hintereinander
const PUFFER := 120.0
## Weitere Sprünge zwischen zwei Paketen sind kein Laufen, sondern ein Ortswechsel
const SPRUNG := 5.0
## Bit für Bit in zustand
const BODEN := 1
const RUECKWAERTS := 2
const ANSCHLAG := 4
const ZIELT := 8
const FENSTER := 16
const ROLLT := 32
const STEIGT_AUS := 64
const HOCKT := 128
const DRINNEN := 256
const KLETTERT := 512
const AUF_DACH := 1024

## Diese fünf gehen übers Netz
var zeit := 0
var ort := Vector3.ZERO
var blick := Vector2.ZERO
var dreh := PI
var zustand := BODEN

var nummer := 1
var spielername := ""
var farbe := 0
## Der Spieler an diesem Rechner, nur bei der eigenen Figur gesetzt
var ich: CharacterBody3D
## Kein Name über dem Kopf
var namenlos := false
## Fliegende Kugeln dieser Figur, jeder hat seinen eigenen Vorrat
var kugeln: Farbkugeln

var _abgleich := MultiplayerSynchronizer.new()
var _puffer: Array[Dictionary] = []
## Unterschied zwischen der Uhr des anderen und unserer, und was die letzten Pakete dazu sagen
var _versatz := INF
var _versaetze: Array[float] = []
var _koerper: Koerper
var _waffe: Node3D
var _tempo := Vector3.ZERO
var _heben := 0.0
var _zielen := 0.0
var _in_der_luft := false
var _kunst := ""
var _kunst_zeit := 0.0
var _form: CollisionShape3D
var _wolke: MeshInstance3D
var _schild: Label3D
var _schuesse: Array[Array] = []
var _seit_schuss := 10.0
var _traegt := false


func _init() -> void:
	var plan := SceneReplicationConfig.new()
	for n in ["zeit", "ort", "blick", "dreh", "zustand"]:
		var pfad := NodePath(".:" + n)
		plan.add_property(pfad)
		plan.property_set_spawn(pfad, false)
		plan.property_set_replication_mode(pfad, SceneReplicationConfig.REPLICATION_MODE_ALWAYS)
	_abgleich.name = "Abgleich"
	_abgleich.replication_config = plan
	_abgleich.replication_interval = 1.0 / TAKT
	_abgleich.synchronized.connect(_angekommen)
	add_child(_abgleich)


func _ready() -> void:
	visible = false
	if ich:
		_ablesen()
		return
	_koerper = Koerper.new()
	add_child(_koerper)
	_koerper.hemd(Netz.FARBEN[farbe])
	_waffe = Waffe.fuer_figur()
	_koerper.add_child(_waffe)
	_wolke = Waffe.farbwolke(_waffe, Netz.FARBEN[farbe])
	kugeln = Farbkugeln.new()
	kugeln.top_level = true
	add_child(kugeln)
	# Daran erkennen fremde Farbkugeln die Figur, siehe farbkugel.gd
	var ziel := StaticBody3D.new()
	ziel.collision_layer = EBENE_TREFFER
	ziel.collision_mask = 0
	add_child(ziel)
	var kapsel := CapsuleShape3D.new()
	kapsel.radius = 0.32
	kapsel.height = 1.8
	_form = CollisionShape3D.new()
	_form.shape = kapsel
	_form.position.y = 0.9
	ziel.add_child(_form)
	Kleckse.schuetzen(self)
	var schild := Label3D.new()
	schild.text = spielername
	schild.position.y = 2.12
	schild.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	schild.font_size = 56
	schild.outline_size = 16
	schild.pixel_size = 0.0032
	schild.modulate = Netz.FARBEN[farbe].lightened(0.35)
	schild.outline_modulate = Color(0.12, 0.08, 0.05)
	schild.visibility_range_end = 60.0
	add_child(schild)
	_schild = schild


func _physics_process(_delta: float) -> void:
	if ich:
		_ablesen()


## Aus den Rechenschritten statt von der Uhr, dann sind die Abstände immer gleich
static func uhr() -> int:
	return roundi(Engine.get_physics_frames() * 1000.0 / Engine.physics_ticks_per_second)


## Die sichtbare Figur dieses Spielers, auch die eigene
func koerper() -> Koerper:
	return ich.figur if ich else _koerper


## Hat diese Figur die Gans in den Armen? Dann ist die Waffe weg
func traegt(an: bool) -> void:
	_traegt = an
	if ich:
		ich.traegt = an
	if an:
		koerper().unterm_arm()


## Wo die getragene Gans gerade ist. In der Ego-Ansicht unten im Bild
func arme() -> Transform3D:
	if ich and ich.nur_schatten:
		return ich.kamera.global_transform * Koerper.GANS_EGO
	return koerper().gans


func treffbar(an: bool) -> void:
	if _form:
		_form.set_deferred("disabled", not an)


## Ein Schuss aus dem Netz. Er wartet, bis das Bild der Figur bei seiner Zeit angekommen ist.
func schuss(wann: int, von: Vector3, richtung: Vector3, start: int, streuung: float) -> void:
	if _koerper and von.is_finite() and richtung.is_finite() and richtung.length() > 0.5 and _schuesse.size() < 40:
		_schuesse.append([wann, von, richtung, start, clampf(streuung, 0.0, 5.0)])


func _abfeuern(s: Array) -> void:
	_seit_schuss = 0.0
	_wolke.rotation.z = randf() * TAU
	geschossen.emit(s[1])
	var auge := get_viewport().get_camera_3d()
	if auge and auge.global_position.distance_to(s[1]) < KUGELN_BIS:
		kugeln.schuss(s[1], s[2], Netz.FARBEN[farbe], s[3], s[4])


func _ablesen() -> void:
	zeit = uhr()
	ort = ich.global_position
	blick = Vector2(ich.kopf.rotation.x, ich.kopf.rotation.y)
	dreh = ich.figur.rotation.y
	zustand = BODEN * int(ich.is_on_floor() and ich.kunst != "klettern") | RUECKWAERTS * int(ich.rueckwaerts) | ANSCHLAG * int(ich.anschlag) | ZIELT * int(ich.visier > 0.0) \
		| FENSTER * int(ich.kunst == "fenster") | ROLLT * int(ich.kunst == "abrollen") | STEIGT_AUS * int(ich.kunst == "aussteigen") | HOCKT * int(ich.hockt) | DRINNEN * int(ich.drinnen) | KLETTERT * int(ich.kunst == "klettern") | AUF_DACH * int(ich.auf_dach)
	global_position = ort


func _angekommen() -> void:
	if not ort.is_finite() or not blick.is_finite() or not is_finite(dreh):
		return
	if not _puffer.is_empty() and zeit <= _puffer[-1].zeit:
		return
	# Hängt alles deutlich hinterher (der andere Rechner hat gestockt), wird die Uhr neu gestellt
	var jetzt := float(Time.get_ticks_msec() - zeit)
	if absf(jetzt - _versatz) > 250.0:
		_versatz = jetzt
		_versaetze.clear()
	_versaetze.append(jetzt)
	if _versaetze.size() > 40:
		_versaetze.pop_front()
	if not _puffer.is_empty() and ort.distance_to(_puffer[-1].ort) > SPRUNG:
		_puffer.clear()
	_puffer.append({"zeit": zeit, "ort": ort, "blick": blick, "dreh": dreh, "zustand": zustand})
	if _puffer.size() > 40:
		_puffer.pop_front()


func _process(delta: float) -> void:
	if ich or _puffer.is_empty() or delta <= 0.0:
		return
	# Das schnellste Paket zeigt den wahren Unterschied der Uhren, die anderen kamen nur später an.
	# Nachgestellt wird so langsam, dass man es nicht sieht.
	_versatz = move_toward(_versatz, _versaetze.min(), delta * 40.0)
	var t := Time.get_ticks_msec() - _versatz - PUFFER
	while _puffer.size() > 2 and _puffer[1].zeit <= t:
		_puffer.pop_front()
	while not _schuesse.is_empty() and _schuesse[0][0] <= t:
		_abfeuern(_schuesse.pop_front())
	_seit_schuss += delta
	_wolke.visible = _seit_schuss < 0.045
	var a := _puffer[0]
	var b := _puffer[mini(1, _puffer.size() - 1)]
	var anteil := clampf((t - a.zeit) / maxf(b.zeit - a.zeit, 1.0), 0.0, 1.0)
	global_position = (a.ort as Vector3).lerp(b.ort, anteil)
	_koerper.rotation.y = lerp_angle(a.dreh, b.dreh, anteil)
	# Kommt nichts mehr nach, bleibt die Figur stehen
	var ziel := Vector3.ZERO if t > b.zeit + 50.0 else ((b.ort - a.ort) as Vector3) * 1000.0 / maxf(b.zeit - a.zeit, 1.0)
	_tempo = _tempo.lerp(ziel, 1.0 - exp(-15.0 * delta))
	var z: int = b.zustand
	var klettert := z & KLETTERT != 0
	var am_boden := z & BODEN != 0 or klettert
	if am_boden and _in_der_luft and z & ROLLT == 0:
		_koerper.landen(-_tempo.y)
	_in_der_luft = not am_boden
	var hockt := z & HOCKT != 0
	var v := _tempo.length() if klettert else Vector2(_tempo.x, _tempo.z).length()
	_koerper.bewegen(v, am_boden, z & RUECKWAERTS != 0, delta, hockt)
	# Der Name schwebt über dem Kopf und würde jeden hinter seiner Deckung verraten
	_schild.visible = not hockt and not namenlos
	_kunststueck("fenster" if z & FENSTER else "abrollen" if z & ROLLT else "aussteigen" if z & STEIGT_AUS else "fallen" if not am_boden and _tempo.y < -5.5 else "", delta)
	_trefferform(1.1 if Koerper.DAUER.has(_kunst) else Koerper.geduckt(v, z & ANSCHLAG != 0).x if hockt and am_boden else 1.8, hockt)
	_heben = move_toward(_heben, float(z & ANSCHLAG != 0), delta / 0.12)
	_zielen = move_toward(_zielen, float(z & ZIELT != 0), delta / 0.16)
	_koerper.waffe_halten(_waffe, Vector3(lerpf(a.blick.x, b.blick.x, anteil), lerp_angle(a.blick.y, b.blick.y, anteil), 0.0), _heben, _zielen, exp(-22.0 * _seit_schuss))
	_waffe.visible = not _traegt
	if _traegt:
		_koerper.unterm_arm()
	visible = true


## Geduckt ist die Figur auch für Farbkugeln kleiner. In der Hocke lehnt sie sich vor, die Form rückt mit.
func _trefferform(hoch: float, vor: bool) -> void:
	var form: CapsuleShape3D = _form.shape
	if absf(form.height - hoch) > 0.02:
		form.height = hoch
	_form.position = Vector3(0.0, form.height * 0.5, 0.0) + _koerper.basis.z * (0.12 if vor else 0.0)


## Fenster, Fallen und Abrollen
func _kunststueck(neu: String, delta: float) -> void:
	_kunst_zeit = _kunst_zeit + delta if neu == _kunst else 0.0
	_kunst = neu
	_koerper.kunststueck(neu, _kunst_zeit if neu == "fallen" else minf(_kunst_zeit / Koerper.DAUER.get(neu, 1.0), 1.0))
