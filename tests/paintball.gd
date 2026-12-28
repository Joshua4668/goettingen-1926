extends "res://tests/mehrspieler.gd"
## Eine Runde Paintball mit drei Spielen auf einem Rechner: Schüsse, Kleckse, Treffer, Neustart, Schutz, Sieg, später dazukommen.
## Aufruf: godot --headless --path . res://tests/paintball.tscn

var spiel: Paintball


func _init() -> void:
	gaeste = ["gast", "spaet"]


func _gastgeber() -> void:
	spiel = netz.paintball
	await _plaetze()
	_pruefen(netz.eroeffnen("Berta", 0, true) == "", "Runde eröffnet")
	spiel.starten()
	_pruefen(not spiel.laeuft(), "Allein fängt kein Paintball an")
	_melden("offen", true)
	await _bis(func() -> bool: return netz.figuren().size() == 2, 20.0)
	if netz.figuren().size() < 2:
		_pruefen(false, "Gast ist da")
		return
	var anna: int = netz.figuren()[1].nummer
	# Ohne Paintball gibt ein Treffer nur Flecken
	await _sekunden(0.5)
	spiel.melden(anna, Vector3(0.0, 1.2, 0.3), Vector3.BACK, 1)
	_pruefen(spiel.raus.is_empty() and spiel.punkte.is_empty(), "Vor dem Start zählt kein Treffer")
	spiel.starten()
	await _sekunden(1.5)
	var s: CharacterBody3D = welt.spieler
	var a: Vector3 = s.global_position
	var b := netz.figur(anna).global_position
	_pruefen(_platz(a) >= 0 and _platz(b) >= 0 and a.distance_to(b) > 100.0, "Beide stehen an Startplätzen, %d m auseinander" % a.distance_to(b))
	_pruefen(s.fest and spiel.phase == Paintball.Phase.START, "Vor dem Start kann niemand los")
	await _bis(func() -> bool: return spiel.phase == Paintball.Phase.SPIEL, 6.0)
	_pruefen(not s.fest and spiel.phase == Paintball.Phase.SPIEL, "Es geht los")
	# Der Gast stellt sich vor uns und schießt erst auf den Boden, dann auf uns
	var orte: Array = await _warten("boden_getroffen")
	await _sekunden(0.6)
	var gleich := 0
	for o: Array in orte:
		for e in welt.kleckse._liste:
			if (e.ort as Vector3).distance_to(Vector3(o[0], o[1], o[2])) < 0.05:
				gleich += 1
				break
	_pruefen(orte.size() >= 5 and gleich >= orte.size() - 1, "Kleckse des Gasts sind hier an denselben Stellen (%d von %d)" % [gleich, orte.size()])
	_pruefen(welt.klang.gespielt.get("schuss_fern", 0) >= 5, "Seine Schüsse sind zu hören")
	_melden("jetzt_ich", true)
	await _bis(func() -> bool: return spiel.raus.has(1), 15.0)
	_pruefen(spiel.raus.has(1) and spiel.punkte[anna] == 1 and spiel.leben(1) == 0, "Dreimal getroffen, ein Punkt für den Gast")
	_pruefen(s.fest and s.figur.liegt and s.figur._flecken.size() > 0, "Getroffener liegt mit Farbe auf der Jacke am Boden")
	var alt: Vector3 = s.global_position
	await _bis(func() -> bool: return not spiel.raus.has(1), 5.0)
	await _bis(func() -> bool: return s.kunst == "aussteigen", 2.0)
	_pruefen(s.kunst == "aussteigen" and spiel.kutschen.size() >= 2, "Er steigt aus seiner Kutsche")
	await _sekunden(1.7)
	_pruefen(not s.fest and not s.figur.liegt and _platz(s.global_position) >= 0 and s.global_position.distance_to(alt) > 20.0, "Neustart an einem anderen Platz")
	_pruefen(spiel.schutz.has(1), "Nach dem Neustart kurz geschützt")
	spiel._werten(anna, 1, Vector3(0.0, 1.2, 0.3), Vector3.BACK, 1)
	_pruefen(not spiel.raus.has(1) and spiel.punkte[anna] == 1, "Geschützt zählt kein Treffer")
	await _bis(func() -> bool: return not spiel.schutz.has(1), 4.0)
	_pruefen(not spiel.schutz.has(1), "Der Schutz endet")
	# Der Dritte kommt mitten im Spiel
	_melden("komm", true)
	await _warten("mittendrin")
	_pruefen(netz.figuren().size() == 3 and spiel.punkte.size() == 3, "Der Dritte spielt mit")
	_melden("wieder_weg", true)
	await _bis(func() -> bool: return netz.figuren().size() == 2, 6.0)
	await _sekunden(0.2)
	_pruefen(spiel.phase == Paintball.Phase.SPIEL and spiel.punkte.size() == 2, "Er geht, zu zweit geht es weiter")
	# Zehnter Rauswurf
	spiel.punkte[1] = Paintball.SIEG - 1
	await _bis(func() -> bool: return not spiel.schutz.has(anna), 4.0)
	for i in Paintball.LEBEN:
		_pruefen(spiel.phase == Paintball.Phase.SPIEL, "Treffer %d" % (i + 1))
		spiel.melden(anna, Vector3(0.0, 1.2, 0.3), Vector3.BACK, 1)
		await _sekunden(0.6)
	_pruefen(spiel.phase == Paintball.Phase.ENDE and spiel.punkte[1] == Paintball.SIEG, "Mit %d Rauswürfen gewonnen" % Paintball.SIEG)
	await _warten("sieg_gesehen")
	spiel.uhr = 0.2
	await _sekunden(0.8)
	_pruefen(spiel.phase == Paintball.Phase.START and spiel.punkte.values() == [0, 0], "Danach beginnt eine neue Runde bei null")
	_melden("neue_runde", true)
	await _bis(func() -> bool: return netz.figuren().size() == 1, 8.0)
	await _sekunden(0.2)
	_pruefen(not spiel.laeuft() and not s.fest, "Allein übrig: Paintball endet, man kann weiterlaufen")
	netz.verlassen()


