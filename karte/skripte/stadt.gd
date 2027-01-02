extends Node3D
## Lädt die Stadtkacheln rund um den Spieler und baut die Bauteile als MultiMesh auf.

const RADIUS := 330.0
const PUFFER := 70.0
## Sichtweite je Bauteil in Metern: [nah bis, fern bis]; ohne Fernstufe ist der zweite Wert 0
const WEITE := {
	"balken": [65.0, 400.0], "stein": [90.0, 400.0], "fenster": [90.0, 400.0],
	"fensterstein": [90.0, 400.0], "fensterrahmen": [90.0, 400.0], "steinrahmen": [90.0, 400.0], "auslagerahmen": [90.0, 300.0], "tuer": [100.0, 300.0], "auslage": [90.0, 300.0],
	"gaube": [70.0, 340.0], "baum": [80.0, 420.0], "schnitz": [90.0, 300.0],
	"linde": [80.0, 420.0], "obstbaum": [70.0, 380.0], "hecke": [55.0, 300.0], "beet": [45.0, 170.0],
	"staketen": [55.0, 240.0], "staketen_weiss": [55.0, 240.0], "staketen_gruen": [55.0, 240.0],
	"bretterzaun": [55.0, 260.0], "eisenzaun": [60.0, 260.0]
}
## Bauteile ohne Fernstufe: Sichtweite in Metern, sonst WEITE_SONST
const WEITE_EINFACH := {
	"laden": 190.0, "markise": 260.0, "schornstein": 340.0, "first": 200.0,
	"rinne": 170.0, "rohr": 150.0, "putzloch": 130.0, "zwerch": 380.0, "erker": 300.0,
	"erkerfuss": 220.0, "erkerdach": 340.0, "laterne": 220.0, "portal": 180.0, "rosette": 90.0,
	"rauch": 330.0, "vogel": 320.0, "bettzeug": 120.0, "leine": 160.0, "draht": 160.0, "drahtmast": 220.0, "girlande": 160.0,
	"saeule": 200.0, "stand": 200.0, "stand2": 200.0, "marktschirm": 220.0, "marktschirm2": 220.0,
	"zunftarm": 130.0, "ausleger": 130.0, "z_brezel": 130.0, "z_stiefel": 130.0, "z_schluessel": 130.0, "z_buch": 130.0, "z_traube": 130.0, "z_schere": 130.0, "z_uhr": 130.0, "z_schild": 130.0,
	"marktschirm3": 220.0, "fahne_a": 220.0, "fahne_b": 220.0, "fahne_c": 220.0,
	"fahne_stadt": 260.0, "wetterfahne": 200.0, "leiterwagen": 150.0, "pritschenwagen": 150.0,
	"strauch": 230.0, "strauch2": 230.0, "flieder": 230.0, "laube": 280.0, "laube2": 280.0,
	"gelaender": 220.0, "holzgelaender": 180.0, "schranke": 200.0, "steinhaufen": 150.0, "sandhaufen": 170.0,
	"sperrschild": 150.0, "grab_stele": 130.0, "grab_kreuz": 130.0, "grab_saeule": 170.0,
	"waeschepfahl": 130.0, "huehnerstall": 150.0, "scheibe": 400.0, "rundscheibe": 400.0, "schauscheibe": 300.0, "tuerrahmen": 300.0, "tuerblatt": 300.0
}
const WEITE_SONST := 95.0
## Tiergruppen werden einzeln aufgestellt, damit jedes Tier für sich läuft (shader/tiere.gdshader): Netz, Radius der Runde, Höhe wie in werkstatt/gen/tiere.py,
## dann je Tier x, z (Katzen sitzen ein Stück vor Kisten und Körben) und die Nummer des Bildes in material/tiere.webp
const TIERE := {
	"huehner": ["huhn", 0.2, 0.42, [[0.0, 0.0, 0], [0.62, -0.25, 1], [-0.5, -0.5, 0]]],
	"katze_rot": ["katze", 0.0, 0.44, [[0.0, 0.5, 2]]],
	"katze_grau": ["katze", 0.0, 0.44, [[0.0, 0.5, 3]]],
	"tauben": ["taube", 0.17, 0.235, [[0.0, 0.0, 4], [0.55, -0.2, 4], [-0.45, -0.4, 5], [0.13, -0.8, 4], [-0.8, 0.16, 4], [0.97, 0.4, 4], [0.72, -0.8, 5]]],
}
const WEITE_BAU := 380.0
const GROSSBAU := ["bismarckhaus", "baum_weit", "denkmal", "denkmal2", "hirte", "gotik", "rundfenster", "rundrahmen", "kreuzrahmen", "reittor", "bogentuer", "hoftor", "saeule_kor", "koenigswappen", "figur_steht", "figur_fluegel", "figur_sitzt", "figur_nische", "statue_baldachin", "palmette", "obelisk", "zackengiebel", "kandelaber", "bogenlampe"]
## Kleinkram ohne Schatten; alles andere wirft Schatten, solange es in der Nähe ist
const OHNE_SCHATTEN := ["linde_fern", "obstbaum_fern", "hecke_fern", "beet", "beet_fern", "staketen_fern", "staketen_weiss_fern", "staketen_gruen_fern", "bretterzaun_fern", "eisenzaun_fern", "baum_weit", "grab_platte", "steinhaufen", "fenster", "fensterrahmen", "fensterrahmen_fern", "steinrahmen", "steinrahmen_fern", "auslagerahmen", "auslagerahmen_fern", "scheibe", "rundscheibe", "schauscheibe", "stein_fern", "balken_fern", "balken_saum", "fensterstein", "fenster_fern", "fensterstein_fern", "tuer_fern", "auslage_fern", "schnitz", "schnitz_fern", "rosette", "putzloch", "rauch", "dampf", "wirbel", "vogel", "laubhaufen", "huepfkaesten", "draht", "first", "kellerfenster", "blumen", "tafel", "aushang", "auslage", "tuer"]

