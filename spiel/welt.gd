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
var netz: Netz
var anzeige: CanvasLayer
var mitspieler: VBoxContainer
var vorrat: Label
var ort_takt := 0.0
var hinweis: Label
## Fenster, aus dem man hier springen könnte
var ausstieg := {}
## Leiter in Reichweite, siehe karte.leiter()
var leiter := []
var meldung: Label
var fps: Label
var leiste: Lebensleiste
var minimap: Minimap
## Oben in der Mitte: worum es gerade geht
var schild: Spielschild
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
	if OS.has_feature("macos"):
		var blenden := Sichtblenden.new()
		blenden.karte = karte
		add_child(blenden)
	passanten = Node3D.new()
	passanten.set_script(load("res://spiel/passanten.gd"))
	add_child(passanten)
	passanten.spieler = spieler
	_waffe()
	_anzeige()
	karte.zeit_gewechselt.connect(_zeit_gewechselt)
	netz = Netz.new()
	netz.karte = karte
	netz.spieler = spieler
	netz.waffe = waffe
	netz.meldung.connect(zeigen)
	netz.geaendert.connect(_mitspieler_zeigen)
	netz.figur_da.connect(_figur_da)
	add_child(netz)
	kugeln.trifft_figuren = true
	kugeln.figur_getroffen.connect(func(wer: Mitspieler, ort_: Vector3, normale: Vector3, start: int) -> void:
		netz.paintball.melden(wer.nummer, ort_ - wer.global_position, normale, start))
	kugeln.scheibe_getroffen.connect(netz.fenster.treffen)
	spieler.scheibe_beruehrt.connect(netz.fenster.treffen)
	netz.fenster.zerbrochen.connect(klang.klirren)
	var schleier := Farbschleier.new()
	add_child(schleier)
	netz.paintball.schleier.connect(schleier.zeigen)
	netz.paintball.gestreift.connect(schleier.streifen)
	leiste = Lebensleiste.new()
	leiste.netz = netz
	leiste.paintball = netz.paintball
	anzeige.add_child(leiste)
	netz.paintball.meldung.connect(zeigen)
	(netz.paintball.arten[1] as Gaensejagd).schnattert.connect(klang.schnattern)
	netz.paintball.geaendert.connect(_mitspieler_zeigen)
	netz.paintball.klatsch.connect(_spritzer)
	netz.paintball.kutsche_weg.connect(func(ort_: Vector3) -> void: kleckse.abwischen(ort_, 2.6))
	var befreien := Befreien.new()
	befreien.spieler = spieler
	befreien.karte = karte
	befreien.meldung.connect(zeigen)
	add_child(befreien)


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
	spieler.figur.aufgetreten.connect(func(weit: float) -> void: klang.schritt_eigen(weit, _untergrund(spieler.global_position)))
	kugeln.getroffen.connect(treffer)
	Kleckse.schuetzen(spieler)
	Kleckse.schuetzen(passanten)


## Eine Farbkugel ist aufgeschlagen
func treffer(ort_: Vector3, normale: Vector3, farbe: Color, start: int) -> void:
	kleckse.klecks(ort_, normale, farbe, start)
	_spritzer(ort_, normale, farbe, start)


func _spritzer(ort_: Vector3, normale: Vector3, farbe: Color, start: int) -> void:
	klang.klecks(ort_)
	var unten := kugeln.strahl(ort_ + normale * 0.15, ort_ + normale * 0.15 + Vector3.DOWN * 20.0)
	kruemel.spritzen(ort_, normale, farbe, start, unten.position.y if not unten.is_empty() else ort_.y - 20.0)


## Ein Mitspieler ist da: Seine Kugeln machen hier dieselben Kleckse und Geräusche wie die eigenen
func _figur_da(f: Mitspieler) -> void:
	f.kugeln.ausgenommen.append(spieler.get_rid())
	f.kugeln.getroffen.connect(treffer)
	f.geschossen.connect(klang.schuss_fern)
	f.koerper().aufgetreten.connect(func(weit: float) -> void:
		if f.visible:
			klang.schritt(f.global_position, weit, _untergrund(f.global_position)))


## Worauf jemand läuft, danach richtet sich der Klang der Schritte
func _untergrund(p: Vector3) -> String:
	return "holz" if karte.drinnen(p) else "stein"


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
	anzeige = ebene
	add_child(ebene)
	hinweis = _text(22, Control.PRESET_CENTER_BOTTOM)
	hinweis.grow_vertical = Control.GROW_DIRECTION_BEGIN
	ebene.add_child(hinweis)
	meldung = _text(38, Control.PRESET_CENTER_TOP)
	ebene.add_child(meldung)
	schild = Spielschild.new()
	ebene.add_child(schild)
	vorrat = _text(34, Control.PRESET_BOTTOM_RIGHT)
	vorrat.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	vorrat.grow_vertical = Control.GROW_DIRECTION_BEGIN
	# Eine Zeile über den Tasten
	vorrat.offset_top -= 44.0
	vorrat.offset_bottom -= 44.0
	ebene.add_child(vorrat)
	minimap = Minimap.new()
	minimap.spieler = spieler
	minimap.karte = karte
	ebene.add_child(minimap)
	mitspieler = VBoxContainer.new()
	mitspieler.position = Vector2(28.0, 60.0)
	ebene.add_child(mitspieler)
	fps = _text(20, Control.PRESET_TOP_LEFT)
	fps.grow_horizontal = Control.GROW_DIRECTION_END
	fps.visible = false
	ebene.add_child(fps)