func _gast() -> void:
	spiel = netz.paintball
	if rolle == "spaet":
		await _spaet()
		return
	await _warten("offen")
	netz.beitreten("127.0.0.1", "Anna", 1)
	await _bis(func() -> bool: return spiel.phase == Paintball.Phase.SPIEL, 20.0)
	_pruefen(spiel.phase == Paintball.Phase.SPIEL, "Es geht auch hier los")
	var s: CharacterBody3D = welt.spieler
	var berta := netz.figur(1)
	# Zehn Meter vor den Gastgeber, auf die Straße
	var platz := _platz(berta.global_position)
	var p: Vector2 = Paintball.PLAETZE[platz][0]
	p += (Paintball.PLAETZE[platz][1] - p).normalized() * 10.0
	welt.karte.laden(Vector3(p.x, 0.0, p.y))
	await get_tree().physics_frame
	await get_tree().physics_frame
	s.global_position = Vector3(p.x, welt.karte.boden(p.x, p.y) + 0.1, p.y)
	s.ego = true
	await _sekunden(0.8)
	s.kopf.rotation = Vector3(-0.6, s.kopf.rotation.y, 0.0)
	await _sekunden(0.2)
	welt.waffe.abzug = true
	for i in 48:
		s.kopf.rotation.y += 0.015
		await get_tree().physics_frame
	welt.waffe.abzug = false
	await _sekunden(0.3)
	_melden("boden_getroffen", welt.kleckse._liste.map(func(e: Dictionary) -> Array: return [e.ort.x, e.ort.y, e.ort.z]))
	await _warten("jetzt_ich")
	var d: Vector3 = berta.global_position + Vector3.UP * 1.1 - s.kopf.global_position
	s.kopf.rotation = Vector3(atan2(d.y, Vector2(d.x, d.z).length()), atan2(-d.x, -d.z), 0.0)
	await _sekunden(0.2)
	welt.waffe.abzug = true
	await _bis(func() -> bool: return spiel.raus.has(1), 5.0)
	welt.waffe.abzug = false
	_pruefen(spiel.raus.has(1) and berta.koerper().liegt, "Gastgeber getroffen, er liegt auch hier")
	await _bis(func() -> bool: return spiel.phase == Paintball.Phase.ENDE, 60.0)
	_pruefen(spiel.phase == Paintball.Phase.ENDE and spiel.punkte.get(1) == Paintball.SIEG and not s.fest, "Der Sieg kommt auch hier an")
	_melden("sieg_gesehen", true)
	await _warten("neue_runde")
	await _sekunden(0.3)
	_pruefen(spiel.phase == Paintball.Phase.START and _platz(s.global_position) >= 0 and s.fest, "Neue Runde, wieder am Startplatz")
	netz.verlassen()
	_pruefen(not spiel.laeuft() and not s.fest, "Wer geht, ist wieder frei")


func _spaet() -> void:
	await _warten("komm")
	netz.beitreten("127.0.0.1", "Carl", 1)
	await _bis(func() -> bool: return netz.figuren().size() == 3 and spiel.laeuft(), 10.0)
	await _sekunden(1.0)
	_pruefen(netz.figuren().size() == 3 and spiel.phase == Paintball.Phase.SPIEL, "Alle drei sind da, das Spiel läuft")
	_pruefen(spiel.punkte.values().has(1), "Punktestand übernommen")
	_pruefen(_platz(welt.spieler.global_position) >= 0 and not welt.spieler.fest, "Steht an einem Startplatz und kann los")
	_pruefen(netz.eigene().farbe != netz.figur(1).farbe and netz.eigene().farbe == 2, "Bekommt eine freie Farbe")
	_melden("mittendrin", true)
	await _warten("wieder_weg")
	netz.verlassen()


