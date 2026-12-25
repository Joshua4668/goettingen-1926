extends Node
## Zwei Spiele auf einem Rechner in einer Runde: Der Gastgeber startet den Gast selbst, beide prüfen, was sie voneinander sehen.
## Absprachen laufen über kleine Dateien. Aufruf: godot --headless --path . res://tests/mehrspieler.tscn

const HAUSTUER_WEIT := 150.0

var welt: Node3D
var netz: Netz
var ordner := ""
var gast := false
## Für jeden Gast startet der Gastgeber ein eigenes Spiel
var gaeste: Array[String] = ["gast"]
var rolle := ""
var fehler := 0
var gruende: Array[String] = []
var gemessen: Mitspieler
var spur: Array[Array] = []


func _ready() -> void:
	Engine.max_fps = 60
	process_priority = 100
	var a := OS.get_cmdline_user_args()
	gast = a.size() > 1
	rolle = a[0] if gast else ""
	ordner = a[1] if gast else OS.get_cache_dir().path_join("goettingen_mehrspieler_%d" % OS.get_process_id())
	DirAccess.make_dir_recursive_absolute(ordner)
	welt = load("res://spiel/start.tscn").instantiate()
	add_child(welt)
	netz = welt.netz
	netz.getrennt.connect(func(g: String) -> void: gruende.append(g))
	await _sekunden(1.0)
	if gast:
		await _gast()
		_melden(rolle + "_fertig", fehler)
		get_tree().quit(fehler)
		return
	var laufen := {}
	for g in gaeste:
		laufen[g] = OS.create_process(OS.get_executable_path(), ["--headless", "--path", ProjectSettings.globalize_path("res://"), scene_file_path, "--log-file", "%s/%s.log" % [ordner, g], "--", g, ordner])
	await _gastgeber()
	for g in gaeste:
		fehler += int(await _warten(g + "_fertig"))
		await _bis(func() -> bool: return not OS.is_process_running(laufen[g]), 5.0)
		if OS.is_process_running(laufen[g]):
			_pruefen(false, "%s hat sich beendet" % g)
			OS.kill(laufen[g])
		print(FileAccess.get_file_as_string("%s/%s.txt" % [ordner, g]))
	print("Mehrspielertest: ", "ok" if fehler == 0 else "%d FEHLER, Einzelheiten der Gäste in %s" % [fehler, ordner])
	if fehler == 0:
		for d in DirAccess.get_files_at(ordner):
			DirAccess.remove_absolute(ordner.path_join(d))
		DirAccess.remove_absolute(ordner)
	get_tree().quit(mini(fehler, 1))


