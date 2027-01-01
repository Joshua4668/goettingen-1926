class_name Paintball
extends Node
## Was in jeder Runde gleich ist: Vorlauf, Treffer, Leben, Neustart, Kutschen, Sieg. Kind von netz.gd.
## Worum es geht, sagt die Spielart (spielart.gd): gewöhnliches Paintball, Gänsejagd oder Mister X.
## Der Gastgeber entscheidet alles und sagt es den anderen, jeder Rechner führt es bei sich aus.

## Punkte, Phase oder Mitspieler haben sich geändert
signal geaendert
signal meldung(text: String, dauer: float)
## Farbe klatscht auf eine Figur
signal klatsch(ort: Vector3, normale: Vector3, farbe: Color, start: int)
## Eine Kutsche fährt hier weg, Farbkleckse auf ihr müssen mit verschwinden
signal kutsche_weg(ort: Vector3)
## Der Spieler an diesem Rechner ist getroffen (Farbe des Schützen) oder wieder im Spiel (durchsichtig)
signal schleier(farbe: Color)
## Er ist getroffen, aber noch im Spiel
signal gestreift(farbe: Color)

## FREI: zusammen herumlaufen, Treffer zählen nicht. START: alle stehen am Startplatz. ENDE: Pause nach dem Sieg.
enum Phase { FREI, START, SPIEL, ENDE }

## So viele Gegner muss man beim gewöhnlichen Paintball rauswerfen
const SIEG := 10
## So viele Treffer hält man aus, der letzte wirft einen raus
const LEBEN := 3
## Sekunden: Nach einem Treffer zählt so lange keiner, denn die Waffe schießt zehnmal je Sekunde.
## Wer so lange nicht getroffen wird, erholt sich, und so lange dauert dann jedes Leben.
const LUFT := 0.5
const RUHE := 30.0
const ERHOLEN := 4.0
## Sekunden: Vorlauf, liegen bleiben nach einem Treffer, unverwundbar danach, Pause bis zur nächsten Runde
const VORLAUF := 4.0
const LIEGEN := 3.0
const SCHUTZ := 3.0
const PAUSE := 12.0
## So lange wartet der Gastgeber höchstens auf die Meldung, dass jemand aus seiner Kutsche steigt
const ANKOMMEN := 10.0
## Startplätze (x, z) auf der Straße und wohin man schaut, dazu die Seite der Kutsche: 1 rechts, -1 links.
## Im Kreis sortiert. Von jedem sind es 163 bis 178 m bis zum Gänseliesel.
const PLAETZE: Array[Array] = [
	[Vector2(69.6, -143.7), Vector2(72.3, -116.5), -1.0],   # Weender Straße
	[Vector2(171.4, -78.2), Vector2(151.4, -69.6), 1.0],   # Barfüßerstraße
	[Vector2(197.5, -0.1), Vector2(170.2, 11.6), 1.0],     # Rote Straße
	[Vector2(112.8, 125.6), Vector2(87.8, 119.4), -1.0],    # Lange-Geismar-Straße
	[Vector2(14.7, 134.0), Vector2(14.0, 105.0), -1.0],     # Nikolaistraße
	[Vector2(-83.0, 10.7), Vector2(-56.7, 11.6), 1.0],     # Johannisstraße
	[Vector2(-71.0, -49.3), Vector2(-47.0, -47.4), -1.0],   # Paulinerstraße
	[Vector2(-19.2, -100.4), Vector2(-19.1, -71.2), 1.0],  # Gotmarstraße
]

var netz: Netz
var phase := Phase.FREI
## Alle Spielarten in der Reihenfolge des Menüs und die, die gerade gespielt wird
var arten: Array[Spielart] = [Spielart.new(), Gaensejagd.new(), MisterX.new()]
var art := arten[0]
## Nummer des Spielers und seine Punkte, bei jeder Spielart etwas anderes
var punkte := {}
## Wer gerade am Boden liegt und wer nach dem Neustart noch geschützt ist
var raus := {}
var schutz := {}
## Nur beim Gastgeber: Wer neu einsteigt, aber noch nicht aus der Kutsche steigt. Sein ort ist so lange noch der alte
var unterwegs := {}
## Treffer, die jemand gerade abbekommen hat, als Liste der Farbnummern ihrer Schützen. Und wie viele Sekunden der letzte her ist
var wunden := {}
var ruhe := {}
## Wessen Kutsche an welchem Startplatz steht, und die Kutschen selbst
var wagen := {}
var kutschen := {}

