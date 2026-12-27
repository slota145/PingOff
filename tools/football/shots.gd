extends SceneTree
## Pictures of a football match played by the computer: tools/football/shots.gd -- <folder> [stadium] [seed] [frames between] [low].


func _initialize() -> void:
	_go.call_deferred()


var _out := ""


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	_out = args[0]
	var where := args[1] if args.size() > 1 else "snow"
	var seed_ := int(args[2]) if args.size() > 2 else 3
	var gap := int(args[3]) if args.size() > 3 else 150
	DirAccess.make_dir_recursive_absolute(_out)
	var save := root.get_node("Save")
	save.path = "user://screenshot_football.json"
	save.penguins.assign(["kaniek", "chick", "rainbow", "robot", "pirate", "king"])
	save.football.fields = ["candy", "pirate"]
	save.football.cup = 2
	save.football.seen = true
	seed(seed_)
	if args.size() > 4:
		root.get_node("Game").set_quality(args[4])
	change_scene_to_file("res://scenes/football.tscn")
	await process_frame
	await process_frame
	var game: Node = current_scene
	game.choose_field(where)
	await _shot("0_choose", 25)
	game.robot = true
	game.start(seed_)
	await _shot("1_start", 25)
	var i := 0
	var next := gap
	var last := ""
	while game.state == "run" and i < 9000:
		root.disable_3d = true
		await process_frame
		i += 1
		if game.game.phase != last:
			last = game.game.phase
			if last in ["windup", "goal", "over"]:
				var hold: int = {"windup": 26, "goal": 48, "over": 40}[last]
				await _shot("2_%04d_%s" % [i, last], hold)
				i += hold
		elif not game.game.flight.is_empty() and game.game.flight.way > 0.35 and game.game.flight.way < 0.55:
			await _shot("2_%04d_fly_%s" % [i, game.game.flight.kind], 1)
		elif i > next:
			next = i + gap
			await _shot("2_%04d_play" % i, 1)
	await _shot("9_card", 70)
	print("goals ", game.game.goals, " result ", game.result)
	quit()


func _shot(name: String, frames: int) -> void:
	for i in frames:
		root.disable_3d = i < frames - 1
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_jpg(_out + "/" + name + ".jpg", 0.88)
	print("%s: %d triangles, %d draws, script %.1f ms" % [name, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME),
		RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0])
	root.disable_3d = true
