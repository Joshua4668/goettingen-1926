extends Node
## Laub, Stroh, Kiesel, Kanaldeckel, Flicken und Grasbüschel auf Straßen und Plätzen, je Kachel drei MultiMesh.
## Standorte: strasse.json und strasse.bin (karte/werkstatt/grafik/strassenkarte.py). Belag, Wagenspuren und Pfützen rechnet boden.gdshader.

const PFAD := "res://karte/stadt/strasse"
## Sichtweite je Sorte bis zur Kachelmitte, die Teile selbst blenden vorher aus
const WEITE := [95.0, 135.0, 88.0]

var stadt: Node3D
var kopf := {}
var stoffe := []
var netze := []
var fertig := {}


func _ready() -> void:
	var j: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(PFAD + ".json"))
	Materialien.hol("boden").set_shader_parameter("strasse_lage", Vector3(j.lage[0], j.lage[1], j.lage[2]))
	for k in j.kacheln:
		kopf[k.n] = k
	for p in [["strasse_details", 4.0, 0.0, 0.0], ["strasse_deckel", 3.0, 20.0, 0.6]]:
		var m := ShaderMaterial.new()
		m.shader = load("res://karte/shader/strassenkram.gdshader")
		m.set_shader_parameter("bild", load("res://karte/material/%s.png" % p[0]))
		m.set_shader_parameter("felder", p[1])
		m.set_shader_parameter("erstes", p[2])
		m.set_shader_parameter("glanz", p[3])
		stoffe.append(m)
	var h := ShaderMaterial.new()
	h.shader = load("res://karte/shader/strassenhalme.gdshader")
	stoffe.append(h)
	var q := PlaneMesh.new()
	q.size = Vector2.ONE
	netze = [q, q, _bueschel()]


## Ein Büschel aus elf gebogenen Halmen, rund 1 m groß, die Standorte verkleinern es
func _bueschel() -> ArrayMesh:
	var z := RandomNumberGenerator.new()
	z.seed = 1926
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 11:
		var a := i * 2.4 + z.randf() * 0.5
		var r := Vector3(cos(a), 0.0, sin(a))
		var s := Vector3(-r.z, 0.0, r.x) * 0.055
		var fuss := r * z.randf_range(0.02, 0.28)
		var hoch := z.randf_range(0.55, 1.0)
		var mitte := fuss + r * 0.14 + Vector3.UP * hoch * 0.6
		var spitze := fuss + r * z.randf_range(0.3, 0.6) + Vector3.UP * hoch
		for e in [[fuss - s, 0.0], [fuss + s, 0.0], [mitte - s * 0.8, 0.6], [mitte - s * 0.8, 0.6], [fuss + s, 0.0], [mitte + s * 0.8, 0.6], [mitte - s * 0.8, 0.6], [mitte + s * 0.8, 0.6], [spitze, 1.0]]:
			st.set_normal(Vector3.UP)
			st.set_uv(Vector2(0.5, e[1]))
			st.add_vertex(e[0])
	return st.commit()


func _process(_delta: float) -> void:
	for n in fertig.keys():
		if not stadt.aktiv.has(n):
			fertig.erase(n)
	for n in stadt.aktiv:
		if kopf.has(n) and fertig.get(n) != stadt.aktiv[n]:
			fertig[n] = stadt.aktiv[n]
			_legen(kopf[n], stadt.aktiv[n])
			return   # höchstens eine Kachel je Bild


func _legen(k: Dictionary, w: Node) -> void:
	var datei := FileAccess.open(PFAD + ".bin", FileAccess.READ)
	datei.seek(int(k.o))
	var summe := int(k.a[0]) + int(k.a[1]) + int(k.a[2])
	var alle := datei.get_buffer(int(k.l)).decompress(summe * 64, FileAccess.COMPRESSION_DEFLATE).to_float32_array()
	var o := 0
	for i in 3:
		var n := int(k.a[i])
		if n == 0:
			continue
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_custom_data = true
		mm.mesh = netze[i]
		mm.instance_count = n
		mm.buffer = alle.slice(o, o + n * 16)
		o += n * 16
		var mi := MultiMeshInstance3D.new()
		mi.multimesh = mm
		mi.material_override = stoffe[i]
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		mi.visibility_range_end = WEITE[i]
		mi.sorting_offset = [0.2, 0.0, 0.0][i]
		w.add_child(mi)
