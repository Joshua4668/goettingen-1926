extends "res://tests/paintball.gd"
## Eine Runde Gänsejagd mit drei Spielen auf einem Rechner: aufheben, Sekunden sammeln, im Haus, fallen lassen, Grenze, Sieg, später dazukommen.
## Aufruf: godot --headless --path . res://tests/gaensejagd.tscn

var jagd: Gaensejagd


func _gastgeber() -> void:
	spiel = netz.paintball
	jagd = spiel.arten[1]
	await _viertel()
	_pruefen(netz.eroeffnen("Berta", 0, true) == "", "Runde eröffnet")
	_melden("offen", true)
	await _bis(func() -> bool: return netz.figuren().size() == 2, 20.0)
	if netz.figuren().size() < 2:
		_pruefen(false, "Gast ist da")
		return
	var anna: int = netz.figuren()[1].nummer
	var s: CharacterBody3D = welt.spieler
	spiel.starten(jagd)
	await _sekunden(1.5)
	_pruefen(spiel.art == jagd and _platz(s.global_position) >= 0 and _platz(netz.figur(anna).global_position) >= 0, "Beide stehen an Startplätzen im Viertel %s" % Gaensejagd.VIERTEL[jagd.viertel].name)
	_pruefen(jagd._gans != null and jagd.traeger == 0 and absf(jagd.ort.y - welt.karte.boden(jagd.ort.x, jagd.ort.z)) < 0.1, "Die Gans steht auf der Straße")
	await _bis(func() -> bool: return spiel.phase == Paintball.Phase.SPIEL, 6.0)
	# Aufheben
	await _hin(jagd.ort)
	await _bis(func() -> bool: return jagd.traeger == 1, 2.0)
	_pruefen(jagd.traeger == 1 and s.traegt and netz.eigene().arme().origin.distance_to(s.global_position) < 2.5, "Wer hingeht, hat die Gans")
	var schuesse: int = welt.waffe.schuesse
	welt.waffe.abzug = true
	await _sekunden(0.5)
	welt.waffe.abzug = false
	_pruefen(welt.waffe.schuesse == schuesse and not welt.waffe._vorn.visible and not welt.waffe._hand.visible, "Mit Gans keine Waffe")
	var vorher: float = spiel.punkte[1]
	await _sekunden(2.0)
	_pruefen(absf(spiel.punkte[1] - vorher - 2.0) < 0.4, "Zwei Sekunden tragen geben zwei Sekunden (%.1f)" % (spiel.punkte[1] - vorher))
	_melden("getragen", true)
	await _warten("getragen_gesehen")
	# Im Haus zählt es nur eine Weile
	var haus := _haus()
	await _hin(haus)
	await _sekunden(0.3)
	_pruefen(s.drinnen and jagd._im_haus, "Mit der Gans im Haus")
	jagd._haus = Gaensejagd.IM_HAUS - 0.5
	await _sekunden(0.8)
	vorher = spiel.punkte[1]
	await _sekunden(1.0)
	_pruefen(spiel.punkte[1] == vorher and jagd.zeile().contains("nach draußen"), "Zu lange im selben Haus zählt nicht mehr: %s" % jagd.zeile())
	var gans: Vector2 = Gaensejagd.VIERTEL[jagd.viertel].gans
	await _hin(Vector3(gans.x, 0.0, gans.y))
	await _sekunden(0.6)
	_pruefen(spiel.punkte[1] > vorher and jagd._haus > 0.0, "Draußen zählt es wieder")
	await _sekunden(Gaensejagd.LUEFTEN)
	_pruefen(jagd._haus == 0.0, "Nach %d Sekunden an der Luft ist auch das Haus wieder frei" % Gaensejagd.LUEFTEN)
	# Der Dritte kommt dazu und sieht, wer sie hat
	_melden("komm", true)
	await _warten("mittendrin")
	_melden("wieder_weg", true)
	await _bis(func() -> bool: return netz.figuren().size() == 2, 6.0)
	# Drei Treffer, dann fällt sie
	await _bis(func() -> bool: return not spiel.schutz.has(1), 4.0)
	for i in Paintball.LEBEN:
		_pruefen(jagd.traeger == 1, "Treffer %d, sie ist noch da" % (i + 1))
		spiel._werten(anna, 1, Vector3(0.0, 1.2, 0.3), Vector3.BACK, 1)
		await _sekunden(0.6)
	_pruefen(jagd.traeger == 0 and not s.traegt and jagd.ort.distance_to(s.global_position) < 2.0, "Beim dritten Treffer fällt sie herunter")
	_pruefen(spiel.punkte[1] > 3.0 and spiel.punkte[anna] == 0, "Die Sekunden bleiben, Treffer geben keine Punkte")
	await _liegen_lassen(1, "Gastgeber")
	_melden("hol_sie", true)
	await _bis(func() -> bool: return jagd.traeger == anna, 10.0)
	await _sekunden(0.4)
	var f := netz.figur(anna)
	_pruefen(jagd.traeger == anna and f._traegt and not f._waffe.visible and jagd._gans.global_position.distance_to(f.global_position) < 1.6, "Jetzt hat der Gast sie im Arm, auch hier zu sehen")
	_pruefen(jagd.marken().has("gans") and welt.minimap.marken.has("gans"), "Sie steht auf der Karte")
	# Auch der Gast verliert sie, wenn er rausfliegt, und holt sie sich danach wieder
	await _bis(func() -> bool: return not spiel.schutz.has(anna), 4.0)
	for i in Paintball.LEBEN:
		spiel._werten(1, anna, Vector3(0.0, 1.2, 0.3), Vector3.BACK, 1)
		await _sekunden(0.6)
	_pruefen(jagd.traeger == 0 and spiel.raus.has(anna) and not f._traegt, "Auch beim Gast fällt sie herunter")
	await _liegen_lassen(anna, "Gast")
	_melden("hol_sie_wieder", true)
	await _bis(func() -> bool: return jagd.traeger == anna, 10.0)
	_pruefen(jagd.traeger == anna, "Wer rausgeflogen ist, kann wieder hinlaufen und sie nehmen")
	# Grenze
	_melden("raus_hier", true)
	await _bis(func() -> bool: return jagd.traeger == 0, 12.0)
	_pruefen(jagd.traeger == 0 and jagd._drin(jagd.ort), "Außerhalb des Viertels entwischt sie und ist wieder drinnen")
	jagd._ausserhalb[anna] = Gaensejagd.VERLAUFEN - 0.2
	await _bis(func() -> bool: return _platz(f.ort) >= 0, 5.0)
	_pruefen(_platz(f.ort) >= 0, "Wer draußen bleibt, muss zurück an den Start")
	_pruefen(welt.klang.gespielt.get("gans", 0) + welt.klang.gespielt.get("gans_dumpf", 0) >= 2, "Sie schnattert")
	# Sieg
	await _bis(func() -> bool: return not spiel.raus.has(1), 5.0)
	await _sekunden(1.7)
	await _hin(jagd.ort)
	await _bis(func() -> bool: return jagd.traeger == 1, 3.0)
	var viertel := jagd.viertel
	spiel.punkte[1] = Gaensejagd.ZIEL - 0.5
	await _sekunden(1.0)
	_pruefen(spiel.phase == Paintball.Phase.ENDE and not s.traegt and jagd._gans == null, "Mit %d Sekunden gewonnen" % Gaensejagd.ZIEL)
	await _warten("sieg_gesehen")
	spiel.uhr = 0.2
	await _sekunden(0.8)
	_pruefen(spiel.phase == Paintball.Phase.START and jagd.viertel != viertel and spiel.punkte[1] == 0, "Die nächste Runde ist in einem anderen Viertel: %s" % Gaensejagd.VIERTEL[jagd.viertel].name)
	_melden("neue_runde", true)
	await _bis(func() -> bool: return jagd.traeger == anna, 20.0)
	_pruefen(jagd.traeger == anna, "Der Gast hat sie wieder")
	_melden("geh", true)
	await _bis(func() -> bool: return netz.figuren().size() == 1, 8.0)
	await _sekunden(0.2)
	_pruefen(not spiel.laeuft() and jagd._gans == null, "Er geht mit der Gans, allein ist Schluss")
	netz.verlassen()


