class_name UpdateFetch
extends Node
## Downloads updates on a weak internet (Game.fetch). The engine of updates is still scripts/core/updater.gd, which loads the pack at start; it cannot
## be changed by a pack, so everything that is better about downloading lives here.
##
## - Only what has changed: the list of files at the end of the new pack is fetched first (version.json says where: pack.dir; the files themselves begin at pack.files), every file which the game
##   has already is copied from the game itself, and only the others are fetched.
## - In pieces: every piece that has come stays. When the internet goes away (or the game is closed), it goes on from there, for as long as it takes.
##   There is no limit of time, only of silence.
## - The whole pack is checked with SHA-256 before it is used.

signal state_changed(state: String)

## A connection that says nothing for so many seconds is given up and tried again.
const SILENCE := 20.0
const LEAST := 128 * 1024
const MOST := 4 * 1024 * 1024
## Between two pieces less than this is fetched too: asking takes longer.
const GAP := 24 * 1024

## As Updater.state: idle, checking, up_to_date, available, downloading, ready, need_full, error. waiting = no internet, it tries again by itself.
var state := "idle"
var remote: Dictionary = {}
## Bytes to fetch altogether and already here.
var needed := 0
var come := 0
## Tests make waiting shorter and pretend to have other files.
var silence := SILENCE
var patience := 2.0
var local := "res://"
var _http: HTTPRequest
var _part: FileAccess
## [from, to) of the new pack that still have to be fetched, in order.
var _missing: Array[Vector2i] = []
var _piece := 512 * 1024
var _asked := Vector2i.ZERO
var _asked_at := 0
var _quiet := 0.0
var _heard := 0
var _failed := 0
var _refused := 0
var _spoiled := 0
var _wait := 0.0
var _step := ""
var _thread: Thread
var _stop := false


func _ready() -> void:
	_http = HTTPRequest.new()
	_http.accept_gzip = false
	_http.use_threads = false  # with threads cancel_request() waits for a silent server and the whole game stands still
	_http.download_chunk_size = 256 * 1024
	_http.request_completed.connect(_on_answer)
	add_child(_http)


func _exit_tree() -> void:
	_stop = true
	if _thread:
		_thread.wait_to_finish()
		_thread = null


func _part_path() -> String:
	return Updater.dir + "/game.pck.new"


func _notes_path() -> String:
	return Updater.dir + "/new.json"


func _pack() -> Dictionary:
	var pack: Variant = remote.get("pack", {})
	return pack if pack is Dictionary else {}


func _size() -> int:
	return int(_pack().get("size", 0))


func progress() -> float:
	var now := come + (mini(_http.get_downloaded_bytes(), _asked.y - _asked.x) if _step == "piece" else 0)
	return clampf(float(now) / needed, 0.0, 1.0) if needed > 0 else 0.0


## Megabytes still to come.
func left() -> float:
	return needed * (1.0 - progress()) / 1000000.0


func busy() -> bool:
	return state in ["checking", "downloading", "waiting"]


# --- asking ---

func check() -> void:
	if not Updater.enabled or busy() or state == "ready":
		return
	_set_state("checking")
	_ask_version()


func _ask_version() -> void:
	_step = "check"
	_ask("version.json?t=%d" % Time.get_unix_time_from_system(), PackedStringArray(), 64 * 1024)


func download() -> void:
	if state != "available":
		return
	_failed = 0
	_refused = 0
	_set_state("downloading")
	_begin()


func _ask(what: String, headers: PackedStringArray, most: int) -> void:
	_quiet = 0.0
	_heard = 0
	_asked_at = Time.get_ticks_msec()
	_http.body_size_limit = most
	if _http.request(Updater.base_url + what, headers) != OK:
		_on_answer.call_deferred(HTTPRequest.RESULT_CANT_CONNECT, 0, PackedStringArray(), PackedByteArray())


func _process(delta: float) -> void:
	if _thread and not _thread.is_alive():
		var after: Variant = _thread.wait_to_finish()
		_thread = null
		_worked(after)
	if _wait > 0.0:
		_wait -= delta
		if _wait <= 0.0:
			_wait = 0.0
			_again()
	elif _http.get_http_client_status() != HTTPClient.STATUS_DISCONNECTED:
		_quiet += delta
		if _http.get_downloaded_bytes() != _heard:
			_heard = _http.get_downloaded_bytes()
			_quiet = 0.0
		if _quiet > silence:
			_http.cancel_request()
			_on_answer(HTTPRequest.RESULT_TIMEOUT, 0, PackedStringArray(), PackedByteArray())


