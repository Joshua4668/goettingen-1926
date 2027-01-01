extends "res://tests/paintball.gd"
## Mister X mit drei Spielen auf einem Rechner: Vorsprung, Meldungen, Verrat durch Schüsse, Fangen, Wechsel, Durchhalten, Sieg, später dazukommen.
## Aufruf: godot --headless --path . res://tests/misterx.tscn

## Weender Straße ganz im Norden: einmal kurz vor dem Kreisrand, einmal dahinter
const INNEN := Vector3(63.5, 0.0, -222.0)
const AUSSEN := Vector3(63.5, 0.0, -236.0)

var jagd: MisterX


func _gastgeber() -> void:
	spiel = netz.paintball
	jagd = spiel.arten[2]
	_pruefen(netz.eroeffnen("Berta", 0, true) == "", "Runde eröffnet")
	_melden("offen", true)
	await _bis(func() -> bool: return netz.figuren().size() == 2, 20.0)
	if netz.figuren().size() < 2:
		_pruefen(false, "Gast ist da")
		return
	var anna: int = netz.figuren()[1].nummer
	var s: CharacterBody3D = welt.spieler
	# Ausgelost wird sonst zufällig, hier sind wir zuerst dran
	var d := jagd.auswuerfeln(netz.figuren())
	_pruefen(d.reihe.size() == 1 and d.x != d.reihe[0] and d.plaetze[1] != d.plaetze[anna], "Ausgelost: einer flieht, der andere kommt danach dran")
	d.x = 1
	d.reihe = [anna]
	spiel._aufstellen.rpc(2, d)
	await _bis(func() -> bool: return spiel.phase == Paintball.Phase.SPIEL, 8.0)
	_pruefen(spiel.art == jagd and jagd.vorsprung > 19.0 and not s.fest, "Mister X darf sofort los")
	await _sekunden(0.5)
	_melden("vorsprung", true)
	await _warten("steht_fest")
	spiel._werten(anna, 1, Vector3(0.0, 1.2, 0.3), Vector3.BACK, 1)
	_pruefen(spiel.leben(1) == Paintball.LEBEN and not jagd.spur.is_finite(), "Im Vorsprung zählt kein Treffer, und niemand weiß, wo er ist")
	var start: Vector3 = s.global_position
	await _hin(AUSSEN)
	await _sekunden(0.5)
	_pruefen(jagd._uhren.is_empty() and not jagd.zeile().contains("Kreis"), "Im Vorsprung läuft draußen keine Uhr")
	await _hin(start)
	await _sekunden(0.2)
	jagd.vorsprung = 0.2
	await _bis(func() -> bool: return jagd.vorsprung == 0.0 and jagd.spur.is_finite(), 3.0)
	_pruefen(jagd.spur.distance_to(s.global_position) < 3.0, "Mit dem Beginn der Jagd kommt die erste Meldung")
	_melden("jagd", [jagd.spur.x, jagd.spur.z])
	await _warten("jagd_gesehen")
	# Weglaufen merkt keiner, schießen schon
	var alt: Vector3 = jagd.spur
	await _hin(Vector3(63.5, 0.0, 25.0))
	await _sekunden(0.8)
	_pruefen(jagd.spur == alt and jagd.marken().keys() == ["x"], "Unterwegs bleibt die alte Meldung stehen, und er sieht nur, was sie wissen")
	welt.waffe.abzug = true
	await _sekunden(0.3)
	welt.waffe.abzug = false
	await _sekunden(0.2)
	_pruefen(jagd.spur.distance_to(s.global_position) < 4.0, "Ein Schuss verrät ihn sofort")
	await _hin(Vector3(69.6, 0.0, -100.0))
	await _sekunden(0.5)
	jagd._naechste = 0.2
	await _sekunden(0.7)
	_pruefen(jagd.spur.distance_to(s.global_position) < 4.0 and jagd._naechste > MisterX.MELDEN - 1.0, "Nach %d Sekunden kommt die nächste Meldung" % MisterX.MELDEN)
	# Aus dem Kreis laufen
	await _hin(INNEN)
	await _sekunden(0.3)
	await _hin(AUSSEN)
	await _sekunden(0.3)
	_pruefen(jagd.zeile().contains("Zurück in den Kreis, noch 8") and welt.meldung.text.contains("Zurück in den Kreis!\n8"), "Draußen kommt sofort die Warnung: %s" % jagd.zeile())
	jagd._uhren[1] = 6.0
	await _hin(INNEN)
	await _sekunden(1.0)
	_pruefen(not jagd.zeile().contains("Kreis") and jagd._uhren.get(1, 0.0) > 5.0 and jagd._uhren[1] < 6.0, "Drinnen ist die Warnung weg, die Uhr läuft nur langsam zurück: %.1f s" % jagd._uhren.get(1, 0.0))
	await _hin(AUSSEN)
	await _sekunden(0.3)
	_pruefen(jagd.zeile().contains("noch 3 Sekunden") and jagd.zeile().contains("Sie sehen dich"), "Kurz hinein und wieder hinaus hilft nicht: %s" % jagd.zeile())
	_pruefen(jagd.spur.distance_to(s.global_position) < 2.0, "Draußen wird er gemeldet")
	spiel.wunden[1] = [1]
	spiel.ruhe[1] = 0.0
	var uebrig := jagd.rest
	await _bis(func() -> bool: return s.global_position.distance_to(INNEN) < 20.0 and MisterX.im_kreis(s.global_position), 5.0)
	await _sekunden(0.4)
	_pruefen(Vector2(s.global_position.x - INNEN.x, s.global_position.z - INNEN.z).length() < 1.5 and s.is_on_floor() and _passt(), "Nach Ablauf steht er wieder an seinem letzten Ort im Kreis")
	_pruefen(spiel.leben(1) == 2 and not spiel.schutz.has(1) and jagd.x == 1 and jagd.rest < uebrig and jagd.rest > uebrig - 6.0 and not s.fest, "Leben, Zeit und Rolle bleiben, Schutz gibt es keinen")
	_pruefen(jagd.spur.distance_to(s.global_position) < 2.0 and not jagd.zeile().contains("Kreis") and jagd._uhren.is_empty(), "Die Jäger wissen, wo er ist, die Uhr steht wieder auf Anfang")
	spiel._heil(1)
	# Ist der letzte Ort inzwischen zugestellt, gilt der davor
	var da: Vector3 = s.global_position
	var wand: Dictionary = {}
	for seite: float in [60.0, -60.0]:
		if wand.is_empty():
			wand = s.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(da + Vector3.UP * 1.2, da + Vector3(seite, 1.2, 0.0), 1, [s.get_rid()]))
	_pruefen(not wand.is_empty(), "Eine Wand zum Ausprobieren ist da")
	if not wand.is_empty():
		await jagd._hinstellen([Vector3(wand.position.x, da.y, wand.position.z), da])
		await _sekunden(0.3)
		_pruefen(s.global_position.distance_to(da) < 0.5 and _passt(), "Niemand landet in einer Wand")
	_melden("zurueckgesetzt", [s.global_position.x, s.global_position.z])
	# Auch der Jäger muss zurück, er läuft auf seinem eigenen Rechner hinaus
	var vorher: Vector3 = jagd.spur
	await _warten("jaeger_draussen")
	await _bis(func() -> bool: return jagd._unterwegs.has(anna), 10.0)
	_pruefen(jagd._unterwegs.has(anna), "Auch beim Jäger läuft die Uhr ab")
	await _bis(func() -> bool: return MisterX.im_kreis(netz.figur(anna).ort), 3.0)
	_pruefen(Vector2(netz.figur(anna).ort.x - INNEN.x, netz.figur(anna).ort.z - INNEN.z).length() < 1.5 and not spiel.schutz.has(anna) and jagd.spur == vorher, "Der Jäger steht wieder im Kreis, ohne Schutz, und verrät Mister X nicht")
	await _warten("jaeger_zurueck")
	# Der Dritte kommt dazu
	_melden("komm", true)
	await _warten("mittendrin")
	_pruefen(jagd.reihe.size() == 2, "Wer dazukommt, ist auch einmal dran")
	_melden("wieder_weg", true)
	await _bis(func() -> bool: return netz.figuren().size() == 2, 6.0)
	# Fangen
	var zeit := MisterX.JAGD - jagd.rest
	for i in Paintball.LEBEN:
		_pruefen(not spiel.raus.has(1), "Treffer %d, noch frei" % (i + 1))
		spiel._werten(anna, 1, Vector3(0.0, 1.2, 0.3), Vector3.BACK, 1)
		await _sekunden(0.6)
	_pruefen(spiel.raus.has(1) and jagd.ruht() and float(spiel.punkte[1]) >= zeit and spiel.punkte[anna] == 0, "Beim dritten Treffer gefangen, die Zeit steht: %s" % jagd.wertung(1))
	var gehalten: float = spiel.punkte[1]
	await _hin(AUSSEN)
	await _sekunden(0.5)
	_pruefen(jagd._uhren.is_empty() and jagd.zeile() == "", "In der Pause läuft draußen keine Uhr")
	_melden("gefangen", true)
	await _warten("gefangen_gesehen")
	jagd._pause = 0.2
	await _sekunden(0.8)
	_pruefen(jagd.x == anna and jagd.reihe.is_empty() and spiel.punkte[1] == gehalten and spiel.phase == Paintball.Phase.START, "Jetzt flieht der andere, die Zeit des Ersten bleibt")
	await _bis(func() -> bool: return spiel.phase == Paintball.Phase.SPIEL, 8.0)
	await _sekunden(1.5)
	_pruefen(s.fest and netz.figur(anna).namenlos and jagd.zeile().contains("Vorsprung"), "Der Jäger wartet, Mister X hat keinen Namen über dem Kopf")
	jagd.vorsprung = 0.2
	await _bis(func() -> bool: return not s.fest and jagd.spur.is_finite(), 3.0)
	_pruefen(not s.fest, "Dann darf auch der Jäger los")
	# Der Jäger fliegt raus
	await _bis(func() -> bool: return not spiel.schutz.has(1), 5.0)
	for i in Paintball.LEBEN:
		spiel._werten(anna, 1, Vector3(0.0, 1.2, 0.3), Vector3.BACK, 1)
		await _sekunden(0.6)
	_pruefen(spiel.raus.has(1) and spiel.punkte[anna] == 0 and not jagd.ruht(), "Auch Jäger fliegen raus, das gibt keine Punkte")
	await _hin(AUSSEN)
	await _sekunden(0.5)
	_pruefen(spiel.raus.has(1) and not jagd._uhren.has(1) and not jagd.zeile().contains("Kreis"), "Wer liegt, für den läuft keine Uhr")
	await _bis(func() -> bool: return not spiel.raus.has(1), 5.0)
	await _sekunden(0.8)
	_pruefen(_platz(s.global_position) >= 0 and s.global_position.distance_to(netz.figur(anna).ort) >= MisterX.ABSTAND - 5.0, "Er steigt neu ein, %d m von Mister X" % s.global_position.distance_to(netz.figur(anna).ort))
	_pruefen(not jagd._uhren.has(1) and not jagd._bin_draussen, "Nach dem Neustart kommt keine falsche Warnung")
	# Mister X auf dem anderen Rechner läuft hinaus
	_melden("lauf_hinaus", true)
	await _warten("x_draussen")
	await _bis(func() -> bool: return jagd._unterwegs.has(anna), 10.0)
	var text: String = welt.meldung.text
	await _bis(func() -> bool: return MisterX.im_kreis(netz.figur(anna).ort), 3.0)
	_pruefen(text.contains("Mister X war zu weit weg") and Vector2(netz.figur(anna).ort.x - INNEN.x, netz.figur(anna).ort.z - INNEN.z).length() < 1.5, "Auch ein Gast als Mister X muss zurück")
	_pruefen(jagd.spur.distance_to(netz.figur(anna).ort) < 1.5 and jagd.marken().has("x") and not spiel.schutz.has(anna), "Der Jäger bekommt die Meldung mit seinem Ort: %s" % text.replace("\n", " "))
	await _warten("x_zurueck")
	# Durchhalten
	jagd.rest = 0.2
	await _bis(func() -> bool: return jagd.ruht(), 3.0)
	_pruefen(spiel.punkte[anna] == MisterX.JAGD, "Durchgehalten: %s" % jagd.wertung(anna))
	jagd._pause = 0.2
	await _bis(func() -> bool: return spiel.phase == Paintball.Phase.ENDE, 3.0)
	_pruefen(spiel.phase == Paintball.Phase.ENDE and spiel.punkte[1] == gehalten and not s.fest, "Alle waren dran, wer länger durchhielt, gewinnt")
	await _warten("sieg_gesehen")
	spiel.uhr = 0.2
	await _sekunden(0.8)
	_pruefen(spiel.phase == Paintball.Phase.START and jagd.reihe.size() == 1 and spiel.punkte.values() == [0, 0], "Danach beginnt alles von vorn")
	_melden("geh", true)
	await _bis(func() -> bool: return netz.figuren().size() == 1, 8.0)
	await _sekunden(0.2)
	_pruefen(not spiel.laeuft() and jagd.x == 0 and not s.fest, "Allein ist Schluss")
	netz.verlassen()


