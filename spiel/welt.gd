extends Node3D
## Das Spiel: verbindet Karte, Spieler, Passanten und Anzeige.

var karte: Karte
var spieler: CharacterBody3D
var passanten: Node3D
var waffe: Waffe
var kugeln: Farbkugeln
var kleckse: Kleckse
var kruemel: Kruemel
var klang: Klang
var vorrat: Label
var ort: Label
var ort_takt := 0.0
var hinweis: Label
var meldung: Label
var fps: Label
var meldung_zeit := 0.0


func _ready() -> void:
	karte = Karte.new()
	add_child(karte)
	spieler = CharacterBody3D.new()
	spieler.set_script(load("res://spiel/spieler.gd"))
	add_child(spieler)
	spieler.global_position = Karte.START
	spieler.start = Karte.START
	spieler.kopf.rotation.y = PI / 2.0 - 0.1
	karte.folgen(spieler)
	passanten = Node3D.new()
	passanten.set_script(load("res://spiel/passanten.gd"))
	add_child(passanten)
	passanten.spieler = spieler
	_waffe()
	_anzeige()
	karte.zeit_gewechselt.connect(_zeit_gewechselt)


## Waffe, Farbkugeln, Kleckse und Klang. Sie kennen sich nicht und reden nur über diese Signale miteinander.
func _waffe() -> void:
	kugeln = Farbkugeln.new()
	add_child(kugeln)
	kugeln.ausgenommen.append(spieler.get_rid())
	kleckse = Kleckse.new()
	add_child(kleckse)
	kruemel = Kruemel.new()
	add_child(kruemel)
	klang = Klang.new()
	add_child(klang)
	waffe = Waffe.new()
	waffe.spieler = spieler
	spieler.add_child(waffe)
	waffe.geschossen.connect(kugeln.schuss)
	waffe.geschossen.connect(func(_o, _r, _f, _s, _st): klang.schuss())
	waffe.geraeusch.connect(klang.spielen)
	kugeln.getroffen.connect(treffer)
	Kleckse.schuetzen(spieler)
	Kleckse.schuetzen(passanten)


## Eine Farbkugel ist aufgeschlagen
func treffer(ort_: Vector3, normale: Vector3, farbe: Color, start: int) -> void:
	kleckse.klecks(ort_, normale, farbe, start)
	klang.klecks(ort_)
	var unten := kugeln.strahl(ort_ + normale * 0.15, ort_ + normale * 0.15 + Vector3.DOWN * 20.0)
	kruemel.spritzen(ort_, normale, farbe, start, unten.position.y if not unten.is_empty() else ort_.y - 20.0)


func _zeit_gewechselt(zeitname: String, nacht: bool) -> void:
	passanten.nacht = nacht
	zeigen(zeitname, 2.0)


## Große Meldung oben in der Mitte
func zeigen(text: String, dauer := 4.0) -> void:
	meldung.text = text
	meldung_zeit = dauer


func _text(groesse: int, anker: Control.LayoutPreset) -> Label:
	var l := Label.new()
	l.add_theme_font_size_override("font_size", groesse)
	l.add_theme_color_override("font_outline_color", Color(0.12, 0.08, 0.05))
	l.add_theme_constant_override("outline_size", 8)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.set_anchors_and_offsets_preset(anker, Control.PRESET_MODE_MINSIZE, 28)
	l.grow_horizontal = Control.GROW_DIRECTION_BOTH
	return l


func _anzeige() -> void:
	var ebene := CanvasLayer.new()
	add_child(ebene)
	hinweis = _text(22, Control.PRESET_CENTER_BOTTOM)
	hinweis.grow_vertical = Control.GROW_DIRECTION_BEGIN
	ebene.add_child(hinweis)
	meldung = _text(38, Control.PRESET_CENTER_TOP)
	ebene.add_child(meldung)
	ort = _text(30, Control.PRESET_TOP_RIGHT)
	ort.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	ebene.add_child(ort)
	vorrat = _text(34, Control.PRESET_BOTTOM_RIGHT)
	vorrat.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	vorrat.grow_vertical = Control.GROW_DIRECTION_BEGIN
	# Eine Zeile über den Tasten
	vorrat.offset_top -= 44.0
	vorrat.offset_bottom -= 44.0
	ebene.add_child(vorrat)
	fps = _text(20, Control.PRESET_TOP_LEFT)
	fps.grow_horizontal = Control.GROW_DIRECTION_END
	fps.visible = false
	ebene.add_child(fps)


func _process(delta: float) -> void:
	var p := spieler.global_position
	var am_brunnen := Vector2(p.x - Karte.BRUNNEN.x, p.z - Karte.BRUNNEN.z).length() < 3.9 and p.y > 0.55
	spieler.drinnen = karte.drinnen(p)
	if klang.drinnen != spieler.drinnen:
		klang.drinnen = spieler.drinnen
	vorrat.text = "Lädt nach" if waffe.laedt else "%d / %d" % [waffe.magazin, Waffe.TROMMEL]
	vorrat.modulate = Color(1.0, 0.45, 0.35) if waffe.magazin <= 10 else Color.WHITE
	var tuer := karte.tuer(p)
	if tuer != "":
		hinweis.text = "E  Tür schließen" if tuer == "auf" else "E  Tür öffnen"
	elif am_brunnen:
		hinweis.text = "E  Gänseliesel küssen"
	else:
		hinweis.text = "WASD laufen   Maus links schießen, rechts zielen   R nachladen   2x W rennen   Strg langsam   Leertaste springen   V Ansicht   T Tageszeit   F3 FPS   Esc Maus frei"
	meldung_zeit -= delta
	if meldung_zeit <= 0.0:
		meldung.text = ""
	ort_takt -= delta
	if ort_takt <= 0.0:
		ort_takt = 0.5
		ort.text = karte.strasse(p)
	fps.text = "%d FPS" % Engine.get_frames_per_second()


func _unhandled_input(event: InputEvent) -> void:
	if not (event is InputEventKey) or not event.pressed or event.echo:
		return
	if event.physical_keycode == KEY_T:
		karte.zeit_setzen(karte.zeit + 1)
	elif event.physical_keycode == KEY_F3:
		fps.visible = not fps.visible
	elif event.physical_keycode == KEY_E and hinweis.text.begins_with("E  Tür"):
		karte.tuer_bewegen(spieler.global_position)
	elif event.physical_keycode == KEY_E and hinweis.text.begins_with("E "):
		zeigen("Erwischt! Der Magistrat verlangt zehn Reichsmark Strafe.", 5.0)
