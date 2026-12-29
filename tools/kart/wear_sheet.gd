extends SceneTree
## All karts in the same look, from the front and from behind: does it sit well on every one?
## tools/kart/wear_sheet.gd -- <folder> <kind=id,...> [back]


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	DirAccess.make_dir_recursive_absolute(args[0])
	var look := {}
	for one in args[1].split(","):
		look[one.get_slice("=", 0)] = one.get_slice("=", 1)
	var back := "back" in args
	var air := WorldEnvironment.new()
	air.environment = Environment.new()
	air.environment.background_mode = Environment.BG_COLOR
	air.environment.background_color = Color("#cfe0ee")
	air.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	air.environment.ambient_light_color = Color(0.80, 0.88, 1)
	air.environment.ambient_light_energy = 0.7
	root.add_child(air)
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(-0.85, 0.5, 0)
	sun.light_energy = 0.8
	root.add_child(sun)
	var camera := Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = 11.5
	root.add_child(camera)
	camera.position = Vector3(0, 14, 24)
	camera.look_at(Vector3(0, 0.2, 0))
	camera.make_current()
	var script: GDScript = load("res://scripts/world/kart/kart_car.gd")
	for i: int in script.IDS.size():
		var car: Node3D = script.make(script.IDS[i], look)
		root.add_child(car)
		car.position = Vector3((i % 5 - 2.0) * 4.1, 0, (i / 5 - 1.5) * 5.4)
		car.rotation.y = 2.45 if back else 0.75
		car.speed = 6.0
	for i in 26:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("%s/%s_%s.png" % [args[0], args[1].replace(",", "_").replace("=", "-"), "back" if back else "front"])
	quit()
