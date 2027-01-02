class_name Gaensejagd
extends Spielart
## Gänsejagd: In einem Viertel steht eine Gans. Wer sie trägt, sammelt Sekunden, kann aber nicht schießen und rennt etwas langsamer.
## Beim dritten Treffer fällt sie herunter. Wo sie ist und wer sie hat, entscheidet der Gastgeber.

## Die Gans schnattert hier, weit sagt, wie viele Meter weit man es hört. Bei der eigenen Gans ist eigene true
signal schnattert(ort: Vector3, weit: float, eigene: bool)

## So viele Sekunden muss man sie insgesamt tragen
const ZIEL := 60.0
## So lange zählt es im selben Haus, danach erst wieder draußen. Kurz vor die Tür treten reicht nicht
const IM_HAUS := 20.0
const LUEFTEN := 2.0
## So oft zeigt die Karte, wo der Träger ist
const MELDEN := 10.0
const GREIFEN := 1.4
## So lange flattert sie nach dem Fallen, bevor sie jemand nehmen kann
const FLATTERN := 1.2
## Sekunden außerhalb des Viertels: Dann entwischt die Gans, und wer ohne sie draußen ist, muss zurück an den Start
const ENTWISCHT := 4.0
const VERLAUFEN := 10.0
const HOERWEITE := 55.0
## Viertel mit vielen offenen Häusern. mitte und gans sind (x, z), plaetze sind aufgebaut wie Paintball.PLAETZE.
## Gesucht mit tests/viertel_suchen.gd, geprüft in tests/gaensejagd.gd.
const VIERTEL: Array[Dictionary] = [
	{"name": "Zindelstraße", "mitte": Vector2(24.0, 91.0), "weite": 75.0, "gans": Vector2(12.4, 89.9), "plaetze": [
		[Vector2(13.9, 38.4), Vector2(7.9, 62.7), 1.0],
		[Vector2(52.2, 30.6), Vector2(27.2, 30.6), -1.0],
		[Vector2(78.5, 62.7), Vector2(78.3, 87.7), 1.0],
		[Vector2(78.2, 102.6), Vector2(77.9, 127.6), 1.0],
		[Vector2(14.6, 142.2), Vector2(14.9, 117.2), 1.0],
		[Vector2(-43.3, 98.9), Vector2(-18.4, 101.4), 1.0],
	]},
	{"name": "Groner Straße", "mitte": Vector2(-48.0, 113.0), "weite": 75.0, "gans": Vector2(-46.3, 98.6), "plaetze": [
		[Vector2(-110.7, 92.9), Vector2(-85.8, 95.1), 1.0],
		[Vector2(-91.2, 60.6), Vector2(-92.5, 85.6), -1.0],
		[Vector2(12.5, 83.7), Vector2(11.9, 108.7), 1.0],
		[Vector2(14.7, 139.0), Vector2(14.9, 114.0), 1.0],
		[Vector2(-32.4, 174.9), Vector2(-33.0, 149.9), 1.0],
		[Vector2(-69.1, 137.1), Vector2(-67.1, 112.2), 1.0],
	]},
	{"name": "Rote Straße", "mitte": Vector2(93.0, 45.0), "weite": 75.0, "gans": Vector2(90.1, 34.1), "plaetze": [
		[Vector2(26.7, 30.6), Vector2(51.7, 30.6), 1.0],
		[Vector2(57.2, -3.4), Vector2(56.8, 21.6), 1.0],
		[Vector2(77.9, -19.0), Vector2(77.3, 6.0), 1.0],
		[Vector2(137.8, 23.2), Vector2(113.9, 30.5), 1.0],
		[Vector2(78.1, 108.8), Vector2(78.3, 83.8), 1.0],
		[Vector2(78.4, 81.1), Vector2(78.6, 56.1), 1.0],
	]},
	{"name": "Jüdenstraße", "mitte": Vector2(166.0, -95.0), "weite": 75.0, "gans": Vector2(176.8, -97.5), "plaetze": [
		[Vector2(161.4, -160.3), Vector2(167.4, -136.0), 1.0],
		[Vector2(232.4, -98.4), Vector2(212.5, -113.6), 1.0],
		[Vector2(191.9, -34.5), Vector2(185.0, -58.5), 1.0],
		[Vector2(132.8, -37.1), Vector2(125.9, -61.1), 1.0],
		[Vector2(141.3, -65.6), Vector2(165.0, -73.6), 1.0],
		[Vector2(113.9, -56.9), Vector2(137.9, -63.7), 1.0],
	]},
	{"name": "Östliche Rote Straße", "mitte": Vector2(216.0, 5.0), "weite": 75.0, "gans": Vector2(213.2, -5.8), "plaetze": [
		[Vector2(185.9, -55.3), Vector2(192.8, -31.2), 1.0],
		[Vector2(273.0, -27.4), Vector2(249.5, -18.9), 1.0],
		[Vector2(279.9, 26.1), Vector2(258.5, 39.0), 1.0],
		[Vector2(242.9, 48.3), Vector2(264.3, 35.4), 1.0],
		[Vector2(204.7, 70.9), Vector2(225.6, 57.2), 1.0],
		[Vector2(150.9, 19.1), Vector2(174.2, 10.0), 1.0],
	]},
	{"name": "Johannisstraße", "mitte": Vector2(-104.0, -1.0), "weite": 75.0, "gans": Vector2(-103.3, 8.8), "plaetze": [
		[Vector2(-145.0, -52.8), Vector2(-120.0, -51.7), 1.0],
		[Vector2(-100.7, -50.7), Vector2(-75.7, -49.5), 1.0],
		[Vector2(-64.0, -24.2), Vector2(-65.3, 0.8), 1.0],
		[Vector2(-39.8, 13.0), Vector2(-64.7, 10.9), 1.0],
		[Vector2(-91.3, 63.8), Vector2(-90.0, 38.8), 1.0],
		[Vector2(-171.4, 3.0), Vector2(-146.6, 5.6), 1.0],
	]},
	{"name": "Barfüßerstraße", "mitte": Vector2(89.0, -39.0), "weite": 75.0, "gans": Vector2(86.5, -49.1), "plaetze": [
		[Vector2(73.2, -102.8), Vector2(74.8, -77.8), 1.0],
		[Vector2(150.0, -69.0), Vector2(126.8, -59.7), 1.0],
		[Vector2(134.4, -31.5), Vector2(127.5, -55.5), 1.0],
		[Vector2(78.8, 27.5), Vector2(78.3, 2.5), 1.0],
		[Vector2(57.1, -0.2), Vector2(57.5, -25.2), 1.0],
		[Vector2(26.7, -15.9), Vector2(51.7, -15.6), 1.0],
	]},
	{"name": "Westlich vom Markt", "mitte": Vector2(-13.0, 27.0), "weite": 75.0, "gans": Vector2(-11.4, 15.4), "plaetze": [
		[Vector2(-64.5, -15.0), Vector2(-65.8, 10.0), 1.0],
		[Vector2(-14.9, -40.0), Vector2(7.0, -27.8), 1.0],
		[Vector2(37.2, -16.1), Vector2(12.2, -14.7), 1.0],
		[Vector2(52.2, 30.6), Vector2(27.2, 30.6), -1.0],
		[Vector2(13.3, 48.5), Vector2(13.8, 23.5), 1.0],
		[Vector2(12.5, 83.7), Vector2(13.1, 58.7), 1.0],
	]},
]

