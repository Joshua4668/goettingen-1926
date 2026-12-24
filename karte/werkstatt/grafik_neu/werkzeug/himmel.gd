extends RefCounted
# Neue Werte für Himmel und Licht je Tageszeit. Nur die genannten Werte ändern sich, der Rest bleibt wie in ZEITEN (karte.gd).
const ZEITEN := [
	{
		"farbe": "ffe2b4", "kraft": 1.95, "schatten": 0.95, "fuell": "c4c8dc", "fuellkraft": 0.22,
		"zenit": "1f6db8", "mitte": "6fb4e2", "dunst": "efe6d0", "dunst_gegen": "cfe0ea", "licht": "fff6e4", "wmitte": "d3dbe6",
		"wschatten": "8c9dba", "umgebung": "efe6e0", "menge": 0.72, "hinten": 1.25,
		"nebel": 0.0011, "nebelfarbe": "d3dfe8", "streu": 0.12, "luft": 0.25, "glow": 0.35,
		"belichtung": 1.0, "satt": 1.12, "kontrast": 1.08
	},
	{
		"farbe": "ffa764", "kraft": 1.65, "schatten": 0.92, "fuell": "c0a0b4", "fuellkraft": 0.30,
		"zenit": "4f8fae", "mitte": "a9c0bc", "dunst": "ffc182", "dunst_gegen": "f2b79a", "licht": "ffd6a2", "wmitte": "eda588",
		"wschatten": "a8748a", "umgebung": "ead0d0", "menge": 0.74, "hinten": 1.25,
		"nebel": 0.0016, "nebelfarbe": "ffcf9c", "streu": 0.35, "luft": 0.20, "glow": 0.45,
		"belichtung": 1.0, "satt": 1.12, "kontrast": 1.08
	},
	{
		"dunst_gegen": "2a4260", "licht": "7d98b8", "wmitte": "40587c", "wschatten": "1c2b47", "menge": 0.55
	}
]

static func anwenden(karte: Node, ordner: String, tafel: Texture2D) -> void:
	var z: Dictionary = karte.ZEITEN[karte.zeit].duplicate()
	z.merge(ZEITEN[karte.zeit], true)
	var m: ShaderMaterial = karte.himmel_mat
	if not m.has_meta("neu"):
		var s := Shader.new()
		s.code = FileAccess.get_file_as_string(ordner + "/werkzeug/himmel.gdshader")
		m.shader = s
		m.set_shader_parameter("pinsel", load("res://karte/material/pinsel.png"))
		m.set_shader_parameter("tafel", tafel)
		m.set_meta("neu", true)
	for n in [["zenit", "zenit"], ["mitte", "mitte"], ["dunst", "dunst"], ["dunst_gegen", "dunst_gegen"], ["wolke_licht", "licht"], ["wolke_mitte", "wmitte"], ["wolke_schatten", "wschatten"], ["umgebung", "umgebung"]]:
		m.set_shader_parameter(n[0], Color(z[n[1]]))
	m.set_shader_parameter("menge", z.menge)
	m.set_shader_parameter("sterne", z.sterne)
	karte.sonne.light_color = Color(z.farbe)
	karte.sonne.light_energy = z.kraft
	karte.sonne.shadow_opacity = z.schatten
	karte.fuellung.light_color = Color(z.fuell)
	karte.fuellung.light_energy = z.fuellkraft
	var u: Environment = karte.umwelt
	u.background_energy_multiplier = z.hinten
	u.tonemap_exposure = z.belichtung
	u.glow_intensity = z.glow
	u.fog_density = z.nebel
	u.fog_light_color = Color(z.nebelfarbe)
	u.fog_sun_scatter = z.streu
	u.fog_aerial_perspective = z.luft
	u.adjustment_saturation = z.satt
	u.adjustment_contrast = z.kontrast
