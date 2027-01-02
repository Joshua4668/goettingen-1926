class_name Karte
extends Node3D
## Die Stadt als fertiger Baustein: Kacheln, Marktplatz, Licht und Himmel.
## Das Spiel benutzt nur die Funktionen in diesem oberen Teil (siehe karte/KARTE.md).

signal zeit_gewechselt(name: String, nacht: bool)
## Jemand an diesem Rechner hat eine Haustür bewegt
signal tuer_bewegt(ort: Vector3, offen: bool)

const START := Vector3(80.0, 0.6, 10.0)
const BRUNNEN := Vector3(63.54, 0.0, 7.2)

var stadt: Node3D
var innen: Node3D
var scheiben: Scheiben
var gross: Node3D
var wiese: Node3D
var leitern: Leitern
var _orte := {}
var _offene: Array[Vector3] = []


func _ready() -> void:
	_licht()
	stadt = Node3D.new()
	stadt.set_script(load("res://karte/skripte/stadt.gd"))
	add_child(stadt)
	stadt.sofort(START, 130.0)
	innen = Node3D.new()
	innen.set_script(load("res://karte/skripte/innen.gd"))
	innen.stadt = stadt
	innen.offene = _offene
	add_child(innen)
	scheiben = Scheiben.new()
	scheiben.stadt = stadt
	scheiben.innen = innen
	innen.scheiben = scheiben
	var umland := Node3D.new()
	umland.set_script(load("res://karte/skripte/umland.gd"))
	umland.stadt = stadt
	add_child(umland)
	gross = Node3D.new()
	gross.set_script(load("res://karte/skripte/grossbau.gd"))
	gross.stadt = stadt
	gross.offene = _offene
	gross.umland = umland
	gross.scheiben = scheiben
	add_child(gross)
	scheiben.gross = gross
	add_child(scheiben)   # zählt die Häuser durch, deshalb nach innen und gross
	stadt.gross = gross
	var markt := (load("res://karte/stadt/markt.glb") as PackedScene).instantiate()
	add_child(markt)
	gross.markt = markt
	markt.position = Vector3(47.3, 0.05, 5.2)
	markt.rotation.y = PI / 2.0
	Materialien.anwenden(markt)
	stadt.markt_einrichten(markt)
	# Der Sackkarren neben den Ständen
	var karren := MeshInstance3D.new()
	karren.mesh = stadt.teile["karren"]
	karren.position = Vector3(8.2, 0.0, 22.5)
	karren.rotation.y = deg_to_rad(204.0)
	markt.add_child(karren)
	var brunnen := Node3D.new()
	brunnen.set_script(load("res://karte/skripte/brunnen.gd"))
	markt.add_child(brunnen)
	leitern = Leitern.new()
	leitern.stadt = stadt
	add_child(leitern)
	wiese = Node3D.new()
	wiese.set_script(load("res://karte/skripte/wiese.gd"))
	add_child(wiese)
	_orte = JSON.parse_string(FileAccess.get_file_as_string("res://karte/stadt/orte.json"))


## Um diese Figur herum werden Häuser nachgeladen und Laternen angezündet.
func folgen(figur: Node3D) -> void:
	stadt.spieler = figur
	wiese.folgt = figur


## Lädt die Umgebung eines Ortes sofort, vor einem Sprung dorthin aufrufen.
func laden(p: Vector3, umkreis := 130.0) -> void:
	stadt.sofort(p, umkreis)
	innen.sofort(p)
	gross.sofort(p)


## Bodenhöhe, nur wo schon geladen ist.
func boden(x: float, z: float) -> float:
	return stadt.boden(x, z)


## Name der Straße an dieser Stelle, leer wenn keine in der Nähe ist.
func strasse(p: Vector3) -> String:
	return stadt.strasse(p)


## Namen aller bekannten Orte, zum Beispiel "Aula" oder "Junkernschänke".
func orte() -> Array:
	return _orte.keys()


## Platz auf der Straße vor einem bekannten Ort (Höhe 0, mit boden() ergänzen).
func platz_vor(ort: String) -> Vector3:
	var o: Array = _orte[ort].stehen
	return Vector3(o[0], 0.0, o[1])


## Punkt an der Fassade eines bekannten Ortes, gut zum Hinschauen.
func fassade(ort: String) -> Vector3:
	var o: Array = _orte[ort].fassade
	return Vector3(o[0], 0.0, o[1])


## Steht dieser Punkt in einem begehbaren Haus?
func drinnen(p: Vector3) -> bool:
	return innen.drinnen(p) or gross.drinnen(p)


## Haustür in Reichweite: "auf" oder "zu", leer wenn keine da ist.
func tuer(p: Vector3) -> String:
	var t: Dictionary = gross.tuer_bei(p)
	if t.is_empty():
		t = innen.tuer_bei(p)
	return "" if t.is_empty() else "auf" if t.offen else "zu"


