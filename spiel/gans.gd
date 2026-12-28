class_name Gans
extends Node3D
## Die Gans selbst: steht herum, zappelt, wenn sie getragen wird, und flattert, wenn sie fällt. Wo sie ist, sagt gaensejagd.gd.
## Das Modell mit seinen Knochen baut werkstatt/gans.py.

const MODELL := preload("res://spiel/gans.glb")
const KNOCHEN: Array[String] = ["Rumpf", "Hals", "Hals2", "Kopf", "Schnabel", "FluegelL", "FluegelR", "FussL", "FussR", "Schwanz"]

## Wird sie gerade getragen?
var getragen := false

var _skelett: Skeleton3D
var _nr := {}
var _zeit := 0.0
var _flattern := 0.0
var _ruf := 0.0
var _schaut := 0.0
var _schaut_hin := 0.0
var _wackeln := 0.0


func _ready() -> void:
	var w := MODELL.instantiate()
	add_child(w)
	_skelett = w.find_children("*", "Skeleton3D", true, false)[0]
	for n in KNOCHEN:
		_nr[n] = _skelett.find_bone(n)
	for m: MeshInstance3D in w.find_children("*", "MeshInstance3D", true, false):
		m.extra_cull_margin = 0.3   # Flügel und Hals reichen beim Bewegen über den Kasten hinaus
	Kleckse.schuetzen(self)


func flattern(sekunden := 1.0) -> void:
	_flattern = maxf(_flattern, sekunden)


## Schnabel auf, Hals lang
func rufen() -> void:
	_ruf = 0.45


func _process(delta: float) -> void:
	_zeit += delta
	_ruf = maxf(_ruf - delta, 0.0)
	_flattern = maxf(_flattern - delta, 0.0)
	_wackeln = maxf(_wackeln - delta, 0.0)
	if randf() < delta * 0.7:
		_schaut_hin = randf_range(-1.1, 1.1)
	if randf() < delta * 0.25:
		_wackeln = 0.7
	_schaut = lerpf(_schaut, _schaut_hin, 1.0 - exp(-7.0 * delta))
	var ruf := sin(clampf(_ruf / 0.45, 0.0, 1.0) * PI)
	# Der Blick verteilt sich auf den ganzen Hals, beim Rufen streckt sie ihn nach vorn
	var quer := _schaut * (1.0 - ruf)
	var atem := sin(_zeit * 2.3)
	_drehen("Hals", Vector3(-0.22 * ruf + 0.03 * atem, quer * 0.2, 0.03 * sin(_zeit * 1.7)))
	_drehen("Hals2", Vector3(-0.30 * ruf - 0.02 * atem, quer * 0.3, 0.0))
	_drehen("Kopf", Vector3(0.50 * ruf - 0.02 * atem, quer * 0.5, 0.10 * quer))
	_drehen("Schnabel", Vector3(-0.42 * ruf, 0.0, 0.0))
	_drehen("Schwanz", Vector3(0.0, 0.35 * sin(_zeit * 26.0) * minf(_wackeln * 3.0, 1.0), 0.0))
	var schlag := 0.0
	if _flattern > 0.0:
		schlag = (0.85 + 0.75 * sin(_zeit * 34.0)) * minf(_flattern * 3.0, 1.0)
	elif getragen:
		schlag = 0.12 * maxf(sin(_zeit * 5.0) * sin(_zeit * 1.3), 0.0)
	_drehen("FluegelL", Vector3(0.0, 0.0, -schlag))
	_drehen("FluegelR", Vector3(0.0, 0.0, schlag))
	for n: String in ["FussL", "FussR"]:
		var seite := 1.0 if n == "FussR" else -1.0
		_drehen(n, Vector3(-0.5 + 0.4 * sin(_zeit * 11.0 + seite * 1.5), 0.0, 0.0) if getragen else Vector3.ZERO)
	# Unter dem Arm steckt der innere Fuß im Mantel und käme sonst vorn wieder heraus
	_skelett.set_bone_pose_scale(_nr["FussR"], Vector3.ONE * (0.01 if getragen else 1.0))


func _drehen(n: String, w: Vector3) -> void:
	_skelett.set_bone_pose_rotation(_nr[n], Quaternion.from_euler(w))