## Leuchten: Lage des Lichts am Bauteil, Stärke, Reichweite. Schaufenster werfen einen warmen Schein auf den Gehweg.
const LAMPEN := {
	"laterne": [Vector3(0, 3.55, 0), 4.2, 13.0], "wandlampe": [Vector3(0, 0.4, 0.46), 2.6, 9.0], "kandelaber": [Vector3(0, 3.1, 0), 4.2, 13.0],
	"bogenlampe": [Vector3(0, 6.1, 1.5), 9.0, 22.0], "schauscheibe": [Vector3.ZERO, 1.5, 6.5], "auslage": [Vector3.ZERO, 1.5, 6.5]
}
const LICHTER := 22
const AUFRICHTEN := ["marktschirm", "marktschirm2", "marktschirm3", "laubhaufen", "figur_sitzt"]
## Stoffe der alten Formen, die bleiben, wenn ein gemaltes Bauteil sie ersetzt: Blumen und Wasser immer, dazu Obst auf den Ständen, Licht in Lampen und Blätter auf dem Grab
const BLEIBT := {"stand": "kram", "stand2": "kram", "schranke": "licht", "pendel": "licht", "grab_platte": "pflanze_ruhig"}
## Was in markt.glb fest eingebaut war und jetzt einzeln steht: Bauteil, Ort und Drehung in Grad (im Markt, siehe _markt_einrichten)
const MARKT := [
	["stand", 13.0, 14.5, -60.0], ["stand2", 14.2, 20.6, -85.0], ["saeule", -17.5, 22.5, 0.0], ["rad", 5.6, 3.75, 3.0], ["badeschild", 2.9, 19.6, 18.0],
	["tauben", -9.4, 14.6, 40.0], ["tauben", -6.0, 20.9, 100.0], ["tauben", -0.9, 23.1, 200.0], ["tauben", 1.4, 8.0, 10.0], ["tauben", 5.0, 17.9, 300.0]
]

