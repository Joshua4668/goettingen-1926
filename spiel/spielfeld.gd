class_name Spielfeld
extends Node3D
## Was man vom Spielfeld in der Stadt sieht: ein Kreidestrich mit schimmernder Wand an der Grenze und Laternen an den Türen der offenen Häuser.
## Die Laterne baut werkstatt/laterne.py.

const LATERNE := preload("res://spiel/laterne.glb")
## Wo die Laterne neben der Tür hängen darf (zur Seite, hoch), der erste Platz mit glatter Wand gilt
const PLAETZE: Array[Vector2] = [Vector2(0.95, 2.28), Vector2(-0.95, 2.28), Vector2(1.25, 2.28), Vector2(-1.25, 2.28), Vector2(0.8, 2.35), Vector2(-0.8, 2.35), Vector2(0.0, 2.95), Vector2(1.6, 2.5), Vector2(-1.6, 2.5)]
## Halbes Wandblech, dort muss die Wand überall da sein
const BLECH: Array[Vector2] = [Vector2.ZERO, Vector2(-0.05, 0.15), Vector2(0.05, 0.15), Vector2(-0.05, -0.16), Vector2(0.05, -0.16)]
const WAND := "shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
uniform vec3 farbe : source_color = vec3(1.0, 0.86, 0.55);
varying vec3 welt;
void vertex() {
	welt = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
void fragment() {
	float weit = distance(welt, CAMERA_POSITION_WORLD);
	float nah = 1.0 - smoothstep(9.0, 26.0, weit);
	float schraeg = fract((UV.x * 471.0 + welt.y * 0.8 + TIME * 0.12) * 0.5);
	float strich = smoothstep(0.0, 0.08, schraeg) * (1.0 - smoothstep(0.22, 0.30, schraeg));
	float hoch = 1.0 - smoothstep(0.0, 5.0, abs(welt.y - CAMERA_POSITION_WORLD.y + 0.6));
	ALBEDO = farbe;
	ALPHA = (0.10 + 0.42 * strich) * nah * hoch;
}"

## So nah muss man einer Tür kommen, damit ihre Laterne hängt. Weiter weg sind die Wände noch nicht geladen
const NAH := 100.0
const SICHT := 130.0

var _teile: Array[Node] = []
## Türen, an denen noch keine Laterne hängt
var _ohne: Array[Dictionary] = []
var _form: Mesh
var _warten := 0.0


func aufbauen(mitte: Vector3, weite: float, tueren: Array[Dictionary]) -> void:
	abbauen()
	var rohr := CylinderMesh.new()
	rohr.top_radius = weite
	rohr.bottom_radius = weite
	rohr.height = 60.0
	rohr.radial_segments = 96
	rohr.rings = 1
	rohr.cap_top = false
	rohr.cap_bottom = false
	var wand := MeshInstance3D.new()
	wand.mesh = rohr
	var shader := Shader.new()
	shader.code = WAND
	var stoff := ShaderMaterial.new()
	stoff.shader = shader
	wand.material_override = stoff
	wand.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	wand.position = Vector3(mitte.x, 10.0, mitte.z)
	_dazu(wand)
	_ohne = tueren.duplicate()
	_warten = 0.0
	if _form == null:
		var vorlage := LATERNE.instantiate()
		_form = (vorlage if vorlage is MeshInstance3D else vorlage.find_children("*", "MeshInstance3D", true, false)[0]).mesh
		vorlage.free()
		# Glas und Kerze wie bei den Laternen der Stadt, nur brennen diese auch am Tag: Sie zeigen die offenen Häuser
		for i in _form.get_surface_count():
			var name_ := _form.surface_get_material(i).resource_name
			if name_ in ["laternenglas", "laternenscheibe"]:
				var glas := Materialien.hol(name_).duplicate() as ShaderMaterial
				glas.set_shader_parameter("an", 1.0)
				_form.surface_set_material(i, glas)


func _physics_process(delta: float) -> void:
	_warten -= delta
	var kamera := get_viewport().get_camera_3d()
	if _ohne.is_empty() or _warten > 0.0 or kamera == null:
		return
	_warten = 0.5
	for i in range(_ohne.size() - 1, -1, -1):
		var tuer := _ohne[i]
		if (tuer.ort as Vector3).distance_to(kamera.global_position) > NAH:
			continue
		var l: Variant = lage(tuer)
		if l == null:
			continue
		var laterne := MeshInstance3D.new()
		laterne.mesh = _form
		laterne.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		laterne.visibility_range_end = SICHT
		_dazu(laterne)
		laterne.global_transform = l
		Kleckse.schuetzen(laterne)
		_ohne.remove_at(i)


## Wie viele Laternen hängen schon?
func laternen() -> int:
	return maxi(_teile.size() - 1, 0)


## Wo die Laterne einer Tür hängt, tuer kommt von karte.haustueren(). Das Wandblech sitzt auf der Wand, die ein Strahl von der Straße aus trifft.
## null, solange dort keine Wand geladen ist.
func lage(tuer: Dictionary) -> Variant:
	var aus: Vector3 = tuer.aus
	var b := Basis(Vector3.UP, atan2(-aus.x, -aus.z))
	var raum := get_world_3d().direct_space_state
	for p in PLAETZE:
		var ort: Vector3 = (tuer.ort as Vector3) + b.x * p.x + Vector3.UP * p.y
		var nah := INF
		var fern := -INF
		for e in BLECH:
			var q := ort + b.x * e.x + Vector3.UP * e.y
			var strahl := PhysicsRayQueryParameters3D.create(q + aus * 1.2, q - aus * 0.5)
			var t := raum.intersect_ray(strahl)
			var tief := aus.dot((t.position as Vector3) - q) if not t.is_empty() and (t.normal as Vector3).dot(aus) > 0.9 else INF
			nah = minf(nah, tief)
			fern = maxf(fern, tief)
		if fern - nah < 0.03:
			return Transform3D(b, ort + aus * nah)
	return null


func abbauen() -> void:
	for t in _teile:
		t.queue_free()
	_teile.clear()
	_ohne.clear()


func _dazu(k: Node3D) -> void:
	add_child(k)
	_teile.append(k)
