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
## Weiter weg vom Gänseliesel wird er dauernd gemeldet
const WEITE := 235.0
const ZU_WEIT := 3.0
const MITTE := Vector3(63.5, 0.0, 7.2)
## Die Jäger fangen auf den Startplätzen links, rechts und gegenüber von ihm an
const JAEGER: Array[int] = [2, -2, 4]
## Wer rausfliegt, steigt nah an der letzten Meldung wieder ein, aber nicht näher
const ABSTAND := 70.0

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
var _draussen := 0.0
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
	_draussen = 0.0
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
	_feld.abbauen()
	for f in netz.figuren():
		f.namenlos = false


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
		_meldung.rpc(f.ort, _naechste)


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
	if vorsprung > 0.0:
		if vorsprung - delta <= 0.0:
			_jagd.rpc()
		return
	_draussen = _draussen + delta if Vector2(f.ort.x - MITTE.x, f.ort.z - MITTE.z).length() > WEITE else 0.0
	if _naechste <= 0.0:
		_meldung.rpc(f.ort, MELDEN)
	elif _draussen > ZU_WEIT:
		_draussen = ZU_WEIT - 1.0
		_meldung.rpc(f.ort, _naechste)
	if rest <= 0.0:
		_vorbei.rpc(0, JAGD)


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
		paintball.meldung.emit("Sie wissen jetzt, wo du bist!", 1.8)
	else:
		paintball.meldung.emit("Mister X: %s" % (name_ if name_ != "" else "abseits der Straßen"), 3.0)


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
	var text := "Noch %s" % dauer(rest)
	if _bin_x():
		if Vector3(netz.spieler.global_position.x - MITTE.x, 0.0, netz.spieler.global_position.z - MITTE.z).length() > WEITE:
			return text + "   ·   Zu weit weg, sie sehen dich die ganze Zeit!"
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
