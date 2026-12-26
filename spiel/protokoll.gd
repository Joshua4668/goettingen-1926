class_name Protokoll
extends Node
## Schreibt jede Sekunde mit, wo man ist und was die Grafik leistet. Nach einem Absturz steht so am Ende der Datei, was zuletzt los war.
## Jedes Spiel hat einen eigenen Ordner in user://absturz. Temperatur und Windows-Meldungen legt werkzeuge/waechter.ps1 dazu.

const ORDNER := "user://absturz"
## Älteres wird gelöscht. Ordner mit einem Absturzbericht bleiben immer liegen.
const BEHALTEN := 12
const MB := 1048576.0

var welt: Node3D
var _datei: FileAccess
var _rest := 0.0
var _laengstes := 0.0
var _bilder := 0
var _schuesse := 0
var _scheiben := 0
var _gebaut := 0
var _ort := Vector3.INF
var _merker := {}


func _ready() -> void:
	# Auch im Menü und beim Laden weiterschreiben
	process_mode = Node.PROCESS_MODE_ALWAYS
	# Den Namen gibt die Startdatei vor, damit ihr Wächter in denselben Ordner schreibt
	var stempel := OS.get_environment("GOETTINGEN_PROTOKOLL")
	if stempel == "" or not stempel.is_valid_filename():
		stempel = Time.get_datetime_string_from_system().replace("T", "_").replace(":", "-")
	var ordner := ORDNER.path_join(stempel)
	DirAccess.make_dir_recursive_absolute(ordner)
	_datei = FileAccess.open(ordner.path_join("spiel.txt"), FileAccess.WRITE)
	if _datei == null:
		set_process(false)
		return
	_aufraeumen(stempel)
	_kopf()
	welt.karte.zeit_gewechselt.connect(func(zeitname: String, _nacht: bool) -> void: _ereignis("Tageszeit " + zeitname))
	welt.karte.tuer_bewegt.connect(func(_wo: Vector3, offen: bool) -> void: _ereignis("Tür auf" if offen else "Tür zu"))
	welt.waffe.geschossen.connect(func(_o: Vector3, _r: Vector3, _f: Color, _s: int, _st: float) -> void: _schuesse += 1)
	welt.netz.fenster.zerbrochen.connect(func(_wo: Vector3) -> void: _scheiben += 1)
	welt.netz.verbunden.connect(func() -> void: _ereignis("Mit einer Runde verbunden"))
	welt.netz.getrennt.connect(func(_grund: String) -> void: _ereignis("Verbindung zur Runde getrennt"))


func _exit_tree() -> void:
	if _datei:
		_ereignis("Ende: normal beendet")
		_datei.close()


func _notification(was: int) -> void:
	if _datei == null or not _datei.is_open():
		return
	if was == NOTIFICATION_APPLICATION_FOCUS_OUT:
		_ereignis("Fenster nicht mehr im Vordergrund")
	elif was == NOTIFICATION_APPLICATION_FOCUS_IN:
		_ereignis("Fenster wieder im Vordergrund")


func _process(delta: float) -> void:
	_laengstes = maxf(_laengstes, delta)
	_bilder += 1
	_rest += delta
	_aenderungen()
	if _rest >= 1.0:
		_zeile()
		_rest = 0.0
		_laengstes = 0.0
		_bilder = 0
		_schuesse = 0
		_scheiben = 0


## Was sich nicht über ein Signal meldet: Menü, Ansicht, Haus, Fenstergröße, Sprünge an einen anderen Ort
func _aenderungen() -> void:
	var p: Vector3 = welt.spieler.global_position
	if _ort != Vector3.INF and p.distance_to(_ort) > 20.0:
		_ereignis("Versetzt nach " + _punkt(p))
	_ort = p
	_wechsel("Menü", "offen" if welt.spieler.gesperrt else "zu")
	_wechsel("Ansicht", "Ego" if welt.spieler.im_kopf() else "von hinten")
	_wechsel("Ort", "im Haus" if welt.spieler.drinnen else "draußen")
	_wechsel("Bild", "%s, Fensterart %d" % [get_window().size, get_window().mode])


func _wechsel(was: String, wert: String) -> void:
	if _merker.get(was, "") != wert:
		_merker[was] = wert
		_ereignis(was + " " + wert)


func _zeile() -> void:
	var p: Vector3 = welt.spieler.global_position
	# Neu gebaute Shader: Viele auf einmal kosten Zeit und sind eine mögliche Spur
	var gebaut := 0
	for i: RenderingServer.RenderingInfo in [RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_CANVAS, RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_MESH,
			RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_SURFACE, RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_DRAW,
			RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_SPECIALIZATION]:
		gebaut += RenderingServer.get_rendering_info(i)
	_schreiben("%d FPS, längstes Bild %d ms | %s %s | Blick %d° %d° | %s | Bildspeicher %d MB (Texturen %d, Puffer %d) | Aufrufe %d, Dreiecke %d Tsd. | Shader neu %d | Knoten %d | Schüsse %d, Scheiben %d | Figuren im Netz %d" % [
		roundi(_bilder / _rest), roundi(_laengstes * 1000.0), _punkt(p), welt.karte.strasse(p),
		roundi(rad_to_deg(wrapf(welt.spieler.kamera.global_rotation.y, 0.0, TAU))), roundi(rad_to_deg(welt.spieler.kamera.global_rotation.x)), welt.karte.zeit_name(),
		_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / MB, _info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED) / MB, _info(RenderingServer.RENDERING_INFO_BUFFER_MEM_USED) / MB,
		_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), _info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 1000.0,
		gebaut - _gebaut, int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT)), _schuesse, _scheiben, welt.netz.figuren().size()])
	_gebaut = gebaut


func _info(was: RenderingServer.RenderingInfo) -> float:
	return float(RenderingServer.get_rendering_info(was))


func _punkt(p: Vector3) -> String:
	return "(%.1f, %.1f, %.1f)" % [p.x, p.y, p.z]


func _ereignis(text: String) -> void:
	_schreiben("* " + text)


## Jede Zeile geht sofort hinaus, sonst fehlten beim Absturz gerade die letzten
func _schreiben(text: String) -> void:
	_datei.store_line("%s | %d s | %s" % [Time.get_time_string_from_system(), Time.get_ticks_msec() / 1000, text])
	_datei.flush()


func _kopf() -> void:
	_datei.store_line("Göttingen 1926, Spiel vom " + Time.get_datetime_string_from_system(false, true))
	_datei.store_line("Godot " + str(Engine.get_version_info().string))
	_datei.store_line("Grafikkarte: %s, %s, %s" % [RenderingServer.get_video_adapter_name(), RenderingServer.get_video_adapter_api_version(), " ".join(OS.get_video_adapter_driver_info())])
	_datei.store_line("Aufrufe und Dreiecke zählen das ganze Bild samt Schatten. Zeilen mit * sind Ereignisse.")
	_datei.flush()


func _aufraeumen(jetzt: String) -> void:
	var alte: Array[String] = []
	for name_ in DirAccess.get_directories_at(ORDNER):
		if name_ != jetzt and not FileAccess.file_exists(ORDNER.path_join(name_).path_join("bericht.txt")):
			alte.append(name_)
	alte.sort()
	for name_: String in alte.slice(0, maxi(0, alte.size() - BEHALTEN + 1)):
		var ordner := ORDNER.path_join(name_)
		for datei in DirAccess.get_files_at(ordner):
			DirAccess.remove_absolute(ordner.path_join(datei))
		DirAccess.remove_absolute(ordner)