var spieler: Node3D
var plan := {}
## Begehbare große Gebäude (grossbau.gd). Ihre Außenhüllen sind eigene Kacheln h_<name> mit "haus" im Plan
var gross: Node3D
## Außenhüllen, die gerade nur Schatten werfen, weil man in diesem Haus steht: Kachelname -> [[Teil, Schatten vorher], ...]
var drin := {}
var teile := {}
var aktiv := {}
var huellen := []
## Fensterläden und Türen aus gestrichenen Brettern statt aus Balkenholz
const BRETTER := {
	"laden": "brett", "laden_fern": "brett", "hoftor": "brett", "torblatt_rund": "brett", "torblatt_spitz": "brett",
	"tuer": "tuer", "tuer_fern": "tuer", "tuerblatt": "tuer", "portal": "tuer", "bogentuer": "tuer", "innentuer": "tuer", "zarge": "tuer", "tuerrahmen": "tuer"
}
## Große Eingangstüren in der Fassade, die grossbau.gd gegen echte tauscht
const GROSSTUER := ["tuer", "bogentuer", "portal", "reittor", "torblatt_rund", "torblatt_spitz", "torblatt_eckig"]
## Scheiben, Rahmen, Türblätter und Dachaufbauten je Kachel, die innen.gd und scheiben.gd bei begehbaren Häusern austauschen
var bauteile := {}
var daecher := Daecher.new()
var wartend := {}
var takt := 0.0
var lampen := {}
var lichter: Array[OmniLight3D] = []
var licht_an := false


func _ready() -> void:
	plan = JSON.parse_string(FileAccess.get_file_as_string("res://karte/stadt/stadt.json"))
	daecher.zuordnen(plan.kacheln)
	huellen = plan.kacheln.filter(func(k: Dictionary) -> bool: return k.has("haus"))
	_module_laden("res://karte/stadt/module.glb")
	_module_laden("res://karte/innen/module.glb")
	_pflanzen_laden()
	_gemaltes_laden("wagen")
	_gemaltes_laden("zunft")
	_gemaltes_laden("kleinkram")
	_gemaltes_laden("tiere")
	_gemaltes_laden("hausrat")
	_gemaltes_laden("standbilder", "hausrat")
	_uhr_einbauen()
	for skript in ["strassenkram", "ranken"]:
		var k := Node.new()
		k.set_script(load("res://karte/skripte/%s.gd" % skript))
		k.stadt = self
		add_child(k)
	_rand_bauen()


func _module_laden(datei: String) -> void:
	var szene := (load(datei) as PackedScene).instantiate()
	for mi: MeshInstance3D in szene.find_children("*", "MeshInstance3D", true, false):
		var n := String(mi.name)
		var schnitt := n.rfind("_")
		var teil := n.left(schnitt)
		var mat := n.substr(schnitt + 1)
		if teil.trim_suffix("_fern") in ["balken", "stein", "schnitz"]:
			mat = "balken_" + mat
		elif mat == "holz":
			mat = BRETTER.get(teil, mat)
		if not teile.has(teil):
			teile[teil] = ArrayMesh.new()
		var ziel: ArrayMesh = teile[teil]
		ziel.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, mi.mesh.surface_get_arrays(0))
		ziel.surface_set_material(ziel.get_surface_count() - 1, Materialien.hol(mat))
	szene.free()


## Bäume, Sträucher und Blumen aus gemalten Blättern. Kästen, Kübel und Töpfe aus module.glb bleiben, nur was wächst, wird ersetzt.
func _pflanzen_laden() -> void:
	var stoffe := {"laub": "pflanze", "blatt": "pflanze_ruhig", "rinde": "rinde", "blume": "blume", "holz": "holz"}
	var neu := {}
	var szene := (load("res://karte/stadt/pflanzen.glb") as PackedScene).instantiate()
	for mi: MeshInstance3D in szene.find_children("*", "MeshInstance3D", true, false):
		var n := String(mi.name)
		var teil := n.left(n.rfind("_"))
		var ziel: ArrayMesh = teile[teil]
		if not neu.has(teil):
			neu[teil] = true
			var weg := [Materialien.hol("blatt")]
			if teil.begins_with("blumen_"):
				weg.append(Materialien.hol("stoff"))   # die alten Blütenkugeln
			var gefaess := teil.begins_with("blumen") or teil in ["kuebel", "tisch", "grab_platte"]
			for s in range(ziel.get_surface_count() - 1, -1, -1):
				if not gefaess or ziel.surface_get_material(s) in weg:
					ziel.surface_remove(s)
		ziel.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, mi.mesh.surface_get_arrays(0))
		ziel.surface_set_material(ziel.get_surface_count() - 1, Materialien.hol(stoffe[n.substr(n.rfind("_") + 1)]))
	szene.free()


