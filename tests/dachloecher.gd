extends "res://tests/hoefe.gd"
## Sucht Löcher in den festen Dächern: Vergleicht jeden halben Meter sichtbares Dach der ganzen Stadt mit der Fläche, auf der man steht.
## Schmale Stücke an Kanten zählen nicht, hindurch fällt man erst, wo ein ganzes Feld aus vier Messstellen fehlt.
## Aufruf: godot --headless --path . res://tests/dachloecher.tscn -- [teil teile] [x z]   Die ganze Stadt in einem Lauf dauert unter einer Minute

const WEITE := 0.5
## So weit darf die feste Fläche unter der sichtbaren liegen
const TIEFER := 0.7
## Kleinere Löcher sind Ecken zwischen zwei Dächern
const KLEIN := 2.0


func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var teil := int(a[0]) if a.size() > 1 else 0
	var teile := int(a[1]) if a.size() > 1 else 1
	_stadt()
	var kacheln: Array = karte.stadt.plan.kacheln.filter(func(k: Dictionary) -> bool: return not k.has("haus"))
	kacheln.sort_custom(func(x: Dictionary, y: Dictionary) -> bool: return x.x * 1000.0 + x.z < y.x * 1000.0 + y.z)
	@warning_ignore("integer_division")
	kacheln = kacheln.slice(kacheln.size() * teil / teile, kacheln.size() * (teil + 1) / teile)
	if a.size() > 3:
		kacheln = kacheln.filter(func(k: Dictionary) -> bool: return absf(k.x - float(a[2])) < 50.0 and absf(k.z - float(a[3])) < 50.0)
	for k: Dictionary in kacheln:
		karte.stadt.sofort(Vector3(k.x, 0.0, k.z), 125.0)
	await _bereit()
	var loch := {}
	var felder := 0
	for k: Dictionary in kacheln:
		for i in range(roundi((k.x - 40.0) / WEITE), roundi((k.x + 40.0) / WEITE)):
			for j in range(roundi((k.z - 40.0) / WEITE), roundi((k.z + 40.0) / WEITE)):
				var von := Vector3(i * WEITE + 0.13, 90.0, j * WEITE + 0.11)
				var ziegel := raum.intersect_ray(PhysicsRayQueryParameters3D.create(von, von + Vector3.DOWN * 130.0, 1 << 9))
				if ziegel.is_empty():
					continue
				felder += 1
				var fest := raum.intersect_ray(PhysicsRayQueryParameters3D.create(von, von + Vector3.DOWN * 130.0, Daecher.FEST))
				if fest.is_empty() or fest.position.y < ziegel.position.y - TIEFER:
					loch[Vector2i(i, j)] = ziegel.position
	var fehler := 0
	while not loch.is_empty():
		var insel := {}
		var stapel: Array[Vector2i] = [loch.keys()[0]]
		while not stapel.is_empty():
			var c: Vector2i = stapel.pop_back()
			if not loch.has(c):
				continue
			insel[c] = loch[c]
			loch.erase(c)
			for r: Vector2i in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
				stapel.append(c + r)
		var breit := insel.keys().filter(func(c: Vector2i) -> bool: return insel.has(c + Vector2i(1, 0)) and insel.has(c + Vector2i(0, 1)) and insel.has(c + Vector2i(1, 1)))
		if breit.is_empty() or insel.size() * WEITE * WEITE < KLEIN:
			continue
		fehler += 1
		print("Loch im Dach bei %s: %.1f m²" % [insel[breit[0]].snapped(Vector3.ONE * 0.1), insel.size() * WEITE * WEITE])
	print("Dachlöcher Teil %d: %d Messstellen auf Dächern, %d Löcher, %.0f s" % [teil, felder, fehler, Time.get_ticks_msec() / 1000.0])
	get_tree().quit(1 if fehler > 0 else 0)