func _again() -> void:
	match _step:
		"check":
			_ask_version()
		"list":
			_ask_list()
		"piece":
			_ask_piece()


func _on_answer(result: int, code: int, _headers: PackedStringArray, body: PackedByteArray) -> void:
	var well := result == HTTPRequest.RESULT_SUCCESS and code in [200, 206]
	match _step:
		"check":
			_on_version(well, body)
		"list", "piece":
			var whole := body.size() == _asked.y - _asked.x
			if well and code == 206 and whole:
				_failed = 0
				_refused = 0
				if _step == "list":
					_on_list(body)
				else:
					_on_piece(body)
				return
			if code >= 400 or (well and not whole) or result == HTTPRequest.RESULT_BODY_SIZE_LIMIT_EXCEEDED:
				_refused += 1  # the server is there and says no: perhaps a newer version is just being put there
				if _refused > 5:
					_fail()
					return
			_failed += 1
			_piece = maxi(LEAST, _piece / 2)
			_wait = minf(patience * _failed, patience * 6.0)
			if _failed > 1:
				_set_state("waiting")
			if _refused > 1:
				_step = "check"


func _on_version(well: bool, body: PackedByteArray) -> void:
	var loading := state in ["downloading", "waiting"]
	var data: Variant = JSON.parse_string(body.get_string_from_utf8()) if well else null
	if not data is Dictionary:
		if loading:
			_failed += 1
			_wait = minf(patience * _failed, patience * 6.0)
		else:
			_set_state("error")
		return
	remote = data
	if int(remote.get("build", 0)) <= Updater.build:
		if not loading:
			_forget()  # half a pack from before is of no use any more
		_set_state("up_to_date")
	elif int(remote.get("base", 0)) > Updater.BASE_LEVEL:
		_set_state("need_full")
	elif not _pack().has("dir") or not _pack().has("files"):
		_set_state("error")
	elif loading or _begun():  # it was on its way already: on it goes
		_set_state("downloading")
		_begin()
	else:
		_set_state("available")


# --- what is needed ---

## Something of this very pack is here from before.
func _begun() -> bool:
	return Updater.read_json(_notes_path()).get("sha256", "") == _pack().get("sha256", "-") and FileAccess.file_exists(_part_path())


func _begin() -> void:
	DirAccess.make_dir_recursive_absolute(Updater.dir)
	_part = null
	_missing.clear()
	needed = 0
	come = 0
	if _begun():
		var notes := Updater.read_json(_notes_path())
		for one: Variant in notes.get("missing", []):
			if one is Array and one.size() == 2 and int(one[0]) >= 0 and int(one[1]) <= _size() and int(one[0]) < int(one[1]):
				_missing.append(Vector2i(int(one[0]), int(one[1])))
		needed = int(notes.get("needed", 0))
		_part = FileAccess.open(_part_path(), FileAccess.READ_WRITE)
		if _part and _part.get_length() == _size():
			come = needed - _still()
			_next()
			return
	_ask_list()


func _still() -> int:
	var sum := 0
	for one in _missing:
		sum += one.y - one.x
	return sum


func _ask_list() -> void:
	_step = "list"
	_asked = Vector2i(int(_pack().dir), _size())
	if int(_pack().files) < 40 or _asked.x < int(_pack().files) or _asked.x >= _asked.y or _asked.y - _asked.x > 16 * 1024 * 1024:
		_fail()
		return
	_ask_range()


func _ask_range() -> void:
	_ask("game.pck?b=%d" % int(remote.get("build", 0)), PackedStringArray(["Range: bytes=%d-%d" % [_asked.x, _asked.y - 1]]), _asked.y - _asked.x + 1024)


func _on_list(body: PackedByteArray) -> void:
	_step = "copy"
	_set_state("downloading")
	_thread = Thread.new()
	_thread.start(_copy.bind(body, int(_pack().files), _asked.x, _size(), _part_path(), local))


