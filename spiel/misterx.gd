class_name MisterX
extends Spielart
## Mister X: Einer flieht durch die Altstadt, alle anderen jagen ihn. Alle 20 Sekunden erfahren sie, wo er gerade ist, und jeder Schuss verrät ihn sofort.
## Jeder ist einmal dran. Wer am längsten durchhält, gewinnt.

const VORSPRUNG := 20.0
const JAGD := 240.0
const MELDEN := 20.0
## Pause, bevor der Nächste dran ist
const WECHSEL := 7.0
## Schüsse verraten ihn höchstens so oft
const VERRAT := 1.5
## Gespielt wird so weit um das Gänseliesel
const WEITE := 235.0
## Sekunden außerhalb: Dann geht es zurück, und schon vorher wird Mister X jede Sekunde gemeldet
const HINAUS := 8.0
const ZU_WEIT := 3.0
## Drinnen läuft die Uhr nur so schnell zurück. Kurz hereinkommen und wieder hinaus hilft also nicht
const ABKLINGEN := 0.5
const MITTE := Vector3(63.5, 0.0, 7.2)
## Die Jäger fangen auf den Startplätzen links, rechts und gegenüber von ihm an
const JAEGER: Array[int] = [2, -2, 4]
## Wer rausfliegt, steigt nah an der letzten Meldung wieder ein, aber nicht näher
const ABSTAND := 70.0
## Von jedem merkt sich der Gastgeber die letzten Orte im Kreis mit Boden unter den Füßen, so weit auseinander
const ORTE := 6
const SCHRITT := 1.5
## So lange darf jemand nach dem Zurücksetzen noch draußen erscheinen, bis seine Figur angekommen ist
const UNTERWEGS := 2.0

## Nummer von Mister X, 0 wenn gerade keiner flieht
var x := 0
## Wer noch nicht dran war
var reihe: Array = []
var vorsprung := 0.0
var rest := JAGD
## Letzte Meldung
var spur := Vector3.INF

var _naechste := MELDEN
var _pause := 0.0
var _verrat := 0.0
# Nur beim Gastgeber, je Spieler: Sekunden draußen, ob er gerade draußen ist, letzte sichere Orte (neuester zuerst), gerade zurückgesetzt
var _uhren := {}
var _draussen := {}
var _orte := {}
var _unterwegs := {}
var _gesehen := 0.0
# Dieselbe Uhr für den eigenen Spieler, zum Anzeigen
var _bin_draussen := false
var _uhr := 0.0
var _gezeigt := 0
var _feld := Spielfeld.new()


func _init() -> void:
	name = "MisterX"
	add_child(_feld)


func titel() -> String:
	return "Mister X"


func zeichen() -> Texture2D:
	return Minimap.HUT


func kurz() -> String:
	return "Einer flieht, die anderen jagen ihn. Alle %d Sekunden zeigt die Karte, wo er ist. Am besten ab drei Leuten." % MELDEN


func anleitung() -> String:
	var f := netz.figur(x)
	if f and f.ich:
		return "Du bist Mister X! Halte %d Minuten durch.\nWer schießt, verrät sich" % roundi(JAGD / 60.0)
	return "%s ist Mister X. Fangt ihn mit %d Treffern!\nAlle %d Sekunden steht auf der Karte, wo er ist" % [f.spielername if f else "Jemand", Paintball.LEBEN, MELDEN]


func auswuerfeln(leute: Array[Mitspieler]) -> Dictionary:
	var da := leute.map(func(f: Mitspieler) -> int: return f.nummer)
	if paintball.phase != Paintball.Phase.SPIEL:
		reihe = []   # neu gestartet, nicht der nächste Durchgang
	reihe = reihe.filter(func(n: int) -> bool: return da.has(n))
	var stand_ := paintball.punkte.duplicate()
	if reihe.is_empty():
		reihe = da.duplicate()
		reihe.shuffle()
		stand_ = {}
	var neu: int = reihe.pop_front()
	var zahl := plaetze().size()
	var platz := randi() % zahl
	var wohin := {neu: platz}
	var i := 0
	for n: int in da:
		if n != neu:
			wohin[n] = posmod(platz + JAEGER[i], zahl)
			i += 1
	return {"x": neu, "reihe": reihe, "plaetze": wohin, "punkte": stand_, "vorsprung": VORSPRUNG, "rest": JAGD, "naechste": 0.0, "spur": Vector3.INF, "pause": 0.0}


func stand() -> Dictionary:
	return {"x": x, "reihe": reihe, "vorsprung": vorsprung, "rest": rest, "naechste": _naechste, "spur": spur, "pause": _pause}


