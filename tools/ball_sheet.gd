extends SceneTree
## The giant balls of the belly slide on one picture: godot --path . -s res://tools/ball_sheet.gd -- <output.png>


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	root.size = Vector2i(1500, 700)
	var stage := Node3D.new()
	root.add_child(stage)
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(-0.8, -0.5, 0)
	stage.add_child(sun)
	var world := WorldEnvironment.new()
	world.environment = Environment.new()
	world.environment.background_mode = Environment.BG_COLOR
	world.environment.background_color = Color("#8fb8d8")
	world.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	world.environment.ambient_light_color = Color("#b8d0f0")
	world.environment.ambient_light_energy = 0.7
	stage.add_child(world)
	var i := 0
	for id: String in ["Ball", "BallDino", "BallSpace", "BallPirate", "BallReef", "BallAurora", "BallToys", "BallCandy", "BallGhosts", "Ledge", "Bump"]:
		var one := MeshInstance3D.new()
		one.mesh = load("res://scripts/world/slide/slide_theme.gd").moment_model(id)
		one.position = Vector3((i % 6 - 2.5) * 2.35, 1.3 - 2.6 * (i / 6), 0)
		one.rotation.y = 0.35 * (1 if i % 6 < 3 else -1) if i < 9 else 0.0
		if id == "Ledge":
			one.scale = Vector3.ONE * 0.3
		stage.add_child(one)
		i += 1
	var camera := Camera3D.new()
	camera.fov = 32.0
	camera.position = Vector3(0, 1.5, 12)
	stage.add_child(camera)
	camera.look_at(Vector3(0, 0, 0))
	for k in 4:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(OS.get_cmdline_user_args()[0])
	quit()
