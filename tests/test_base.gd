extends SceneTree
## Base of the headless tests: `extends "res://tests/test_base.gd"`, override run(), use check().
## Each test prints "OK   ..." / "FAIL ..." lines and quits with code 1 when anything failed.
## Run all: tests/run_tests.sh (Linux, CI).

var failed := 0
var passed := 0
## Autoloads (tests cannot name them directly: test scripts compile before autoloads exist).
var game: Node
var updater: Node
var save: Node


func _initialize() -> void:
	# tests never touch the player's real settings
	game = root.get_node("Game")
	updater = root.get_node("Updater")
	save = root.get_node("Save")
	# always the same day (another one: DAY=2026-03-14 tests/run_tests.sh); the full bay is a matter of luck, which must not change with the calendar
	save.pretended = OS.get_environment("DAY") if OS.has_environment("DAY") else "2026-12-28"
	# tests run at the same time: each has its own files
	var own := (get_script() as Script).resource_path.get_file().get_basename()
	game.settings_path = "user://%s.cfg" % own
	save.path = "user://%s.json" % own
	for file: String in [game.settings_path, save.path, save.path + ".copy"]:
		DirAccess.remove_absolute(file)  # nothing left from the previous run
	_start.call_deferred()


func _start() -> void:
	await run()
	print("RESULT: %s" % ("all OK (%d)" % passed if failed == 0 else "%d failed" % failed))
	quit(1 if failed else 0)


## Overridden by tests.
func run() -> void:
	pass


func check(ok: bool, what: String) -> void:
	if ok:
		passed += 1
	else:
		failed += 1
	print(("OK   " if ok else "FAIL ") + what)


## Chooses a penguin from the list (PenguinPicker) of a game: the penguin itself opens it, a tap on the card closes it.
func pick_penguin(hud: Node, opener: Node, species: String) -> void:
	(opener.get_node("Body") as Button).pressed.emit()
	await wait_frames(4)
	var list: Control = hud._window
	var card: Button = list.find_child(species, true, false)
	check(card != null and list.find_child("Scroll", true, false).get_global_rect().size.y < list.size.y, "the list shows %s" % species)
	card.pressed.emit()
	await wait_frames(4)
	check(not is_instance_valid(hud._window), "and closes")


func wait_frames(count: int) -> void:
	for i in count:
		await process_frame


## Removes a folder with everything inside (test data only).
static func remove_tree(path: String) -> void:
	if not DirAccess.dir_exists_absolute(path):
		return
	for dir in DirAccess.get_directories_at(path):
		remove_tree(path.path_join(dir))
	for file in DirAccess.get_files_at(path):
		DirAccess.remove_absolute(path.path_join(file))
	DirAccess.remove_absolute(path)