func _gast() -> void:
	spiel = netz.paintball
	jagd = spiel.arten[1]
	if rolle == "spaet":
		await _spaet()
		return
	await _warten("offen")
	netz.beitreten("127.0.0.1", "Anna", 1)
	await _bis(func() -> bool: return spiel.phase == Paintball.Phase.SPIEL, 25.0)
	await _warten("getragen")
	_pruefen(jagd.traeger == 1 and spiel.punkte[1] > 1.0 and netz.figur(1)._traegt, "Auch hier hat der Gastgeber die Gans, %.1f s" % spiel.punkte[1])
	_melden("getragen_gesehen", true)
	await _warten("hol_sie")
	await _hin(jagd.ort)
	await _bis(func() -> bool: return jagd.traeger == netz.eigene().nummer, 4.0)
	_pruefen(welt.spieler.traegt, "Aufgehoben")
	await _warten("hol_sie_wieder")
	_pruefen(jagd.traeger == 0 and not welt.spieler.traegt and not netz.figur(1)._traegt and _platz(welt.spieler.global_position) >= 0, "Nach dem Rauswurf ohne Gans am Startplatz")
	await _hin(jagd.ort)
	await _warten("raus_hier")
	var aussen := jagd.mitte() + Vector3(Gaensejagd.VIERTEL[jagd.viertel].weite + 12.0, 0.0, 0.0)
	welt.spieler.global_position = aussen + Vector3.UP * 30.0
	var warnungen := {}
	for i in 400:
		# In der Luft halten, dort steht vielleicht ein Haus
		if jagd.traeger == 0:
			break
		warnungen[jagd.zeile()] = true
		welt.spieler.global_position = aussen + Vector3.UP * 30.0
		await get_tree().physics_frame
	_pruefen(jagd.traeger == 0 and not welt.spieler.traegt, "Entwischt")
	var gezaehlt := [4, 3, 2, 1].all(func(n: int) -> bool: return warnungen.has("Zurück ins Viertel, in %d s entwischt die Gans!" % n))
	_pruefen(gezaehlt, "Vorher zählt die Warnung herunter: %s" % ", ".join(warnungen.keys()))
	_pruefen(jagd.zeile() == "Zurück ins Viertel, in 6 s musst du an den Start!", "Ohne Gans geht es weiter: %s" % jagd.zeile())
	while _platz(welt.spieler.global_position) < 0 and spiel.phase == Paintball.Phase.SPIEL:
		welt.spieler.global_position = aussen + Vector3.UP * 30.0
		await get_tree().physics_frame
		if welt.spieler.fest or welt.spieler.kunst != "":
			break
	await _bis(func() -> bool: return spiel.phase == Paintball.Phase.ENDE, 30.0)
	_pruefen(spiel.phase == Paintball.Phase.ENDE and jagd._gans == null, "Der Sieg kommt auch hier an")
	_melden("sieg_gesehen", true)
	await _warten("neue_runde")
	await _bis(func() -> bool: return spiel.phase == Paintball.Phase.SPIEL, 8.0)
	await _hin(jagd.ort)
	await _warten("geh")
	netz.verlassen()
	_pruefen(not spiel.laeuft() and not welt.spieler.traegt and not welt.spieler.fest, "Wer geht, ist frei und hat keine Gans mehr")


