class_name Lebensleiste
extends Control
## Lebensanzeige unten links: ein eiserner Rahmen mit drei Fenstern, eins je Leben. Ein Treffer leert eins, beim Erholen füllt es sich langsam wieder.
## Den Rahmen schneidet werkstatt/rahmen.py zu. Zu sehen ist die Leiste nur, solange eine Runde läuft.

const RAHMEN: Texture2D = preload("res://spiel/bilder/balken_rahmen.png")
const GROSS := Vector2(420.0, 69.5)
## Linker und rechter Rand der drei Fenster, dazu oben und unten. Etwas größer als die Löcher, der Rahmen liegt darüber
const FENSTER: Array[Vector2] = [Vector2(56.0, 156.0), Vector2(159.0, 264.0), Vector2(267.0, 368.0)]
const OBEN := 18.0
const UNTEN := 50.0
const LEER := Color(0.16, 0.10, 0.08, 0.92)
const VOLL := Color(0.72, 0.17, 0.13)
const KNAPP := Color(0.96, 0.32, 0.16)
const VERLOREN := Color(0.97, 0.88, 0.70)

var paintball: Paintball
var netz: Netz

## So viele Leben sind gerade zu sehen, auch Bruchteile. Läuft dem echten Wert kurz nach
var stand := float(Paintball.LEBEN)
## Das eben verlorene Stück bleibt einen Augenblick hell stehen
var _spur := float(Paintball.LEBEN)
var _zeit := 0.0


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	offset_left = 18.0
	offset_right = offset_left + GROSS.x
	offset_bottom = -60.0
	offset_top = offset_bottom - GROSS.y
	visible = false


func _process(delta: float) -> void:
	var ich := netz.eigene()
	visible = ich != null and paintball.laeuft()
	if not visible:
		return
	_zeit += delta
	stand = move_toward(stand, paintball.leben(ich.nummer) + paintball.erholung(ich.nummer), delta * 10.0)
	_spur = maxf(stand, move_toward(_spur, stand, delta * 1.4))
	queue_redraw()


func _draw() -> void:
	# Beim letzten Leben pulsiert sie
	var farbe := VOLL.lerp(KNAPP, 0.5 + 0.5 * sin(_zeit * 6.0)) if stand < 1.95 else VOLL
	for i in FENSTER.size():
		_fuellen(i, 1.0, UNTEN, LEER)
		_fuellen(i, _spur - i, UNTEN, VERLOREN)
		_fuellen(i, stand - i, UNTEN, farbe)
		_fuellen(i, stand - i, lerpf(OBEN, UNTEN, 0.42), Color(1.0, 0.85, 0.75, 0.20))
	draw_texture_rect(RAHMEN, Rect2(Vector2.ZERO, GROSS), false)


func _fuellen(i: int, wie_voll: float, unten: float, farbe: Color) -> void:
	var f := FENSTER[i]
	draw_rect(Rect2(f.x, OBEN, (f.y - f.x) * clampf(wie_voll, 0.0, 1.0), unten - OBEN), farbe)
