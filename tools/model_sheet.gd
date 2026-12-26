extends SceneTree
## Any models from the front, three-quarter, side and back, to compare with docs/references.
## xvfb-run godot --path . -s res://tools/model_sheet.gd -- <output.png> <height in metres> <model.glb> [model.glb ...]


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var high := float(args[1])
	var files := args.slice(2)
	var view := SubViewport.new()
	view.size = Vector2i(1600, 400 * files.size())
	view.own_world_3d = true
	view.msaa_3d = Viewport.MSAA_4X
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.disable_3d = true
	root.add_child(view)
	var world := WorldEnvironment.new()
	world.environment = Environment.new()
	world.environment.background_mode = Environment.BG_COLOR
	world.environment.background_color = Color("#c9d3e0")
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
	camera.size = high * files.size()
	view.add_child(camera)
	camera.position = Vector3(0, camera.size / 2.0 - high * 0.08, 30)
	for row in files.size():
		for i in 4:
			var model: Node3D = (load(files[row] if files[row].begins_with("res://") else "res://" + files[row]) as PackedScene).instantiate()
			view.add_child(model)
			model.position = Vector3((i - 1.5) * high, (files.size() - 1 - row) * high, 0)
			model.rotation = Vector3(0.0 if i != 1 else 0.25, [0.0, -0.7, -PI / 2, PI][i], 0)
	for i in 3:
		await process_frame
	await RenderingServer.frame_post_draw
	view.get_texture().get_image().save_png(args[0])
	print("saved %s" % args[0])
	quit()