## Sekunden bis zur nächsten Phase
var uhr := 0.0
var _gezeigt := 0
var _umzug := 0


func _init() -> void:
	name = "Paintball"
	for a in arten:
		a.paintball = self
		add_child(a)


func _ready() -> void:
	for a in arten:
		a.netz = netz
	netz.geaendert.connect(_wer_ist_da)


func laeuft() -> bool:
	return phase != Phase.FREI


# Nur beim Gastgeber

## Beginnt eine Runde. Ohne Angabe wird dasselbe noch einmal gespielt.
func starten(neu: Spielart = art) -> void:
	var leute := netz.figuren()
	if netz.ist_gastgeber() and leute.size() >= 2:
		_aufstellen.rpc(arten.find(neu), neu.auswuerfeln(leute))


func beenden() -> void:
	if netz.ist_gastgeber() and laeuft():
		_frei.rpc(art.titel() + " ist beendet")


## Ein neuer Gast bekommt den Stand und fängt gleich mit an
func dazu(nummer: int) -> void:
	if not laeuft():
		return
	_stand.rpc_id(nummer, arten.find(art), art.stand(), phase, uhr, punkte, raus.keys(), schutz.keys(), wagen, wunden)
	if phase != Phase.ENDE:
		art.dazugekommen(nummer)
		neu_einsteigen(nummer)


## Schickt jemanden mit seiner Kutsche an einen Startplatz
func neu_einsteigen(nummer: int) -> void:
	unterwegs[nummer] = ANKOMMEN
	_zurueck.rpc(nummer, _bester_platz(nummer), punkte.get(nummer, 0))


func gewonnen(nummern: Array) -> void:
	_sieg.rpc(nummern)


## Wer schießt, ist nicht mehr geschützt
func hat_geschossen(nummer: int) -> void:
	if not netz.ist_gastgeber() or not laeuft():
		return
	if schutz.has(nummer):
		_schutz_weg.rpc(nummer)
	art.geschossen(nummer)


func _process(delta: float) -> void:
	uhr = maxf(uhr - delta, 0.0)
	if phase == Phase.START and ceili(uhr) != _gezeigt:
		_gezeigt = ceili(uhr)
		if _gezeigt > 0:
			meldung.emit("%s\n%d" % [art.anleitung(), _gezeigt], 1.5)
	for n: int in ruhe:
		ruhe[n] += delta
	if laeuft():
		art.takt(delta)
	if not netz.ist_gastgeber() or not laeuft():
		return
	for n: int in unterwegs.keys():
		unterwegs[n] -= delta
		var f := netz.figur(n)
		if unterwegs[n] <= 0.0 or (f and f.zustand & Mitspieler.STEIGT_AUS):
			unterwegs.erase(n)
	if phase == Phase.START and uhr <= 0.0:
		_los.rpc()
	elif phase == Phase.SPIEL:
		art.leiten(delta)
	elif phase == Phase.ENDE and uhr <= 0.0:
		starten()
	for n: int in raus.keys():
		raus[n] -= delta
		if raus[n] <= 0.0 and not art.ruht():
			neu_einsteigen(n)
	for n: int in schutz.keys():
		schutz[n] -= delta
		if schutz[n] <= 0.0:
			_schutz_weg.rpc(n)
	for n: int in wunden.keys():
		if not raus.has(n) and ruhe[n] >= RUHE + ERHOLEN:
			_erholt.rpc(n)


func leben(nummer: int) -> int:
	return LEBEN - (wunden.get(nummer, []) as Array).size()


## Wie weit das nächste Leben schon zurück ist, 0 bis 1
func erholung(nummer: int) -> float:
	return clampf((ruhe.get(nummer, 0.0) - RUHE) / ERHOLEN, 0.0, 1.0) if wunden.has(nummer) and not raus.has(nummer) else 0.0