func _gastgeber() -> void:
	var tueren := _tueren()
	await _schlechtes_wlan()
	welt.karte.zeit_setzen(2)
	welt.karte.tuer_setzen(tueren[0], true)
	var scheiben := _scheiben()
	netz.fenster.treffen(scheiben[0], welt.karte.scheiben.ort(scheiben[0]), Vector3.RIGHT)
	_pruefen(netz.eroeffnen("  Berta\n", 0, true) == "", "Runde eröffnet")
	_pruefen(netz.figuren().size() == 1 and netz.figuren()[0].spielername == "Berta", "Gastgeber steht in der Liste, Name ist sauber")
	# Volle Runde vortäuschen
	for i in 3:
		netz._gemeldet[100 + i] = {}
	_melden("voll", true)
	await _warten("voll_gesehen")
	netz._gemeldet.clear()
	_melden("frei", true)
	await _bis(func() -> bool: return netz.figuren().size() == 2, 20.0)
	_pruefen(netz.figuren().size() == 2, "Gast ist da")
	if netz.figuren().size() < 2:
		return
	var anna := netz.figuren()[1]
	_pruefen(anna.spielername == "Anna" and anna.farbe == 1, "Gast hat seinen Namen und eine freie Farbe")
	# Der Gast läuft los: Wie gleichmäßig sieht das hier aus?
	await _warten("laeuft")
	await _sekunden(1.0)
	await _gleichmaessig(anna, "Gast läuft gleichmäßig, ohne Ruckeln")
	var p: Array = await _warten("steht")
	await _sekunden(0.5)
	var ort := Vector3(p[0], p[1], p[2])
	_pruefen(anna.visible and anna.global_position.distance_to(ort) < 0.05, "Gast steht hier, wo er bei sich steht")
	# Der Gast ist an ihm vorbeigelaufen und hockt sich jetzt hin
	var gehoert: Dictionary = welt.klang.gespielt
	_pruefen(gehoert.get("schritt", 0) + gehoert.get("schritt_dumpf", 0) >= 6, "Seine Schritte waren hier zu hören, %d Stück" % (gehoert.get("schritt", 0) + gehoert.get("schritt_dumpf", 0)))
	await _bis(func() -> bool: return anna._koerper._hocke > 0.99, 10.0)
	_pruefen(anna._koerper._hocke > 0.99 and (anna._form.shape as CapsuleShape3D).height < 1.0 and not anna._schild.visible, "Gast hockt auch hier, sein Name ist weg")
	_melden("hocken_gesehen", true)
	# Türen und Tageszeit
	await _warten("tuer_auf")
	await _sekunden(0.4)
	_pruefen(Karte.ist_dabei(welt.karte.offene_tueren(), tueren[1]), "Tür vom Gast ist auch hier offen")
	await _bis(func() -> bool: return welt.karte.tuer(tueren[1]) != "", 15.0)
	_pruefen(welt.karte.tuer(tueren[1]) == "auf", "Das Haus lädt hier mit offener Tür")
	# Der Gast springt aus einem Fenster
	await _bis(func() -> bool: return anna._kunst == "fenster", 15.0)
	_pruefen(anna._kunst == "fenster", "Gast quetscht sich hier sichtbar durchs Fenster")
	await _bis(func() -> bool: return welt.karte.kaputte_scheiben().has(scheiben[1]), 3.0)
	_pruefen(welt.karte.kaputte_scheiben().has(scheiben[1]), "Seine Scheibe ist auch hier zerbrochen")
	await _sekunden(1.0)
	netz.fenster._seit[scheiben[1]] = Fensterbruch.HEIL
	await _warten("gesprungen")
	welt.karte.tuer_bewegen(tueren[1])
	_pruefen(not Karte.ist_dabei(welt.karte.offene_tueren(), tueren[1]), "Gastgeber schließt sie wieder")
	welt.karte.zeit_setzen(0)
	welt.spieler.global_position += Vector3(0.0, 0.0, 3.0)
	await _sekunden(0.6)
	var s: Vector3 = welt.spieler.global_position
	_melden("umgestellt", [s.x, s.y, s.z])
	await _warten("einmal_weg")
	await _bis(func() -> bool: return netz.figuren().size() == 1, 5.0)
	_pruefen(netz.figuren().size() == 1, "Gast ist gegangen, seine Figur ist weg")
	_melden("nochmal", true)
	await _bis(func() -> bool: return netz.figuren().size() == 2, 10.0)
	_pruefen(netz.figuren().size() == 2, "Gast kommt ein zweites Mal")
	await _sekunden(0.5)
	netz.verlassen()
	_pruefen(not netz.aktiv() and netz.figuren().is_empty(), "Gastgeber beendet die Runde")


## Schreibt mit, wo eine Figur in jedem Bild steht, nachdem sie sich bewegt hat
func _process(_delta: float) -> void:
	if gemessen:
		spur.append([Time.get_ticks_usec(), gemessen.global_position])


## Misst zwei Sekunden lang, wie ruhig eine Figur mit 5 m/s läuft. nachschub liefert auf Wunsch vor jedem Bild Pakete.
func _gleichmaessig(f: Mitspieler, was: String, nachschub := Callable()) -> void:
	spur.clear()
	gemessen = f
	for i in 120:
		if nachschub.is_valid():
			nachschub.call()
		await get_tree().process_frame
	gemessen = null
	var tempo: Array[float] = []
	for i in range(1, spur.size()):
		tempo.append((spur[i][1] as Vector3).distance_to(spur[i - 1][1]) * 1000000.0 / (spur[i][0] - spur[i - 1][0]))
	tempo.sort()
	var n := tempo.size()
	print("Mitspieler läuft hier mit %.1f m/s, langsamstes Zwanzigstel %.1f, schnellstes %.1f" % [tempo[n / 2], tempo[n / 20], tempo[n - 1 - n / 20]])
	_pruefen(absf(tempo[n / 2] - 5.0) < 0.6 and tempo[n / 20] > 3.5 and tempo[n - 1 - n / 20] < 6.5, was)


