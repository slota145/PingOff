extends SceneTree
## Draws penguins from the front, three-quarter, side and back, and with the laughing eyes, to compare with docs/references.
## xvfb-run godot --path . -s res://tools/turnaround.gd -- <output.png> <species> [species ...]
## (import the models first: godot --headless --path . --import)


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var names := args.slice(1)
	var view := SubViewport.new()
	view.size = Vector2i(2000, 480 * names.size())
	view.own_world_3d = true
	view.msaa_3d = Viewport.MSAA_4X
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(view)
	var world := WorldEnvironment.new()
	world.environment = Environment.new()
	world.environment.background_mode = Environment.BG_COLOR
	world.environment.background_color = Color("#d9dce3")
	world.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	world.environment.ambient_light_color = Color(0.80, 0.88, 1)
	world.environment.ambient_light_energy = 0.65
	view.add_child(world)
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(-0.7, -0.5, 0)
	sun.light_energy = 0.75
	view.add_child(sun)
	var camera := Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = 2.4 * names.size()
	view.add_child(camera)
	camera.position = Vector3(0, camera.size / 2.0 - 0.15, 20)
	for row in names.size():
		for i in 5:
			var model: Node3D = (load("res://assets/models/penguin_%s.glb" % names[row]) as PackedScene).instantiate()
			view.add_child(model)
			for side: String in ["L", "R"]:
				(model.find_child("Eye" + side) as Node3D).visible = i < 4
				(model.find_child("Happy" + side) as Node3D).visible = i == 4
			model.position = Vector3((i - 2) * 1.95, (names.size() - 1 - row) * 2.4, 0)
			model.rotation.y = [0.0, -0.7, -PI / 2, PI, 0.0][i]
	for i in 3:
		await process_frame
	await RenderingServer.frame_post_draw
	view.get_texture().get_image().save_png(args[0])
	print("saved %s" % args[0])
	quit()
