extends SceneTree
## Furniture of the ice house as the player sees it (the camera of the room), each piece turned to the left and to the right, with Kaniek for the size:
## xvfb-run godot --path . -s res://tools/furniture_sheet.gd -- <output.png> <metres of a cell> bed sofa ...


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var cell := float(args[1])
	var ids := args.slice(2)
	var columns := mini(4, ids.size())
	var rows := ceili(float(ids.size()) / columns)
	var view := SubViewport.new()
	view.size = Vector2i(400 * columns, 400 * rows)
	view.own_world_3d = true
	view.msaa_3d = Viewport.MSAA_4X
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.disable_3d = true
	root.add_child(view)
	var world := WorldEnvironment.new()
	world.environment = Environment.new()
	world.environment.background_mode = Environment.BG_COLOR
	world.environment.background_color = Color("#dbe8f3")
	world.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	world.environment.ambient_light_color = Color(0.80, 0.88, 1)
	world.environment.ambient_light_energy = 0.62
	view.add_child(world)
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(-0.95, -0.45, 0)
	sun.light_energy = 0.72
	sun.light_color = Color(1, 0.96, 0.9)
	view.add_child(sun)
	var camera := Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = cell * rows
	view.add_child(camera)
	var tilt := deg_to_rad(26.0)
	camera.rotation.x = -tilt
	camera.position = camera.basis.z * 60.0
	var furniture: GDScript = load("res://scripts/world/house/furniture.gd")
	for i in ids.size():
		var at := camera.basis.x * (i % columns - (columns - 1) / 2.0) * cell - camera.basis.y * (int(i / columns) - (rows - 1) / 2.0) * cell
		for side: int in [-1, 1]:
			var model: Node3D = furniture.load_model(ids[i])
			view.add_child(model)
			model.position = at + camera.basis.x * side * cell * 0.24 - camera.basis.y * (cell * (0.05 if side < 0 else 0.42))
			model.rotation.y = side * PI / 4
			model.scale = Vector3.ONE * 0.72
	for i in 3:
		await process_frame
	await RenderingServer.frame_post_draw
	view.get_texture().get_image().save_png(args[0])
	print("saved %s" % args[0])
	quit()