## Der Platz, der der Spielart am besten gefällt, mit etwas Zufall. Wo eine fremde Kutsche steht, geht es nicht.
func _bester_platz(nummer: int) -> int:
	var bester := 0
	var weite := -INF
	var plaetze := art.plaetze()
	for i in plaetze.size():
		if wagen.keys().any(func(n: int) -> bool: return n != nummer and wagen[n] == i):
			continue
		var wert := art.platzwert(nummer, plaetze[i][0]) + randf() * 30.0
		if wert > weite:
			weite = wert
			bester = i
	return bester


# Treffer: Der Rechner des Schützen meldet, der Gastgeber wertet

## stelle ist der Ort des Treffers, gemessen von den Füßen der Figur
func melden(opfer: int, stelle: Vector3, normale: Vector3, start: int) -> void:
	if netz.ist_gastgeber():
		_werten(1, opfer, stelle, normale, start)
	elif netz.aktiv():
		_treffer.rpc_id(1, opfer, stelle, normale, start)


@rpc("any_peer", "call_remote", "reliable")
func _treffer(opfer: int, stelle: Vector3, normale: Vector3, start: int) -> void:
	if netz.ist_gastgeber():
		_werten(multiplayer.get_remote_sender_id(), opfer, stelle, normale, start)


func _werten(schuetze: int, opfer: int, stelle: Vector3, normale: Vector3, start: int) -> void:
	if schuetze == opfer or netz.figur(schuetze) == null or netz.figur(opfer) == null:
		return
	if not stelle.is_finite() or not normale.is_finite() or stelle.length() > 3.0:
		return
	if phase == Phase.FREI:
		_getroffen.rpc(schuetze, opfer, stelle, normale, start, -1)
	elif phase == Phase.SPIEL and not raus.has(opfer) and not schutz.has(opfer):
		# Wer selbst schon liegt, darf mit einer Kugel, die noch flog, trotzdem treffen
		if not art.zaehlt(schuetze, opfer) or (wunden.has(opfer) and ruhe[opfer] < LUFT):
			_getroffen.rpc(schuetze, opfer, stelle, normale, start, -1)
			return
		_verwundet.rpc(schuetze, opfer)
		_getroffen.rpc(schuetze, opfer, stelle, normale, start, art.lohn(schuetze) if leben(opfer) <= 0 else -1)
		if raus.has(opfer):
			art.rausgeworfen(schuetze, opfer)


# Ab hier läuft alles auf jedem Rechner

@rpc("authority", "call_local", "reliable")
## d kommt aus auswuerfeln() der Spielart
func _aufstellen(nr: int, d: Dictionary) -> void:
	_leeren()
	art = arten[nr]
	art.einrichten(d)
	var plaetze: Dictionary = d.plaetze
	punkte = (d.get("punkte", {}) as Dictionary).duplicate()
	netz.fenster.alle_heil()
	phase = Phase.START
	uhr = VORLAUF
	_gezeigt = 0
	for n: int in plaetze:
		punkte.get_or_add(n, 0)
		_vorfahren(n, plaetze[n], true)
	var ich := netz.eigene()
	if ich and plaetze.has(ich.nummer):
		_hinstellen(plaetze[ich.nummer])
	geaendert.emit()


@rpc("authority", "call_local", "reliable")
func _los() -> void:
	phase = Phase.SPIEL
	netz.spieler.fest = false
	meldung.emit("Los!", 1.5)
	art.los()
	geaendert.emit()


## Ein Leben weniger. Beim letzten kommt gleich danach _getroffen und wirft raus.
@rpc("authority", "call_local", "reliable")
func _verwundet(schuetze: int, opfer: int) -> void:
	var a := netz.figur(schuetze)
	var b := netz.figur(opfer)
	if a == null or b == null:
		return
	if not wunden.has(opfer):
		wunden[opfer] = []
	wunden[opfer].append(a.farbe)
	ruhe[opfer] = 0.0
	if leben(opfer) > 0:
		if b.ich:
			gestreift.emit(Netz.FARBEN[a.farbe])
		elif a.ich:
			meldung.emit("%s hat noch %d Leben" % [b.spielername, leben(opfer)], 1.2)