## Schlechtes WLAN ohne Netz nachgestellt: Pakete brauchen 5 bis 60 ms, jedes zwanzigste fehlt
func _schlechtes_wlan() -> void:
	var f := Mitspieler.new()
	f.farbe = 2
	add_child(f)
	var unterwegs: Array[Array] = []
	var stand := {"naechstes": Time.get_ticks_msec()}
	seed(1926)
	var nachschub := func() -> void:
		var jetzt := Time.get_ticks_msec()
		while stand.naechstes <= jetzt:
			if randf() > 0.05:
				unterwegs.append([stand.naechstes + randi_range(5, 60), stand.naechstes])
			stand.naechstes += roundi(1000.0 / Mitspieler.TAKT)
		while not unterwegs.is_empty() and unterwegs[0][0] <= jetzt:
			f.zeit = unterwegs.pop_front()[1] + 777777
			f.ort = Vector3(0.0, 0.0, fmod(f.zeit * 0.005, 100000.0))
			f._angekommen()
	for i in 90:
		nachschub.call()
		await get_tree().process_frame
	await _gleichmaessig(f, "Auch bei schlechtem WLAN läuft ein Mitspieler ruhig", nachschub)
	f.queue_free()


func _gast() -> void:
	var tueren := _tueren()
	await _warten("voll")
	netz.beitreten("127.0.0.1", "Anna", 0)
	await _bis(func() -> bool: return gruende.size() == 1, 10.0)
	_pruefen(gruende == ["Die Runde ist voll."], "Volle Runde wird abgelehnt")
	_melden("voll_gesehen", true)
	await _warten("frei")
	netz.fassung = 999
	netz.beitreten("127.0.0.1", "Anna", 0)
	await _bis(func() -> bool: return gruende.size() == 2, 10.0)
	_pruefen(gruende.size() == 2 and gruende[1].contains("verschiedene Fassungen"), "Andere Fassung wird abgelehnt")
	netz.fassung = Netz.FASSUNG
	netz.beitreten("127.0.0.1", "Anna", 0)
	await _bis(func() -> bool: return netz.figuren().size() == 2, 10.0)
	_pruefen(netz.aktiv() and not netz.ist_gastgeber() and netz.figuren().size() == 2, "Beigetreten, beide sind zu sehen")
	await _sekunden(0.5)
	_pruefen(welt.karte.zeit == 2, "Tageszeit vom Gastgeber übernommen")
	_pruefen(Karte.ist_dabei(welt.karte.offene_tueren(), tueren[0]), "Offene Tür vom Gastgeber übernommen")
	_pruefen(welt.waffe.farbe == Netz.FARBEN[1], "Eigene Farbe übernommen")
	var scheiben := _scheiben()
	_pruefen(welt.karte.kaputte_scheiben() == [scheiben[0]], "Zerbrochene Scheibe vom Gastgeber übernommen")
	var s: CharacterBody3D = welt.spieler
	s.kopf.rotation.y = PI / 2.0 - 0.1
	_melden("laeuft", true)
	_taste(KEY_W, true)
	await _sekunden(3.5)
	_taste(KEY_W, false)
	await _sekunden(1.0)
	_melden("steht", [s.global_position.x, s.global_position.y, s.global_position.z])
	await _sekunden(1.0)
	_taste(KEY_C, true)
	_taste(KEY_C, false)
	await _warten("hocken_gesehen")
	_taste(KEY_C, true)
	_taste(KEY_C, false)
	# Vor eine Haustür stellen und warten, bis ihr Haus geladen ist
	welt.karte.laden(tueren[1])
	s.global_position = tueren[1]
	await _bis(func() -> bool: return welt.karte.tuer(tueren[1]) != "", 15.0)
	welt.karte.tuer_bewegen(tueren[1])
	_pruefen(welt.karte.tuer(tueren[1]) == "auf", "Gast öffnet eine Haustür")
	_melden("tuer_auf", true)
	await _sekunden(2.0)
	var hier := s.global_position
	s.hinausspringen({"nr": scheiben[1], "bank": hier + Vector3(0.6, 0.8, 0.0), "draussen": hier + Vector3(1.2, 0.8, 0.0), "aus": Vector3.RIGHT})
	await _sekunden(0.6)
	_pruefen(welt.karte.kaputte_scheiben().has(scheiben[1]), "Beim Sprung ist die Scheibe zerbrochen")
	await _sekunden(0.6)
	s.global_position = welt.karte.scheiben.ort(scheiben[1]) + Vector3(30.0, 0.0, 0.0)
	await _bis(func() -> bool: return not welt.karte.kaputte_scheiben().has(scheiben[1]), 15.0)
	_pruefen(not welt.karte.kaputte_scheiben().has(scheiben[1]), "Der Gastgeber lässt sie überall wieder heil werden")
	_melden("gesprungen", true)
	var p: Array = await _warten("umgestellt")
	await _sekunden(0.4)
	_pruefen(welt.karte.tuer(tueren[1]) == "zu", "Gastgeber hat sie geschlossen, sie ist hier auch zu")
	_pruefen(welt.karte.zeit == 0, "Tageszeit wechselt mit")
	var berta: Mitspieler = netz.figuren().filter(func(f: Mitspieler) -> bool: return f.ich == null)[0]
	_pruefen(berta.global_position.distance_to(Vector3(p[0], p[1], p[2])) < 0.05, "Gastgeber steht hier, wo er bei sich steht")
	netz.verlassen()
	_pruefen(not netz.aktiv() and netz.figuren().is_empty(), "Runde verlassen")
	_melden("einmal_weg", true)
	await _warten("nochmal")
	netz.beitreten("127.0.0.1", "Anna", 3)
	await _bis(func() -> bool: return netz.figuren().size() == 2, 10.0)
	await _bis(func() -> bool: return gruende.size() == 3, 15.0)
	_pruefen(gruende.size() == 3 and gruende[2].contains("Runde ist zu Ende") and netz.figuren().is_empty(), "Gastgeber weg: Runde endet mit Hinweis")