func _gast() -> void:
	spiel = netz.paintball
	jagd = spiel.arten[2]
	if rolle == "spaet":
		await _spaet()
		return
	await _warten("offen")
	netz.beitreten("127.0.0.1", "Anna", 1)
	var s: CharacterBody3D = welt.spieler
	await _warten("vorsprung")
	await _bis(func() -> bool: return s.kunst == "", 3.0)
	_pruefen(jagd.x == 1 and s.fest and netz.figur(1).namenlos and jagd.marken().is_empty(), "Der Jäger wartet am Startplatz und weiß noch nichts")
	_melden("steht_fest", true)
	var p: Array = await _warten("jagd")
	await _bis(func() -> bool: return jagd.spur.is_finite(), 3.0)
	_pruefen(not s.fest and jagd.marken().has("x") and Vector2(jagd.spur.x - p[0], jagd.spur.z - p[1]).length() < 0.1, "Er darf los und sieht die Meldung auf der Karte: %s" % jagd.zeile())
	_melden("jagd_gesehen", true)
	p = await _warten("zurueckgesetzt")
	await _sekunden(0.3)
	_pruefen(welt.meldung.text.contains("Mister X war zu weit weg") and Vector2(jagd.spur.x - p[0], jagd.spur.z - p[1]).length() < 1.5, "Die Jäger erfahren, wo Mister X wieder steht: %s" % welt.meldung.text.replace("\n", " "))
	await _hinaus("jaeger_draussen")
	_pruefen(welt.meldung.text.contains("Du bist zurück an deinem letzten Ort"), "Dem Jäger wird gesagt, warum")
	_melden("jaeger_zurueck", true)
	await _warten("gefangen")
	await _bis(func() -> bool: return float(spiel.punkte[1]) > 0.0, 3.0)
	_pruefen(float(spiel.punkte[1]) > 0.0 and netz.figur(1).koerper().liegt, "Gefangen, auch hier zu sehen")
	_melden("gefangen_gesehen", true)
	await _bis(func() -> bool: return jagd.x == netz.eigene().nummer and spiel.phase == Paintball.Phase.SPIEL, 15.0)
	await _bis(func() -> bool: return s.kunst == "", 4.0)
	_pruefen(not s.fest and not netz.figur(1).namenlos and jagd.zeile() != "", "Jetzt fliehen wir selbst")
	await _warten("lauf_hinaus")
	await _hinaus("x_draussen")
	_pruefen(jagd.spur.distance_to(s.global_position) < 2.0 and welt.meldung.text.contains("sie wissen, wo"), "Mister X weiß, dass sie ihn sehen")
	_melden("x_zurueck", true)
	await _bis(func() -> bool: return spiel.phase == Paintball.Phase.ENDE, 40.0)
	_pruefen(spiel.phase == Paintball.Phase.ENDE and jagd.x == 0 and spiel.punkte[netz.eigene().nummer] == MisterX.JAGD, "Der Sieg kommt auch hier an")
	_melden("sieg_gesehen", true)
	await _warten("geh")
	netz.verlassen()
	_pruefen(not spiel.laeuft() and not s.fest and jagd.x == 0, "Wer geht, ist wieder frei")


