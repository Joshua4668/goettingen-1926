@icon("res://addons/lan_discovery/icon.svg")
class_name LanDiscovery
extends Node
## Find games on the same Wi-Fi without typing an address. A hosting game sends
## a small UDP beacon once a second; any game that is listening lists what it
## hears and drops a game four seconds after it goes quiet.
##
## The beacon goes to the broadcast address of every common network size, not
## only /24, because Godot doesn't report the netmask and a phone hotspot is a
## much smaller network than a home router. That is the difference between an
## empty list and a working one on a hotspot.
##
## A beacon is a hint for a list, never trusted: joining still goes through your
## own connection and checks. From Mytheria (cobomakesgames.com/blog/godot-lan-multiplayer/).

## Emitted whenever the list of games changes (one appears, updates or drops off).
signal games_changed(games: Array[Dictionary])

## Only beacons with this id are listed. Use your game's name.
@export var game_id: String = "my-game"
## The UDP port beacons are sent to and heard on (not your game's own port).
@export_range(1024, 65535) var beacon_port: int = 4576
@export_range(0.25, 10.0, 0.05) var interval_seconds: float = 1.0
@export_range(1.0, 60.0, 0.5) var expire_seconds: float = 4.0
@export_range(1, 64) var max_games: int = 16

const MAX_BYTES: int = 512
## Network sizes the beacon is broadcast for, from very large to very small.
const PREFIXES: Array[int] = [16, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29]
const BEACON_VERSION: int = 1

## A random id per running game, so one host heard on Wi-Fi and on loopback lists once.
var instance_id: String = Crypto.new().generate_random_bytes(6).hex_encode()
## Why listening failed ("" while it works), e.g. the port is taken.
var listen_error: String = ""
## Addresses the last beacon went to.
var send_targets: PackedStringArray = []
var sent_packets: int = 0

var _sender: PacketPeerUDP
var _listener: PacketPeerUDP
var _info: Dictionary = {}
var _advertising: bool = false
var _last_sent_ms: int = -1000000
var _found: Dictionary = {}


## Start announcing this game. `info` is what other players see: keep it small
## (strings and numbers; it must fit in 512 bytes with the beacon's own fields).
## Include "port" so listeners know where to connect.
func start_advertising(info: Dictionary) -> void:
	_info = info.duplicate()
	_advertising = true
	_last_sent_ms = -1000000
	set_process(true)


## Change what the beacon says (player count, world name) while advertising.
func update_info(info: Dictionary) -> void:
	_info = info.duplicate()


func stop_advertising() -> void:
	_advertising = false
	if _sender != null:
		_sender.close()
	_sender = null


## Start listening. Returns false when the port can't be opened; `listen_error`
## says why, and players can still connect by typing an address.
func start_listening() -> bool:
	if _listener != null:
		return true
	var socket: PacketPeerUDP = PacketPeerUDP.new()
	socket.set_broadcast_enabled(true)
	var error: Error = socket.bind(beacon_port, "*")
	if error != OK:
		listen_error = "Can't listen for games on port %d (%s)." % [beacon_port, error_string(error)]
		return false
	listen_error = ""
	_listener = socket
	set_process(true)
	return true


func stop_listening() -> void:
	if _listener != null:
		_listener.close()
	_listener = null
	if not _found.is_empty():
		_found.clear()
		games_changed.emit(games())


func is_listening() -> bool:
	return _listener != null


func is_advertising() -> bool:
	return _advertising


## The games heard lately, sorted, each {key, address, info, seen_ms}. `address`
## is where the beacon came from; connect to it on info.port.
func games() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	for key: String in _found:
		var entry: Dictionary = _found[key]
		result.append({"key": key, "address": entry.address, "info": entry.info.duplicate(), "seen_ms": entry.seen_ms})
	result.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return str(a.key) < str(b.key))
	return result


func _process(_delta: float) -> void:
	var now: int = Time.get_ticks_msec()
	if _advertising and now - _last_sent_ms >= int(interval_seconds * 1000.0):
		_last_sent_ms = now
		_send()
	if _listener != null:
		poll(now)
	if not _advertising and _listener == null:
		set_process(false)


## Reads waiting beacons and expires quiet games. Called every frame while
## listening; call it yourself only if you drive the node manually.
func poll(now_ms: int) -> void:
	var changed: bool = false
	var budget: int = 64
	while _listener != null and _listener.get_available_packet_count() > 0 and budget > 0:
		budget -= 1
		var bytes: PackedByteArray = _listener.get_packet()
		var address: String = _listener.get_packet_ip()
		var beacon: Dictionary = decode(bytes, game_id)
		if beacon.is_empty() or address.is_empty() or beacon.id == instance_id:
			continue
		changed = _remember(address, beacon, now_ms) or changed
	for key: String in _found.keys():
		if now_ms - int(_found[key].seen_ms) > int(expire_seconds * 1000.0):
			_found.erase(key)
			changed = true
	if changed:
		games_changed.emit(games())


