class_name Minimap
extends Control
## Runder Stadtplan oben rechts. Er dreht sich mit dem Blick, oben ist immer vorn. Offene Häuser sind ziegelrot, die großen Gebäude dunkelrot.
## Den Plan malt werkstatt/plan.py aus der fertigen Karte, Rahmen und Pfeil kommen aus werkstatt/rahmen.py.
## Gegner zeigt er nicht. Was sonst darauf soll, kommt in marken.

const BILDER := "res://spiel/bilder/"
## Zeichen für Marken, zugeschnitten von werkstatt/zeichen.py
const GANS: Texture2D = preload("res://spiel/bilder/zeichen_gans.png")
const HUT: Texture2D = preload("res://spiel/bilder/zeichen_misterx.png")
const GROSS := 304.0
## Das Straßenschild hängt an zwei Ketten darunter. Sein Bild ist doppelt so groß wie auf dem Schirm, die Enden (SCHILD_ENDE) ziehen sich nicht mit
const SCHILD_HOCH := 72.0
const SCHILD_ENDE := 121
## So viel breiter als der Name ist das Schild
const SCHILD_RAND := 118.0
const SCHRIFT := 22
## So viele Meter weit sieht man bis zum Rand
const WEITE := 80.0
## Ausschnitt des Plans in Metern, wie in werkstatt/plan.py
const ECKE := Vector2(-542.0, -683.0)
const SEITE := 1152.0
## Öffnung des Rahmens im Verhältnis zum halben Bild, werkstatt/rahmen.py nennt sie
const OEFFNUNG := 0.81
const ZEICHNEN := "shader_type canvas_item;
uniform vec2 mitte;
uniform float dreh;
uniform float weite;
uniform vec2 ecke;
uniform float seite;
uniform float innen;
uniform vec3 licht = vec3(1.0);
void fragment() {
	vec2 s = (UV - 0.5) * 2.0;
	float c = cos(dreh);
	float n = sin(dreh);
	vec2 m = mitte + vec2(s.x * c + s.y * n, s.y * c - s.x * n) * weite / innen;
	vec4 b = texture(TEXTURE, clamp((m - ecke) / seite, 0.001, 0.999));
	b.rgb *= 1.0 - 0.45 * smoothstep(innen * 0.86, innen, length(s));   // Schatten des Rahmens
	COLOR = vec4(b.rgb * licht, 1.0 - smoothstep(innen + 0.01, innen + 0.03, length(s)));
}"

var spieler: CharacterBody3D
var karte: Karte
## Name → {"ort": Vector3, "farbe": Color}, dazu wahlweise "bild": Texture2D. Mit "rand": true bleibt die Marke am Rand stehen, wenn sie zu weit weg ist
var marken := {}
## Grenze des Spielfelds: {"ort": Vector3, "weite": Meter}, leer ohne
var kreis := {}
## Steht auf dem Schild, leer nimmt es ab. Zusätze in Klammern passen nicht darauf
var strasse := "":
	set(s):
		s = s.get_slice(" (", 0)
		if s != strasse:
			strasse = s
			_schild_setzen()

var _plan: TextureRect
var _ebene := Control.new()
var _ketten := Control.new()
var _schild := NinePatchRect.new()
var _name := Label.new()
var _richtungen := Control.new()
var _schrift := SystemFont.new()


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	offset_left = -GROSS - 22.0
	offset_top = 14.0
	offset_right = -22.0
	offset_bottom = offset_top + GROSS
	_schrift.font_names = PackedStringArray(["Georgia", "Times New Roman", "serif"])
	_schrift.font_weight = 700
	_ketten.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_ketten.draw.connect(_ketten_malen)
	add_child(_ketten)
	_plan = _bild("plan.webp")
	_plan.material = ShaderMaterial.new()
	var shader := Shader.new()
	shader.code = ZEICHNEN
	_plan.material.shader = shader
	for w: Array in [["weite", WEITE], ["ecke", ECKE], ["seite", SEITE], ["innen", OEFFNUNG]]:
		_plan.material.set_shader_parameter(w[0], w[1])
	_ebene.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_ebene.size = Vector2(GROSS, GROSS)
	_ebene.draw.connect(_marken_malen)
	add_child(_ebene)
	_bild("plan_rahmen.png")
	_richtungen.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_richtungen.draw.connect(_richtungen_malen)
	add_child(_richtungen)
	_schild_bauen()
	var pfeil := _bild("plan_pfeil.png")
	pfeil.size = Vector2(30.0, 30.0)
	pfeil.position = Vector2(GROSS, GROSS) * 0.5 - pfeil.size * 0.5


func _bild(name_: String) -> TextureRect:
	var t := TextureRect.new()
	t.texture = load(BILDER + name_)
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	t.size = Vector2(GROSS, GROSS)
	add_child(t)
	return t


func _schild_bauen() -> void:
	_schild.texture = load(BILDER + "strassenschild.png")
	_schild.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	_schild.patch_margin_left = SCHILD_ENDE
	_schild.patch_margin_right = SCHILD_ENDE
	_schild.scale = Vector2(0.5, 0.5)
	_schild.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_schild)
	_name.add_theme_font_override("font", _schrift)
	_name.add_theme_font_size_override("font_size", SCHRIFT)
	_name.add_theme_color_override("font_color", Color(0.98, 0.94, 0.84))
	_name.add_theme_color_override("font_shadow_color", Color(0.03, 0.06, 0.14, 0.8))
	_name.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_name.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	add_child(_name)
	_schild_setzen()