## Gemalte Wagen und Karren (werkstatt/gen/wagen.py), Zunftzeichen und Fahnen (zunft.py), Kleinkram (kleinkram.py) statt der einfachen aus module.glb.
## Blumen in Töpfen und Wasser im Trog bleiben, wie sie sind.
func _gemaltes_laden(name_: String, stoff_ := name_) -> void:
	var szene := (load("res://karte/stadt/%s.glb" % name_) as PackedScene).instantiate()
	for mi: MeshInstance3D in szene.find_children("*", "MeshInstance3D", true, false):
		var netz: ArrayMesh = mi.mesh
		netz.surface_set_material(0, Materialien.hol("markise" if mi.name == "markise" else stoff_))
		var alt: ArrayMesh = teile.get(String(mi.name))
		for s in (alt.get_surface_count() if alt else 0):
			var stoff := alt.surface_get_material(s)
			if stoff in [Materialien.hol("blume"), Materialien.hol("wasser"), Materialien.hol(BLEIBT.get(String(mi.name), "blume"))]:
				netz.shadow_mesh = null   # das mitgelieferte Schattennetz kennt nur die eine Fläche
				netz.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, alt.surface_get_arrays(s))
				netz.surface_set_material(netz.get_surface_count() - 1, stoff)
		teile[String(mi.name)] = netz
	szene.free()


## Leiterwagen ohne Umzugsgut bekommen Heu
func _heu(w: Node, leiterwagen: PackedFloat32Array, truhen: PackedFloat32Array) -> void:
	var puffer := PackedFloat32Array()
	for i in range(0, leiterwagen.size(), 16):
		var frei := true
		for j in range(0, truhen.size(), 16):
			frei = frei and Vector2(leiterwagen[i + 3] - truhen[j + 3], leiterwagen[i + 11] - truhen[j + 11]).length() > 1.5
		if frei:
			puffer.append_array(leiterwagen.slice(i, i + 16))
	if not puffer.is_empty():
		multimesh(w, "heu", puffer.size() / 16, puffer, 0.0, WEITE_EINFACH["leiterwagen"])


## Zifferblatt der Wanduhr: eine Fläche mit Bild vor dem Gehäuse
func _uhr_einbauen() -> void:
	teile["wanduhr"].shadow_mesh = null
	_bildflaeche(teile["wanduhr"], 2, Vector2(0.115, 0.115), 0.13, 0.1207, 28)


## Stände, Litfaßsäule, Fahrrad, Schild und Tauben auf dem Marktplatz. Obst, Kisten und Fässer stecken weiter in markt.glb.
func markt_einrichten(markt: Node3D) -> void:
	for alt: MeshInstance3D in markt.find_children("deko_*", "MeshInstance3D", true, false):
		if alt.name != "deko_kram":
			alt.queue_free()
	for m: Array in MARKT:
		var b := Basis(Vector3.UP, deg_to_rad(m[3]))
		var ort := Vector3(m[1], 0.0, m[2])
		var puffer := PackedFloat32Array([b.x.x, b.y.x, b.z.x, ort.x, b.x.y, b.y.y, b.z.y, ort.y, b.x.z, b.y.z, b.z.z, ort.z, 1.0, 1.0, 1.0, 1.0])
		if TIERE.has(m[0]):
			_tiere(markt, m[0], puffer)
		else:
			multimesh(markt, m[0], 1, puffer, 0.0, WEITE_EINFACH.get(m[0], WEITE_SONST))


