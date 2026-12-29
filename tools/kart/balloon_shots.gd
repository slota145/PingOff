extends SceneTree
## Pictures of the balloon battle, the computer drives: tools/kart/balloon_shots.gd -- <folder> <arena> <solo|team> choose [seconds]... pop aim end card, or only: <folder> races -


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	var folder := args[0]
	DirAccess.make_dir_recursive_absolute(folder)
	var save := root.get_node("Save")
	save.path = "user://balloon_shots.json"
	save.penguins.assign(["kaniek", "chick"])
	save.coins = 95
	save.kart = save._known_kart(null)
	save.kart.balloons.arenas = ["room", "dino", "space", "candy", "castle"]
	save.kart.balloons.teams = args[2] == "team"
	save.kart.balloons.level = 0.4
	if args[1] == "races":
		change_scene_to_file("res://scenes/kart.tscn")
		await _wait(10)
		await _save(folder, "races")
		quit()
		return
	var script: GDScript = load("res://scripts/world/kart_balloons.gd")
	script.where = args[1]
	change_scene_to_file("res://scenes/kart_balloons.tscn")
	await _wait(10)
	var scene: Node = current_scene
	var name_ := args[1] + "_" + args[2] + "_"
	var popped := [false]
	scene.game.popped.connect(func(_who: Object, by: Object, _how: String) -> void: popped[0] = popped[0] or by == scene.me)
	for what in args.slice(3):
		if what == "choose":
			await _save(folder, name_ + what)
			scene.hud.open_tracks()
			await _wait(10)
			await _save(folder, name_ + "list")
			scene.go_back()
			await _wait(4)
			continue
		if scene.state == "choose":
			scene.robot = true
			scene.me.skill = 0.7
			scene.start()
		root.disable_3d = true
		if what == "end" or what == "card":
			if scene.state == "run":
				scene.game.left = minf(scene.game.left, 0.3)
			while scene.state != ("finish" if what == "end" else "card"):
				await process_frame
			root.disable_3d = false
			await _wait(16 if what == "end" else 60)
		else:
			popped[0] = false
			for i in 3000:
				await process_frame
				if scene.state != "ready" and (what == "pop" and popped[0] or what == "aim" and scene.game.target(scene.me) and scene.me.power == "snowball" or what.is_valid_float() and scene.game.time >= float(what)):
					break
			root.disable_3d = false
			await _wait(3)
		await _save(folder, name_ + what)
	quit()


func _wait(frames: int) -> void:
	for i in frames:
		await process_frame


func _save(folder: String, name_: String) -> void:
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("%s/%s.png" % [folder, name_])