func _send() -> void:
	if _sender == null:
		_sender = PacketPeerUDP.new()
		_sender.set_broadcast_enabled(true)
		if _sender.bind(0) != OK:
			_sender = null
			return
	var bytes: PackedByteArray = encode(game_id, instance_id, _info)
	if bytes.is_empty():
		push_warning("LanDiscovery: the beacon info is larger than %d bytes; nothing was sent." % MAX_BYTES)
		return
	send_targets = targets(IP.get_local_addresses())
	for target: String in send_targets:
		if _sender.set_dest_address(target, beacon_port) == OK and _sender.put_packet(bytes) == OK:
			sent_packets += 1


func _remember(address: String, beacon: Dictionary, now_ms: int) -> bool:
	var key: String = str(beacon.id)
	var known: Variant = _found.get(key)
	if known is Dictionary:
		# Keep the first real address; a loopback copy of the same game doesn't replace it.
		if str(known.address).begins_with("127.") and not address.begins_with("127."):
			known.address = address
		var changed: bool = known.info != beacon.info
		known.info = beacon.info
		known.seen_ms = now_ms
		return changed
	if _found.size() >= max_games:
		return false
	_found[key] = {"address": address, "info": beacon.info, "seen_ms": now_ms}
	return true


## Every address a beacon is sent to: the limited broadcast, loopback (two games
## on one computer), and for each IPv4 address the directed broadcast of every
## network size in PREFIXES.
static func targets(local_addresses: PackedStringArray) -> PackedStringArray:
	var result: PackedStringArray = ["255.255.255.255", "127.0.0.1"]
	for address: String in local_addresses:
		var parts: PackedStringArray = address.split(".")
		if parts.size() != 4 or address.begins_with("127.") or address.begins_with("169.254."):
			continue
		var valid: bool = true
		for part: String in parts:
			valid = valid and part.is_valid_int() and int(part) >= 0 and int(part) <= 255
		if not valid:
			continue
		var ip: int = (int(parts[0]) << 24) | (int(parts[1]) << 16) | (int(parts[2]) << 8) | int(parts[3])
		for prefix: int in PREFIXES:
			var b: int = ip | ((1 << (32 - prefix)) - 1)
			var directed: String = "%d.%d.%d.%d" % [(b >> 24) & 255, (b >> 16) & 255, (b >> 8) & 255, b & 255]
			if not result.has(directed):
				result.append(directed)
	return result


## The beacon as bytes, or empty when it would exceed MAX_BYTES.
static func encode(game: String, id: String, info: Dictionary) -> PackedByteArray:
	var clean: Dictionary = {}
	for key: Variant in info:
		var value: Variant = info[key]
		if value is String:
			clean[str(key).left(32)] = (value as String).left(64)
		elif value is int or value is float or value is bool:
			clean[str(key).left(32)] = value
	var bytes: PackedByteArray = JSON.stringify({"game": game, "v": BEACON_VERSION, "id": id, "info": clean}).to_utf8_buffer()
	return bytes if bytes.size() <= MAX_BYTES else PackedByteArray()


## {id, info} for a well-formed beacon of this game, {} for anything else
## (stray traffic on the port is ignored quietly).
static func decode(bytes: PackedByteArray, game: String) -> Dictionary:
	if bytes.is_empty() or bytes.size() > MAX_BYTES:
		return {}
	var parser: JSON = JSON.new()
	if parser.parse(bytes.get_string_from_utf8()) != OK:
		return {}
	var data: Variant = parser.data
	if not data is Dictionary or data.get("game") != game or not data.get("id") is String or not data.get("info") is Dictionary:
		return {}
	var info: Dictionary = {}
	for key: Variant in data.info:
		var value: Variant = data.info[key]
		if value is String:
			info[str(key).left(32)] = _printable(value, 64)
		elif value is float:
			info[str(key).left(32)] = int(value) if value == floorf(value) else value
		elif value is bool:
			info[str(key).left(32)] = value
	if info.has("port") and (not info.port is int or info.port < 1 or info.port > 65535):
		return {}
	return {"id": _printable(data.id, 16), "info": info}


static func _printable(text: String, limit: int) -> String:
	var result: String = ""
	for character: String in text.left(limit):
		if character.unicode_at(0) >= 32:
			result += character
	return result.strip_edges()


func _exit_tree() -> void:
	stop_advertising()
	stop_listening()