## Öffnet oder schließt die nächste Haustür in Reichweite.
func tuer_bewegen(p: Vector3) -> void:
	var t: Dictionary = gross.tuer_bei(p)
	if t.is_empty():
		t = innen.tuer_bei(p)
	if t.is_empty():
		return
	tuer_setzen(t.ort, not t.offen)
	tuer_bewegt.emit(t.ort, t.offen)


## Stellt eine bestimmte Haustür. Geht auch, wenn ihr Haus noch nicht geladen ist, dann steht sie beim Laden richtig.
func tuer_setzen(ort: Vector3, offen: bool) -> void:
	for i in range(_offene.size() - 1, -1, -1):
		if ist_dabei([ort], _offene[i]):
			_offene.remove_at(i)
	if offen:
		_offene.append(ort)
	gross.tuer_stellen(ort, offen)
	innen.tuer_stellen(ort, offen)


## Orte aller offenen Haustüren der Stadt
func offene_tueren() -> Array[Vector3]:
	return _offene.duplicate()


## Haustüren der begehbaren Häuser im Umkreis, auch wenn dort noch nichts geladen ist: [{"ort": Mitte der Schwelle, "aus": Richtung nach draußen}].
## Die 13 großen Gebäude sind nicht dabei.
func haustueren(p: Vector3, umkreis: float) -> Array[Dictionary]:
	return innen.haustueren(p, umkreis)


## Liegt einer dieser Orte genau hier? Mit etwas Spiel, weil andere Rechner anders runden.
static func ist_dabei(orte_: Array, ort: Vector3) -> bool:
	return orte_.any(func(o: Vector3) -> bool: return o.distance_to(ort) < 0.3)


## Aus welchem Fenster kann man hier springen? Siehe scheiben.gd, leer wenn aus keinem.
func ausstieg(p: Vector3, blick: Vector3) -> Dictionary:
	return scheiben.ausstieg(p, blick)


## Leiter in Reichweite: [Fuß, Dachkante, Platz oben], leer wenn keine da ist. Siehe leitern.gd
func leiter(p: Vector3) -> Array:
	return leitern.bei(p)


## Zerbricht eine Fensterscheibe. Ohne ort fallen keine Splitter, dann ist sie einfach weg.
func scheibe_brechen(nr: int, ort := Vector3.INF, richtung := Vector3.ZERO) -> void:
	scheiben.brechen(nr, ort, richtung)


func scheibe_heilen(nr: int) -> void:
	scheiben.heilen(nr)


## Nummern aller zerbrochenen Scheiben
func kaputte_scheiben() -> Array:
	return scheiben.kaputt.keys()


func ist_nacht() -> bool:
	return ZEITEN[zeit].abend > 0.9


func zeit_name() -> String:
	return ZEITEN[zeit].name


## Drei gemalte Tageszeiten
const ZEITEN := [
	{
		"name": "Vormittag", "sonne": Vector3(-0.70, -0.72, -0.36), "farbe": "ffe2b4", "kraft": 1.95,
		"schatten": 0.95, "fuell": "c4c8dc", "fuellkraft": 0.22,
		"zenit": "1f6db8", "mitte": "6fb4e2", "dunst": "efe6d0", "dunst_gegen": "cfe0ea", "licht": "fff6e4", "wmitte": "d3dbe6",
		"wschatten": "8c9dba", "umgebung": "efe6e0", "sterne": 0.0, "menge": 0.72, "hinten": 1.25,
		"nebel": 0.0011, "nebelfarbe": "d3dfe8", "streu": 0.12, "luft": 0.25, "glow": 0.35,
		"schwelle": 1.0, "belichtung": 1.0, "satt": 1.12, "kontrast": 1.08, "abend": 0.0
	},
	{
		"name": "Abendsonne", "sonne": Vector3(-0.30, -0.27, -0.90), "farbe": "ffa764", "kraft": 1.65,
		"schatten": 0.92, "fuell": "c0a0b4", "fuellkraft": 0.30,
		"zenit": "4f8fae", "mitte": "a9c0bc", "dunst": "ffc182", "dunst_gegen": "f2b79a", "licht": "ffd6a2", "wmitte": "eda588",
		"wschatten": "a8748a", "umgebung": "ead0d0", "sterne": 0.0, "menge": 0.74, "hinten": 1.25,
		"nebel": 0.0016, "nebelfarbe": "ffcf9c", "streu": 0.35, "luft": 0.20, "glow": 0.45,
		"schwelle": 0.9, "belichtung": 1.0, "satt": 1.12, "kontrast": 1.08, "abend": 0.45
	},
	{
		"name": "Nacht", "sonne": Vector3(-0.60, -0.62, -0.50), "farbe": "8fb0ff", "kraft": 0.44,
		"schatten": 0.85, "fuell": "4a6aa0", "fuellkraft": 0.18,
		"zenit": "0b1730", "mitte": "1b3354", "dunst": "33506a", "dunst_gegen": "2a4260", "licht": "7d98b8", "wmitte": "40587c",
		"wschatten": "1c2b47", "umgebung": "9fb4e0", "sterne": 0.8, "menge": 0.55, "hinten": 1.0,
		"nebel": 0.0020, "nebelfarbe": "22344c", "streu": 0.05, "luft": 0.18, "glow": 0.8,
		"schwelle": 0.8, "belichtung": 1.4, "satt": 1.05, "kontrast": 1.04, "abend": 1.0
	}
]
var zeit := 0
var sonne: DirectionalLight3D
var fuellung: DirectionalLight3D
var umwelt: Environment
var himmel_mat: ShaderMaterial