## Lange genug nicht getroffen: Der letzte Treffer ist vergessen
@rpc("authority", "call_local", "reliable")
func _erholt(nummer: int) -> void:
	if wunden.has(nummer):
		wunden[nummer].pop_back()
		ruhe[nummer] = RUHE
		if wunden[nummer].is_empty():
			_heil(nummer)


func _heil(nummer: int) -> void:
	wunden.erase(nummer)
	ruhe.erase(nummer)


## stand sind die Punkte des Schützen danach. -1 heißt: Das Opfer bleibt im Spiel, es gibt nur Flecken
@rpc("authority", "call_local", "reliable")
func _getroffen(schuetze: int, opfer: int, stelle: Vector3, normale: Vector3, start: int, stand: Variant) -> void:
	var a := netz.figur(schuetze)
	var b := netz.figur(opfer)
	if a == null or b == null:
		return
	var farbe := Netz.FARBEN[a.farbe]
	var ort := b.global_position + stelle
	b.koerper().bekleckern(ort, normale, farbe)
	klatsch.emit(ort, normale, farbe, start)
	if stand < 0:
		return
	punkte[schuetze] = stand
	raus[opfer] = LIEGEN
	b.treffbar(false)
	b.koerper().umfallen()
	if b.ich:
		netz.spieler.fest = true
		schleier.emit(farbe)
		meldung.emit("Rausgeworfen von " + a.spielername, LIEGEN)
	elif a.ich:
		meldung.emit("Du hast %s rausgeworfen!" % b.spielername, 2.0)
	geaendert.emit()


@rpc("authority", "call_local", "reliable")
func _zurueck(nummer: int, platz: int, stand: Variant) -> void:
	raus.erase(nummer)
	_heil(nummer)
	schutz[nummer] = SCHUTZ
	punkte[nummer] = stand
	_vorfahren(nummer, platz, true)
	var f := netz.figur(nummer)
	if f:
		f.koerper().aufstehen()
		f.koerper().durchsichtig(true)
		f.treffbar(false)
		if f.ich:
			schleier.emit(Color.TRANSPARENT)
			_hinstellen(platz)
	geaendert.emit()


@rpc("authority", "call_local", "reliable")
func _schutz_weg(nummer: int) -> void:
	schutz.erase(nummer)
	var f := netz.figur(nummer)
	if f:
		f.koerper().durchsichtig(false)
		f.treffbar(not raus.has(nummer))


@rpc("authority", "call_local", "reliable")
func _sieg(nummern: Array) -> void:
	var stand := punkte.duplicate()
	var plaetze := wagen.duplicate()
	_leeren()
	punkte = stand
	for n: int in plaetze:
		_vorfahren(n, plaetze[n], false)
	phase = Phase.ENDE
	uhr = PAUSE
	var wer: Array[String] = []
	for f in netz.figuren():
		if nummern.has(f.nummer):
			wer.append("Du" if f.ich and nummern.size() == 1 else f.spielername)
	if not wer.is_empty():
		meldung.emit("%s %s gewonnen!\nGleich beginnt die nächste Runde" % [" und ".join(wer), "haben" if wer.size() > 1 else "hast" if wer[0] == "Du" else "hat"], PAUSE - 1.0)
	geaendert.emit()


@rpc("authority", "call_local", "reliable")
func _frei(grund: String) -> void:
	_leeren()
	meldung.emit(grund, 4.0)
	geaendert.emit()


@rpc("authority", "call_remote", "reliable")
func _stand(nr: int, d: Dictionary, phase_: Phase, uhr_: float, punkte_: Dictionary, liegen: Array, geschuetzt: Array, plaetze: Dictionary, wunden_: Dictionary) -> void:
	art = arten[nr]
	art.einrichten(d)
	phase = phase_
	uhr = uhr_
	punkte = punkte_
	wunden = wunden_
	for n: int in wunden:
		ruhe[n] = 0.0
	for n: int in plaetze:
		_vorfahren(n, plaetze[n], false)
	for n: int in liegen:
		raus[n] = LIEGEN
		if netz.figur(n):
			netz.figur(n).koerper().umfallen()
			netz.figur(n).treffbar(false)
	for n: int in geschuetzt:
		schutz[n] = SCHUTZ
		if netz.figur(n):
			netz.figur(n).koerper().durchsichtig(true)
			netz.figur(n).treffbar(false)
	geaendert.emit()