func _spaet() -> void:
	await _warten("komm")
	netz.beitreten("127.0.0.1", "Carl", 1)
	await _bis(func() -> bool: return netz.figuren().size() == 3 and spiel.laeuft(), 10.0)
	await _sekunden(1.0)
	_pruefen(spiel.art == jagd and jagd.traeger == 1 and netz.figur(1)._traegt, "Der Dritte sieht, wer die Gans hat")
	_pruefen(_platz(welt.spieler.global_position) >= 0 and welt.minimap.kreis.has("ort"), "Er steht im Viertel und sieht die Grenze auf der Karte")
	_melden("mittendrin", true)
	await _warten("wieder_weg")
	netz.verlassen()


## Der Rausgeworfene steigt neu ein, und niemand hebt die Gans auf: Sie muss liegen bleiben, statt mit ihm an den Start zu springen
func _liegen_lassen(nummer: int, wer: String) -> void:
	var wo := jagd.ort
	var f := netz.figur(nummer)
	var geschnappt := false
	# Hier ist er schon wieder im Spiel, steht aber noch am alten Ort. Ob dazwischen ein Bild liegt, ist Glück, deshalb fest eins einschieben
	var gleich := func() -> void:
		if not spiel.raus.has(nummer) and jagd.traeger == 0:
			jagd.leiten(0.0)
	spiel.geaendert.connect(gleich)
	var ende := Time.get_ticks_msec() + 9000
	var da := INF
	while Time.get_ticks_msec() < minf(ende, da):
		await get_tree().process_frame
		geschnappt = geschnappt or jagd.traeger != 0
		if da == INF and not spiel.raus.has(nummer) and _platz(f.ort) >= 0:
			da = Time.get_ticks_msec() + 1500.0
	spiel.geaendert.disconnect(gleich)
	_pruefen(da < INF and not geschnappt and jagd.ort == wo, "%s steigt ohne Gans wieder ein, sie liegt noch da" % wer)


