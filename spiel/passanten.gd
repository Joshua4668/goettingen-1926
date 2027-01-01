extends Node3D
## Passanten auf den Gehwegen: laufen Wegstücke ab, wechseln an Ecken und bleiben
## vor dem Spieler stehen. Dazu stehende Paare und Händler.

const GEHER := 80
const NAH := 95.0
const FREI := 26
## So weit weg sieht man noch die feine Figur, dahinter eine einfache
const FEIN := 20.0
## Wer weiter weg ist und nicht im Blickfeld, wird nicht gezeichnet. Näher schon, sein Schatten könnte ins Bild fallen
const RUECKEN := 15.0
## Je Grundfigur ein Skelett. Meter je Doppelschritt, damit die Füße nicht rutschen, siehe figuren/FIGUREN.md
const SCHRITT := {"mann": 1.572, "alter": 1.01, "frau": 1.193, "kind": 1.025}
## Wie oft wer unterwegs ist: viele vom Land, dazu Studenten und ein paar Professoren
const ERWACHSEN := {
	"bauer": 5, "knecht": 5, "altbauer": 5, "baeuerin": 7, "marktfrau": 4,
	"student": 4, "student_brille": 4, "studentin": 4, "professor": 2, "professor_hut": 2,
	"arbeiter": 4, "baecker": 1, "wirt": 1, "herr": 3, "buerger": 3, "dame": 3, "buergerin": 3
}
const KINDER := ["junge", "lausbub", "maedchen", "maedchen_rot"]
## Wer etwas trägt, hält den Arm anders
const TRAGEN := {
	"bauer": "schulter", "student": "korb", "professor_hut": "korb", "baeuerin": "korb",
	"studentin": "korb", "buergerin": "korb", "maedchen_rot": "korb"
}
## Die Karte nennt für stehende Leute nur grobe Arten
const STEHEND := {
	"arbeiter": ["arbeiter", "knecht", "bauer", "baecker"], "dame": ["dame", "buergerin", "studentin"],
	"bart": ["altbauer", "professor", "buerger", "wirt"], "student": ["student", "student_brille"],
	"marktfrau": ["marktfrau", "baeuerin"], "herr": ["herr", "professor_hut", "buerger"],
	"sommer": ["knecht", "wirt", "student_brille"], "junge": ["junge", "lausbub"], "maedchen": ["maedchen", "maedchen_rot"]
}
## So weit von der Mitte einer Kutsche gehen sie vorbei
const NEBEN_KUTSCHE := 1.5
## Zeitpunkte je Bewegung im Bild für den Shader
const ZEITEN := 24

var spieler: Node3D
var nacht := false
var ketten: Array = []
var anschluss: Array = []
var stehende: Array = []
## Art → [fein, einfach] als MultiMeshInstance3D
var netze := {}
## Art → Meter je Doppelschritt
var schritte := {}
var geher: Array[Dictionary] = []
var blick := Vector3.ZERO
var vorn := Vector3.FORWARD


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
			"art": (STEHEND[s[0]] as Array).pick_random(), "ort": Vector3(s[1], s[2], s[3]), "dreh": s[4],
			"farbe": randi() % 10, "zufall": randf(), "gross": randf_range(0.95, 1.05)
		})
	_netze_laden()
	var topf: Array[String] = []
	for art: String in ERWACHSEN:
		for i: int in ERWACHSEN[art]:
			topf.append(art)
	for i in GEHER:
		var g := {"art": topf.pick_random(), "farbe": randi() % 10, "zufall": randf(), "gross": randf_range(0.95, 1.05)}
		if i % 6 == 5:
			g.art = KINDER.pick_random()
		g.tempo = randf_range(0.95, 1.45) * (0.8 if schritte[g.art] < 1.02 else 1.0)
		g.phase = randf()
		g.staerke = 1.0
		g.kette = -1
		geher.append(g)


func _netze_laden() -> void:
	for grund: String in SCHRITT:
		var szene := (load("res://figuren/leute_%s.glb" % grund) as PackedScene).instantiate()
		var skelett: Skeleton3D = szene.find_children("*", "Skeleton3D", true, false)[0]
		var ablauf: AnimationPlayer = szene.find_children("*", "AnimationPlayer", true, false)[0]
		var ab := {}
		var bild: ImageTexture = null
		for mi: MeshInstance3D in szene.find_children("*", "MeshInstance3D", true, false):
			var name_ := String(mi.name)
			var art := name_.get_slice("_nah", 0).get_slice("_fern", 0)
			var fein := name_.contains("_nah")
			if bild == null:
				bild = _bewegungen(skelett, ablauf, mi.skin, ab)
			var stoff := ShaderMaterial.new()
			stoff.shader = load("res://figuren/passant.gdshader")
			stoff.set_shader_parameter("farbe", load("res://figuren/leute_%s.jpg" % grund))
			stoff.set_shader_parameter("maske", load("res://figuren/leute_%s_maske.png" % grund))
			stoff.set_shader_parameter("bewegung", bild)
			stoff.set_shader_parameter("zeiten", ZEITEN)
			var trage: String = "_" + TRAGEN[art] if TRAGEN.has(art) else ""
			stoff.set_shader_parameter("gehen", ab["gehen" + trage])
			stoff.set_shader_parameter("stehen", ab["stehen" + trage])
			stoff.set_shader_parameter("fein", fein)
			stoff.set_shader_parameter("grau", grund == "alter")
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.use_colors = true
			mm.use_custom_data = true
			mm.mesh = _netz(mi.mesh)
			mm.mesh.surface_set_material(0, stoff)
			mm.instance_count = 40
			for i in 40:
				mm.set_instance_color(i, Color.WHITE)
			mm.visible_instance_count = 0
			var knoten := MultiMeshInstance3D.new()
			knoten.multimesh = mm
			knoten.custom_aabb = AABB(Vector3(-2000, -50, -2000), Vector3(4000, 200, 4000))
			knoten.visible = false
			add_child(knoten)
			if not netze.has(art):
				netze[art] = [null, null]
				schritte[art] = SCHRITT[grund]
			netze[art][0 if fein else 1] = knoten
		szene.free()