## Alles auf Anfang: niemand liegt, niemand ist geschützt, keine Punkte
func _leeren() -> void:
	art.aufraeumen()
	phase = Phase.FREI
	punkte = {}
	raus.clear()
	schutz.clear()
	unterwegs.clear()
	wunden.clear()
	ruhe.clear()
	for n: int in wagen.keys():
		_wegfahren(n)
	_umzug += 1
	netz.spieler.fest = false
	schleier.emit(Color.TRANSPARENT)
	netz.spieler.figur.aufstehen()
	netz.spieler.figur.durchsichtig(false)
	for f in netz.figuren():
		f.koerper().aufstehen()
		f.koerper().durchsichtig(false)
		f.treffbar(true)


func _wer_ist_da() -> void:
	if not laeuft():
		return
	if not netz.aktiv():
		_leeren()
	for n: int in punkte.keys():
		if netz.figur(n) == null:
			art.gegangen(n)
	for liste: Dictionary in [punkte, raus, schutz, unterwegs, wunden, ruhe]:
		for n: int in liste.keys():
			if netz.figur(n) == null:
				liste.erase(n)
	for n: int in wagen.keys():
		if netz.figur(n) == null:
			_wegfahren(n)
	if netz.ist_gastgeber() and laeuft() and netz.figuren().size() < 2:
		_frei.rpc(art.titel() + " ist beendet, du bist allein")
	geaendert.emit()


## Stellt die Kutsche eines Spielers neben seinen Startplatz
func _vorfahren(nummer: int, platz: int, aussteigen: bool) -> void:
	var f := netz.figur(nummer)
	if f == null:
		return
	if wagen.get(nummer, -1) != platz:
		_wegfahren(nummer)
		var k := Kutsche.new()
		k.farbe = Netz.FARBEN[f.farbe]
		add_child(k)
		k.vorfahren(art.plaetze()[platz])
		kutschen[nummer] = k
		wagen[nummer] = platz
	if aussteigen:
		(kutschen[nummer] as Kutsche).oeffnen(-art.plaetze()[platz][2])


func _wegfahren(nummer: int) -> void:
	if kutschen.has(nummer):
		var k: Kutsche = kutschen[nummer]
		kutsche_weg.emit(k.position)
		kutsche_weg.emit(k.position - k.basis.z * 3.2)   # dort steht das Pferd
		kutschen[nummer].queue_free()
	kutschen.erase(nummer)
	wagen.erase(nummer)


## Setzt den eigenen Spieler in seine Kutsche am Startplatz, sobald dort der Boden geladen ist, und lässt ihn aussteigen
func _hinstellen(platz: int) -> void:
	var eintrag: Array = art.plaetze()[platz]
	var p: Vector2 = eintrag[0]
	var blick: Vector2 = eintrag[1] - p
	var s := netz.spieler
	_umzug += 1
	var nr := _umzug
	s.fest = true
	netz.karte.laden(Vector3(p.x, 0.0, p.y))
	await get_tree().physics_frame
	await get_tree().physics_frame
	if nr != _umzug:
		return
	s.aufhoeren()
	s.global_position = Vector3(p.x, netz.karte.boden(p.x, p.y) + 0.1, p.y)
	s.start = s.global_position
	s.velocity = Vector3.ZERO
	s.kopf.rotation = Vector3(0.0, atan2(-blick.x, -blick.y), 0.0)
	s.figur.rotation.y = s.kopf.rotation.y + PI
	netz.waffe.voll()
	var seite: float = -eintrag[2]
	var k := Kutsche.lage(eintrag)
	k.origin.y = s.global_position.y - 0.1
	s.aussteigen(k * Kutsche.SITZ, k * (Kutsche.TRITT * Vector3(seite, 1.0, 1.0)), s.global_position, seite)
	s.fest = phase == Phase.START or art.haelt_fest()
