extends Node3D
## Passanten auf den Gehwegen: laufen Wegstücke ab, wechseln an Ecken und bleiben
## vor dem Spieler stehen. Dazu stehende Paare und Händler.

const GEHER := 60
const NAH := 95.0
const FREI := 22
const ERWACHSEN := ["herr", "herr", "bart", "arbeiter", "student", "dame", "dame", "marktfrau", "sommer"]
## So weit von der Mitte einer Kutsche gehen sie vorbei
const NEBEN_KUTSCHE := 1.5
const GROESSE := {"junge": 0.74, "maedchen": 0.72}

var spieler: Node3D
var nacht := false
var ketten: Array = []
var anschluss: Array = []
var stehende: Array = []
var netze := {}
var geher: Array[Dictionary] = []


func _ready() -> void:
	var plan: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://karte/stadt/wege.json"))
	# Hinter der Grenze des Spielfelds laufen auch Leute, ihre Wege stehen getrennt
	anschluss = plan.anschluss + plan.draussen.anschluss
	for k in plan.ketten + plan.draussen.ketten:
		var p := PackedVector3Array()
		for q in k:
			p.append(Vector3(q[0], q[1], q[2]))
		ketten.append(p)
	for s in plan.stehende:
		stehende.append({
			"art": s[0], "ort": Vector3(s[1], s[2], s[3]), "dreh": s[4],
			"farbe": randi() % 10, "zufall": randf()
		})
	_netze_laden()
	for i in GEHER:
		var g := {"art": ERWACHSEN.pick_random(), "farbe": randi() % 10, "zufall": randf()}
		if i % 9 == 8:
			g.art = ["junge", "maedchen"].pick_random()
		g.tempo = randf_range(0.95, 1.45) * (1.15 if GROESSE.has(g.art) else 1.0)
		g.phase = randf() * TAU
		g.staerke = 1.0
		g.kette = -1
		geher.append(g)


func _netze_laden() -> void:
	var szene := (load("res://figuren/passanten.glb") as PackedScene).instantiate()
	var stoff := ShaderMaterial.new()
	stoff.shader = load("res://figuren/passant.gdshader")
	for mi: MeshInstance3D in szene.find_children("*", "MeshInstance3D", true, false):
		var art := String(mi.name).get_slice("_", 0)
		if not netze.has(art):
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.use_colors = true
			mm.use_custom_data = true
			mm.mesh = ArrayMesh.new()
			var knoten := MultiMeshInstance3D.new()
			knoten.multimesh = mm
			knoten.custom_aabb = AABB(Vector3(-2000, -50, -2000), Vector3(4000, 200, 4000))
			add_child(knoten)
			netze[art] = mm
		var ziel: ArrayMesh = netze[art].mesh
		ziel.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, mi.mesh.surface_get_arrays(0))
		ziel.surface_set_material(ziel.get_surface_count() - 1, stoff)
	for art in netze:
		netze[art].instance_count = 40
		for i in 40:
			netze[art].set_instance_color(i, Color.WHITE)
		netze[art].visible_instance_count = 0
	szene.free()


## Neuer Ort auf einem Weg in passender Entfernung
func _setzen(g: Dictionary, von: float, bis: float) -> void:
	var p := spieler.global_position
	for versuch in 60:
		var k: int = randi() % ketten.size()
		var i: int = randi() % (ketten[k].size() - 1)
		var d: float = ketten[k][i].distance_to(p)
		if d > von and d < bis:
			g.kette = k
			g.nr = i
			g.schritt = 1 if randf() < 0.5 else -1
			g.ort = ketten[k][i]
			g.dreh = randf() * TAU
			_weiter(g)
			return
	g.kette = -1