## Zwei Scheiben, die nicht am Startplatz liegen, auf jedem Rechner dieselben. Die zweite gehört zu einem großen Gebäude, die haben die höchsten Nummern
func _scheiben() -> Array[int]:
	var liste: Array[int] = []
	for n: String in welt.karte.innen.haeuser.keys() + welt.karte.gross.haeuser.keys():
		for f: Dictionary in welt.karte.scheiben.fenster(n):
			var weit := (f.mitte as Vector3).distance_to(Karte.START)
			if weit > 40.0 and weit < 70.0:
				liste.append(f.nr)
	liste.sort()
	return [liste[0], liste[-1]]


## Zwei Haustüren nahe am Start, auf jedem Rechner dieselben
func _tueren() -> Array[Vector3]:
	var liste: Array[Vector3] = []
	for n in welt.karte.innen.haeuser:
		for t in welt.karte.innen.haeuser[n].tueren:
			var o := Vector3(t.ort[0], t.ort[1], t.ort[2])
			if o.distance_to(Karte.START) < HAUSTUER_WEIT:
				liste.append(o)
	liste.sort_custom(func(x: Vector3, y: Vector3) -> bool: return x.distance_to(Karte.START) < y.distance_to(Karte.START))
	return [liste[0], liste[1]]


func _pruefen(gut: bool, was: String) -> void:
	var zeile := ("ok      " if gut else "FEHLER  ") + (rolle.capitalize() + ": " if gast else "") + was
	if not gut:
		fehler += 1
	if not gast:
		print(zeile)
		return
	var datei := "%s/%s.txt" % [ordner, rolle]
	var d := FileAccess.open(datei, FileAccess.READ_WRITE if FileAccess.file_exists(datei) else FileAccess.WRITE)
	d.seek_end()
	d.store_line(zeile)


func _melden(was: String, wert: Variant) -> void:
	# Erst fertig schreiben, dann umbenennen, damit der andere nie eine halbe Datei liest
	var d := FileAccess.open(ordner + "/" + was + ".neu", FileAccess.WRITE)
	d.store_string(JSON.stringify([wert]))
	d.close()
	DirAccess.rename_absolute(ordner + "/" + was + ".neu", ordner + "/" + was + ".json")


func _warten(was: String) -> Variant:
	var datei := ordner + "/" + was + ".json"
	await _bis(func() -> bool: return FileAccess.file_exists(datei), 40.0)
	if not FileAccess.file_exists(datei):
		_pruefen(false, "Warten auf „%s“" % was)
		return [0.0, 0.0, 0.0] if was in ["steht", "umgestellt"] else 0
	return JSON.parse_string(FileAccess.get_file_as_string(datei))[0]


func _bis(fertig: Callable, sekunden: float) -> void:
	var ende := Time.get_ticks_msec() + sekunden * 1000.0
	while not fertig.call() and Time.get_ticks_msec() < ende:
		await get_tree().process_frame


func _sekunden(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _taste(k: Key, an: bool) -> void:
	var e := InputEventKey.new()
	e.physical_keycode = k
	e.pressed = an
	Input.parse_input_event(e)
