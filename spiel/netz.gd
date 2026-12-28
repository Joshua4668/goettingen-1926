class_name Netz
extends Node
## Mehrspieler im selben WLAN. Einer eröffnet die Runde, die anderen treten bei. Kind von welt.gd, ohne Runde tut es nichts.
## Verbindung, Figuren und Abgleich macht Godot selbst (ENet, MultiplayerSpawner, MultiplayerSynchronizer),
## offene Runden findet das Add-on LanDiscovery.

## Es ist jemand gekommen oder gegangen, oder die Runde hat begonnen oder aufgehört
signal geaendert
signal meldung(text: String)
## Ein Mitspieler ist aufgetaucht, die eigene Figur zählt nicht
signal figur_da(f: Mitspieler)
## Die eigene Verbindung steht, oder sie kam nicht zustande oder ist weg (Grund, leer = selbst beendet)
signal verbunden
signal getrennt(grund: String)

const PORT := 19260
const SPIELER := 4
## Bei jeder Änderung an dem, was übers Netz geht, um eins erhöhen. Nur gleiche Fassungen spielen zusammen.
const FASSUNG := 7
const KENNUNG := "goettingen-1926"
const FARBEN: Array[Color] = [Color("0fa3b1"), Color("f2b705"), Color("d81e5b"), Color("5b3fd6")]
const FARBNAMEN: Array[String] = ["Türkis", "Sonnengelb", "Himbeere", "Blauviolett"]
## So lange wartet man auf eine Antwort des Gastgebers
const GEDULD := 8.0

var karte: Karte
var fassung := FASSUNG
var spieler: CharacterBody3D
var waffe: Waffe
## Ruft offene Runden aus und findet sie
var suche := LanDiscovery.new()
var paintball := Paintball.new()
var fenster := Fensterbruch.new()

var _figuren := Node3D.new()
var _spawner := MultiplayerSpawner.new()
var _gemeldet := {}
var _name := ""
var _farbe := 0
var _versuch := 0
var _laeuft := false


func _init() -> void:
	name = "Netz"
	_figuren.name = "Figuren"
	add_child(_figuren)
	_spawner.name = "Spawner"
	_spawner.spawn_function = _figur
	add_child(_spawner)
	suche.name = "Suche"
	suche.game_id = KENNUNG
	add_child(suche)
	paintball.netz = self
	add_child(paintball)
	fenster.netz = self
	add_child(fenster)


func _ready() -> void:
	_spawner.spawn_path = _spawner.get_path_to(_figuren)
	var m := multiplayer as SceneMultiplayer
	m.auth_callback = _ausweis
	m.auth_timeout = GEDULD
	m.peer_authenticating.connect(_anklopfen)
	m.peer_connected.connect(_gekommen)
	m.peer_disconnected.connect(_gegangen)
	m.connected_to_server.connect(_drin)
	m.connection_failed.connect(func() -> void: _ende("Der Gastgeber antwortet nicht."))
	m.server_disconnected.connect(func() -> void: _ende("Die Runde ist zu Ende, der Gastgeber ist weg."))
	karte.tuer_bewegt.connect(_tuer)
	waffe.geschossen.connect(_geschossen)
	karte.zeit_gewechselt.connect(_zeit_gewechselt)


func _exit_tree() -> void:
	verlassen()
	(multiplayer as SceneMultiplayer).auth_callback = Callable()


## Läuft gerade eine gemeinsame Runde?
func aktiv() -> bool:
	return _laeuft


func ist_gastgeber() -> bool:
	return _laeuft and multiplayer.is_server()


## Alle Figuren der Runde, die eigene auch
func figuren() -> Array[Mitspieler]:
	var liste: Array[Mitspieler] = []
	for f in _figuren.get_children():
		if not f.is_queued_for_deletion():
			liste.append(f)
	return liste


func figur(nummer: int) -> Mitspieler:
	for f in figuren():
		if f.nummer == nummer:
			return f
	return null


## Die Figur des Spielers an diesem Rechner, null ohne Runde
func eigene() -> Mitspieler:
	return figur(multiplayer.get_unique_id()) if _laeuft else null


## Macht diesen Rechner zum Gastgeber. Gibt den Grund zurück, wenn es nicht geht, sonst "".
func eroeffnen(name_: String, farbe: int, nur_hier := false) -> String:
	verlassen()
	var p := ENetMultiplayerPeer.new()
	if nur_hier:
		p.set_bind_ip("127.0.0.1")
	# Ein paar Plätze mehr als nötig, damit wir selbst sagen können, dass die Runde voll ist
	if p.create_server(PORT, SPIELER + 3) != OK:
		return "Das geht nicht: Auf diesem Rechner läuft wohl schon eine Runde."
	multiplayer.multiplayer_peer = p
	_laeuft = true
	_name = sauber(name_)
	_aufstellen(1, _name, farbe)
	suche.start_advertising(_aushang())
	verbunden.emit()
	return ""


