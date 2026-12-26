extends Node
## Start des Spiels: die Stadt (start.tscn) und darüber das Menü. Tests laden nur start.tscn und kommen ohne Menü aus.


func _ready() -> void:
	var welt: Node3D = (load("res://spiel/start.tscn") as PackedScene).instantiate()
	add_child(welt)
	var menue := Menue.new()
	menue.welt = welt
	add_child(menue)
	if DisplayServer.get_name() != "headless":
		var protokoll := Protokoll.new()
		protokoll.welt = welt
		add_child(protokoll)
