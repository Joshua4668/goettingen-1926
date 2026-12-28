class_name Farbschleier
extends CanvasLayer
## Farbspritzer auf dem Bildschirm, wenn man getroffen ist

const ZAHL := 7

var _flecken: Array[TextureRect] = []
var _wechsel: Tween
var _voll := false


func _ready() -> void:
	layer = 0  # unter der Schrift
	for i in ZAHL:
		var t := TextureRect.new()
		t.texture = load(Kleckse.BILDER + "klecks_%d.png" % (i % (Kleckse.WAND + Kleckse.BODEN)))
		t.mouse_filter = Control.MOUSE_FILTER_IGNORE
		t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		t.modulate = Color.TRANSPARENT
		add_child(t)
		_flecken.append(t)


## Durchsichtige Farbe heißt: Schleier weg
func zeigen(farbe: Color) -> void:
	if _wechsel:
		_wechsel.kill()
	_wechsel = create_tween().set_parallel()
	_voll = farbe.a > 0.0
	if not _voll:
		for t in _flecken:
			_wechsel.tween_property(t, "modulate:a", 0.0, 0.6)
		return
	for i in ZAHL:
		_setzen(i, farbe, 1.0)
		_wechsel.tween_property(_flecken[i], "modulate:a", 0.9, 0.08)


## Ein Treffer, der noch nicht rauswirft: kleinere Spritzer, die gleich wieder verlaufen
func streifen(farbe: Color) -> void:
	if _voll:
		return
	if _wechsel:
		_wechsel.kill()
	_wechsel = create_tween().set_parallel()
	for i in ZAHL:
		_setzen(i, farbe, 0.6)
		_flecken[i].modulate.a = 0.75
		_wechsel.tween_property(_flecken[i], "modulate:a", 0.0, 1.1).set_delay(0.25)


func _setzen(i: int, farbe: Color, gross: float) -> void:
	var feld := get_viewport().get_visible_rect().size
	var t := _flecken[i]
	var g := feld.y * randf_range(0.35, 0.7) * gross
	t.size = Vector2(g, g)
	# Rundherum am Rand, die Mitte bleibt frei
	var w := TAU * (i + randf() * 0.5) / ZAHL
	t.position = feld * 0.5 + Vector2(cos(w) * feld.x, sin(w) * feld.y) * 0.42 - t.size * 0.5
	t.modulate = Color(farbe, 0.0)