func einrichten(d: Dictionary) -> void:
	x = d.x
	reihe = (d.reihe as Array).duplicate()
	vorsprung = d.vorsprung
	rest = d.rest
	_naechste = d.naechste
	spur = d.spur
	_pause = d.pause
	_verrat = 0.0
	_kreis_leeren()
	_feld.aufbauen(MITTE, WEITE, netz.karte.haustueren(MITTE, WEITE))
	for f in netz.figuren():
		f.namenlos = f.nummer == x


func los() -> void:
	netz.spieler.fest = haelt_fest()
	paintball.meldung.emit("Lauf! Du hast %d Sekunden Vorsprung" % VORSPRUNG if _bin_x() else "Mister X hat %d Sekunden Vorsprung" % VORSPRUNG, 3.0)


func aufraeumen() -> void:
	x = 0
	vorsprung = 0.0
	_pause = 0.0
	spur = Vector3.INF
	_kreis_leeren()
	_feld.abbauen()
	for f in netz.figuren():
		f.namenlos = false


func _kreis_leeren() -> void:
	for d: Dictionary in [_uhren, _draussen, _orte, _unterwegs]:
		d.clear()
	_gesehen = 0.0
	_bin_draussen = false
	_uhr = 0.0


func gegangen(nummer: int) -> void:
	for d: Dictionary in [_uhren, _draussen, _orte, _unterwegs]:
		d.erase(nummer)


func _bin_x() -> bool:
	return netz.eigene() != null and netz.eigene().nummer == x


func haelt_fest() -> bool:
	return vorsprung > 0.0 and not _bin_x()


func ruht() -> bool:
	return _pause > 0.0


# Nur beim Gastgeber

func zaehlt(a: int, b: int) -> bool:
	return vorsprung <= 0.0 and _pause <= 0.0 and x != 0 and (a == x) != (b == x)


func lohn(schuetze: int) -> Variant:
	return paintball.punkte.get(schuetze, 0)


func rausgeworfen(schuetze: int, opfer: int) -> void:
	if opfer == x:
		_vorbei.rpc(schuetze, JAGD - rest)


func geschossen(nummer: int) -> void:
	var f := netz.figur(nummer)
	if f and nummer == x and vorsprung <= 0.0 and _pause <= 0.0 and _verrat <= 0.0 and paintball.phase == Paintball.Phase.SPIEL:
		_verrat = VERRAT
		_meldung.rpc(_wo(f), _naechste)


func platzwert(nummer: int, p: Vector2) -> float:
	var f := netz.figur(x)
	if f == null or nummer == x:
		return super(nummer, p)
	var weit := p.distance_to(Vector2(f.ort.x, f.ort.z))
	if weit < ABSTAND:
		return weit - 1000.0
	return -p.distance_to(Vector2(spur.x, spur.z)) if spur.is_finite() else -weit


func dazugekommen(nummer: int) -> void:
	_noch_einer.rpc(nummer)


func leiten(delta: float) -> void:
	_verrat = maxf(_verrat - delta, 0.0)
	if _pause > 0.0:
		_pause -= delta
		if _pause <= 0.0:
			_weiter()
		return
	var f := netz.figur(x)
	if f == null:
		_pause = 0.01
		return
	for g in netz.figuren():
		_merken(g)
	if vorsprung > 0.0:
		if vorsprung - delta <= 0.0:
			_jagd.rpc()
		return
	for g in netz.figuren():
		_kreisregel(g, delta)
	_gesehen = maxf(_gesehen - delta, 0.0)
	if _naechste <= 0.0:
		_meldung.rpc(_wo(f), MELDEN)
	elif _draussen.has(x) and _uhren[x] > ZU_WEIT and _gesehen <= 0.0:
		_gesehen = 1.0
		_meldung.rpc(f.ort, _naechste)
	if rest <= 0.0:
		_vorbei.rpc(0, JAGD)


static func im_kreis(p: Vector3) -> bool:
	return Vector2(p.x - MITTE.x, p.z - MITTE.z).length() <= WEITE


## Wo jemand ist. Wer gerade zurückgesetzt wurde, zählt schon an seinem neuen Ort
func _wo(f: Mitspieler) -> Vector3:
	return _orte[f.nummer][0] if _unterwegs.has(f.nummer) and _orte.has(f.nummer) else f.ort


## Merkt sich, wo jemand im Kreis sicher steht
func _merken(f: Mitspieler) -> void:
	var n := f.nummer
	# Von einem neuen Gast ist noch nichts angekommen, und beim Aussteigen und im Fenster wird die Figur geführt
	if not (f.ich or f.visible) or not f.ort.is_finite() or paintball.raus.has(n) or not im_kreis(f.ort) \
			or f.zustand & Mitspieler.BODEN == 0 or f.zustand & (Mitspieler.FENSTER | Mitspieler.STEIGT_AUS) != 0:
		return
	var liste: Array = _orte.get_or_add(n, [])
	if liste.size() < 2 or (liste[1] as Vector3).distance_to(f.ort) > SCHRITT:
		liste.push_front(f.ort)
		if liste.size() > ORTE:
			liste.pop_back()
	else:
		liste[0] = f.ort