## Gemalte Bauteile sind geschlossene Körper: Gespiegelt aufgestellt zeigten sie ihre Innenseite, deshalb werden sie zurückgedreht.
## Sitzende Figuren in den Giebelecken sind gestaucht, sie werden kleiner statt breiter.
func _aufrichten(typ: String, puffer: PackedFloat32Array) -> void:
	for i in range(0, puffer.size(), 16):
		var x := Vector3(puffer[i], puffer[i + 4], puffer[i + 8])
		var y := Vector3(puffer[i + 1], puffer[i + 5], puffer[i + 9])
		var z := Vector3(puffer[i + 2], puffer[i + 6], puffer[i + 10])
		if x.cross(y).dot(z) < 0.0:
			x = -x
		if typ == "figur_sitzt":
			x = x.normalized() * minf(x.length(), y.length() * 1.15)
		for k in 3:
			puffer[i + 4 * k] = x[k]


func _bildflaeche(netz: ArrayMesh, art: int, halb: Vector2, mitte: float, tief: float, rund: int) -> void:
	var stoff := ShaderMaterial.new()
	stoff.shader = load("res://karte/shader/gemaelde.gdshader")
	stoff.set_shader_parameter("tafel", load("res://karte/material/gemaelde.png"))
	stoff.set_shader_parameter("art", art)
	var ecken := [Vector2(-1, -1), Vector2(-1, 1), Vector2(1, 1), Vector2(1, -1)]
	if rund > 0:
		ecken = range(rund).map(func(i: int) -> Vector2: return Vector2(sin(TAU * i / rund), cos(TAU * i / rund)))
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in range(1, ecken.size() - 1):
		for e: Vector2 in [ecken[0], ecken[i], ecken[i + 1]]:
			s.set_normal(Vector3(0, 0, 1))
			s.set_uv(Vector2(e.x * 0.5 + 0.5, 0.5 - e.y * 0.5))
			s.add_vertex(Vector3(e.x * halb.x, mitte + e.y * halb.y, tief))
	s.set_material(stoff)
	s.commit(netz)


func _rand_bauen() -> void:
	var koerper := StaticBody3D.new()
	add_child(koerper)
	var r: Array = plan.rand
	for i in r.size() - 1:
		var a := Vector3(r[i][0], 0.0, r[i][1])
		var b := Vector3(r[i + 1][0], 0.0, r[i + 1][1])
		if a.distance_to(b) < 0.1:
			continue
		var form := BoxShape3D.new()
		form.size = Vector3(0.6, 80.0, a.distance_to(b) + 0.6)
		var k := CollisionShape3D.new()
		k.shape = form
		koerper.add_child(k)
		k.look_at_from_position((a + b) * 0.5, b, Vector3.UP)


func _abstand(k: Dictionary, p: Vector3) -> float:
	return Vector2(k.x - p.x, k.z - p.z).length()


## Lädt alles im Umkreis sofort, damit beim Start Boden da ist.
func sofort(p: Vector3, umkreis: float) -> void:
	for k in plan.kacheln:
		if _abstand(k, p) < umkreis and not aktiv.has(k.n):
			_einbauen(k, load("res://karte/stadt/kacheln/%s.glb" % k.n))


func _process(delta: float) -> void:
	_huellen()
	takt -= delta
	if spieler == null:
		return
	if takt <= 0.0:
		takt = 0.4
		_pruefen()
		_lichter_setzen()
	for n in wartend.keys():
		var pfad := "res://karte/stadt/kacheln/%s.glb" % n
		if ResourceLoader.load_threaded_get_status(pfad) == ResourceLoader.THREAD_LOAD_LOADED:
			var k: Dictionary = wartend[n]
			wartend.erase(n)
			_einbauen(k, ResourceLoader.load_threaded_get(pfad))
			break


