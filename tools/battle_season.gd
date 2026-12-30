extends SceneTree
## Pictures of the season road of the snowball battle, in a new save.
## godot --path . --resolution 1600x720 -s res://tools/battle_season.gd -- <folder> <what> ...
## what: map:<season>:<steps>:<taken> look:<id> frame:<id> egg chest closet:<look|frame> lobby fly:<species>:<look>
## The endless levels: rank:<species>:<points> badge:<species>:<points> won:<species>:<points>:<frames> sparks:<species>:<spark>

var _out := ""
var _save: Node


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	_out = args[0]
	DirAccess.make_dir_recursive_absolute(_out)
	for i in 3:
		await process_frame
	_save = root.get_node("Save")
	_save.path = "user://battle_season_shots.json"
	for species: String in load("res://scripts/core/catalog.gd").RARITY:
		if not species in _save.penguins:
			_save.penguins.append(species)
	_save.coins = 340
	_save.battle.seen = true
	_save.battle.looks.assign(["melon", "fun_hat", "fun_flake", "fun_coconut"])
	_save.battle.frames.assign(["ice", "rope", "coral"])
	_save.battle.frame = "ice"
	_save.battle.look = "fun_hat"
	for i in range(1, args.size()):
		var words := args[i].split(":")
		await call("_" + words[0], words)
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s/%02d_%s.png" % [_out, i, args[i].replace(":", "_")])
	print("saved %d" % (args.size() - 1))
	quit()


func _frames(count: int) -> void:
	for i in count:
		await process_frame


func _open_battle() -> void:
	change_scene_to_file(root.get_node("Game").BATTLE)
	await _frames(4)


func _map(words: PackedStringArray) -> void:
	_save.battle.season = int(words[1])
	_save.battle.steps = int(words[2])
	_save.battle.taken = range(int(words[3]))
	await _open_battle()
	var before: Array[int] = [int(words[1]), maxi(0, int(words[2]) - 2)]
	load("res://scripts/ui/battle_season.gd").stood = before
	current_scene.hud._open("road")
	await _frames(100 if words.size() < 5 else int(words[4]))


func _prize(gives: Dictionary) -> void:
	var map: Control = current_scene.hud._window
	map._show([gives])
	await _frames(45)


func _look(words: PackedStringArray) -> void:
	await _prize({"look": words[1]})


func _frame(words: PackedStringArray) -> void:
	await _prize({"frame": words[1]})


func _egg(_words: PackedStringArray) -> void:
	await _prize({"egg": 1})


func _chest(words: PackedStringArray) -> void:
	_save.battle.steps = 90
	current_scene.hud._window.open_chest()
	await _frames(int(words[1]) if words.size() > 1 else 190)


func _closet(words: PackedStringArray) -> void:
	load("res://scripts/ui/battle_closet.gd").page = words[1]
	current_scene.hud._window._window = null
	current_scene.hud._window.open_closet()
	await _frames(15)


func _lobby(_words: PackedStringArray) -> void:
	await _open_battle()
	await _frames(75)


func _album(_words: PackedStringArray) -> void:
	await _open_battle()
	current_scene.hud._open("all")
	await _frames(15)


## A round: the penguin throws, the picture is taken on the way.
func _fly(words: PackedStringArray) -> void:
	_save.battle.looks.append(words[2])
	_save.battle.look = words[2]
	await _open_battle()
	var scene := current_scene
	scene.choose(words[1])
	scene.start(5, 1)
	await _frames(20)
	var me: RefCounted = scene.battle.fighters[0]
	for i in 200:
		if me.playing() and me.can_throw():
			break
		await process_frame
	for i in 40:
		await process_frame
	scene.battle.throw(me, Vector2(0.2, -1), 6.0)
	for i in 30:  # a drum or a bow needs a moment
		await process_frame
		if scene.battle.shots.any(func(shot: RefCounted) -> bool: return shot.alive and shot.owner == me and shot.age > 0.16):
			break


func _points(species: String, points: int) -> void:
	var wins := floori(points / 3.0)
	_save.battle.penguins[species] = [points - wins, wins, 3]


func _badge(words: PackedStringArray) -> void:
	_points(words[1], int(words[2]))
	await _open_battle()
	current_scene.choose(words[1])
	await _frames(60)


func _rank(words: PackedStringArray) -> void:
	await _badge(words)
	for kind: String in ["spark", "dance"]:
		if not _save.battle_things(words[1], kind).is_empty():
			_save.battle_put_on(words[1], kind, _save.battle_things(words[1], kind)[0])
	current_scene.hud._open("rank")
	await _frames(12)


## The end of a won round, so many points before it.
func _won(words: PackedStringArray) -> void:
	await _badge(words)
	if not _save.battle_things(words[1], "dance").is_empty():
		_save.battle_put_on(words[1], "dance", _save.battle_things(words[1], "dance")[0])
	if not _save.battle_things(words[1], "spark").is_empty():
		_save.battle_put_on(words[1], "spark", _save.battle_things(words[1], "spark")[-1])
	current_scene.start(5, 1)
	await _frames(20)
	current_scene.battle.winner = 0
	current_scene._on_finished(0)
	await _frames(int(words[3]))


func _sparks(words: PackedStringArray) -> void:
	_points(words[1], 400)
	_save.battle_put_on(words[1], "spark", words[2])
	await _fly(PackedStringArray(["", words[1], "fun_hat"]))
	await _frames(int(words[3]) if words.size() > 3 else 6)