var viertel := 0
## Nummer des Spielers mit der Gans, 0 wenn sie auf dem Boden steht
var traeger := 0
## Wo sie steht oder zuletzt fiel
var ort := Vector3.ZERO

var _gans: Gans
var _feld := Spielfeld.new()
## Wo die Karte sie zeigt, und Sekunden bis zur nächsten Meldung und zum nächsten Schnattern
var _gemeldet := Vector3.ZERO
var _melden := 0.0
var _schnattern := 0.0
## So viele Sekunden zählt es im Haus noch, für die Anzeige
var _haus_rest := IM_HAUS
var _im_haus := false
## So viele Sekunden ist der eigene Spieler schon außerhalb des Viertels, für die Warnung
var _verlaufen := 0.0
# Nur beim Gastgeber
var _sperre := 0.0
var _haus := 0.0
var _draussen := 0.0
var _gesendet := 0
## Letzter Ort jedes Spielers mit festem Boden unter den Füßen und im Viertel. Dort landet die Gans, wenn er rausfliegt
var _boden := {}
var _ausserhalb := {}


func _init() -> void:
	name = "Gaensejagd"
	add_child(_feld)


func titel() -> String:
	return "Gänsejagd"


func zeichen() -> Texture2D:
	return Minimap.GANS


func kurz() -> String:
	return "Schnapp dir die Gans und behalte sie zusammen %d Sekunden lang. Wer sie trägt, kann nicht schießen." % ZIEL


