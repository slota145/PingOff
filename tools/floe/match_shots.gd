extends SceneTree
## Pictures of a short match, played by the computer: tools/floe/match_shots.gd -- <folder> <team|solo> <castle|port|candy> [every n frames] [how many]
## "tour" in place of a number of frames: the empty arena from above and from several places, for comparing it with the picture of the author.
## Needs --fixed-fps 30 (only the last frames before a picture are drawn in 3D).

var out_ := ""


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	out_ = args[0]
	DirAccess.make_dir_recursive_absolute(out_)
	var save := root.get_node("Save")
	save.path = "user://screenshot_match.json"
	for one: String in ["kaniek", "chick", "ninja", "viking"]:
		if not one in save.penguins:
			save.penguins.append(one)
	save.floe.mode = args[1]
	save.floe.hard = 1
	seed(5)
	change_scene_to_file("res://scenes/floe.tscn")
	await process_frame
	await process_frame
	var floe: Node = current_scene
	var tour := args.size() > 3 and args[3] == "tour"
	if not tour:
		await _shot("0_choose", 12)
		floe._on_go()
		await _shot("1_maps", 6)
		floe.hud.close_window()
	floe.map = args[2]
	floe.start(3)
	if tour:
		await _tour(floe)
	else:
		await _shot("2_start", 24)
		root.disable_3d = true
		floe.robot = true
		var every := int(args[3]) if args.size() > 3 else 150
		for k in int(args[4]) if args.size() > 4 else 6:
			for i in every:
				if floe.state != "card":
					await process_frame
			await _shot("3_play_%02d" % k, 2)
		floe.game.points[floe.me.team] = floe.game.goal() - 1  # soon over
		while not floe.game.over:
			await process_frame
		await _shot("4_end", 20)
		for i in 90:
			await process_frame
		await _shot("5_card", 20)
	quit()


func _tour(floe: Node) -> void:
	floe.set_process(false)
	floe.hud.hide()
	var camera: Camera3D = floe.camera
	camera.fov = 38
	var from: Array[Vector3] = [Vector3(0, 62, 68), Vector3(-34, 7, 3), Vector3(-14, 5.5, 12), Vector3(6, 6.4, -13), Vector3(12, 4.0, 8), Vector3(0, 9, 24)]
	var to: Array[Vector3] = [Vector3(0, 0, 1), Vector3(-10, 2, 0), Vector3(4, 2.0, -4), Vector3(-10, 2, 4), Vector3(-8, 2.5, -10), Vector3(0, 2, 0)]
	for i in from.size():
		if i == 1:
			camera.fov = 62
		camera.global_position = from[i]
		camera.look_at(to[i])
		await _shot("tour_%d" % i, 4)


func _shot(name: String, frames: int) -> void:
	root.disable_3d = true
	for i in frames:
		await process_frame
	root.disable_3d = false
	for i in 2:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out_ + "/" + name + ".png")
	print(Time.get_ticks_msec() / 1000, " s ", "%s: %d triangles, %d draws, script %.1f ms" % [name, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME),
		RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0])
	root.disable_3d = true