## Tritt einer Runde bei. Ob es geklappt hat, melden die Signale verbunden und getrennt.
func beitreten(adresse: String, name_: String, farbe: int, port := PORT) -> void:
	verlassen()
	_name = sauber(name_)
	_farbe = farbe
	var p := ENetMultiplayerPeer.new()
	if p.create_client(adresse, port) != OK:
		getrennt.emit("Diese Adresse gibt es nicht.")
		return
	multiplayer.multiplayer_peer = p
	_versuch += 1
	var nr := _versuch
	await get_tree().create_timer(GEDULD).timeout
	if nr == _versuch and not _laeuft:
		_ende("Der Gastgeber antwortet nicht. Seid ihr im selben WLAN, und darf das Spiel durch die Firewall?")


## Verlässt die Runde. Beim Gastgeber ist sie damit für alle zu Ende.
func verlassen() -> void:
	_versuch += 1
	_laeuft = false
	suche.stop_advertising()
	if multiplayer.multiplayer_peer is ENetMultiplayerPeer:
		multiplayer.multiplayer_peer.close()
		multiplayer.multiplayer_peer = OfflineMultiplayerPeer.new()
	_gemeldet.clear()
	for f in figuren():
		f.queue_free()
	spieler.figur.hemd()
	waffe.faerben(FARBEN[0])
	geaendert.emit()


func _ende(grund: String) -> void:
	verlassen()
	getrennt.emit(grund)


static func sauber(name_: String) -> String:
	var rein := ""
	for z in name_.left(16):
		if z.unicode_at(0) >= 32:
			rein += z
	rein = rein.strip_edges()
	return rein if rein != "" else "Namenlos"


## Kennzahl der Dateien, die bei allen gleich sein sollten. Leer im fertig gebauten Spiel, dort liegen sie nicht einzeln vor.
static func spielstand() -> String:
	if OS.has_feature("template"):
		return ""
	var s := ""
	for d in DirAccess.get_files_at("res://spiel"):
		if d.ends_with(".gd"):
			s += FileAccess.get_md5("res://spiel/" + d)
	for d in ["karte/stadt/stadt.json", "karte/stadt/wege.json", "karte/innen/haeuser.json"]:
		s += FileAccess.get_md5("res://" + d)
	return s.md5_text()


func _aushang() -> Dictionary:
	return {"name": _name, "port": PORT, "spieler": figuren().size(), "fassung": fassung}


# Anmeldung: Der Gast schickt seine Daten, der Gastgeber sagt ja oder nennt den Grund. Erst danach gehört er dazu.

func _anklopfen(id: int) -> void:
	if not multiplayer.is_server():
		(multiplayer as SceneMultiplayer).send_auth(id, var_to_bytes({"fassung": fassung, "name": _name, "farbe": _farbe}))


func _ausweis(id: int, daten: PackedByteArray) -> void:
	var m := multiplayer as SceneMultiplayer
	var d: Variant = bytes_to_var(daten)
	if not d is Dictionary:
		return
	if not multiplayer.is_server():
		if d.get("grund", "") is String and d.get("grund", "") != "":
			_ende.call_deferred(d.grund)
			return
		if d.get("stand", "") != spielstand() and d.get("stand", "") != "" and spielstand() != "":
			meldung.emit.call_deferred("Ihr habt nicht denselben Spielstand. Holt euch beide den neuesten, sonst passt manches nicht.")
		m.complete_auth(id)
		return
	var grund := ""
	if d.get("fassung") != fassung:
		grund = "Ihr habt verschiedene Fassungen des Spiels. Holt euch beide die neueste."
	elif figuren().size() + _gemeldet.size() >= SPIELER:
		grund = "Die Runde ist voll."
	m.send_auth(id, var_to_bytes({"grund": grund, "stand": spielstand()}))
	if grund == "":
		_gemeldet[id] = {"name": sauber(str(d.get("name", ""))), "farbe": int(d.farbe) if d.get("farbe") is int else 0}
		m.complete_auth(id)


func _gekommen(id: int) -> void:
	if not multiplayer.is_server() or not _gemeldet.has(id):
		return
	var g: Dictionary = _gemeldet[id]
	_gemeldet.erase(id)
	_aufstellen(id, g.name, g.farbe)
	_welt.rpc_id(id, karte.zeit, karte.offene_tueren())
	fenster.dazu(id)
	paintball.dazu(id)
	suche.update_info(_aushang())