func _spaet() -> void:
	await _warten("komm")
	netz.beitreten("127.0.0.1", "Carl", 1)
	await _bis(func() -> bool: return netz.figuren().size() == 3 and spiel.laeuft(), 10.0)
	await _sekunden(1.8)
	_pruefen(spiel.art == jagd and jagd.x == 1 and jagd.marken().has("x") and netz.figur(1).namenlos, "Der Dritte weiß, wen er sucht und wo er zuletzt war")
	_pruefen(_platz(welt.spieler.global_position) >= 0 and not welt.spieler.fest and welt.minimap.kreis.has("ort"), "Er steht am Startplatz, darf los und sieht die Grenze auf der Karte")
	_melden("mittendrin", true)
	await _warten("wieder_weg")
	netz.verlassen()


## Läuft als Gast aus dem Kreis und wartet, bis ihn der Gastgeber zurücksetzt
func _hinaus(was: String) -> void:
	var s: CharacterBody3D = welt.spieler
	await _hin(INNEN)
	await _sekunden(0.5)
	await _hin(AUSSEN)
	await _bis(func() -> bool: return jagd.zeile().contains("Kreis"), 2.0)
	_pruefen(jagd.zeile().contains("Zurück in den Kreis, noch 8"), "Die Warnung kommt auch beim Gast: %s" % jagd.zeile())
	_melden(was, true)
	await _sekunden(3.0)
	_pruefen(jagd.zeile().contains("noch 5") or jagd.zeile().contains("noch 4"), "Der Countdown läuft: %s" % jagd.zeile())
	await _bis(func() -> bool: return MisterX.im_kreis(s.global_position), 8.0)
	await _sekunden(0.3)
	_pruefen(Vector2(s.global_position.x - INNEN.x, s.global_position.z - INNEN.z).length() < 1.5 and s.is_on_floor() and _passt() and not s.fest and not jagd.zeile().contains("Kreis"), "Der Gast steht wieder im Kreis auf festem Boden")


## Steckt die eigene Figur nirgends fest?
func _passt() -> bool:
	var s: CharacterBody3D = welt.spieler
	return not s.test_move(Transform3D(Basis.IDENTITY, s.global_position + Vector3.UP * 0.35), Vector3.ZERO)


## Stellt den eigenen Spieler an einen Ort
func _hin(ort: Vector3) -> void:
	var s: CharacterBody3D = welt.spieler
	s.aufhoeren()
	welt.karte.laden(ort)
	await get_tree().physics_frame
	await get_tree().physics_frame
	s.global_position = Vector3(ort.x, welt.karte.boden(ort.x, ort.z) + 0.1, ort.z)
	s.velocity = Vector3.ZERO