func _weiter(g: Dictionary) -> void:
	var weg: PackedVector3Array = ketten[g.kette]
	g.nr += g.schritt
	if g.nr >= 0 and g.nr < weg.size():
		return
	var ende := 0 if g.nr < 0 else 1
	var wahl: Array = anschluss[g.kette][ende]
	if wahl.is_empty() or randf() < 0.12:
		g.schritt = -g.schritt
		g.nr = clampi(g.nr + g.schritt * 2, 0, weg.size() - 1)
		return
	var neu: Array = wahl.pick_random()
	g.kette = int(neu[0])
	g.schritt = 1 if int(neu[1]) == 0 else -1
	g.nr = 0 if int(neu[1]) == 0 else ketten[g.kette].size() - 1


func _process(delta: float) -> void:
	if spieler == null or ketten.is_empty():
		return
	delta = minf(delta, 0.1)
	var zahl := {}
	for art in netze:
		zahl[art] = 0
	var p := spieler.global_position
	var viele := FREI if nacht else GEHER
	for i in viele:
		var g := geher[i]
		if g.kette < 0:
			_setzen(g, 6.0, NAH - 12.0)
			if g.kette < 0:
				continue
		elif g.ort.distance_to(p) > NAH:
			_setzen(g, 48.0, NAH - 10.0)
			continue
		var ziel: Vector3 = ketten[g.kette][g.nr]
		var weg := ziel - (g.ort as Vector3)
		var flach := Vector2(weg.x, weg.z).length()
		if flach < 0.25:
			_weiter(g)
			continue
		var r := weg / maxf(weg.length(), 0.01)
		var zum := p - (g.ort as Vector3)
		var halt := zum.length() < 1.4 and zum.dot(r) > 0.2
		g.staerke = move_toward(g.staerke, 0.0 if halt else 1.0, delta * 4.0)
		var v: float = g.tempo * g.staerke
		g.ort += r * v * delta
		g.phase = fmod(g.phase + v * delta * 4.4 / float(GROESSE.get(g.art, 1.0)), TAU)
		var hier := umgehen(g.ort)
		var schritt: Vector3 = hier - (g.get("hier", hier) as Vector3)
		g.hier = hier
		if schritt.length_squared() < 0.000001 or schritt.length_squared() > 0.25:
			schritt = r
		g.dreh = lerp_angle(g.dreh, atan2(schritt.x, schritt.z), 1.0 - exp(-6.0 * delta))
		_zeigen(g, zahl, g.phase, g.staerke, hier)
	for s in stehende:
		if (s.ort as Vector3).distance_squared_to(p) < NAH * NAH and (not nacht or s.zufall < 0.35):
			_zeigen(s, zahl, 0.0, 0.0, s.ort)
	for art in netze:
		netze[art].visible_instance_count = zahl[art]


## Schiebt einen Punkt auf dem Gehweg seitlich um die Kutschen herum, siehe kutsche.gd
func umgehen(p: Vector3) -> Vector3:
	for k: Node3D in get_tree().get_nodes_in_group("kutschen"):
		if k.global_position.distance_squared_to(p) > 64.0:
			continue
		var o := k.to_local(p)
		var weit := NEBEN_KUTSCHE * smoothstep(-6.8, -4.0, o.z) * (1.0 - smoothstep(1.5, 4.3, o.z))
		if absf(o.x) >= weit:
			continue
		o.x = weit if o.x >= 0.0 else -weit
		var neu := k.to_global(o)
		var t := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(
			Vector3(neu.x, p.y + 1.0, neu.z), Vector3(neu.x, p.y - 1.0, neu.z), 1))
		neu.y = p.y if t.is_empty() else (t.position as Vector3).y
		return neu
	return p


func _zeigen(g: Dictionary, zahl: Dictionary, phase: float, staerke: float, ort: Vector3) -> void:
	var mm: MultiMesh = netze[g.art]
	var i: int = zahl[g.art]
	if i >= mm.instance_count:
		return
	mm.set_instance_transform(i, Transform3D(Basis(Vector3.UP, g.dreh), ort))
	mm.set_instance_custom_data(i, Color(phase, staerke, g.farbe, g.zufall))
	zahl[g.art] = i + 1