func anleitung() -> String:
	return "Gänsejagd! Viertel: %s\nHol dir die Gans! Wer sie %d Sekunden trägt, gewinnt" % [VIERTEL[viertel].name, ZIEL]


func plaetze() -> Array:
	return VIERTEL[viertel].plaetze


func auswuerfeln(leute: Array[Mitspieler]) -> Dictionary:
	# Nie zweimal hintereinander dasselbe Viertel
	viertel = (viertel + 1 + randi() % (VIERTEL.size() - 1)) % VIERTEL.size()
	return {"viertel": viertel, "traeger": 0, "ort": Vector3.INF, "plaetze": verteilen(leute)}


func stand() -> Dictionary:
	return {"viertel": viertel, "traeger": traeger, "ort": ort}


func einrichten(d: Dictionary) -> void:
	viertel = d.viertel
	traeger = 0
	_boden.clear()
	_ausserhalb.clear()
	_verlaufen = 0.0
	var m := mitte()
	netz.karte.laden(m)
	_feld.aufbauen(m, VIERTEL[viertel].weite, netz.karte.haustueren(m, VIERTEL[viertel].weite))
	ort = d.ort if (d.ort as Vector3).is_finite() else Vector3(VIERTEL[viertel].gans.x, 0.0, VIERTEL[viertel].gans.y)
	if _gans == null:
		_gans = Gans.new()
		add_child(_gans)
	_absetzen(ort)
	if d.traeger != 0:
		_gegriffen(d.traeger)
	if d.ort == Vector3.INF:
		# Der Boden ist erst zwei Rechenschritte nach dem Laden da
		await get_tree().physics_frame
		await get_tree().physics_frame
		if _gans and traeger == 0:
			ort.y = netz.karte.boden(ort.x, ort.z)
			_absetzen(ort)


func mitte() -> Vector3:
	var m: Vector2 = VIERTEL[viertel].mitte
	return Vector3(m.x, 0.0, m.y)


func aufraeumen() -> void:
	_loslassen()
	_feld.abbauen()
	if _gans:
		_gans.queue_free()
		_gans = null


func gegangen(nummer: int) -> void:
	if traeger == nummer and netz.ist_gastgeber():
		_gefallen.rpc(_boden.get(nummer, ort))


# Nur beim Gastgeber

func lohn(schuetze: int) -> Variant:
	return paintball.punkte.get(schuetze, 0)


func rausgeworfen(_schuetze: int, opfer: int) -> void:
	if opfer == traeger:
		_gefallen.rpc(_boden.get(opfer, ort))


## Neu einsteigen soll man nicht direkt neben der Gans
func platzwert(nummer: int, p: Vector2) -> float:
	var f := netz.figur(traeger)
	var g := f.ort if f else ort
	return minf(super(nummer, p), p.distance_to(Vector2(g.x, g.z)))