func _gegangen(id: int) -> void:
	_gemeldet.erase(id)
	if not _laeuft or not multiplayer.is_server():
		return
	if figur(id):
		figur(id).queue_free()
	suche.update_info(_aushang())


func _drin() -> void:
	_laeuft = true
	verbunden.emit()


## Nur beim Gastgeber: neue Figur für alle. Ist die Wunschfarbe vergeben, gibt es die nächste freie.
func _aufstellen(id: int, name_: String, farbe: int) -> void:
	var weg := figuren().map(func(f: Mitspieler) -> int: return f.farbe)
	farbe = posmod(farbe, FARBEN.size())
	while weg.has(farbe):
		farbe = (farbe + 1) % FARBEN.size()
	_spawner.spawn({"nummer": id, "name": name_, "farbe": farbe})


## Baut auf jedem Rechner die Figur, ruft der Spawner auf
func _figur(d: Dictionary) -> Node:
	var f := Mitspieler.new()
	f.name = str(d.nummer)
	f.nummer = d.nummer
	f.spielername = d.name
	f.farbe = d.farbe
	f.set_multiplayer_authority(d.nummer)
	if d.nummer == multiplayer.get_unique_id():
		f.ich = spieler
		spieler.figur.hemd(FARBEN[d.farbe])
		waffe.faerben(FARBEN[d.farbe])
		if not multiplayer.is_server():
			_zum_start(d.farbe)
	else:
		f.tree_exiting.connect(func() -> void:
			if _laeuft:
				meldung.emit(d.name + " ist gegangen."))
		# Wer schon vorher da war, steht in der Liste und wird nicht einzeln gemeldet
		if multiplayer.is_server():
			meldung.emit(d.name + " ist da!")
		f.ready.connect(func() -> void: figur_da.emit(f))
	f.tree_exited.connect(func() -> void: geaendert.emit())
	f.ready.connect(func() -> void: geaendert.emit())
	return f


## Neue Gäste fangen am Markt an, nebeneinander
func _zum_start(platz: int) -> void:
	var p := Karte.START + Vector3(0.0, 0.0, 1.2 * platz)
	karte.laden(p)
	spieler.global_position = p
	spieler.velocity = Vector3.ZERO


# Schüsse. Jeder geht einzeln hinaus, höchstens zehn je Sekunde. Geht einer verloren, macht das nichts.

func _geschossen(ort: Vector3, richtung: Vector3, _farbe_: Color, start: int, streuung: float) -> void:
	if _laeuft:
		_schuss.rpc(Mitspieler.uhr(), ort, richtung, start, streuung)
		paintball.hat_geschossen(multiplayer.get_unique_id())


@rpc("any_peer", "call_remote", "unreliable")
func _schuss(zeit: int, ort: Vector3, richtung: Vector3, start: int, streuung: float) -> void:
	var f := figur(multiplayer.get_remote_sender_id())
	if f:
		f.schuss(zeit, ort, richtung, start, streuung)
		paintball.hat_geschossen(f.nummer)


# Türen und Tageszeit. Alles läuft über den Gastgeber, damit am Ende bei allen dasselbe gilt.

func _tuer(ort: Vector3, offen: bool) -> void:
	if ist_gastgeber():
		_tuer_steht.rpc(ort, offen)
	elif _laeuft:
		_tuer_bitte.rpc_id(1, ort, offen)


@rpc("any_peer", "call_remote", "reliable")
func _tuer_bitte(ort: Vector3, offen: bool) -> void:
	if ist_gastgeber() and ort.is_finite():
		karte.tuer_setzen(ort, offen)
		_tuer_steht.rpc(ort, offen)


@rpc("authority", "call_remote", "reliable")
func _tuer_steht(ort: Vector3, offen: bool) -> void:
	karte.tuer_setzen(ort, offen)


func _zeit_gewechselt(_zeitname: String, _nacht: bool) -> void:
	if ist_gastgeber():
		_zeit.rpc(karte.zeit)


@rpc("authority", "call_remote", "reliable")
func _zeit(i: int) -> void:
	karte.zeit_setzen(i)


## Was ein neuer Gast wissen muss
@rpc("authority", "call_remote", "reliable")
func _welt(zeit: int, tueren: Array[Vector3]) -> void:
	for ort in karte.offene_tueren():
		karte.tuer_setzen(ort, false)
	for ort in tueren:
		karte.tuer_setzen(ort, true)
	if karte.zeit != zeit:
		karte.zeit_setzen(zeit)
