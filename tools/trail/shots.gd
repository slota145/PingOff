extends SceneTree
## Pictures of the snowy trail: godot ... -s res://tools/trail/shots.gd -- <folder> <what> ...
## what: walk:<from>:<to> (six pictures of the walk), at:<step>, look:<x>, prize:<id>, closet:<page>, choose, card

var _folder := "build/trail"
var _save: Node
var _game: Node


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	_save = root.get_node("Save")
	_game = root.get_node("Game")
	_save.path = "user://shots.json"
	_save.open_everything()
	var args := OS.get_cmdline_user_args()
	_folder = args[0]
	DirAccess.make_dir_recursive_absolute(_folder)
	for what in args.slice(1):
		await _shoot(what)
	quit()


func _walked(steps: int, seen: int) -> void:
	_save.floe.steps = steps
	_save.floe.seen = seen


func _scene(file: String) -> Node:
	if current_scene and file.ends_with("floe.tscn") and current_scene.scene_file_path == file:
		current_scene.hud.close_window()
		await _wait(3)
		return current_scene
	if current_scene:
		current_scene.free()
	var scene: Node = (load(file) as PackedScene).instantiate()
	root.add_child(scene)
	current_scene = scene
	await _wait(12)
	return scene


func _wait(count: int) -> void:
	for i in count:
		root.disable_3d = i < count - 4  # only the last frames are drawn in 3D: much faster
		await process_frame


func _snap(name_: String) -> void:
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(_folder.path_join(name_.replace(":", "_") + ".png"))
	print("shot ", name_)


func _shoot(what: String) -> void:
	var part := what.split(":")
	match part[0]:
		"walk":
			_walked(int(part[2]), int(part[1]))
			await _scene("res://scenes/trail.tscn")
			for i in 6:
				await _wait(12 if i else 32)
				if current_scene.hud.get_node_or_null("Prize") and i % 2 == 0:
					current_scene.hud.close_prize()
				await _snap("%s_%d" % [what, i])
		"at":
			_walked(int(part[1]), int(part[1]))
			await _scene("res://scenes/trail.tscn")
			await _wait(30)
			await _snap(what)
		"look":
			_walked(5, 5)
			var trail := await _scene("res://scenes/trail.tscn")
			trail._free = true
			trail._look = float(part[1])
			await _wait(10)
			await _snap(what)
		"prize":
			_walked(5, 5)
			var trail := await _scene("res://scenes/trail.tscn")
			trail._show(part[1])
			await _wait(30)
			await _snap(what)
		"closet":
			_save.floe.won = _save.floe.won.slice(0, 9)
			(load("res://scripts/ui/floe_closet.gd") as GDScript).set("page", part[1])
			var floe := await _scene("res://scenes/floe.tscn")
			floe.hud.open_closet()
			await _wait(16)
			await _snap(what)
		"choose":
			_walked(9, 5)
			_save.floe.gun = part[1] if part.size() > 1 else ""
			var floe := await _scene("res://scenes/floe.tscn")
			floe._on_look("gun", _save.floe.gun)
			await _wait(30)
			await _snap(what)
		"smoke":
			var floe := await _scene("res://scenes/floe.tscn")
			floe._on_look("smoke", part[1])
			await _wait(int(part[2]) if part.size() > 2 else 26)
			await _snap(what)
		"match":  # match:<gun>:<smoke>:<dance>: throwing, a shout, the podium
			_save.floe.gun = part[1]
			_save.floe.smoke = part[2]
			_save.floe.dance = part[3]
			_save.floe.shout = "shout_laugh"
			_save.floe.mode = "team"
			if current_scene:
				current_scene.free()
			var floe := await _scene("res://scenes/floe.tscn")
			floe.map = "castle"
			floe.robot = true
			floe.start(3)
			for i in 5:
				await _wait(60)
				if i == 3:
					floe.shout()
				await _snap("%s_%d" % [what, i])
			floe.game.points[floe.me.team] = 99
			for i in 3:
				await _wait(45)
				await _snap("%s_end_%d" % [what, i])
		"card":
			var floe := await _scene("res://scenes/floe.tscn")
			floe.hud.show_card(1, {"coins": 48, "best": true, "steps": 4, "tasks": ["hit", "chest"]}, Array([], TYPE_INT, "", null), Vector2(600, 300))
			await _wait(60)
			await _snap(what)