## Wer zu lange draußen ist, muss zurück, Mister X wie Jäger
func _kreisregel(f: Mitspieler, delta: float) -> void:
	var n := f.nummer
	if paintball.raus.has(n):
		# Er steigt gleich neu ein, bis dahin liegt er vielleicht noch draußen
		_uhren.erase(n)
		_orte.erase(n)
		_unterwegs[n] = UNTERWEGS
		if _draussen.erase(n):
			_kreis.rpc_id(n, false, 0.0)
		return
	if not (f.ich or f.visible) or not f.ort.is_finite():
		return
	var drin := im_kreis(f.ort)
	if _unterwegs.has(n):
		_unterwegs[n] -= delta
		if drin or _unterwegs[n] <= 0.0:
			_unterwegs.erase(n)
		return
	if drin:
		if _draussen.erase(n):
			_kreis.rpc_id(n, false, _uhren[n])
		if _uhren.has(n):
			_uhren[n] -= delta * ABKLINGEN
			if _uhren[n] <= 0.0:
				_uhren.erase(n)
		return
	_uhren[n] = _uhren.get(n, 0.0) + delta
	if not _draussen.has(n):
		_draussen[n] = true
		_kreis.rpc_id(n, true, _uhren[n])
	if _uhren[n] >= HINAUS:
		_uhren.erase(n)
		_draussen.erase(n)
		_unterwegs[n] = UNTERWEGS
		_zuruecksetzen.rpc(n, _orte.get(n, []))


func _weiter() -> void:
	var da := netz.figuren().map(func(f: Mitspieler) -> int: return f.nummer)
	reihe = reihe.filter(func(n: int) -> bool: return da.has(n))
	if not reihe.is_empty():
		paintball.starten()
		return
	var beste := []
	var weit := -1.0
	for n: int in paintball.punkte:
		var p := float(paintball.punkte[n])
		if p > weit + 0.05:
			weit = p
			beste = [n]
		elif absf(p - weit) <= 0.05:
			beste.append(n)
	paintball.gewonnen(beste)


# Auf jedem Rechner

func takt(delta: float) -> void:
	if paintball.phase != Paintball.Phase.SPIEL or _pause > 0.0:
		return
	if _warnt():
		_uhr = minf(_uhr + delta, HINAUS)
		var noch := ceili(HINAUS - _uhr)
		if noch != _gezeigt and noch > 0:
			_gezeigt = noch
			paintball.meldung.emit("Zurück in den Kreis!\n%d" % noch, 1.2)
	if vorsprung > 0.0:
		# Den Schluss sagt der Gastgeber an
		vorsprung = maxf(vorsprung - delta, 0.001)
		return
	rest = maxf(rest - delta, 0.0)
	_naechste = maxf(_naechste - delta, 0.0)


@rpc("authority", "call_local", "reliable")
func _jagd() -> void:
	vorsprung = 0.0
	if paintball.phase == Paintball.Phase.SPIEL and not _bin_x():
		netz.spieler.fest = false
	paintball.meldung.emit("Sie sind hinter dir her!" if _bin_x() else "Die Jagd beginnt!", 2.5)


@rpc("authority", "call_local", "reliable")
func _meldung(wo: Vector3, naechste: float) -> void:
	spur = wo
	_naechste = naechste
	var name_ := netz.karte.strasse(wo)
	if _bin_x():
		# Draußen steht es schon auf dem Schild, und der Countdown ist wichtiger
		if not _warnt():
			paintball.meldung.emit("Sie wissen jetzt, wo du bist!", 1.8)
	else:
		paintball.meldung.emit("Mister X: %s" % (name_ if name_ != "" else "abseits der Straßen"), 3.0)


## Nur an den, der gerade hinausgelaufen oder zurückgekommen ist. Die Uhr läuft auf beiden Seiten gleich schnell weiter
@rpc("authority", "call_local", "reliable")
func _kreis(draussen: bool, uhr: float) -> void:
	_bin_draussen = draussen
	_uhr = uhr
	_gezeigt = 0
	if not draussen:
		paintball.meldung.emit("", 0.0)