## MultiMesh kennt kein Skelett, darum wandern Knochen und Gewichte in freie Kanäle für den Shader
func _netz(quelle: Mesh) -> ArrayMesh:
	var a := quelle.surface_get_arrays(0)
	var neu := []
	neu.resize(Mesh.ARRAY_MAX)
	for k: int in [Mesh.ARRAY_VERTEX, Mesh.ARRAY_NORMAL, Mesh.ARRAY_TEX_UV, Mesh.ARRAY_INDEX]:
		neu[k] = a[k]
	neu[Mesh.ARRAY_CUSTOM0] = PackedFloat32Array(Array(a[Mesh.ARRAY_BONES]))
	neu[Mesh.ARRAY_CUSTOM1] = PackedFloat32Array(Array(a[Mesh.ARRAY_WEIGHTS]))
	var netz := ArrayMesh.new()
	netz.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, neu, [], {},
		(Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
		| (Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT))
	return netz


## Schreibt alle Bewegungen als Knochenmatrizen in ein Bild. `ab` merkt sich, in welcher Zeile jede beginnt
func _bewegungen(skelett: Skeleton3D, ablauf: AnimationPlayer, skin: Skin, ab: Dictionary) -> ImageTexture:
	var knochen: Array[int] = []
	for i in skin.get_bind_count():
		var name_ := skin.get_bind_name(i)
		knochen.append(skelett.find_bone(name_) if name_ != &"" else skin.get_bind_bone(i))
	var werte := PackedFloat32Array()
	for clip in ablauf.get_animation_list():
		var bewegung := ablauf.get_animation(clip)
		ab[String(clip)] = werte.size() / (knochen.size() * 12)
		var spuren := {}
		for s in bewegung.get_track_count():
			spuren[s] = skelett.find_bone(bewegung.track_get_path(s).get_concatenated_subnames())
		for z in ZEITEN:
			var t := bewegung.length * z / ZEITEN
			skelett.reset_bone_poses()
			for s: int in spuren:
				match bewegung.track_get_type(s):
					Animation.TYPE_ROTATION_3D:
						skelett.set_bone_pose_rotation(spuren[s], bewegung.rotation_track_interpolate(s, t))
					Animation.TYPE_POSITION_3D:
						skelett.set_bone_pose_position(spuren[s], bewegung.position_track_interpolate(s, t))
			for i in knochen.size():
				var m := _haltung(skelett, knochen[i]) * skin.get_bind_pose(i)
				for r in 3:
					werte.append_array([m.basis.x[r], m.basis.y[r], m.basis.z[r], m.origin[r]])
	var breit := knochen.size() * 3
	return ImageTexture.create_from_image(Image.create_from_data(
		breit, werte.size() / (breit * 4), false, Image.FORMAT_RGBAF, werte.to_byte_array()))


## Haltung eines Knochens im Skelett. Das Skelett hängt nicht im Baum, darum hier selbst gerechnet
func _haltung(skelett: Skeleton3D, knochen: int) -> Transform3D:
	var m := skelett.get_bone_pose(knochen)
	var eltern := skelett.get_bone_parent(knochen)
	while eltern >= 0:
		m = skelett.get_bone_pose(eltern) * m
		eltern = skelett.get_bone_parent(eltern)
	return m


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
		zahl[art] = [0, 0]
	var auge := get_viewport().get_camera_3d()
	blick = auge.global_position if auge else spieler.global_position
	vorn = -auge.global_basis.z if auge else Vector3.ZERO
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
		g.phase = fmod(g.phase + v * delta / (float(schritte[g.art]) * float(g.gross)), 1.0)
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
		for i in 2:
			var knoten: MultiMeshInstance3D = netze[art][i]
			knoten.multimesh.visible_instance_count = zahl[art][i]
			knoten.visible = zahl[art][i] > 0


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
	var weit := ort.distance_to(blick)
	# 0,4 sind 66 Grad zur Seite, das Bild reicht bis in die Ecken nur 55 Grad weit
	if weit > RUECKEN and vorn != Vector3.ZERO and vorn.dot(ort - blick) < 0.4 * weit:
		return
	var stufe := 0 if weit < FEIN else 1
	var mm: MultiMesh = netze[g.art][stufe].multimesh
	var i: int = zahl[g.art][stufe]
	if i >= mm.instance_count:
		return
	mm.set_instance_transform(i, Transform3D(Basis(Vector3.UP, g.dreh).scaled(Vector3.ONE * float(g.gross)), ort))
	mm.set_instance_custom_data(i, Color(phase, staerke, g.farbe, g.zufall))
	zahl[g.art][stufe] = i + 1