## Stellt den eigenen Spieler an einen Ort
func _hin(ort: Vector3) -> void:
	var s: CharacterBody3D = welt.spieler
	s.aufhoeren()
	welt.karte.laden(ort)
	await get_tree().physics_frame
	await get_tree().physics_frame
	s.global_position = Vector3(ort.x, (ort.y if ort.y != 0.0 else welt.karte.boden(ort.x, ort.z)) + 0.1, ort.z)
	s.velocity = Vector3.ZERO


## Ein Ort in einem offenen Haus des Viertels
func _haus() -> Vector3:
	for t: Dictionary in welt.karte.haustueren(jagd.mitte(), 60.0):
		var p: Vector3 = t.ort - t.aus * 1.6
		if welt.karte.drinnen(p + Vector3.UP * 0.1):
			return p
	_pruefen(false, "Kein Haus gefunden")
	return Vector3.ZERO


## Alle Viertel: Startplätze frei, die Gans steht frei, genug offene Häuser, Laternen an der Wand
func _viertel() -> void:
	var frage := PhysicsShapeQueryParameters3D.new()
	var form := CapsuleShape3D.new()
	form.radius = 0.5
	form.height = 1.7
	frage.shape = form
	frage.exclude = [welt.spieler.get_rid()]
	for v: Dictionary in Gaensejagd.VIERTEL:
		await _plaetze(v.plaetze, " " + v.name)
		var g: Vector2 = v.gans
		var h: float = welt.karte.boden(g.x, g.y)
		frage.transform.origin = Vector3(g.x, h + 1.25, g.y)
		var frei: bool = (welt as Node3D).get_world_3d().direct_space_state.intersect_shape(frage, 1).is_empty()
		var drin: bool = (v.plaetze as Array).all(func(p: Array) -> bool: return (p[0] as Vector2).distance_to(v.mitte) < v.weite - 4.0 and (p[0] as Vector2).distance_to(g) > 30.0)
		var tueren: int = welt.karte.haustueren(Vector3(v.mitte.x, 0.0, v.mitte.y), v.weite).size()
		_pruefen(frei and drin and tueren >= 12, "%s: Gans steht frei, Plätze liegen drin, %d Haustüren mit Laterne" % [v.name, tueren])
