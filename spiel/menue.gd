class_name Menue
extends CanvasLayer
## Startmenü über der laufenden Stadt: allein spielen, Runde eröffnen, im WLAN beitreten. Mit Esc kommt man wieder hierher.

const DATEI := "user://spieler.cfg"
const DUNKEL := Color(0.13, 0.09, 0.06)
const HELL := Color(0.96, 0.90, 0.78)
const GOLD := Color(0.85, 0.62, 0.27)

var welt: Node3D
var _farbe := 0
var _gestartet := false

var _name := LineEdit.new()
var _farbknoepfe: Array[Button] = []
var _eingaben := VBoxContainer.new()
var _allein: Button
var _eroeffnen: Button
var _runden_titel: Label
var _runden := VBoxContainer.new()
var _adresse := LineEdit.new()
var _verbinden: Button
var _weiter: Button
var _arten := HBoxContainer.new()
var _arten_text: Label
var _beenden: Button
var _trennen: Button
var _hinweis: Label


func _ready() -> void:
	layer = 10
	_bauen()
	_laden()
	var netz: Netz = welt.netz
	netz.suche.games_changed.connect(func(_r: Array[Dictionary]) -> void: _runden_zeigen())
	netz.verbunden.connect(_verbunden)
	netz.getrennt.connect(_getrennt)
	netz.geaendert.connect(_stand)
	netz.paintball.geaendert.connect(_stand)
	oeffnen()


func oeffnen() -> void:
	visible = true
	welt.menue_offen(true)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	_hinweis.text = ""
	_stand()


func schliessen() -> void:
	_gestartet = true
	visible = false
	welt.netz.suche.stop_listening()
	welt.menue_offen(false)
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo and event.physical_keycode == KEY_ESCAPE:
		get_viewport().set_input_as_handled()
		if not visible:
			oeffnen()
		elif _gestartet:
			schliessen()


# Aufbau

func _bauen() -> void:
	var grund := ColorRect.new()
	grund.color = Color(DUNKEL, 0.55)
	grund.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(grund)
	var mitte := CenterContainer.new()
	mitte.set_anchors_preset(Control.PRESET_FULL_RECT)
	mitte.theme = _stil()
	add_child(mitte)
	var tafel := PanelContainer.new()
	mitte.add_child(tafel)
	var spalte := VBoxContainer.new()
	spalte.custom_minimum_size.x = 620.0
	spalte.add_theme_constant_override("separation", 14)
	tafel.add_child(spalte)

	var titel := _text("Göttingen 1926", 58, GOLD)
	titel.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	spalte.add_child(titel)

	_weiter = _knopf("Weiterspielen", schliessen)
	spalte.add_child(_weiter)

	_eingaben.add_theme_constant_override("separation", 14)
	spalte.add_child(_eingaben)
	var zeile := HBoxContainer.new()
	zeile.add_theme_constant_override("separation", 12)
	_eingaben.add_child(zeile)
	_name.placeholder_text = "Dein Name"
	_name.max_length = 16
	_name.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	zeile.add_child(_name)
	var gruppe := ButtonGroup.new()
	for i in Netz.FARBEN.size():
		var k := Button.new()
		k.toggle_mode = true
		k.button_group = gruppe
		k.custom_minimum_size = Vector2(52.0, 52.0)
		k.tooltip_text = Netz.FARBNAMEN[i]
		for zustand in ["normal", "hover", "pressed", "hover_pressed"]:
			var s := StyleBoxFlat.new()
			s.bg_color = Netz.FARBEN[i]
			s.set_corner_radius_all(26)
			s.set_border_width_all(5 if zustand.contains("pressed") else 0)
			s.border_color = HELL
			k.add_theme_stylebox_override(zustand, s)
		k.pressed.connect(func() -> void: _farbe = i)
		_farbknoepfe.append(k)
		zeile.add_child(k)
	_allein = _knopf("Allein spielen", _allein_spielen)
	_eingaben.add_child(_allein)
	_eroeffnen = _knopf("Runde im WLAN eröffnen", _runde_eroeffnen)
	_eingaben.add_child(_eroeffnen)
	_runden_titel = _text("Offene Runden in deinem WLAN", 24, GOLD)
	_eingaben.add_child(_runden_titel)
	_runden.add_theme_constant_override("separation", 8)
	_eingaben.add_child(_runden)
	var von_hand := HBoxContainer.new()
	von_hand.add_theme_constant_override("separation", 12)
	_eingaben.add_child(von_hand)
	_adresse.placeholder_text = "oder Adresse, z. B. 192.168.178.20"
	_adresse.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_adresse.text_submitted.connect(func(_t: String) -> void: _von_hand())
	von_hand.add_child(_adresse)
	_verbinden = _knopf("Beitreten", _von_hand)
	von_hand.add_child(_verbinden)

	_arten.add_theme_constant_override("separation", 12)
	spalte.add_child(_arten)
	for a: Spielart in welt.netz.paintball.arten:
		var k := _knopf(a.titel(), _spielen.bind(a))
		k.icon = a.zeichen()
		k.vertical_icon_alignment = VERTICAL_ALIGNMENT_TOP
		k.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
		k.add_theme_constant_override("icon_max_width", 112)
		k.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		k.mouse_entered.connect(func() -> void: _arten_text.text = a.kurz())
		_arten.add_child(k)
	_arten_text = _text("", 21, HELL)
	_arten_text.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_arten_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_arten_text.custom_minimum_size = Vector2(620.0, 58.0)
	spalte.add_child(_arten_text)
	_beenden = _knopf("", _spiel_beenden)
	spalte.add_child(_beenden)
	_trennen = _knopf("Runde verlassen", _runde_verlassen)
	spalte.add_child(_trennen)
	spalte.add_child(_knopf("Spiel beenden", func() -> void: get_tree().quit()))
	_hinweis = _text("", 22, HELL)
	_hinweis.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_hinweis.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_hinweis.custom_minimum_size = Vector2(620.0, 62.0)
	spalte.add_child(_hinweis)


