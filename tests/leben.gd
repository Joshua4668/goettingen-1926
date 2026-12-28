extends Node
## Drei Leben: Treffer, kurze Luft danach, Erholen, Rauswurf, Anzeige. Ein Spiel allein, der Mitspieler ist nur eine Puppe.
## Aufruf: godot --headless --fixed-fps 60 --path . res://tests/leben.tscn
## Mit "-- zielordner" und Fenster statt --headless kommen Bilder dazu.

const PUPPE := 77
const ORT := Vector3(0.0, 1.2, 0.3)

var welt: Node3D
var spiel: Paintball
var fehler := 0


func _ready() -> void:
	welt = load("res://spiel/start.tscn").instantiate()
	add_child(welt)
	spiel = welt.netz.paintball
	await _sekunden(0.5)
	_pruefen(not welt.leiste.visible, "Ohne Runde keine Leiste")
	_pruefen(welt.netz.eroeffnen("Berta", 0, true) == "", "Runde eröffnet")
	welt.netz._aufstellen(PUPPE, "Puppe", 2)
	await _sekunden(0.3)
	spiel.starten()
	spiel.uhr = 0.1
	await _sekunden(2.0)
	_pruefen(spiel.phase == Paintball.Phase.SPIEL and spiel.leben(1) == 3 and welt.leiste.visible, "Runde läuft, drei Leben, die Leiste ist da")
	await _foto("heil")
	_treffen(PUPPE, 1)
	_pruefen(spiel.leben(1) == 2 and not spiel.raus.has(1) and not welt.spieler.fest, "Erster Treffer: noch zwei Leben, man kann weiterlaufen")
	_treffen(PUPPE, 1)
	_pruefen(spiel.leben(1) == 2, "Dauerfeuer: Direkt danach zählt kein Treffer")
	await _sekunden(0.6)
	_treffen(PUPPE, 1)
	_pruefen(spiel.leben(1) == 1 and spiel.punkte[PUPPE] == 0, "Eine halbe Sekunde später zählt es wieder")
	await _foto("zwei_treffer")
	await _sekunden(28.0)
	_pruefen(spiel.leben(1) == 1 and spiel.erholung(1) == 0.0, "Nach 28 Sekunden noch keine Erholung")
	await _sekunden(4.0)
	_pruefen(spiel.erholung(1) > 0.2 and spiel.erholung(1) < 0.8, "Nach 32 Sekunden füllt sich die Leiste, %d %%" % roundi(spiel.erholung(1) * 100.0))
	await _foto("erholt_sich")
	await _sekunden(2.5)
	_pruefen(spiel.leben(1) == 2, "Nach 34 Sekunden ist ein Leben zurück")
	await _sekunden(4.0)
	_pruefen(spiel.leben(1) == 3 and spiel.wunden.is_empty(), "Vier Sekunden später auch das zweite")
	for i in 3:
		_pruefen(not spiel.raus.has(1), "Treffer %d kommt" % (i + 1))
		_treffen(PUPPE, 1)
		if i < 2:
			await _sekunden(0.6)
	_pruefen(spiel.raus.has(1) and spiel.punkte[PUPPE] == 1 and welt.spieler.fest, "Der dritte wirft raus, ein Punkt")
	await _foto("raus")
	await _sekunden(3.3)
	_pruefen(not spiel.raus.has(1) and spiel.leben(1) == 3, "Neustart mit drei Leben")
	await _sekunden(1.0)
	_pruefen(welt.leiste.stand == 3.0, "Die Leiste ist wieder voll")
	# Kurz vor dem Sieg
	spiel.punkte[1] = Paintball.SIEG - 1
	for i in 3:
		_treffen(1, PUPPE)
		await _sekunden(0.6)
	_pruefen(spiel.phase == Paintball.Phase.ENDE and spiel.punkte[1] == Paintball.SIEG and spiel.wunden.is_empty(), "Der letzte Rauswurf gewinnt")
	welt.netz.verlassen()
	print("Lebenstest: ", "ok" if fehler == 0 else "%d FEHLER" % fehler)
	get_tree().quit(mini(fehler, 1))


func _treffen(schuetze: int, opfer: int) -> void:
	spiel._werten(schuetze, opfer, ORT, Vector3.BACK, 1)


func _foto(name_: String) -> void:
	var a := OS.get_cmdline_user_args()
	if a.is_empty():
		return
	await _sekunden(0.25)
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%s.png" % [a[0], name_])


func _pruefen(gut: bool, was: String) -> void:
	print("ok      " if gut else "FEHLER  ", was)
	fehler += int(not gut)


func _sekunden(s: float) -> void:
	for i in roundi(s * 60.0):
		await get_tree().physics_frame
