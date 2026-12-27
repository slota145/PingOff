extends "res://tests/test_base.gd"
## Updates without the whole app (Updater): a mini HTTP server in the test plays the GitHub release
## (version.json and game.pck made with PCKPacker). Checks: no new version, a newer base level,
## a bad SHA-256, download, loading the pack (a file from the pack visible as res://), removing an old pack.
## Then the way the game really downloads (UpdateFetch): only what changed, in pieces, over a line that breaks, after the game was closed.
## Needs the argument: godot --headless --path . -s res://tests/test_updater.gd -- --with-updates

const DIR := "user://test_update"
const SRV := "user://test_update_srv"
const PROBE := "res://updater_probe.txt"
const FINAL_STATES := ["up_to_date", "available", "error", "need_full"]

var _server := TCPServer.new()
var _files: Dictionary = {}  # path -> bytes
var _peers: Array = []  # [peer, received text]
## A bad line: how many bytes of an answer come before it breaks (0 = a good line), and answers that never come.
var _breaks_after := 0
var _silent := 0
var _down := false
var _quiet_ones: Array[StreamPeerTCP] = []
var _sent := 0
var _asked := 0


func _process(_delta: float) -> bool:
	_serve()
	return false


## The simplest HTTP server: one request per connection, answer and close; never blocks a frame.
func _serve() -> void:
	while _server.is_listening() and _server.is_connection_available():
		_peers.append([_server.take_connection(), ""])
	for entry in _peers.duplicate():
		var peer: StreamPeerTCP = entry[0]
		peer.poll()
		if peer.get_available_bytes() > 0:
			entry[1] += peer.get_utf8_string(peer.get_available_bytes())
		if not entry[1].contains("\r\n\r\n"):
			continue
		var path: String = entry[1].get_slice(" ", 1).get_slice("?", 0)
		var body: PackedByteArray = _files.get(path, PackedByteArray())
		var status := "200 OK" if _files.has(path) else "404 Not Found"
		_asked += 1
		if _down:
			peer.disconnect_from_host()
			_peers.erase(entry)
			continue
		if _silent > 0:
			_silent -= 1
			_quiet_ones.append(peer)
			_peers.erase(entry)
			continue
		var range_: String = entry[1].get_slice("Range: bytes=", 1).get_slice("\r\n", 0) if entry[1].contains("Range: bytes=") else ""
		if range_ != "" and _files.has(path):
			status = "206 Partial Content"
			body = body.slice(int(range_.get_slice("-", 0)), int(range_.get_slice("-", 1)) + 1)
		var head := "HTTP/1.1 %s\r\nContent-Length: %d\r\nConnection: close\r\n\r\n" % [status, body.size()]
		peer.put_data(head.to_utf8_buffer())
		if _breaks_after > 0 and body.size() > _breaks_after:
			body = body.slice(0, _breaks_after)
		_sent += body.size()
		peer.put_data(body)
		peer.disconnect_from_host()
		_peers.erase(entry)


func _wait_state(states: Array) -> void:
	for i in 600:
		if updater.state in states:
			return
		await process_frame


func _publish(build: int, base: int, sha_ok := true, with_pack := true) -> void:
	DirAccess.make_dir_recursive_absolute(SRV)
	var src := SRV + "/probe.txt"
	var f := FileAccess.open(src, FileAccess.WRITE)
	f.store_string("build %d" % build)
	f.close()
	var pck_path := SRV + "/game.pck"
	var packer := PCKPacker.new()
	packer.pck_start(pck_path)
	packer.add_file(PROBE, src)
	packer.flush()
	var pck := FileAccess.get_file_as_bytes(pck_path)
	_files["/game.pck"] = pck
	var pack_info := {}
	if with_pack:
		pack_info = {"size": pck.size(), "sha256": FileAccess.get_sha256(pck_path) if sha_ok else "bad"}
	_files["/version.json"] = JSON.stringify({"build": build, "base": base, "commit": "c%d" % build,
		"pack": pack_info}).to_utf8_buffer()


func _check_now() -> void:
	updater.check()
	await _wait_state(FINAL_STATES)