func _stil() -> Theme:
	var t := Theme.new()
	var schrift := SystemFont.new()
	schrift.font_names = ["Georgia", "Times New Roman", "serif"]
	t.default_font = schrift
	t.default_font_size = 28
	t.set_stylebox("panel", "PanelContainer", _kasten(Color(DUNKEL, 0.93), GOLD, 3, 36.0))
	t.set_stylebox("normal", "Button", _kasten(Color(0.26, 0.17, 0.11), GOLD.darkened(0.35), 2, 12.0))
	t.set_stylebox("hover", "Button", _kasten(Color(0.38, 0.25, 0.15), GOLD, 2, 12.0))
	t.set_stylebox("pressed", "Button", _kasten(Color(0.20, 0.13, 0.08), GOLD, 2, 12.0))
	t.set_stylebox("disabled", "Button", _kasten(Color(0.18, 0.13, 0.09), Color(0.3, 0.24, 0.18), 2, 12.0))
	t.set_stylebox("focus", "Button", StyleBoxEmpty.new())
	t.set_stylebox("normal", "LineEdit", _kasten(Color(0.08, 0.055, 0.035), GOLD.darkened(0.35), 2, 12.0))
	t.set_stylebox("focus", "LineEdit", _kasten(Color(0, 0, 0, 0), GOLD, 2, 12.0))
	t.set_color("font_color", "Button", HELL)
	t.set_color("font_color", "LineEdit", HELL)
	t.set_color("font_placeholder_color", "LineEdit", Color(HELL, 0.45))
	return t


func _kasten(flaeche: Color, rand: Color, dick: int, innen: float) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = flaeche
	s.border_color = rand
	s.set_border_width_all(dick)
	s.set_corner_radius_all(6)
	s.set_content_margin_all(innen)
	return s


func _text(text: String, groesse: int, farbe: Color) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_size_override("font_size", groesse)
	l.add_theme_color_override("font_color", farbe)
	return l


func _knopf(text: String, tun: Callable) -> Button:
	var k := Button.new()
	k.text = text
	k.pressed.connect(tun)
	return k


# Was gerade zu sehen ist

func _stand() -> void:
	var netz: Netz = welt.netz
	var aktiv := netz.aktiv()
	_weiter.visible = _gestartet
	_allein.visible = not _gestartet
	_eingaben.visible = not aktiv
	_trennen.visible = aktiv
	_trennen.text = "Runde für alle beenden" if netz.ist_gastgeber() else "Runde verlassen"
	var laeuft := netz.paintball.laeuft()
	var allein := netz.figuren().size() < 2
	_arten.visible = netz.ist_gastgeber() and not laeuft
	_arten_text.visible = _arten.visible
	_arten_text.text = "Es geht los, sobald noch jemand da ist." if allein else "Was wollt ihr spielen?"
	for k: Button in _arten.get_children():
		k.disabled = allein
		# Ausgegraut auch das Zeichen
		k.add_theme_color_override("icon_disabled_color", Color(1.0, 1.0, 1.0, 0.45))
	_beenden.visible = netz.ist_gastgeber() and laeuft
	_beenden.text = netz.paintball.art.titel() + " beenden"
	if not visible:
		return
	if aktiv:
		netz.suche.stop_listening()
		var wer := ", ".join(netz.figuren().map(func(f: Mitspieler) -> String: return f.spielername))
		_hinweis.text = "Dabei: " + wer
		if netz.ist_gastgeber():
			_hinweis.text += "\nFindet dich jemand nicht? Deine Adresse: " + _eigene_adresse()
	# Ohne Bild läuft nur ein Test, dort soll keine Firewall nachfragen
	elif DisplayServer.get_name() != "headless" and not netz.suche.start_listening():
		_hinweis.text = "Die Suche geht gerade nicht, vielleicht läuft das Spiel hier zweimal. Mit der Adresse klappt es trotzdem."
	_runden_zeigen()