## Nummer des Startplatzes, an dem dieser Ort liegt, sonst -1
func _platz(ort: Vector3) -> int:
	for i in spiel.art.plaetze().size():
		if (spiel.art.plaetze()[i][0] as Vector2).distance_to(Vector2(ort.x, ort.z)) < 2.3:
			return i
	return -1


## Jeder Startplatz liegt frei auf der Straße, und man kann von dort losgehen
func _plaetze(liste: Array = Paintball.PLAETZE, wo := "") -> void:
	var schlecht: Array[String] = []
	for i in liste.size():
		for f in await _platz_fehler(liste[i]):
			schlecht.append("%d: %s" % [i, f])
	_pruefen(schlecht.is_empty(), "Alle %d Startplätze%s sind frei, auch mit Kutsche, und Passanten laufen herum %s" % [liste.size(), wo, ", ".join(schlecht)])


## Was an einem Startplatz nicht stimmt, leer ist gut
func _platz_fehler(platz: Array) -> Array[String]:
	var schlecht: Array[String] = []
	var frage := PhysicsShapeQueryParameters3D.new()
	var form := CapsuleShape3D.new()
	form.radius = 0.6
	form.height = 1.7
	frage.shape = form
	frage.exclude = [welt.spieler.get_rid()]
	var p: Vector2 = platz[0]
	var vorn := ((platz[1] as Vector2) - p).normalized()
	welt.karte.laden(Vector3(p.x, 0.0, p.y), 65.0)   # die nächste Kachelmitte ist bis zu 57 m entfernt
	await get_tree().physics_frame
	await get_tree().physics_frame
	# Mit Kutsche daneben: Sie steht frei auf der Straße, und die Passanten laufen um sie herum
	var k := Kutsche.new()
	add_child(k)
	k.vorfahren(platz)
	if not k.visible or absf(rad_to_deg(k.rotation.x)) > 6.0 or not _steht_frei(k):
		schlecht.append("Kutsche steht schlecht")
	for kette: PackedVector3Array in welt.passanten.ketten:
		for j in kette.size() - 1:
			if kette[j].distance_to(k.position) > 40.0:
				continue
			for u in 40:
				var weg := kette[j].lerp(kette[j + 1], u / 40.0)
				var o: Vector3 = k.to_local(welt.passanten.umgehen(weg))
				if absf(o.y) < 2.0 and absf(o.x) < 1.2 and o.z > -4.7 and o.z < 1.4 and not schlecht.has("Passanten laufen hindurch"):
					schlecht.append("Passanten laufen hindurch")
				if absf(welt.passanten.umgehen(weg).y - weg.y) > 0.3 and not schlecht.has("Höhe neben der Kutsche"):
					schlecht.append("Höhe neben der Kutsche")
	await get_tree().physics_frame
	for m in [0.0, 1.5, 3.0, 5.0]:
		var q: Vector2 = p + vorn * m
		var h: float = welt.karte.boden(q.x, q.y)
		frage.transform.origin = Vector3(q.x, h + 1.25, q.y)
		if absf(h) > 5.0 or not (welt as Node3D).get_world_3d().direct_space_state.intersect_shape(frage, 1).is_empty():
			schlecht.append("nach %.1f m, Boden %.1f" % [m, h])
	var zweite := Kutsche.new()
	add_child(zweite)
	zweite.vorfahren(platz)
	if absf(zweite.position.y - k.position.y) > 0.05:
		schlecht.append("Kutsche schwebt")
	zweite.queue_free()
	k.queue_free()
	return schlecht


func _steht_frei(k: Kutsche) -> bool:
	var frage := PhysicsShapeQueryParameters3D.new()
	var form := BoxShape3D.new()
	form.size = Vector3(1.9, 1.5, 3.0)
	frage.shape = form
	frage.exclude = [k._koerper.get_rid(), welt.spieler.get_rid()]
	frage.transform = k.global_transform * Transform3D(Basis.IDENTITY, Vector3(0.0, 1.1, -0.2))
	if not k.get_world_3d().direct_space_state.intersect_shape(frage, 1).is_empty():
		return false
	form.size = Vector3(0.9, 1.4, 2.8)   # das Pferd davor
	frage.transform = k.global_transform * Transform3D(Basis.IDENTITY, Vector3(0.0, 1.15, -3.35))
	return k.get_world_3d().direct_space_state.intersect_shape(frage, 1).is_empty()