func run() -> void:
	check(updater.enabled, "updates enabled by --with-updates")
	check(_server.listen(0, "127.0.0.1") == OK, "mini server listens")
	updater.base_url = "http://127.0.0.1:%d/" % _server.get_local_port()
	updater.dir = DIR
	remove_tree(DIR)
	updater.build = 5

	_publish(5, updater.BASE_LEVEL)
	await _check_now()
	check(updater.state == "up_to_date", "same build: no update (%s)" % updater.state)

	_publish(7, updater.BASE_LEVEL + 1)
	await _check_now()
	check(updater.state == "need_full", "newer base level: full download needed (%s)" % updater.state)

	_publish(7, updater.BASE_LEVEL, true, false)
	await _check_now()
	check(updater.state == "error", "no pack published: error (%s)" % updater.state)

	_publish(7, updater.BASE_LEVEL, false)
	await _check_now()
	updater.download()
	await _wait_state(["ready", "error"])
	check(updater.state == "error" and not FileAccess.file_exists(DIR + "/game.pck"), "bad SHA-256: pack refused")
	check(not FileAccess.file_exists(DIR + "/game.pck.part"), "refused download removed")

	_publish(8, updater.BASE_LEVEL)
	await _check_now()
	check(updater.state == "available", "new build available (%s)" % updater.state)
	updater.download()
	await _wait_state(["ready", "error"])
	check(updater.state == "ready" and FileAccess.file_exists(DIR + "/game.pck"), "pack downloaded and verified (%s)" % updater.state)
	check(is_equal_approx(updater.progress(), 1.0), "progress at 100%")
	var info: Dictionary = updater.read_json(DIR + "/info.json")
	check(int(info.get("build", 0)) == 8 and info.get("commit") == "c8", "pack build and commit saved")

	# loading at start: the install has build 5, the pack 8
	updater.base_build = 5
	check(not FileAccess.file_exists(PROBE), "before loading, the pack file is not there")
	updater._load_pack()
	check(updater.pack_loaded and updater.build == 8, "pack loaded, build 8 runs")
	check(FileAccess.get_file_as_string(PROBE) == "build 8", "file from the pack visible in the game")

	# a newer install than the pack: the pack is removed
	updater.pack_loaded = false
	updater.base_build = 9
	updater._load_pack()
	check(not updater.pack_loaded and not FileAccess.file_exists(DIR + "/game.pck"), "old pack removed after a newer install")

	await _on_a_bad_line()
	_server.stop()
	remove_tree(DIR)
	remove_tree(SRV)


func _bytes(size: int, seed_: int) -> PackedByteArray:
	var random := RandomNumberGenerator.new()
	random.seed = seed_
	var out := PackedByteArray()
	out.resize(size)
	for i in range(0, size - 3, 4):
		out.encode_u32(i, random.randi())
	return out


func _write(path: String, bytes: PackedByteArray) -> void:
	DirAccess.make_dir_recursive_absolute(path.get_base_dir())
	var file := FileAccess.open(path, FileAccess.WRITE)
	file.store_buffer(bytes)
	file.close()


## A pack of files {name: bytes}, published as this build.
func _publish_files(build: int, files: Dictionary) -> void:
	var path := SRV + "/big.pck"
	var packer := PCKPacker.new()
	packer.pck_start(path)
	for name: String in files:
		_write(SRV + "/src/" + name, files[name])
		packer.add_file("res://" + name, SRV + "/src/" + name)
	packer.flush()
	var pck := FileAccess.get_file_as_bytes(path)
	_files["/game.pck"] = pck
	_files["/version.json"] = JSON.stringify({"build": build, "base": updater.BASE_LEVEL, "commit": "c%d" % build,
		"pack": {"size": pck.size(), "sha256": FileAccess.get_sha256(path), "dir": pck.decode_s64(32), "files": pck.decode_s64(24)}}).to_utf8_buffer()


func _fetcher() -> Node:
	var one: Node = load("res://scripts/core/update_fetch.gd").new()
	one.local = "user://test_update_local/"
	one.patience = 0.02
	one.silence = 0.4
	root.add_child(one)
	return one


func _until(one: Node, states: Array, frames := 3000) -> void:
	for i in frames:
		if one.state in states:
			return
		await process_frame


