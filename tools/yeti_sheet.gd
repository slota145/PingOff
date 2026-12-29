extends SceneTree
## The big yeti in all his poses, to compare him with docs/references/battle_yeti_sheet.jpg, or his things.
## godot --path . -s res://tools/yeti_sheet.gd -- <output.png> [things]


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var things := args.size() > 1
	root.size = Vector2i(1800, 1000)
	var scene := Node3D.new()
	root.add_child(scene)
	var world := WorldEnvironment.new()
	world.environment = Environment.new()
	world.environment.background_mode = Environment.BG_COLOR
	world.environment.background_color = Color("#c9d9ea")
	world.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	world.environment.ambient_light_color = Color(0.66, 0.79, 1.0)
	world.environment.ambient_light_energy = 0.6
	scene.add_child(world)
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(-0.8, 0.5, 0)
	sun.light_energy = 0.85
	scene.add_child(sun)
	var camera := Camera3D.new()
	camera.fov = 24.0
	scene.add_child(camera)
	if things:
		var i := 0
		for id: String in ["yeti_kid", "yeti_ball", "yeti_wave", "yeti_icicle", "yeti_slipper", "yeti_cup", "yeti_chest", "yeti_pillow"]:
			var model: Node3D = load("res://scripts/world/battle/battle_model.gd").make(id)
			model.position = Vector3(i % 4 * 2.6 - 3.9, 1.6 - i / 4 * 2.6, 0)
			model.scale = Vector3.ONE * float({"yeti_kid": 1.7, "yeti_cup": 2.0, "yeti_slipper": 1.4, "yeti_ball": 0.95, "yeti_wave": 1.4}.get(id, 1.0))
			model.rotation.y = 0.4
			scene.add_child(model)
			i += 1
		camera.position = Vector3(0, 3.0, 14)
		camera.look_at(Vector3(0, 0.9, 0))
	else:
		var show := [["stand", "grump"], ["lift", "shout"], ["throw", "shout"], ["raise", "angry"], ["roar", "roar"], ["reach", "angry"], ["sit", "dizzy"], ["sleep", "asleep"], ["wave", "happy"], ["stand", "yawn"]]
		for i in show.size():
			var yeti: Node3D = load("res://scripts/world/battle/battle_yeti.gd").new()
			yeti.position = Vector3(i % 5 * 4.0 - 8.0, 2.6 - i / 5 * 5.0, 0)
			yeti.rotation.y = 0.5 if i in [5, 6] else 0.0
			scene.add_child(yeti)
			yeti.pose(show[i][0])
			yeti.look(show[i][1])
			if show[i][0] == "roar":
				yeti.steam = 9.0
		camera.position = Vector3(0, 6.5, 26)
		camera.look_at(Vector3(0, 1.9, 0))
	for i in 70:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(args[0])
	quit()
