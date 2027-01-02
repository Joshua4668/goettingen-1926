extends Node3D
## Prüft den Rand der Karte: Kommt man irgendwo über die Grenze? Schwebt oder versinkt etwas am Wall und in den Gärten?
## Aufruf: Godot --headless --path . res://tests/grenze.tscn

const HOEHEN := [0.3, 1.5, 4.0, 9.0]
## Bauteile, die auf dem Boden stehen müssen. Zäune stehen in der Mitte zwischen zwei Bodenpunkten, daher mehr Spielraum.
const STEHT := {
	"linde": 0.35, "obstbaum": 0.3, "strauch": 0.35, "strauch2": 0.35, "flieder": 0.35, "beet": 0.3, "laube": 0.45,
	"laube2": 0.45, "kompost": 0.3, "huehnerstall": 0.3, "waeschepfahl": 0.3, "bank": 0.3, "laterne": 0.3,
	"schranke": 0.3, "steinhaufen": 0.35, "sandhaufen": 0.35, "sperrschild": 0.3, "grab_stele": 0.3,
	"grab_kreuz": 0.3, "grab_platte": 0.3, "grab_saeule": 0.3, "hecke": 0.6, "staketen": 0.6,
	"staketen_weiss": 0.6, "staketen_gruen": 0.6, "bretterzaun": 0.6, "eisenzaun": 0.6
}

var raum: PhysicsDirectSpaceState3D


func _ready() -> void:
	var stadt := Node3D.new()
	stadt.set_script(load("res://karte/skripte/stadt.gd"))
	add_child(stadt)
	raum = get_world_3d().direct_space_state
	await get_tree().physics_frame
	await get_tree().physics_frame
	var fehler := _grenze(stadt.plan.rand)
	fehler += await _boden(stadt.plan)
	print("Grenze: %s" % ("ok" if fehler == 0 else "%d Fehler" % fehler))
	get_tree().quit(0 if fehler == 0 else 1)


func _strahl(a: Vector3, b: Vector3) -> Dictionary:
	return raum.intersect_ray(PhysicsRayQueryParameters3D.create(a, b))


## Alle 40 cm von innen nach außen tasten. Hier ist noch keine Kachel geladen, es zählt also nur die unsichtbare Wand.
func _grenze(r: Array) -> int:
	var flaeche := PackedVector2Array()
	for p in r:
		flaeche.append(Vector2(p[0], p[1]))
	var proben := 0
	var loecher := 0
	for i in r.size() - 1:
		var a := flaeche[i]
		var b := flaeche[i + 1]
		if a.distance_to(b) < 0.05:
			continue
		var quer := (b - a).normalized().orthogonal()
		if Geometry2D.is_point_in_polygon((a + b) * 0.5 + quer * 0.2, flaeche):
			quer = -quer
		for j in int(a.distance_to(b) / 0.4) + 1:
			var m := a.lerp(b, minf(1.0, j * 0.4 / a.distance_to(b)))
			for h in [-8.0, 0.5, 6.0, 14.0, 25.0, 38.0]:   # bis über die höchsten Dächer, auf denen man laufen kann
				proben += 1
				var innen := m - quer * 1.2
				var aussen := m + quer * 1.2
				if _strahl(Vector3(innen.x, h, innen.y), Vector3(aussen.x, h, aussen.y)).is_empty():
					loecher += 1
	print("Grenze: %d Proben, %d Lücken, geschlossen: %s" % [proben, loecher, flaeche[0].distance_to(flaeche[-1]) < 0.1])
	return loecher


func _boden(plan: Dictionary) -> int:
	var geprueft := 0
	var schlecht := {}
	var stellen := []
	for k in plan.kacheln:
		if k.has("haus"):   # Außenhülle eines großen Gebäudes, der Boden dazu liegt in der gewöhnlichen Kachel
			continue
		if not k.m.any(func(e): return STEHT.has(e[0])):
			continue
		var w := (load("res://karte/stadt/kacheln/%s.glb" % k.n) as PackedScene).instantiate()
		add_child(w)
		await get_tree().physics_frame
		await get_tree().physics_frame
		var datei := FileAccess.open("res://karte/stadt/kacheln/%s.bin" % k.n, FileAccess.READ)
		for eintrag in k.m:
			var werte := datei.get_buffer(int(eintrag[1]) * 64).to_float32_array()
			if not STEHT.has(eintrag[0]):
				continue
			for i in int(eintrag[1]):
				var o := Vector3(werte[i * 16 + 3], werte[i * 16 + 7], werte[i * 16 + 11])
				if absf(o.x - k.x) > 39.5 or absf(o.z - k.z) > 39.5:
					continue
				var t := _strahl(o + Vector3.UP * 0.7, o + Vector3.DOWN * 4.0)
				geprueft += 1
				var ab: float = 9.0 if t.is_empty() else o.y - t.position.y
				if ab > STEHT[eintrag[0]] or ab < -0.6:
					schlecht[eintrag[0]] = schlecht.get(eintrag[0], 0) + 1
					stellen.append("%s %.0f,%.0f %+.2f" % [eintrag[0], o.x, o.z, ab])
		w.queue_free()
	print("Boden: %d Teile geprüft, %d stehen falsch: %s" % [geprueft, stellen.size(), schlecht])
	for s in stellen.slice(0, 25):
		print("  ", s)
	return stellen.size()
