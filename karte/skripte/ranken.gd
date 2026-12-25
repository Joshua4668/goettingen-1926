extends Node
## Efeu, wilder Wein, Rosen, Reben und Blauregen an Hauswänden, dazu Hängendes an Blumenkästen und Ampeln.
## Standorte: ranken.json und ranken.bin (karte/werkstatt/grafik/rankenkarte.py), Bausteine: ranken.glb.

const PFAD := "res://karte/stadt/ranken"
## Baustein: [nah bis, danach diese einfache Form, fern bis, Schatten in der Nähe]
const WEITE := {
	"ballen": [42.0, "ballen_fern", 300.0, true], "trieb": [42.0, "trieb_fern", 170.0, false], "franse": [90.0, "", 0.0, true],
	"stamm": [50.0, "", 0.0, false], "wurzel": [80.0, "", 0.0, false], "fuss": [90.0, "", 0.0, false],
	"kasten": [120.0, "", 0.0, false], "ampel": [120.0, "", 0.0, true]
}
const LAENGE := 20   # Zahlen je Instanz: 12 Lage, 4 Farbe, 4 Felder

var stadt: Node3D
var kopf := {}
var datei: FileAccess
var netze := {}
var fertig := {}


func _ready() -> void:
	kopf = (JSON.parse_string(FileAccess.get_file_as_string(PFAD + ".json")) as Dictionary).kacheln
	datei = FileAccess.open(PFAD + ".bin", FileAccess.READ)
	var blatt := ShaderMaterial.new()
	blatt.shader = load("res://karte/shader/ranken.gdshader")
	blatt.set_shader_parameter("bild", load("res://karte/material/ranken.png"))
	var holz := StandardMaterial3D.new()
	holz.albedo_texture = load("res://karte/material/rinde.png")
	holz.vertex_color_use_as_albedo = true
	holz.albedo_color = Color(1.1, 1.0, 0.9)
	holz.uv1_scale = Vector3(1.0, 0.6, 1.0)
	holz.roughness = 0.9
	var metall := StandardMaterial3D.new()
	metall.vertex_color_use_as_albedo = true
	metall.albedo_color = Color(0.35, 0.34, 0.36)
	metall.roughness = 0.6
	var stoffe := {"blatt": blatt, "holz": holz, "metall": metall}
	var szene := (load(PFAD + ".glb") as PackedScene).instantiate()
	for mi: MeshInstance3D in szene.find_children("*", "MeshInstance3D", true, false):
		var n := String(mi.name)
		var i := n.rfind("_")
		var netz: ArrayMesh = netze.get_or_add(n.left(i), ArrayMesh.new())
		netz.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, mi.mesh.surface_get_arrays(0))
		netz.surface_set_material(netz.get_surface_count() - 1, stoffe[n.substr(i + 1)])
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


func _process(_delta: float) -> void:
	for n in fertig.keys():
		if not stadt.aktiv.has(n):
			fertig.erase(n)
	for n in stadt.aktiv:
		if kopf.has(n) and fertig.get(n) != stadt.aktiv[n]:
			fertig[n] = stadt.aktiv[n]
			_pflanzen(kopf[n], stadt.aktiv[n])
			return   # höchstens eine Kachel je Bild


func _pflanzen(eintraege: Array, w: Node) -> void:
	var fern := {}
	for e in eintraege:
		datei.seek(int(e[2]))
		var puffer := datei.get_buffer(int(e[1]) * LAENGE * 4).to_float32_array()
		var weite: Array = WEITE[e[0].get_slice("_", 0)]
		_mm(w, e[0], puffer, 0.0, weite[0], weite[3])
		if weite[1] != "":
			if not fern.has(weite[1]):
				fern[weite[1]] = [PackedFloat32Array(), weite]
			fern[weite[1]][0].append_array(puffer)
	for f in fern:
		_mm(w, f, fern[f][0], fern[f][1][0], fern[f][1][2], false)
