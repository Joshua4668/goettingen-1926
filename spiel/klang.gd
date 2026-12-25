class_name Klang
extends Node3D
## Alle Geräusche der Waffe und der Farbkugeln. Bekommt nur gesagt, was wo passiert, siehe welt.gd.
## Die Klänge mischt spiel/werkstatt/klang.py.

const BUS := "Waffe"
## So viele Kleckse können gleichzeitig zu hören sein
const STIMMEN := 8
## Lautstärke in Dezibel
const LAUT := {"schuss": -7.0, "hall": -9.0, "klecks": -3.0, "leer": -8.0, "trommel_raus": -8.0, "trommel_rein": -6.0, "spannen": -8.0}

## Drinnen hallt es kurz im Zimmer nach, draußen lang zwischen den Häusern
var drinnen := false:
	set(wert):
		drinnen = wert
		AudioServer.set_bus_effect_enabled(AudioServer.get_bus_index(BUS), 0, wert)
## Wie oft jedes Geräusch schon gespielt wurde, für die Prüfung
var gespielt := {}

var _nah := {}
var _kleckse: Array[AudioStreamPlayer3D] = []
var _naechster := 0
var _ferne: Array[AudioStreamPlayer3D] = []
var _naechste_ferne := 0
var _glas: Array[AudioStreamPlayer3D] = []


func _ready() -> void:
	_bus_anlegen()
	for name_: String in LAUT:
		if name_ == "klecks":
			continue
		var a := AudioStreamPlayer.new()
		a.stream = _mischung("schuss", 3, 1.05) if name_ == "schuss" else load("res://spiel/klang/%s.wav" % name_)
		a.volume_db = LAUT[name_]
		a.max_polyphony = 5 if name_ == "schuss" else 2
		a.bus = BUS
		add_child(a)
		_nah[name_] = a
	var klatscher := _mischung("klecks", 5, 1.15)
	for i in STIMMEN:
		var a := AudioStreamPlayer3D.new()
		a.stream = klatscher
		a.volume_db = LAUT["klecks"]
		a.unit_size = 6.0
		a.max_distance = 70.0
		a.bus = BUS
		add_child(a)
		_kleckse.append(a)
	var fern := _mischung("schuss", 3, 1.05)
	for i in STIMMEN:
		var a := AudioStreamPlayer3D.new()
		a.stream = fern
		a.unit_size = 16.0
		a.max_distance = 260.0
		a.bus = BUS
		add_child(a)
		_ferne.append(a)
	for i in 4:
		var a := AudioStreamPlayer3D.new()
		a.stream = _mischung("glas", 3, 1.08)
		a.volume_db = -2.0
		a.unit_size = 9.0
		a.max_distance = 140.0
		a.bus = BUS
		add_child(a)
		_glas.append(a)
	drinnen = false


## Eine Fensterscheibe zerspringt
func klirren(ort: Vector3) -> void:
	var a: AudioStreamPlayer3D = _glas.pop_front()
	_glas.append(a)
	a.global_position = ort
	a.play()
	gespielt["glas"] = gespielt.get("glas", 0) + 1


## Geräusch an der eigenen Waffe
func spielen(name_: String) -> void:
	_nah[name_].play()
	gespielt[name_] = gespielt.get(name_, 0) + 1


func schuss() -> void:
	spielen("schuss")
	if not drinnen:
		spielen("hall")


## Ein Mitspieler schießt, man hört, aus welcher Richtung
func schuss_fern(ort: Vector3) -> void:
	var a := _ferne[_naechste_ferne]
	_naechste_ferne = (_naechste_ferne + 1) % STIMMEN
	a.global_position = ort
	a.play()
	gespielt["schuss_fern"] = gespielt.get("schuss_fern", 0) + 1


## Farbe klatscht irgendwo in der Welt auf
func klecks(ort: Vector3) -> void:
	var a := _kleckse[_naechster]
	_naechster = (_naechster + 1) % STIMMEN
	a.global_position = ort
	a.play()
	gespielt["klecks"] = gespielt.get("klecks", 0) + 1


## Mehrere Aufnahmen im Wechsel, jede leicht anders hoch, damit Dauerfeuer nicht wie eine Maschine klingt
func _mischung(name_: String, zahl: int, tonhoehe: float) -> AudioStreamRandomizer:
	var m := AudioStreamRandomizer.new()
	m.playback_mode = AudioStreamRandomizer.PLAYBACK_RANDOM_NO_REPEATS
	m.random_pitch = tonhoehe
	m.random_volume_offset_db = 1.0
	for i in zahl:
		m.add_stream(-1, load("res://spiel/klang/%s_%d.wav" % [name_, i]))
	return m


## Eigener Kanal mit Zimmerhall und einer Grenze nach oben, sonst übersteuert Dauerfeuer
func _bus_anlegen() -> void:
	if AudioServer.get_bus_index(BUS) >= 0:
		return
	var i := AudioServer.bus_count
	AudioServer.add_bus(i)
	AudioServer.set_bus_name(i, BUS)
	var zimmer := AudioEffectReverb.new()
	zimmer.room_size = 0.35
	zimmer.damping = 0.6
	zimmer.wet = 0.22
	zimmer.dry = 0.9
	AudioServer.add_bus_effect(i, zimmer)
	var grenze := AudioEffectHardLimiter.new()
	grenze.ceiling_db = -1.0
	AudioServer.add_bus_effect(i, grenze)
