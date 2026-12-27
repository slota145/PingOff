extends SceneTree
## Pictures of the last one on the floe, played by the computer: tools/floe/shots.gd -- <folder> [seed]. Prints what each picture costs.

var out_ := ""


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	out_ = args[0]
	var seed_ := int(args[1]) if args.size() > 1 else 3
	DirAccess.make_dir_recursive_absolute(out_)
	var save := root.get_node("Save")
	save.path = "user://screenshot_floe.json"
	save.reset() if save.has_method("reset") else null
	for one: String in ["kaniek", "chick", "ninja", "viking"]:
		if not one in save.penguins and true:
			save.penguins.append(one)
	seed(seed_)
	change_scene_to_file("res://scenes/floe.tscn")
	await process_frame
	await process_frame
	var floe: Node = current_scene
	if args.size() > 3:  # "low": as on a phone
		root.get_node("Game").set_quality(args[3])
		floe._sun.shadow_enabled = root.get_node("Game").shadows()
	await _shot("0_choose", 20)
	floe.start(seed_)
	await _shot("1_whale", 60)
	floe._jumped = true
	await _shot("2_fall", 40)
	await _shot("3_glide", 70)
	var begun := Time.get_ticks_msec()
	root.disable_3d = true
	var i := 0
	var next := 0
	while not floe.game.over and floe.state != "card" and i < 6000:
		floe.robot = true
		await process_frame
		i += 1
		if i == next + 2:
			await _shot("4_play_%04d" % i, 2)
			next = i + int(args[2] if args.size() > 2 else 200)
	print(i, " frames in ", Time.get_ticks_msec() - begun, " ms")
	await _shot("8_end", 20)
	await _shot("9_card", 110)
	quit()


func _shot(name: String, frames: int) -> void:
	root.disable_3d = true  # only the last frames are drawn: the rest goes quickly
	for i in frames:
		root.disable_3d = i < frames - 1
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_jpg(out_ + "/" + name + ".jpg", 0.88)
	root.disable_3d = true
	print("%s: %d triangles, %d draws, script %.1f ms" % [name, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME),
		RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0])
