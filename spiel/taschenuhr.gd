class_name Taschenuhr
extends Control
## Lebensanzeige: eine Taschenuhr mit drei Dritteln. Jeder Treffer färbt eins in der Farbe des Schützen,
## beim Erholen trocknet es langsam ein. Die Bilder malt werkstatt/uhr.py. Zu sehen ist sie nur, solange eine Runde läuft.

const BILDER := "res://spiel/bilder/"
## Größe der Bilder im Verhältnis 420 zu 520
const GROSS := Vector2(206.0, 255.0)
## Je weiter rest zurückgeht, desto dicker muss die Farbe sein, damit sie noch zu sehen ist
const TROCKNEN := "shader_type canvas_item;
uniform vec4 farbe : source_color = vec4(1.0);
uniform float rest = 0.0;
void fragment() {
	vec4 b = texture(TEXTURE, UV);
	float grenze = 1.02 - rest;
	COLOR = vec4(farbe.rgb * b.r, smoothstep(grenze, grenze + 0.09, b.a) * step(0.001, rest) * 0.96);
}"

var paintball: Paintball
var netz: Netz

var _farben: Array[TextureRect] = []
## So viel Farbe ist auf jedem Drittel gerade zu sehen, 0 bis 1
var _rest: Array[float] = []
var _wunden := 0
var _wackeln := 0.0


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	size = GROSS
	position = Vector2(0.0, get_parent_area_size().y - GROSS.y - 62.0)
	pivot_offset = GROSS * Vector2(0.53, 0.18)
	visible = false
	_bild("uhr.png")
	var shader := Shader.new()
	shader.code = TROCKNEN
	for i in Paintball.LEBEN:
		var t := _bild("uhr_farbe_%d.png" % i)
		t.material = ShaderMaterial.new()
		(t.material as ShaderMaterial).shader = shader
		_farben.append(t)
		_rest.append(0.0)
	_bild("uhr_vorn.png")


func _bild(name_: String) -> TextureRect:
	var t := TextureRect.new()
	t.texture = load(BILDER + name_)
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	t.size = GROSS
	add_child(t)
	return t


func _process(delta: float) -> void:
	var ich := netz.eigene()
	visible = ich != null and paintball.laeuft()
	if not visible:
		return
	var w: Array = paintball.wunden.get(ich.nummer, [])
	if w.size() > _wunden:
		_wackeln = 1.0
	_wunden = w.size()
	for i in _farben.size():
		var soll := 0.0
		if i < w.size():
			soll = 1.0 - (paintball.erholung(ich.nummer) if i == w.size() - 1 else 0.0)
			_farben[i].material.set_shader_parameter("farbe", Netz.FARBEN[w[i]])
		_rest[i] = move_toward(_rest[i], soll, delta * (7.0 if soll > _rest[i] else 1.5))
		_farben[i].material.set_shader_parameter("rest", _rest[i])
	# Ein Treffer lässt sie an der Kette pendeln
	_wackeln = move_toward(_wackeln, 0.0, delta / 0.9)
	rotation = sin(_wackeln * 22.0) * 0.16 * _wackeln * _wackeln