## So breit wie der Name, aber nicht breiter als die Karte. Sehr lange Namen werden kleiner geschrieben
func _schild_setzen() -> void:
	_schild.visible = strasse != ""
	_name.text = strasse
	_name.visible = _schild.visible
	var platz := GROSS + 40.0 - SCHILD_RAND
	var breit := _schrift.get_string_size(strasse, HORIZONTAL_ALIGNMENT_LEFT, -1, SCHRIFT).x
	_name.add_theme_font_size_override("font_size", mini(SCHRIFT, int(SCHRIFT * platz / maxf(breit, 1.0))))
	var ganz := clampf(breit, 90.0, platz) + SCHILD_RAND
	_schild.size = Vector2(ganz, SCHILD_HOCH) * 2.0
	_schild.position = Vector2((GROSS - ganz) * 0.5, GROSS + 2.0)
	_name.position = _schild.position
	_name.size = Vector2(ganz, SCHILD_HOCH)
	_ketten.queue_redraw()


func _ketten_malen() -> void:
	if not _schild.visible:
		return
	for x: float in [GROSS * 0.5 - 46.0, GROSS * 0.5 + 46.0]:
		for i in 5:
			var stelle := Vector2(x, GROSS - 25.0 + i * 9.5)
			# Abwechselnd von vorn und von der Seite gesehen
			_ketten.draw_set_transform(stelle, 0.0, Vector2(0.62 if i % 2 == 0 else 0.22, 1.0))
			_ketten.draw_arc(Vector2.ZERO, 6.5, 0.0, TAU, 20, Color(0.07, 0.06, 0.07), 4.5, true)
			_ketten.draw_arc(Vector2.ZERO, 6.5, PI, TAU - 0.6, 12, Color(0.45, 0.42, 0.44), 1.6, true)
	_ketten.draw_set_transform(Vector2.ZERO)


## Wo ein Ort auf der Karte liegt, gemessen von ihrer Mitte. Länge 1 ist der Rand.
func lage(ort: Vector3) -> Vector2:
	var weg := ort - spieler.global_position
	return Vector2(weg.x, weg.z).rotated(spieler.kopf.rotation.y) / WEITE


func _process(_delta: float) -> void:
	if not is_visible_in_tree():
		return
	var p := spieler.global_position
	_plan.material.set_shader_parameter("mitte", Vector2(p.x, p.z))
	_plan.material.set_shader_parameter("dreh", spieler.kopf.rotation.y)
	_richtungen.queue_redraw()
	# Nachts soll das Papier nicht leuchten
	_plan.material.set_shader_parameter("licht", Vector3(0.68, 0.70, 0.80) if karte.ist_nacht() else Vector3.ONE)
	_ebene.queue_redraw()


## Die vier Himmelsrichtungen wandern auf dem Rahmen mit
func _richtungen_malen() -> void:
	for i in 4:
		var stelle := Vector2(GROSS, GROSS) * 0.5 + Vector2.UP.rotated(spieler.kopf.rotation.y + i * PI / 2.0) * GROSS * 0.5 * (OEFFNUNG + 0.055)
		_richtungen.draw_circle(stelle, 12.5, Color(0.72, 0.56, 0.30), true, -1.0, true)
		_richtungen.draw_circle(stelle, 11.0, Color(0.13, 0.09, 0.08), true, -1.0, true)
		var b := "NOSW"[i]
		var g := _schrift.get_string_size(b, HORIZONTAL_ALIGNMENT_LEFT, -1, 16)
		_richtungen.draw_string(_schrift, stelle + Vector2(-g.x * 0.5, 5.5), b, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color(1.0, 0.45, 0.36) if i == 0 else Color(0.98, 0.90, 0.72))


func _kreis_malen() -> void:
	var halb := GROSS * 0.5
	var stueck := PackedVector2Array()
	for i in 361:
		var l := lage((kreis.ort as Vector3) + Vector3.RIGHT.rotated(Vector3.UP, deg_to_rad(i)) * (kreis.weite as float))
		# Unter dem Rahmen ist noch etwas Platz, dort hört der Strich auf
		if l.length() < 1.02:
			stueck.append(Vector2(halb, halb) + l * halb * OEFFNUNG)
		if (l.length() >= 1.02 or i == 360) and stueck.size() > 1:
			_ebene.draw_polyline(stueck, Color(0.17, 0.10, 0.07, 0.85), 7.0, true)
			_ebene.draw_polyline(stueck, Color(1.0, 0.86, 0.55), 3.5, true)
		if l.length() >= 1.02:
			stueck.clear()


func _marken_malen() -> void:
	var halb := GROSS * 0.5
	if not kreis.is_empty():
		_kreis_malen()
	for m: Dictionary in marken.values():
		var l := lage(m.ort)
		var fern := l.length() > 0.9
		if fern and not m.get("rand", false):
			continue
		var stelle := Vector2(halb, halb) + l.limit_length(0.9) * halb * OEFFNUNG
		if m.has("bild"):
			var g := Vector2(40.0, 40.0) * (0.8 if fern else 1.0)
			_ebene.draw_texture_rect(m.bild, Rect2(stelle - g * 0.5, g), false)
		else:
			_ebene.draw_circle(stelle, 8.5, Color(0.17, 0.10, 0.07), true, -1.0, true)
			_ebene.draw_circle(stelle, 6.0, m.farbe, true, -1.0, true)
