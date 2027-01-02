extends SceneTree
## A robot of the heroes close up (one shape alone: a square picture with nothing behind, assets/ui/robot_full_<id>.png): tools/hero/robot_sheet.gd -- <file.png> <robot> <shape 0-1>[:<angle>[:<height>]] ...   (under Vulkan)


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(-0.85, 0.6, 0)
	sun.light_energy = 1.3
	root.add_child(sun)
	var air := Environment.new()
	air.background_mode = Environment.BG_COLOR
	air.background_color = Color("#dfe4ea") if args.size() > 3 else Color(0, 0, 0, 0)
	root.transparent_bg = args.size() == 3
	air.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	air.ambient_light_color = Color("#dbe8ff")
	air.ambient_light_energy = 0.62
	var world := WorldEnvironment.new()
	world.environment = air
	root.add_child(world)
	var count := args.size() - 2
	var across := ceili(sqrt(count))
	for k in count:
		var words := args[k + 2].split(":")
		var robot: Node3D = (load("res://scripts/world/hero/robots/robot.gd") as GDScript).call("make", args[1])
		root.add_child(robot)
		robot.call("pose", float(words[0]))
		var tilt := Basis(Vector3.RIGHT, float(words[2]) if words.size() > 2 else 0.42)
		robot.transform = Transform3D(tilt * Basis(Vector3.UP, float(words[1]) if words.size() > 1 else -0.7), Vector3((k % across) * 9.0, -(k / across) * 6.6, 0))
		if args[1] == "mech":
			robot.transform = robot.transform * Transform3D(Basis.from_scale(Vector3.ONE * (0.26 if count > 1 else 0.33)), Vector3(0, -3.2 if count > 1 else -4.1, 0))
			robot.call("pose", 0.0, float(words[0]) > 0.5)
			if words.size() > 3:
				robot.set("proud", 1.0)
				robot.call("pose", 0.0, float(words[0]) > 0.5)
	var camera := Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	var rows := ceili(float(count) / across)
	camera.size = maxf(rows * 6.6, across * 9.0 * root.size.y / root.size.x) if count > 1 else 9.0
	camera.far = 200.0
	root.add_child(camera)
	camera.position = Vector3((across - 1) * 4.5, -(rows - 1) * 3.3, 60)
	for k in 6:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(args[0])
	quit()