func _licht() -> void:
	sonne = DirectionalLight3D.new()
	add_child(sonne)
	sonne.shadow_enabled = true
	sonne.directional_shadow_max_distance = 170.0
	sonne.directional_shadow_blend_splits = true
	# Gleichmäßig weiche Kante statt berechneter Halbschatten: spart auf dem Mac ein Viertel der Bildzeit
	sonne.shadow_blur = 1.6
	RenderingServer.directional_soft_shadow_filter_set_quality(mini(3, ProjectSettings.get_setting_with_override("rendering/lights_and_shadows/directional_shadow/soft_shadow_filter_quality")))
	fuellung = DirectionalLight3D.new()
	add_child(fuellung)
	fuellung.light_specular = 0.0
	fuellung.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY

	himmel_mat = ShaderMaterial.new()
	himmel_mat.shader = load("res://karte/shader/himmel.gdshader")
	himmel_mat.set_shader_parameter("tafel", load("res://karte/material/himmel_wolken.png"))
	himmel_mat.set_shader_parameter("pinsel", load("res://karte/material/pinsel.png"))
	var himmel := Sky.new()
	himmel.sky_material = himmel_mat
	himmel.radiance_size = Sky.RADIANCE_SIZE_128
	himmel.process_mode = Sky.PROCESS_MODE_INCREMENTAL
	var e := Environment.new()
	umwelt = e
	e.background_mode = Environment.BG_SKY
	e.sky = himmel
	e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	e.ambient_light_energy = 1.1
	e.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	e.tonemap_white = 6.0
	e.sdfgi_enabled = true
	e.ssao_enabled = true
	e.ssao_radius = 0.8
	e.ssao_intensity = 1.6
	e.ssao_light_affect = 0.15
	e.glow_enabled = true
	e.glow_blend_mode = Environment.GLOW_BLEND_MODE_SCREEN
	e.fog_enabled = true
	e.fog_sky_affect = 0.0
	e.adjustment_enabled = true
	var we := WorldEnvironment.new()
	we.environment = e
	add_child(we)
	zeit_setzen(0)


func zeit_setzen(i: int) -> void:
	zeit = i % ZEITEN.size()
	var z: Dictionary = ZEITEN[zeit]
	sonne.look_at_from_position(Vector3.ZERO, z.sonne, Vector3.UP)
	sonne.light_color = Color(z.farbe)
	sonne.light_energy = z.kraft
	sonne.shadow_opacity = z.schatten
	var gegen: Vector3 = z.sonne
	fuellung.look_at_from_position(Vector3.ZERO, Vector3(-gegen.x, -0.45, -gegen.z), Vector3.UP)
	fuellung.light_color = Color(z.fuell)
	fuellung.light_energy = z.fuellkraft
	for n in [["zenit", "zenit"], ["mitte", "mitte"], ["dunst", "dunst"], ["dunst_gegen", "dunst_gegen"], ["wolke_licht", "licht"], ["wolke_mitte", "wmitte"], ["wolke_schatten", "wschatten"], ["umgebung", "umgebung"]]:
		himmel_mat.set_shader_parameter(n[0], Color(z[n[1]]))
	himmel_mat.set_shader_parameter("menge", z.menge)
	himmel_mat.set_shader_parameter("sterne", z.sterne)
	umwelt.background_energy_multiplier = z.hinten
	umwelt.tonemap_exposure = z.belichtung
	umwelt.glow_intensity = z.glow
	umwelt.glow_hdr_threshold = z.schwelle
	umwelt.fog_density = z.nebel
	umwelt.fog_light_color = Color(z.nebelfarbe)
	umwelt.fog_sun_scatter = z.streu
	umwelt.fog_aerial_perspective = z.luft
	umwelt.adjustment_saturation = z.satt
	umwelt.adjustment_contrast = z.kontrast
	RenderingServer.global_shader_parameter_set("abend", z.abend)
	if stadt:
		stadt.laternen_an(z.abend > 0.2)
		innen.abend_setzen(z.abend)
	zeit_gewechselt.emit(z.name, ist_nacht())