func _pruefen() -> void:
	var p := spieler.global_position
	var neu := []
	for k in plan.kacheln:
		var d := _abstand(k, p)
		if aktiv.has(k.n):
			if d > RADIUS + PUFFER:
				aktiv[k.n].queue_free()
				aktiv.erase(k.n)
				bauteile.erase(k.n)
				lampen.erase(k.n)
				drin.erase(k.n)
		elif d < RADIUS and not wartend.has(k.n):
			neu.append([d, k])
	neu.sort_custom(func(a, b): return a[0] < b[0])
	for e in neu:
		if wartend.size() >= 4:
			break
		wartend[e[1].n] = e[1]
		ResourceLoader.load_threaded_request("res://karte/stadt/kacheln/%s.glb" % e[1].n)


## Drinnen wirft die Außenhülle des Hauses nur noch Schatten. Sonst stünden bei offener Haustür alte Wände, Fensterrahmen und Ecksteine der Fassade im Raum
func _huellen() -> void:
	if gross == null:
		return
	for k in huellen:
		if not aktiv.has(k.n):
			continue
		var innen: bool = gross.da.has(k.haus) and gross.da[k.haus].von_innen
		if innen and not drin.has(k.n):
			drin[k.n] = []
			for g: GeometryInstance3D in aktiv[k.n].find_children("*", "GeometryInstance3D", true, false):
				drin[k.n].append([g, g.cast_shadow])
				if g.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:
					g.visible = false
				else:
					g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		elif not innen and drin.has(k.n):
			for v in drin[k.n]:
				if is_instance_valid(v[0]):
					v[0].visible = true
					v[0].cast_shadow = v[1]
			drin.erase(k.n)


func _einbauen(k: Dictionary, szene: PackedScene) -> void:
	var w := szene.instantiate()
	Materialien.anwenden(w)
	# Was in der Kachel selbst als Glas steckt, sind runde Giebel- und Turmfenster: keine Wohnzimmer. Die Synagoge hat Bleiglas
	var synagoge: bool = k.get("haus", "") == "synagoge"
	for mi: MeshInstance3D in w.find_children("*", "MeshInstance3D", true, false):
		for i in mi.mesh.get_surface_count():
			if mi.get_surface_override_material(i) == Materialien.hol("glas"):
				mi.set_surface_override_material(i, Materialien.hol("bleiglas" if synagoge else "glasklar"))
	daecher.aufstellen(k.n, w)
	add_child(w)
	aktiv[k.n] = w
	var datei := FileAccess.open("res://karte/stadt/kacheln/%s.bin" % k.n, FileAccess.READ)
	var ladung := {"leiterwagen": PackedFloat32Array(), "truhe": PackedFloat32Array()}
	for eintrag in k.m:
		var typ: String = eintrag[0]
		var anzahl := int(eintrag[1])
		var puffer := datei.get_buffer(anzahl * 64).to_float32_array()
		if typ in AUFRICHTEN:
			_aufrichten(typ, puffer)
		if ladung.has(typ):
			ladung[typ] = puffer
		if typ == "efeu":   # dort wachsen die Ranken aus ranken.gd
			continue
		if LAMPEN.has(typ):
			_lampen_merken(k.n, typ, puffer)
		if WEITE.has(typ):
			var nah := multimesh(w, typ, anzahl, puffer, 0.0, WEITE[typ][0])
			if typ in GROSSTUER or typ == "gaube":
				bauteile.get_or_add(k.n, {})[typ] = {"mm": nah.multimesh, "puffer": puffer}
			var fern := multimesh(w, typ + "_fern", anzahl, puffer, WEITE[typ][0], WEITE[typ][1])
			if typ in ["fensterrahmen", "steinrahmen", "auslagerahmen"]:
				bauteile.get_or_add(k.n, {})[typ] = {"mm": nah.multimesh, "fern": fern.multimesh, "puffer": puffer}
			if typ == "balken":
				multimesh(w, "balken_saum", anzahl, puffer, 0.0, 75.0)
		elif TIERE.has(typ):
			_tiere(w, typ, puffer)
		elif typ in GROSSBAU:
			var gb := multimesh(w, typ, anzahl, puffer, 0.0, WEITE_BAU)
			if synagoge and typ == "rundfenster":
				gb.multimesh.mesh = _bunt()
			if typ in GROSSTUER or typ in ["rundrahmen", "kreuzrahmen"]:
				bauteile.get_or_add(k.n, {})[typ] = {"mm": gb.multimesh, "puffer": puffer}
		else:
			var mi := multimesh(w, typ, anzahl, puffer, 0.0, WEITE_EINFACH.get(typ, WEITE_SONST))
			if typ in ["scheibe", "schauscheibe", "rundscheibe", "tuerblatt", "zwerch", "schornstein"] or typ in GROSSTUER:
				bauteile.get_or_add(k.n, {})[typ] = {"mm": mi.multimesh, "puffer": puffer}
	_heu(w, ladung.leiterwagen, ladung.truhe)