## Works beside the game: makes the new pack with everything the game has already. Returns the missing pieces, or null.
func _copy(list: PackedByteArray, first: int, dir_at: int, size: int, path: String, from: String) -> Variant:
	var files := read_list(list)
	if files.is_empty():
		return null
	var part := FileAccess.open(path, FileAccess.WRITE)
	if part == null or part.resize(size) != OK:
		return null
	part.seek(dir_at)
	part.store_buffer(list)
	files.sort_custom(func(a: Array, b: Array) -> bool: return a[1] < b[1])
	var out: Array[Vector2i] = [Vector2i(0, first)]
	for one: Array in files:
		if _stop:
			return null
		var at: int = one[1] + first
		var long: int = one[2]
		if long == 0:
			continue
		if at < first or at + long > dir_at:
			return null
		var mine := FileAccess.get_file_as_bytes(from + one[0]) if FileAccess.file_exists(from + one[0]) else PackedByteArray()
		if mine.size() == long and md5(mine) == one[3]:
			part.seek(at)
			if not part.store_buffer(mine):
				return null
		elif at - out[-1].y < GAP:
			out[-1].y = at + long
		else:
			out.append(Vector2i(at, at + long))
	part.flush()
	return out if part.get_error() == OK else null


static func _proof(path: String) -> Variant:
	return FileAccess.get_sha256(path)


static func md5(bytes: PackedByteArray) -> PackedByteArray:
	var hash_ := HashingContext.new()
	hash_.start(HashingContext.HASH_MD5)
	hash_.update(bytes)
	return hash_.finish()


## The list of files of a pack: [[path, from, size, md5]].
static func read_list(list: PackedByteArray) -> Array:
	var out: Array = []
	if list.size() < 4:
		return out
	var at := 4
	for i in list.decode_u32(0):
		if at + 4 > list.size():
			return []
		var long := list.decode_u32(at)
		if at + 4 + long + 36 > list.size():
			return []
		var path := list.slice(at + 4, at + 4 + long).get_string_from_utf8()
		at += 4 + long
		out.append([path.trim_prefix("res://"), list.decode_s64(at), list.decode_s64(at + 8), list.slice(at + 16, at + 32)])
		at += 36
	return out


func _worked(after: Variant) -> void:
	match _step:
		"copy":
			if not after is Array:
				_fail()
				return
			_missing.assign(after)
			needed = _still()
			come = 0
			_part = FileAccess.open(_part_path(), FileAccess.READ_WRITE)
			if _part == null:
				_fail()
				return
			_note()
			_next()
		"proof":
			if after != _pack().get("sha256", ""):
				_forget()
				_spoiled += 1
				if _spoiled > 1:
					_fail()
				else:  # perhaps a newer version came in the middle: from the beginning, once
					_step = "check"
					_again()
				return
			DirAccess.rename_absolute(_part_path(), Updater.dir + "/game.pck")
			var info := FileAccess.open(Updater.dir + "/info.json", FileAccess.WRITE)
			if info == null:
				_fail()
				return
			info.store_string(JSON.stringify({"build": int(remote.get("build", 0)), "base": int(remote.get("base", 0)), "commit": str(remote.get("commit", ""))}))
			info.close()
			DirAccess.remove_absolute(_notes_path())
			_set_state("ready")


# --- the pieces ---

func _next() -> void:
	if _missing.is_empty():
		_step = "proof"
		_part = null
		_thread = Thread.new()
		_thread.start(_proof.bind(_part_path()))
		return
	_ask_piece()


func _ask_piece() -> void:
	_step = "piece"
	_asked = Vector2i(_missing[0].x, mini(_missing[0].y, _missing[0].x + _piece))
	_ask_range()


func _on_piece(body: PackedByteArray) -> void:
	_part.seek(_asked.x)
	if not _part.store_buffer(body):
		_fail()
		return
	_part.flush()
	come += body.size()
	if _asked.y >= _missing[0].y:
		_missing.pop_front()
	else:
		_missing[0].x = _asked.y
	_note()
	if Time.get_ticks_msec() - _asked_at < 6000:  # quick: bigger pieces, less asking
		_piece = mini(MOST, _piece * 2)
	_set_state("downloading")
	_next()


## What is still missing, so that it can go on after the game is closed.
func _note() -> void:
	var file := FileAccess.open(_notes_path() + ".tmp", FileAccess.WRITE)
	if file == null:
		return
	file.store_string(JSON.stringify({"sha256": _pack().get("sha256", ""), "needed": needed, "missing": _missing.map(func(one: Vector2i) -> Array: return [one.x, one.y])}))
	file.close()
	DirAccess.rename_absolute(_notes_path() + ".tmp", _notes_path())


func _forget() -> void:
	_part = null
	for path: String in [_part_path(), _notes_path()]:
		if FileAccess.file_exists(path):
			DirAccess.remove_absolute(path)


func _fail() -> void:
	_part = null
	_step = ""
	_set_state("error")


func _set_state(now: String) -> void:
	if now != state:
		state = now
		state_changed.emit(now)
