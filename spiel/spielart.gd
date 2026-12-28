class_name Spielart
extends Node
## Worum es in einer Runde geht. Diese Grundlage ist das gewöhnliche Paintball, gaensejagd.gd und misterx.gd ändern nur, was bei ihnen anders ist.
## Vorlauf, Treffer, Leben, Neustart und Kutschen macht immer paintball.gd, es fragt hier nach.

var netz: Netz
var paintball: Paintball


func titel() -> String:
	return "Paintball"


## Rundes Zeichen für Menü und Schild
func zeichen() -> Texture2D:
	return preload("res://spiel/bilder/zeichen_paintball.png")


## Ein Satz fürs Menü
func kurz() -> String:
	return "Jeder gegen jeden. Wer zuerst %d Leute rauswirft, gewinnt." % Paintball.SIEG


## Steht groß im Bild, während die Runde herunterzählt
func anleitung() -> String:
	return "Paintball! %d Treffer werfen jemanden raus.\nWer das zuerst %d-mal schafft, gewinnt" % [Paintball.LEBEN, Paintball.SIEG]


## Startplätze, aufgebaut wie Paintball.PLAETZE
func plaetze() -> Array:
	return Paintball.PLAETZE


# Nur beim Gastgeber

## Alles, was eine neue Runde ausmacht. Geht an alle Rechner und kommt dort in einrichten() an.
func auswuerfeln(leute: Array[Mitspieler]) -> Dictionary:
	return {"plaetze": verteilen(leute)}


## Gleichmäßig im Kreis verteilt, jede Runde an anderer Stelle
func verteilen(leute: Array[Mitspieler]) -> Dictionary:
	var wohin := {}
	var zahl := plaetze().size()
	var anfang := randi() % zahl
	for i in leute.size():
		@warning_ignore("integer_division")
		wohin[leute[i].nummer] = (anfang + i * zahl / leute.size()) % zahl
	return wohin


## Läuft in jedem Bild, solange gespielt wird
func leiten(_delta: float) -> void:
	pass


## Zählt ein Treffer von a auf b? Flecken gibt es immer
func zaehlt(_a: int, _b: int) -> bool:
	return true


## Punkte des Schützen, nachdem er jemanden rausgeworfen hat
func lohn(schuetze: int) -> Variant:
	return int(paintball.punkte.get(schuetze, 0)) + 1


func rausgeworfen(schuetze: int, _opfer: int) -> void:
	if paintball.punkte.get(schuetze, 0) >= Paintball.SIEG:
		paintball.gewonnen([schuetze])


func geschossen(_nummer: int) -> void:
	pass


## Je größer, desto lieber steigt jemand hier wieder ein: Hier ist der nächste Gegner am weitesten weg.
func platzwert(nummer: int, p: Vector2) -> float:
	var nah := 1000.0
	for f in netz.figuren():
		if f.nummer != nummer:
			nah = minf(nah, p.distance_to(Vector2(f.ort.x, f.ort.z)))
	return nah


## Kommt jemand mitten in der Runde dazu
func dazugekommen(_nummer: int) -> void:
	pass


# Auf jedem Rechner

func einrichten(_d: Dictionary) -> void:
	pass


func los() -> void:
	pass


## Läuft in jedem Bild, solange eine Runde dieser Art läuft
func takt(_delta: float) -> void:
	pass


func aufraeumen() -> void:
	pass


func gegangen(_nummer: int) -> void:
	pass


## Darf der eigene Spieler gerade nicht laufen?
func haelt_fest() -> bool:
	return false


## Kurze Pause zwischen zwei Durchgängen: Niemand steigt neu ein
func ruht() -> bool:
	return false


## Was ein neuer Gast wissen muss, kommt bei ihm in einrichten() an
func stand() -> Dictionary:
	return {}


# Für die Anzeige

func wertung(nummer: int) -> String:
	return "%d" % paintball.punkte.get(nummer, 0)


func zusatz(_nummer: int) -> String:
	return ""


## Steht oben auf dem Schild, leer nimmt es ab
func zeile() -> String:
	return ""


## Punkte auf der Minimap, siehe Minimap.marken
func marken() -> Dictionary:
	return {}


## Grenze des Spielfelds: {"ort": Vector3, "weite": Meter}, leer wenn überall gespielt wird
func grenze() -> Dictionary:
	return {}
