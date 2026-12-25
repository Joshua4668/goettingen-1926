class_name Fensterbruch
extends Node
## Wann Scheiben brechen und wieder heil werden, bei allen gleich. Kind von netz.gd, gilt auch ohne Runde.
## Wer trifft, sieht den Bruch sofort und meldet ihn, der Gastgeber sagt ihn allen und lässt die Scheibe später heilen.

## Eine Scheibe ist zersprungen, und zwar hier vor unseren Augen
signal zerbrochen(ort: Vector3)

## Sekunden, bis eine Scheibe wieder heil ist, und so nah darf dann niemand davor stehen
const HEIL := 90.0
const FREI := 6.0

var netz: Netz
## Nummer der Scheibe und Sekunden seit dem Bruch
var _seit := {}


func _init() -> void:
	name = "Fenster"


## Die eigene Kugel oder der eigene Sprung hat eine Scheibe getroffen
func treffen(nr: int, ort: Vector3, richtung: Vector3) -> void:
	if netz.karte.scheiben.kaputt.has(nr):
		return
	_brechen(nr, ort, richtung)
	if netz.ist_gastgeber():
		_bricht.rpc(nr, ort, richtung)
	elif netz.aktiv():
		_bitte.rpc_id(1, nr, ort, richtung)


@rpc("any_peer", "call_remote", "reliable")
func _bitte(nr: int, ort: Vector3, richtung: Vector3) -> void:
	if netz.ist_gastgeber() and ort.is_finite() and richtung.is_finite() and netz.karte.scheiben.gibt_es(nr):
		_brechen(nr, ort, richtung)
		_bricht.rpc(nr, ort, richtung)


@rpc("authority", "call_remote", "reliable")
func _bricht(nr: int, ort: Vector3, richtung: Vector3) -> void:
	_brechen(nr, ort, richtung)


func _brechen(nr: int, ort: Vector3, richtung: Vector3) -> void:
	_seit[nr] = 0.0
	if not netz.karte.scheiben.kaputt.has(nr):
		netz.karte.scheibe_brechen(nr, ort, richtung)
		zerbrochen.emit(ort)


func _process(delta: float) -> void:
	for nr: int in _seit.keys():
		_seit[nr] += delta
		if _seit[nr] > HEIL and (netz.ist_gastgeber() or not netz.aktiv()):
			if _jemand_da(nr):
				_seit[nr] = HEIL - 5.0
				continue
			if netz.aktiv():
				_heilt.rpc(nr)
			_heilen(nr)


func _jemand_da(nr: int) -> bool:
	var ort := netz.karte.scheiben.ort(nr)
	if netz.spieler.global_position.distance_to(ort) < FREI:
		return true
	return netz.figuren().any(func(f: Mitspieler) -> bool: return f.ort.distance_to(ort) < FREI)


@rpc("authority", "call_remote", "reliable")
func _heilt(nr: int) -> void:
	_heilen(nr)


func _heilen(nr: int) -> void:
	_seit.erase(nr)
	netz.karte.scheibe_heilen(nr)


## Alles wieder ganz, zu Beginn jeder Runde
func alle_heil() -> void:
	for nr: int in netz.karte.kaputte_scheiben():
		_heilen(nr)


## Ein neuer Gast bekommt gesagt, was schon kaputt ist
func dazu(nummer: int) -> void:
	_stand.rpc_id(nummer, netz.karte.kaputte_scheiben())


@rpc("authority", "call_remote", "reliable")
func _stand(nummern: Array) -> void:
	alle_heil()
	for nr: int in nummern:
		_seit[nr] = 0.0
		netz.karte.scheibe_brechen(nr)