func _on_a_bad_line() -> void:
	const LOCAL := "user://test_update_local"
	remove_tree(LOCAL)
	remove_tree(DIR)
	updater.build = 10
	var old := {"same/a.bin": _bytes(900000, 1), "same/b.bin": _bytes(700000, 2), "changed.bin": _bytes(300000, 3)}
	for name: String in old:
		_write(LOCAL + "/" + name, old[name])
	var new_ := {"same/a.bin": old["same/a.bin"], "changed.bin": _bytes(310000, 4), "same/b.bin": old["same/b.bin"], "new/c.bin": _bytes(500000, 5), "empty.txt": PackedByteArray()}
	_publish_files(11, new_)
	var fetch := _fetcher()
	fetch.check()
	await _until(fetch, ["available", "error"])
	check(fetch.state == "available", "the new build is seen (%s)" % fetch.state)
	_sent = 0
	fetch.download()
	await _until(fetch, ["ready", "error"])
	check(fetch.state == "ready" and FileAccess.get_file_as_bytes(DIR + "/game.pck") == _files["/game.pck"], "the pack is put together, byte by byte the same (%s)" % fetch.state)
	check(_sent < 850000, "only what has changed was fetched (%d of %d)" % [_sent, _files["/game.pck"].size()])
	check(int(updater.read_json(DIR + "/info.json").get("build", 0)) == 11 and not FileAccess.file_exists(DIR + "/new.json") and not FileAccess.file_exists(DIR + "/game.pck.new"), "and it waits for the next start, nothing else is left")
	fetch.queue_free()

	# a line that breaks all the time, answers that never come
	remove_tree(DIR)
	fetch = _fetcher()
	fetch._piece = 100000
	fetch.check()
	await _until(fetch, ["available"])
	fetch.download()
	var before := 0
	var back := false
	for i in 4000:
		_breaks_after = 60000 if i % 60 < 30 else 0
		if i % 97 == 0:
			_silent = 1
		back = back or fetch.come < before
		before = fetch.come
		if fetch.state in ["ready", "error"]:
			break
		await process_frame
	_breaks_after = 0
	_silent = 0
	check(fetch.state == "ready" and not back, "a line that breaks all the time: nothing is fetched twice, and it gets there (%s)" % fetch.state)
	fetch.queue_free()

	# no internet in the middle, the game is closed, and tomorrow it goes on
	remove_tree(DIR)
	fetch = _fetcher()
	fetch._piece = 131072
	fetch.check()
	await _until(fetch, ["available"])
	fetch.download()
	for i in 3000:
		if fetch.come > 300000:
			break
		await process_frame
	_down = true
	await _until(fetch, ["waiting"])
	check(fetch.state == "waiting", "no internet: it waits")
	for i in 60:
		await process_frame
	check(fetch.state == "waiting", "and waits, and does not give up")
	var had: int = fetch.come
	fetch.queue_free()
	await process_frame
	_down = false
	fetch = _fetcher()
	fetch.check()
	_sent = 0
	await _until(fetch, ["ready", "error", "available"])
	check(fetch.state == "ready" and had > 250000 and _sent < 850000 - had, "the game was closed: it goes on from there by itself (%s, %d + %d)" % [fetch.state, had, _sent])
	check(FileAccess.get_sha256(DIR + "/game.pck") == fetch._pack().sha256, "and the pack is whole")
	fetch.queue_free()

	# a newer build comes in the middle
	remove_tree(DIR)
	fetch = _fetcher()
	fetch._piece = 131072
	fetch.check()
	await _until(fetch, ["available"])
	fetch.download()
	for i in 3000:
		if fetch.come > 200000:
			break
		await process_frame
	new_["changed.bin"] = _bytes(310000, 9)
	new_["new/d.bin"] = _bytes(200000, 10)
	_publish_files(12, new_)
	await _until(fetch, ["ready", "error"])
	check(fetch.state == "ready" and int(updater.read_json(DIR + "/info.json").get("build", 0)) == 12 and FileAccess.get_file_as_bytes(DIR + "/game.pck") == _files["/game.pck"], "a newer version in the middle: it brings the newer one (%s)" % fetch.state)
	fetch.queue_free()

	# the server has no pack at all
	remove_tree(DIR)
	_files.erase("/game.pck")
	fetch = _fetcher()
	fetch.check()
	await _until(fetch, ["available"])
	fetch.download()
	await _until(fetch, ["error"])
	check(fetch.state == "error" and not FileAccess.file_exists(DIR + "/game.pck"), "a server without the pack: an error, not an endless wait")
	fetch.queue_free()
	await process_frame
	remove_tree(LOCAL)
