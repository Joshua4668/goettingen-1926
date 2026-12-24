extends RefCounted
## Nur zur Fehlersuche: ZUSATZ=...,wachhund.gd meldet, woran ein hängender Lauf hängt (eigener Faden, der auf den Puls des Hauptfadens achtet).


class Hund extends Node:
	var puls := 0
	var bild := 0
	var ende := false
	var faden := Thread.new()
	var karte
	var stadt

	func _ready() -> void:
		puls = Time.get_ticks_msec()
		RenderingServer.frame_post_draw.connect(func(): bild = Time.get_ticks_msec())
		faden.start(_wachen)

	func _process(_d: float) -> void:
		puls = Time.get_ticks_msec()

	func _exit_tree() -> void:
		ende = true
		faden.wait_to_finish()

	func _wachen() -> void:
		var gemeldet := false
		while not ende:
			OS.delay_msec(500)
			var steht := Time.get_ticks_msec() - puls
			if steht < 6000:
				gemeldet = false
			elif not gemeldet:
				gemeldet = true
				var innen = karte.innen
				print("ZUSATZ Wachhund: steht seit %d ms, letztes Bild vor %d ms, Aufträge %d, Kacheln wartend %s, Häuser wartend %s" % [steht, Time.get_ticks_msec() - bild, innen.auftraege.size(), stadt.wartend.keys(), innen.wartend.keys()])
				for a in innen.auftraege:
					print("ZUSATZ Wachhund: Auftrag fertig? ", WorkerThreadPool.is_task_completed(a[0]))
				OS.delay_msec(300)
				OS.kill(OS.get_process_id())   # nur dieser Testlauf


static func anwenden(welt: Node3D, karte, stadt: Node, _ordner: String) -> void:
	var h := Hund.new()
	h.karte = karte
	h.stadt = stadt
	welt.add_child(h)
	print("ZUSATZ Wachhund wacht")
