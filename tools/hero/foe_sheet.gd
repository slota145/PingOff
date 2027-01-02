extends SceneTree
## Models of the city close up (under Vulkan): tools/hero/foe_sheet.gd -- <file.png> <model>[:<angle>[:<how high the eye looks from>[:<size>]]] ...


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
	air.background_color = Color("#dfe4ea")
	air.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	air.ambient_light_color = Color("#dbe8ff")
	air.ambient_light_energy = 0.62
	var world := WorldEnvironment.new()
	world.environment = air
	root.add_child(world)
	var count := args.size() - 1
	var across := ceili(sqrt(count))
	var kit := load("res://scripts/world/hero/city_kit.gd") as GDScript
	for k in count:
		var words := args[k + 1].split(":")
		var model: Node3D = kit.call("make", words[0])
		root.add_child(model)
		var box := AABB()
		for part: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
			var one := part.transform * part.get_aabb()
			box = one if box.size == Vector3.ZERO else box.merge(one)
			for i in part.mesh.get_surface_count():
				var look := part.mesh.surface_get_material(i) as StandardMaterial3D
				if look and look.resource_name == "glass":
					look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
					look.albedo_color.a = 0.3
		var size := 9.0 / maxf(box.size.y, maxf(box.size.x, box.size.z)) * (float(words[3]) if words.size() > 3 else 1.0)
		var turned := Basis(Vector3.RIGHT, float(words[2]) if words.size() > 2 else 0.2) * Basis(Vector3.UP, float(words[1]) if words.size() > 1 else -0.5)
		model.transform = Transform3D(turned.scaled(Vector3.ONE * size), Vector3((k % across) * 10.0, -(k / across) * 10.0, 0) - turned * box.get_center() * size)
	var camera := Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	var rows := ceili(float(count) / across)
	camera.size = maxf(rows * 10.0, across * 10.0 * root.size.y / root.size.x)
	camera.far = 200.0
	root.add_child(camera)
	camera.position = Vector3((across - 1) * 5.0, -(rows - 1) * 5.0, 60)
	for k in 6:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(args[0])
	quit()