## Liegt am Boden oder ist noch auf dem Weg zum Startplatz, dann stimmt sein ort noch nicht
func _weg(nummer: int) -> bool:
	return paintball.raus.has(nummer) or paintball.unterwegs.has(nummer)


func _drin(p: Vector3) -> bool:
	return Vector2(p.x, p.z).distance_to(VIERTEL[viertel].mitte) < VIERTEL[viertel].weite


func leiten(delta: float) -> void:
	_sperre = maxf(_sperre - delta, 0.0)
	for f in netz.figuren():
		var n := f.nummer
		if _weg(n) or not f.ort.is_finite():
			_ausserhalb.erase(n)
			continue
		if _drin(f.ort):
			_ausserhalb.erase(n)
			if f.zustand & (Mitspieler.BODEN | Mitspieler.AUF_DACH) == Mitspieler.BODEN:   # vom Dach fällt die Gans dorthin, wo sie alle erreichen
				_boden[n] = f.ort
			continue
		_ausserhalb[n] = _ausserhalb.get(n, 0.0) + delta
		if n == traeger and _ausserhalb[n] > ENTWISCHT:
			_gefallen.rpc(_boden.get(n, ort))
			_sagen.rpc_id(n, "Die Gans ist dir entwischt, sie will nicht aus dem Viertel")
		elif _ausserhalb[n] > VERLAUFEN:
			_ausserhalb.erase(n)
			paintball.neu_einsteigen(n)
			_sagen.rpc_id(n, "Du warst zu lange außerhalb des Viertels, zurück an den Start")
	if traeger == 0:
		_greifen()
	else:
		_zaehlen(delta)


func _greifen() -> void:
	if _sperre > 0.0:
		return
	var naechster: Mitspieler = null
	var weit := GREIFEN
	for f in netz.figuren():
		var d := f.ort - ort
		if not _weg(f.nummer) and absf(d.y) < 1.3 and Vector2(d.x, d.z).length() < weit:
			weit = Vector2(d.x, d.z).length()
			naechster = f
	if naechster:
		_haus = 0.0
		_draussen = 0.0
		_gesendet = -1
		if paintball.schutz.has(naechster.nummer):
			paintball._schutz_weg.rpc(naechster.nummer)
		_gegriffen.rpc(naechster.nummer)


func _zaehlen(delta: float) -> void:
	var f := netz.figur(traeger)
	if f == null:
		return
	var drinnen := f.zustand & Mitspieler.DRINNEN != 0
	if drinnen:
		_haus += delta
		_draussen = 0.0
	else:
		_draussen += delta
		if _draussen > LUEFTEN:
			_haus = 0.0
	if (not drinnen or _haus < IM_HAUS) and not _ausserhalb.has(traeger):
		paintball.punkte[traeger] = paintball.punkte.get(traeger, 0.0) + delta
	var takt_ := floori(paintball.punkte.get(traeger, 0.0) * 2.0) + floori(_haus * 2.0) * 1000 + int(drinnen) * 1000000
	if takt_ != _gesendet:
		_gesendet = takt_
		_sekunden.rpc(traeger, paintball.punkte.get(traeger, 0.0), maxf(IM_HAUS - _haus, 0.0), drinnen)
	if paintball.punkte.get(traeger, 0.0) >= ZIEL:
		paintball.gewonnen([traeger])


# Auf jedem Rechner

@rpc("authority", "call_local", "reliable")
func _gegriffen(nummer: int) -> void:
	var f := netz.figur(nummer)
	if f == null or _gans == null:
		return
	_loslassen()
	traeger = nummer
	_haus_rest = IM_HAUS
	_im_haus = false
	_gans.getragen = true
	_gans.flattern(0.7)
	f.traegt(true)
	_gemeldet = f.global_position
	_melden = MELDEN
	_schnattern = 0.0
	paintball.meldung.emit("Du hast die Gans! Lauf!" if f.ich else "%s hat die Gans!" % f.spielername, 2.5)
	paintball.geaendert.emit()


