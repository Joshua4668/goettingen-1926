extends Node
# Test: üppige Ranken an Hauswänden. ZUSATZ=ranken.gd, ändert nur die laufende Szene.
# Standorte und fertige MultiMesh-Puffer aus ranken.json / ranken.bin (rankenkarte.py), Bausteine aus ranken.glb (ranken_formen.py).

# Baustein: [nah bis, danach diese einfache Form, fern bis, Schatten in der Nähe]
const WEITE := {
	"ballen": [42.0, "ballen_fern", 300.0, true], "trieb": [42.0, "trieb_fern", 170.0, false], "franse": [90.0, "", 0.0, true],
	"stamm": [50.0, "", 0.0, false], "wurzel": [80.0, "", 0.0, false], "fuss": [90.0, "", 0.0, false],
	"kasten": [120.0, "", 0.0, false], "ampel": [120.0, "", 0.0, true]
}
const LAENGE := 20   # Zahlen je Instanz: 12 Lage, 4 Farbe, 4 Felder

var stadt: Node
var kopf: Dictionary
var datei: FileAccess
var netze := {}
var fertig := {}
var dauer := 0


static func anwenden(welt: Node3D, _karte, stadt_: Node, t: String) -> void:
	var k: Node = load(t + "/werkzeug/ranken.gd").new()
	k.stadt = stadt_
	k.kopf = JSON.parse_string(FileAccess.get_file_as_string(t + "/ranken.json")).kacheln
	k.datei = FileAccess.open(t + "/ranken.bin", FileAccess.READ)
	k._netze_laden(t)
	stadt_.teile["efeu"].clear_surfaces()   # der alte flache Efeu
	welt.add_child(k)
	k._process(0.0)


func _netze_laden(t: String) -> void:
	var f = load(t + "/werkzeug/flaechen.gd")
	var s := Shader.new()
	s.code = FileAccess.get_file_as_string(t + "/werkzeug/ranken.gdshader")
	var blatt := ShaderMaterial.new()
	blatt.shader = s
	blatt.set_shader_parameter("bild", f._bild(t + "/ranken.png", false))
	var holz := StandardMaterial3D.new()
	holz.albedo_texture = f._bild(t + "/rinde.png", false)
	holz.vertex_color_use_as_albedo = true
	holz.albedo_color = Color(1.1, 1.0, 0.9)
	holz.uv1_scale = Vector3(1.0, 0.6, 1.0)
	holz.roughness = 0.9
	var metall := StandardMaterial3D.new()
	metall.vertex_color_use_as_albedo = true
	metall.albedo_color = Color(0.35, 0.34, 0.36)
	metall.roughness = 0.6
	var stoffe := {"blatt": blatt, "holz": holz, "metall": metall}
	var d := GLTFDocument.new()
	var z := GLTFState.new()
	assert(d.append_from_file(t + "/ranken.glb", z) == OK)
	var szene := d.generate_scene(z)
	for mi in szene.find_children("*", "", true, false):
		if not (mi is MeshInstance3D or mi is ImporterMeshInstance3D):
			continue
		var n := String(mi.name)
		var i := n.rfind("_")
		var netz: Mesh = mi.mesh if mi is MeshInstance3D else mi.mesh.get_mesh()
		if not netze.has(n.left(i)):
			netze[n.left(i)] = ArrayMesh.new()
		var ziel: ArrayMesh = netze[n.left(i)]
		ziel.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, netz.surface_get_arrays(0))
		ziel.surface_set_material(ziel.get_surface_count() - 1, stoffe[n.substr(i + 1)])
	szene.free()


func _mm(w: Node, teil: String, puffer: PackedFloat32Array, von: float, bis: float, schatten: bool) -> void:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.use_custom_data = true
	mm.mesh = netze[teil]
	mm.instance_count = puffer.size() / LAENGE
	mm.buffer = puffer
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	mi.visibility_range_begin = von
	mi.visibility_range_end = bis
	if not schatten:
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	w.add_child(mi)


func _process(_d: float) -> void:
	for n in stadt.aktiv:
		if fertig.get(n) == stadt.aktiv[n]:
			continue
		var t0 := Time.get_ticks_usec()
		fertig[n] = stadt.aktiv[n]
		var fern := {}
		for e in kopf.get(n, []):
			datei.seek(int(e[2]))
			var puffer := datei.get_buffer(int(e[1]) * LAENGE * 4).to_float32_array()
			var w: Array = WEITE[e[0].get_slice("_", 0)]
			_mm(stadt.aktiv[n], e[0], puffer, 0.0, w[0], w[3])
			if w[1] != "":
				if not fern.has(w[1]):
					fern[w[1]] = [PackedFloat32Array(), w]
				fern[w[1]][0].append_array(puffer)
		for f in fern:
			_mm(stadt.aktiv[n], f, fern[f][0], fern[f][1][0], fern[f][1][2], false)
		dauer = maxi(dauer, Time.get_ticks_usec() - t0)