## Zu lange draußen: zurück an den letzten sicheren Ort. Leben, Zeit und Rolle bleiben, Schutz gibt es keinen.
@rpc("authority", "call_local", "reliable")
func _zuruecksetzen(nummer: int, orte: Array) -> void:
	var f := netz.figur(nummer)
	if f == null:
		return
	if nummer == x and not orte.is_empty():
		spur = orte[0]
	if f.ich:
		_bin_draussen = false
		_uhr = 0.0
		paintball.meldung.emit("Zu lange außerhalb des Kreises!\n%s" % ("Du bist zurück, und sie wissen, wo" if _bin_x() else "Du bist zurück an deinem letzten Ort"), 3.0)
		_hinstellen(orte)
	elif nummer == x:
		var name_ := netz.karte.strasse(spur)
		paintball.meldung.emit("Mister X war zu weit weg und muss zurück:\n%s" % (name_ if name_ != "" else "abseits der Straßen"), 3.0)


## Stellt den eigenen Spieler an den neuesten Ort, an dem noch Platz ist. Eine Tür kann inzwischen zugefallen sein.
func _hinstellen(orte: Array) -> void:
	var s := netz.spieler
	var umzug := paintball._umzug
	# Ist nirgends mehr Platz, bleibt sein Startplatz
	var ziel: Vector3 = s.start
	netz.karte.laden(orte[0] if not orte.is_empty() else ziel)
	await get_tree().physics_frame
	await get_tree().physics_frame
	# Inzwischen rausgeworfen, oder der nächste Durchgang hat ihn schon versetzt
	if umzug != paintball._umzug or paintball.phase != Paintball.Phase.SPIEL or ruht() or (netz.eigene() and paintball.raus.has(netz.eigene().nummer)):
		return
	for p: Vector3 in orte:
		var da := Transform3D(Basis.IDENTITY, p + Vector3.UP * 0.35)
		if not s.test_move(da, Vector3.ZERO) and s.test_move(da, Vector3.DOWN * 0.9):
			ziel = p
			break
	if ziel == s.start:
		netz.karte.laden(ziel)
	s.aufhoeren()
	s.global_position = ziel + Vector3.UP * 0.05
	s.velocity = Vector3.ZERO
	s.kopf.rotation = Vector3(0.0, atan2(ziel.x - MITTE.x, ziel.z - MITTE.z), 0.0)
	s.figur.rotation.y = s.kopf.rotation.y + PI


@rpc("authority", "call_local", "reliable")
func _vorbei(schuetze: int, zeit: float) -> void:
	var f := netz.figur(x)
	paintball.punkte[x] = zeit
	_pause = WECHSEL
	if f:
		var a := netz.figur(schuetze)
		var text := "%s die ganze Zeit durchgehalten!" % ("Du hast" if f.ich else f.spielername + " hat")
		if a:
			text = "%s Mister X nach %s gefangen!" % ["Du hast" if a.ich else a.spielername + " hat", dauer(zeit)]
		paintball.meldung.emit(text, WECHSEL - 1.0)
	paintball.geaendert.emit()


@rpc("authority", "call_local", "reliable")
func _noch_einer(nummer: int) -> void:
	if not reihe.has(nummer):
		reihe.append(nummer)


# Für die Anzeige

## Läuft für uns gerade der Countdown?
func _warnt() -> bool:
	return _bin_draussen and not paintball.raus.has(netz.eigene().nummer if netz.eigene() else 0)


static func dauer(s: float) -> String:
	return "%d:%02d" % [floori(s / 60.0), floori(s) % 60]


func wertung(nummer: int) -> String:
	return dauer(JAGD - rest if nummer == x and _pause <= 0.0 else float(paintball.punkte.get(nummer, 0)))


func zusatz(nummer: int) -> String:
	return "  ist Mister X" if nummer == x else "  kommt noch dran" if reihe.has(nummer) else ""


func zeile() -> String:
	if paintball.phase != Paintball.Phase.SPIEL or _pause > 0.0 or x == 0:
		return ""
	if vorsprung > 0.0:
		return "Noch %d Sekunden Vorsprung" % ceili(vorsprung)
	if _warnt():
		return "Zurück in den Kreis, noch %d Sekunden%s" % [maxi(ceili(HINAUS - _uhr), 1), "!   ·   Sie sehen dich!" if _bin_x() and _uhr > ZU_WEIT else "!"]
	var text := "Noch %s" % dauer(rest)
	if _bin_x():
		return text + "   ·   Nächste Meldung in %d s" % ceili(_naechste)
	return text + "   ·   Neue Meldung in %d s" % ceili(_naechste)


## Die Jäger sehen einander und die letzte Meldung, Mister X nur, was sie von ihm wissen
func marken() -> Dictionary:
	var liste := {}
	if x == 0:
		return liste
	if not _bin_x():
		for f in netz.figuren():
			if not f.ich and f.nummer != x and f.visible:
				liste[f.nummer] = {"ort": f.global_position, "farbe": Netz.FARBEN[f.farbe], "rand": true}
	if spur.is_finite():
		liste["x"] = {"ort": spur, "bild": Minimap.HUT, "rand": true}
	return liste


func grenze() -> Dictionary:
	return {"ort": MITTE, "weite": WEITE}