@rpc("authority", "call_local", "reliable")
func _gefallen(wo: Vector3) -> void:
	if _gans == null:
		return
	var f := netz.figur(traeger)
	_loslassen()
	_absetzen(wo)
	_sperre = FLATTERN
	_gans.flattern(FLATTERN)
	_schnattern = 0.0
	if f and not f.ich:
		paintball.meldung.emit("Die Gans ist frei!", 2.0)
	paintball.geaendert.emit()


@rpc("authority", "call_local", "reliable")
func _sagen(text: String) -> void:
	paintball.meldung.emit(text, 3.0)


@rpc("authority", "call_local", "reliable")
func _sekunden(nummer: int, wert: float, haus_rest: float, drinnen: bool) -> void:
	paintball.punkte[nummer] = wert
	_haus_rest = haus_rest
	_im_haus = drinnen


func _loslassen() -> void:
	for f in netz.figuren():
		f.traegt(false)
	netz.spieler.traegt = false   # auch wenn die eigene Figur schon weg ist
	traeger = 0
	if _gans:
		_gans.getragen = false


func _absetzen(wo: Vector3) -> void:
	ort = wo
	_gemeldet = wo
	_gans.global_transform = Transform3D(Basis(Vector3.UP, randf() * TAU), wo)


func takt(delta: float) -> void:
	if _gans == null:
		return
	var ich := netz.eigene()
	var draussen := ich != null and paintball.phase == Paintball.Phase.SPIEL and not paintball.raus.has(ich.nummer) and not _drin(ich.global_position)
	_verlaufen = _verlaufen + delta if draussen else 0.0
	var f := netz.figur(traeger)
	if f:
		_gans.global_transform = f.arme()
		_melden -= delta
		if _melden <= 0.0:
			_melden = MELDEN
			_gemeldet = f.global_position
	_schnattern -= delta
	if _schnattern <= 0.0:
		_schnattern = randf_range(3.0, 5.5) if f else randf_range(5.0, 9.0)
		_gans.rufen()
		schnattert.emit(_gans.global_position, HOERWEITE, f != null and f.ich != null)


# Für die Anzeige

func wertung(nummer: int) -> String:
	return "%d s" % floori(paintball.punkte.get(nummer, 0.0))


func zusatz(nummer: int) -> String:
	return "  hat die Gans" if nummer == traeger else ""


func zeile() -> String:
	var ich := netz.eigene()
	if ich == null or paintball.phase != Paintball.Phase.SPIEL or paintball.raus.has(ich.nummer):
		return ""
	if not _drin(ich.global_position):
		var rest := maxi(ceili((ENTWISCHT if ich.nummer == traeger else VERLAUFEN) - _verlaufen), 1)
		return ("Zurück ins Viertel, in %d s entwischt die Gans!" if ich.nummer == traeger else "Zurück ins Viertel, in %d s musst du an den Start!") % rest
	if ich.nummer != traeger:
		var f := netz.figur(traeger)
		return "%s hat die Gans, hol sie dir!" % f.spielername if f else "Hol dir die Gans! Sie steht auf der Karte."
	if not _im_haus:
		return "Du trägst die Gans, noch %d Sekunden" % ceili(ZIEL - paintball.punkte.get(traeger, 0.0))
	return "Im Haus zählt es noch %d Sekunden" % ceili(_haus_rest) if _haus_rest > 0.0 else "Hier zählt es nicht mehr, geh nach draußen!"


func marken() -> Dictionary:
	if _gans == null or (netz.eigene() and netz.eigene().nummer == traeger):
		return {}
	return {"gans": {"ort": _gemeldet, "bild": Minimap.GANS, "rand": true}}


func grenze() -> Dictionary:
	return {"ort": mitte(), "weite": VIERTEL[viertel].weite}