func multimesh(
	w: Node, typ: String, anzahl: int, puffer: PackedFloat32Array, von: float, bis: float
) -> MultiMeshInstance3D:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = teile[typ]
	mm.instance_count = anzahl
	mm.buffer = puffer
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	if typ in ["rauch", "wirbel", "dampf"]:
		mi.extra_cull_margin = 12.0
	elif typ == "vogel":
		mi.extra_cull_margin = 45.0
	mi.visibility_range_begin = von
	mi.visibility_range_end = bis
	if typ in OHNE_SCHATTEN:
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	w.add_child(mi)
	return mi


## Aus jedem Platz einer Gruppe werden einzelne Tiere mit eigener Zeit und leicht verschiedener Größe
func _tiere(w: Node, typ: String, puffer: PackedFloat32Array) -> void:
	var art: Array = TIERE[typ]
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = teile[art[0]]
	mm.instance_count = puffer.size() / 16 * art[3].size()
	var nr := 0
	for i in range(0, puffer.size(), 16):
		var x := Vector3(puffer[i], puffer[i + 4], puffer[i + 8])
		var y := Vector3(puffer[i + 1], puffer[i + 5], puffer[i + 9])
		var z := Vector3(puffer[i + 2], puffer[i + 6], puffer[i + 10])
		var ort := Vector3(puffer[i + 3], puffer[i + 7], puffer[i + 11])
		for tier: Array in art[3]:
			var p: Vector3 = ort + x * tier[0] + z * tier[1] + y * 0.012   # das Pflaster ist etwas uneben
			var eigen := fposmod(sin(p.x * 12.9898 + p.z * 78.233) * 43758.5453, 1.0)
			mm.set_instance_transform(nr, Transform3D(Basis(x, y, z) * (0.92 + 0.16 * eigen), p))
			mm.set_instance_custom_data(nr, Color(tier[2], eigen, art[1], art[2]))
			nr += 1
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	mi.extra_cull_margin = 0.5
	mi.visibility_range_end = WEITE_SONST
	w.add_child(mi)


## Das Rundbogenfenster mit Bleiglas statt eines gemalten Zimmers
func _bunt() -> Mesh:
	if not teile.has("rundfenster_bunt"):
		var netz: ArrayMesh = teile["rundfenster"].duplicate()
		for i in netz.get_surface_count():
			if netz.surface_get_material(i) == Materialien.hol("glas"):
				netz.surface_set_material(i, Materialien.hol("bleiglas"))
		teile["rundfenster_bunt"] = netz
	return teile["rundfenster_bunt"]


## Nächste benannte Straße zur Position, leer wenn keine in der Nähe ist.
func strasse(p: Vector3) -> String:
	var hier := Vector2(p.x, p.z)
	var bester := ""
	var weite := 14.0
	for n in plan.strassen:
		for linie in plan.strassen[n]:
			for i in linie.size() - 1:
				var a := Vector2(linie[i][0], linie[i][1])
				var b := Vector2(linie[i + 1][0], linie[i + 1][1])
				var d := hier.distance_to(Geometry2D.get_closest_point_to_segment(hier, a, b))
				if d < weite:
					weite = d
					bester = n
	return bester