func _runden_zeigen() -> void:
	for k in _runden.get_children():
		k.queue_free()
	var offen: Array[Dictionary] = welt.netz.suche.games()
	for r in offen:
		var zahl := int(r.info.get("spieler", 1))
		var k := _knopf("Runde von %s   (%d von %d)" % [r.info.get("name", "?"), zahl, Netz.SPIELER], _beitreten.bind(r.address, int(r.info.get("port", Netz.PORT))))
		if int(r.info.get("fassung", 0)) != Netz.FASSUNG:
			k.text += "   andere Fassung"
			k.disabled = true
		elif zahl >= Netz.SPIELER:
			k.disabled = true
		_runden.add_child(k)
	if offen.is_empty():
		_runden.add_child(_text("Noch keine gefunden, ich suche weiter …", 22, Color(HELL, 0.6)))


## Die Adresse, unter der andere im WLAN diesen Rechner wahrscheinlich erreichen
func _eigene_adresse() -> String:
	var gut: Array[String] = []
	for a in IP.get_local_addresses():
		if a.begins_with("192.168.") or a.begins_with("10.") or a.begins_with("172.20.10."):   # zuletzt der Hotspot eines iPhones
			gut.append(a)
	return " oder ".join(gut) if not gut.is_empty() else "unbekannt, bist du im WLAN?"


# Knöpfe

func _allein_spielen() -> void:
	_merken()
	schliessen()


func _runde_eroeffnen() -> void:
	_merken()
	var fehler: String = welt.netz.eroeffnen(_name.text, _farbe)
	if fehler != "":
		_hinweis.text = fehler


func _von_hand() -> void:
	var a := _adresse.text.strip_edges()
	if a.is_valid_ip_address():
		_beitreten(a, Netz.PORT)
	else:
		_hinweis.text = "Das ist keine gültige Adresse. Sie sieht aus wie 192.168.178.20."


func _beitreten(adresse: String, port: int) -> void:
	_merken()
	_warten(true)
	_hinweis.text = "Verbinde …"
	welt.netz.beitreten(adresse, _name.text, _farbe, port)


func _spielen(a: Spielart) -> void:
	welt.netz.paintball.starten(a)
	schliessen()


func _spiel_beenden() -> void:
	welt.netz.paintball.beenden()
	schliessen()


func _runde_verlassen() -> void:
	welt.netz.verlassen()
	_hinweis.text = ""


func _verbunden() -> void:
	_warten(false)
	if visible:
		schliessen()
	welt.zeigen("Runde eröffnet, die anderen können jetzt beitreten\nWas ihr spielt, wählst du mit Esc im Menü" if welt.netz.ist_gastgeber() else "Du bist dabei!", 5.0)


func _getrennt(grund: String) -> void:
	_warten(false)
	oeffnen()
	_hinweis.text = grund


func _warten(an: bool) -> void:
	for k: Button in [_eroeffnen, _allein, _verbinden]:
		k.disabled = an
	for k in _runden.get_children():
		if k is Button and an:
			k.disabled = true


# Name und Farbe bleiben bis zum nächsten Mal

func _laden() -> void:
	var c := ConfigFile.new()
	c.load(DATEI)
	_name.text = str(c.get_value("spieler", "name", ""))
	_farbe = clampi(int(c.get_value("spieler", "farbe", 0)), 0, Netz.FARBEN.size() - 1)
	_adresse.text = str(c.get_value("spieler", "adresse", ""))
	_farbknoepfe[_farbe].button_pressed = true


func _merken() -> void:
	var c := ConfigFile.new()
	c.set_value("spieler", "name", _name.text)
	c.set_value("spieler", "farbe", _farbe)
	c.set_value("spieler", "adresse", _adresse.text)
	c.save(DATEI)
