class_name Befreien
extends Node
## Hilfe beim Steckenbleiben: Wer F gedrückt hält, steht wieder dort, wo er kurz vorher frei gelaufen ist, meist zwei bis drei Meter entfernt.
## Zurück auf den eigenen Weg statt an eine beliebige freie Stelle: So kommt man damit nie durch eine Wand oder in ein fremdes Haus.
## Prüfung: tests/stecken.gd

signal meldung(text: String, dauer: float)

## So lange muss die Taste gehalten werden, in Sekunden
const HALTEN := 0.8
## Danach geht es erst nach dieser Pause wieder
const PAUSE := 1.5
## Alle so viele Meter wird eine Stelle gemerkt, höchstens MERKEN Stück
const SCHRITT := 1.0
const MERKEN := 40
## Näher liegt der neue Platz nicht
const ABSTAND := 1.8
## Weiter weg nur, wenn es näher gar nichts gibt
const NAH := 8.0
## Weiter springt niemand beim Laufen in einem Bild: Dann wurde die Figur versetzt und der alte Weg gilt nicht mehr
const VERSETZT := 2.5
## So weit muss man von einem Platz aus gehen können, und das in mindestens WEGE von acht Richtungen
const WEIT := 1.5
const WEGE := 2

var spieler: CharacterBody3D
var karte: Karte
var _weg: Array[Vector3] = []
var _vorher := Vector3.INF
var _rand := PackedVector2Array()
var _gehalten := 0.0
var _pause := 0.0


func _physics_process(delta: float) -> void:
	var p := spieler.global_position
	if _vorher.distance_to(p) > VERSETZT:
		_weg.clear()
	_vorher = p
	if spieler.is_on_floor() and (_weg.is_empty() or _weg[-1].distance_to(p) > SCHRITT):
		_weg.append(p)
		if _weg.size() > MERKEN:
			_weg.pop_front()
	_pause = maxf(_pause - delta, 0.0)
	# Bei einem Kunststück (aus dem Fenster springen, abrollen, aussteigen) führt spieler.gd die Figur
	var kunst: Variant = spieler.get("kunst")
	if not spieler._taste(KEY_F) or _pause > 0.0 or (kunst != null and kunst != ""):
		_gehalten = 0.0
		return
	if _gehalten == 0.0:
		meldung.emit("Befreien ... F gedrückt halten", HALTEN)
	_gehalten += delta
	if _gehalten >= HALTEN:
		_gehalten = 0.0
		_pause = PAUSE
		meldung.emit("Wieder frei!" if befreien() else "Hier ist kein freier Platz in der Nähe", 1.5)


## Stellt die Figur auf den nächsten freien Platz. Falsch, wenn es keinen gibt.
func befreien() -> bool:
	return _zurueck(NAH) or _ringsum() or _zurueck(INF)


## Den eigenen Weg zurück, die neueste Stelle zuerst. Benutzte fallen weg: Wer noch einmal drückt, kommt weiter zurück.
func _zurueck(hoechstens: float) -> bool:
	var p := spieler.global_position
	for i in range(_weg.size() - 1, -1, -1):
		var weit := _weg[i].distance_to(p)
		if weit >= ABSTAND and weit <= hoechstens and _frei(_weg[i]):
			var q := _weg[i]
			_weg.resize(i)
			_stellen(q)
			return true
	return false


## Kein eigener Weg in der Nähe, zum Beispiel gleich nach dem Start: drinnen bleibt drinnen, draußen nur unter freiem Himmel,
## damit niemand in einem verschlossenen Haus landet.
func _ringsum() -> bool:
	var p := spieler.global_position
	var im_haus := karte.drinnen(p)
	for weit: float in [2.0, 3.0, 4.0, 6.0, NAH]:
		for i in 16:
			var q := _boden(p + Vector3(weit, 0.0, 0.0).rotated(Vector3.UP, TAU * i / 16.0))
			if q == Vector3.INF or not _in_der_stadt(q) or karte.drinnen(q) != im_haus or not _frei(q):
				continue
			if im_haus or _strahl(q + Vector3.UP * 60.0, q + Vector3.UP * 0.5).is_empty():
				_stellen(q)
				return true
	return false


## Nie auf die andere Seite der Stadtgrenze
func _in_der_stadt(p: Vector3) -> bool:
	if _rand.is_empty():
		for q: Array in karte.stadt.plan.rand:
			_rand.append(Vector2(q[0], q[1]))
	return Geometry2D.is_point_in_polygon(Vector2(p.x, p.z), _rand)


func _stellen(p: Vector3) -> void:
	if spieler.has_method("aufhoeren"):
		spieler.aufhoeren()
	spieler.global_position = p + Vector3.UP * 0.05
	spieler.velocity = Vector3.ZERO
	spieler.fall = 0.0
	_vorher = spieler.global_position


## Boden in der Nähe der eigenen Höhe. Auf ein Dach kommt damit nur, wer schon auf einem steht
func _boden(p: Vector3) -> Vector3:
	var t := _strahl(p + Vector3.UP * 1.5, p + Vector3.DOWN * 2.5)
	if t.is_empty():
		return Vector3.INF
	if (t.collider as CollisionObject3D).collision_layer & Daecher.EBENE:
		return t.position if spieler.auf_dach and t.normal.y > 0.5 else Vector3.INF
	return t.position if t.normal.y > 0.75 else Vector3.INF


func _strahl(von: Vector3, nach: Vector3) -> Dictionary:
	var frage := PhysicsRayQueryParameters3D.create(von, nach, Daecher.FEST, [spieler.get_rid()])
	return spieler.get_world_3d().direct_space_state.intersect_ray(frage)


## Passt die Figur hierhin, und kommt sie von hier auch weg?
func _frei(p: Vector3) -> bool:
	var da := Transform3D(Basis.IDENTITY, p + Vector3.UP * 0.35)
	if spieler.test_move(da, Vector3.ZERO):
		return false
	var wege := 0
	for i in 8:
		if not spieler.test_move(da, Vector3(WEIT, 0.0, 0.0).rotated(Vector3.UP, TAU * i / 8.0)):
			wege += 1
	return wege >= WEGE and spieler.test_move(da, Vector3.DOWN * 0.9)