## Bodenhöhe per Strahl von oben. Mitspieler liegen auf einer anderen Ebene und zählen nicht als Boden.
func boden(x: float, z: float) -> float:
	var frage := PhysicsRayQueryParameters3D.create(Vector3(x, 60, z), Vector3(x, -30, z), 1)
	var treffer := get_world_3d().direct_space_state.intersect_ray(frage)
	return treffer.position.y if treffer else 0.0


func _lampen_merken(n: String, typ: String, puffer: PackedFloat32Array) -> void:
	var kopf: Vector3 = LAMPEN[typ][0]
	var kraft: float = LAMPEN[typ][1]
	var weite: float = LAMPEN[typ][2]
	if not lampen.has(n):
		lampen[n] = []
	for i in range(0, puffer.size(), 16):
		var x := Vector3(puffer[i], puffer[i + 4], puffer[i + 8])
		var y := Vector3(puffer[i + 1], puffer[i + 5], puffer[i + 9])
		var z := Vector3(puffer[i + 2], puffer[i + 6], puffer[i + 10])
		var o := Vector3(puffer[i + 3], puffer[i + 7], puffer[i + 11])
		if typ == "schauscheibe" or typ == "auslage":   # höchstens alle 5 m eines, die Einheitsscheibe ist verzerrt, deshalb nur die Richtung nach vorn
			var ort := o + y * 0.75 + z.normalized() * 1.1
			if lampen[n].any(func(l): return l[1] == kraft and ort.distance_squared_to(l[0]) < 25.0):
				continue
			lampen[n].append([ort, kraft, weite])
		else:
			lampen[n].append([o + x * kopf.x + y * kopf.y + z * kopf.z, kraft, weite])


## Echte Lichter gibt es nur für die nächsten Lampen und Schaufenster. Die äußersten blenden aus, damit beim Gehen keines aufspringt.
func laternen_an(an: bool) -> void:
	licht_an = an
	# Tags milchiges Glas, erst ab der Dämmerung glüht es
	var glas: StandardMaterial3D = Materialien.hol("licht")
	glas.emission_energy_multiplier = 0.8 if an else 0.04
	glas.albedo_color = Color.WHITE if an else Color(0.8, 0.92, 1.3)
	for n: String in ["laternenglas", "laternenscheibe"]:
		(Materialien.hol(n) as ShaderMaterial).set_shader_parameter("an", 1.0 if an else 0.0)
	_lichter_setzen()


func _lichter_setzen() -> void:
	if lichter.is_empty():
		for i in LICHTER:
			var l := OmniLight3D.new()
			l.light_color = Color(1.0, 0.75, 0.48)
			l.light_specular = 0.35
			l.omni_attenuation = 1.3
			l.visible = false
			add_child(l)
			lichter.append(l)
	if not licht_an or spieler == null:
		for l in lichter:
			l.visible = false
		return
	var p := spieler.global_position
	var alle: Array = []
	for n in lampen:
		for l: Array in lampen[n]:
			var d := p.distance_to(l[0]) + (12.0 if l[1] < 2.0 else 0.0)   # Laternen vor Schaufenstern
			if d < 75.0:
				alle.append([d, l])
	alle.sort_custom(func(a, b): return a[0] < b[0])
	var rand: float = alle[LICHTER][0] if alle.size() > LICHTER else 75.0
	# Jede Lampe behält ihr Licht, sonst springen Farben und Schatten beim Umsortieren
	var frei := lichter.duplicate()
	var neu := []
	for a in alle.slice(0, LICHTER):
		var da := frei.filter(func(l): return l.visible and l.position == a[1][0])
		if da.is_empty():
			neu.append(a)
		else:
			frei.erase(da[0])
			da[0].light_energy = a[1][1] * smoothstep(rand, rand * 0.75, a[0])
	for l in frei:
		l.visible = not neu.is_empty()
		if l.visible:
			var a: Array = neu.pop_back()
			l.position = a[1][0]
			l.omni_range = a[1][2]
			l.light_energy = a[1][1] * smoothstep(rand, rand * 0.75, a[0])
