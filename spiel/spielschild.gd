class_name Spielschild
extends Control
## Emailleschild oben in der Mitte mit dem Zeichen der Spielart: sagt, was man gerade tun soll. Schild und Zeichen sind dieselben wie an der Minimap und im Menü.

const HOCH := 72.0
const RAND := 128.0
const SCHRIFT := 23
const ZEICHEN := 88.0

var _schild := NinePatchRect.new()
var _text := Label.new()
var _bild := TextureRect.new()
var _schrift := SystemFont.new()


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false
	set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_schrift.font_names = PackedStringArray(["Georgia", "Times New Roman", "serif"])
	_schrift.font_weight = 700
	_schild.texture = load(Minimap.BILDER + "strassenschild.png")
	_schild.patch_margin_left = Minimap.SCHILD_ENDE
	_schild.patch_margin_right = Minimap.SCHILD_ENDE
	_schild.scale = Vector2(0.5, 0.5)
	_text.add_theme_font_override("font", _schrift)
	_text.add_theme_font_size_override("font_size", SCHRIFT)
	_text.add_theme_color_override("font_color", Color(0.98, 0.94, 0.84))
	_text.add_theme_color_override("font_shadow_color", Color(0.03, 0.06, 0.14, 0.8))
	_text.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_text.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_bild.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_bild.size = Vector2(ZEICHEN, ZEICHEN)
	for k: Control in [_schild, _text, _bild]:
		k.mouse_filter = Control.MOUSE_FILTER_IGNORE
		k.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		add_child(k)


func zeigen(text: String, zeichen: Texture2D) -> void:
	visible = text != ""
	_bild.texture = zeichen
	if text == _text.text or text == "":
		return
	_text.text = text
	# Zahlen zählen herunter, das Schild soll dabei nicht zittern: Breite in Stufen
	var breit := ceilf(_schrift.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, SCHRIFT).x / 24.0) * 24.0 + RAND
	_schild.size = Vector2(breit, HOCH) * 2.0
	_schild.position = Vector2(-breit * 0.5, 22.0)
	_text.position = _schild.position + Vector2(14.0, 0.0)
	_text.size = Vector2(breit - 14.0, HOCH)
	_bild.position = Vector2(-breit * 0.5 - ZEICHEN * 0.45, 22.0 + (HOCH - ZEICHEN) * 0.5)
