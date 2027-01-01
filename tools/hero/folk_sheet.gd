extends SceneTree
## Tiny penguins of the crowd close up, to choose who walks in the city: tools/hero/folk_sheet.gd -- <file.png> <species ...>


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(-0.8, 0.5, 0)
	root.add_child(sun)
	var air := Environment.new()
	air.background_mode = Environment.BG_COLOR
	air.background_color = Color("#8fb0d0")
	air.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	air.ambient_light_color = Color.WHITE
	air.ambient_light_energy = 0.5
	var world := WorldEnvironment.new()
	world.environment = air
	root.add_child(world)
	for k in args.size() - 1:
		var node := MeshInstance3D.new()
		node.mesh = (load("res://scripts/world/flock/flock_crowd.gd") as GDScript).call("shape", args[k + 1])
		root.add_child(node)
		node.position = Vector3((k % 8) * 1.9, -(k / 8) * 2.5, 0)
		node.rotation.y = 0.4
		var name := Label3D.new()
		name.text = args[k + 1]
		name.pixel_size = 0.008
		root.add_child(name)
		name.position = node.position + Vector3(0, -0.2, 0.5)
	var camera := Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = 8.6
	root.add_child(camera)
	camera.position = Vector3(6.6, -2.0, 12)
	for k in 6:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(args[0])
	quit()