## Solange das Menü offen ist, steht die Figur still und die Anzeige ist weg
func menue_offen(offen: bool) -> void:
	spieler.gesperrt = offen
	anzeige.visible = not offen


## Links oben: wer dabei ist. Während einer Runde mit Punkten, sonst mit der Straße, in der die anderen gerade sind
func _mitspieler_zeigen() -> void:
	var liste := netz.figuren()
	var spiel := netz.paintball
	if spiel.laeuft():
		liste.sort_custom(func(a: Mitspieler, b: Mitspieler) -> bool: return float(spiel.punkte.get(a.nummer, 0)) > float(spiel.punkte.get(b.nummer, 0)))
	while mitspieler.get_child_count() > liste.size():
		var l := mitspieler.get_child(-1)
		mitspieler.remove_child(l)
		l.queue_free()
	while mitspieler.get_child_count() < liste.size():
		var l := _text(24, Control.PRESET_TOP_LEFT)
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
		mitspieler.add_child(l)
	for i in liste.size():
		var f := liste[i]
		var l: Label = mitspieler.get_child(i)
		l.text = f.spielername + (" (du)" if f.ich else "")
		if spiel.laeuft():
			l.text = "%s   %s%s" % [spiel.art.wertung(f.nummer), l.text, spiel.art.zusatz(f.nummer)]
		elif not f.ich and karte.strasse(f.global_position) != "":
			l.text += "  ·  " + karte.strasse(f.global_position)
		l.modulate = Netz.FARBEN[f.farbe].lightened(0.35)


func _process(delta: float) -> void:
	var p := spieler.global_position
	var am_brunnen := Vector2(p.x - Karte.BRUNNEN.x, p.z - Karte.BRUNNEN.z).length() < 3.9 and p.y > 0.55
	spieler.drinnen = karte.drinnen(p)
	if klang.drinnen != spieler.drinnen:
		klang.drinnen = spieler.drinnen
	vorrat.text = "Lädt nach" if waffe.laedt else "%d / %d" % [waffe.magazin, Waffe.TROMMEL]
	vorrat.visible = not spieler.traegt
	vorrat.modulate = Color(1.0, 0.45, 0.35) if waffe.magazin <= 10 else Color.WHITE
	var tuer := karte.tuer(p)
	leiter = karte.leiter(p) if spieler.kunst == "" else []
	ausstieg = karte.ausstieg(p, -spieler.kamera.global_basis.z) if spieler.drinnen and spieler.kunst == "" and spieler.is_on_floor() else {}
	if not ausstieg.is_empty():
		hinweis.text = "E  Aus dem Fenster springen"
	elif not leiter.is_empty():
		hinweis.text = "E  Leiter hochklettern"
	elif tuer != "":
		hinweis.text = "E  Tür schließen" if tuer == "auf" else "E  Tür öffnen"
	elif am_brunnen:
		hinweis.text = "E  Gänseliesel küssen"
	else:
		hinweis.text = "WASD laufen  %s  R nachladen  2x W rennen  Shift schleichen  Leertaste springen  F halten befreien  V Ansicht  T Tageszeit  F3 FPS  Esc Menü" % ("Klick schießen  Q zielen" if OS.has_feature("macos") else "Maus links schießen, rechts zielen")
	# In einer Runde sagt die Spielart, was auf der Karte steht. Beim freien Herumlaufen findet man sich darauf wieder
	var runde := netz.paintball.laeuft()
	minimap.marken = netz.paintball.art.marken() if runde else {}
	minimap.kreis = netz.paintball.art.grenze() if runde else {}
	schild.zeigen(netz.paintball.art.zeile() if runde else "", netz.paintball.art.zeichen())
	meldung.position.y = 28.0 if not schild.visible else 118.0
	if not runde:
		for f in netz.figuren():
			if not f.ich and f.visible:
				minimap.marken[f.nummer] = {"ort": f.global_position, "farbe": Netz.FARBEN[f.farbe], "rand": true}
	meldung_zeit -= delta
	if meldung_zeit <= 0.0:
		meldung.text = ""
	ort_takt -= delta
	if ort_takt <= 0.0:
		ort_takt = 0.5
		minimap.strasse = karte.strasse(p)
		_mitspieler_zeigen()
	fps.text = "%d FPS" % Engine.get_frames_per_second()


func _unhandled_input(event: InputEvent) -> void:
	if not (event is InputEventKey) or not event.pressed or event.echo or spieler.gesperrt:
		return
	if event.physical_keycode == KEY_T:
		if netz.aktiv() and not netz.ist_gastgeber():
			zeigen("Die Tageszeit stellt der Gastgeber", 3.0)
		else:
			karte.zeit_setzen(karte.zeit + 1)
	elif event.physical_keycode == KEY_F3:
		fps.visible = not fps.visible
	elif event.physical_keycode == KEY_E and not ausstieg.is_empty():
		spieler.hinausspringen(ausstieg)
	elif event.physical_keycode == KEY_E and not leiter.is_empty():
		spieler.hochklettern(leiter)
	elif event.physical_keycode == KEY_E and hinweis.text.begins_with("E  Tür"):
		karte.tuer_bewegen(spieler.global_position)
	elif event.physical_keycode == KEY_E and hinweis.text.begins_with("E "):
		zeigen("Erwischt! Der Magistrat verlangt zehn Reichsmark Strafe.", 5.0)
