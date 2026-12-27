extends SceneTree
## Models of the last one on the floe side by side, as the game shows them, with a penguin for the size and their triangles:
## tools/floe/sheet.gd -- <picture.png> <name> [name ...]   ("side" as the first name: seen from the side, for launchers)


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	var names := Array(args).slice(1)
	var side: bool = names[0] == "side"
	if side:
		names.remove_at(0)
	root.disable_3d = false
	var world := WorldEnvironment.new()
	world.environment = Environment.new()
	world.environment.background_mode = Environment.BG_COLOR
	world.environment.background_color = Color("#dfe6ee")
	world.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	world.environment.ambient_light_color = Color(0.62, 0.78, 1.0)
	world.environment.ambient_light_energy = 0.62
	root.add_child(world)
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(-0.95, 0.55, 0)
	sun.light_color = Color(1, 0.95, 0.86)
	sun.light_energy = 0.78
	root.add_child(sun)
	var camera := Camera3D.new()
	camera.fov = 30
	root.add_child(camera)
	var scenery: GDScript = load("res://scripts/world/floe/floe_scenery.gd")
	var columns := ceili(sqrt(names.size() * 1.4))
	var pictures: Array[Image] = []
	for i in names.size():
		var mesh: Mesh = scenery.mesh(names[i])
		var many := MultiMeshInstance3D.new()
		many.multimesh = MultiMesh.new()
		many.multimesh.transform_format = MultiMesh.TRANSFORM_3D
		many.multimesh.use_custom_data = true
		many.multimesh.mesh = mesh
		many.multimesh.instance_count = 1
		many.multimesh.set_instance_transform(0, Transform3D())
		many.multimesh.set_instance_custom_data(0, scenery.TINTS[i % 6])
		root.add_child(many)
		var box := mesh.get_aabb()
		var penguin: Node3D
		if not side:
			penguin = (load("res://assets/models/penguin_kaniek.glb") as PackedScene).instantiate()
			penguin.position = Vector3(box.end.x + 0.8, 0, box.end.z * 0.6)
			root.add_child(penguin)
		var middle := box.get_center()
		var far := box.size.length() * 1.05 / tan(deg_to_rad(15.0)) * (0.62 if not side else 0.5)
		var from := Vector3(0.55, 0.42, 1.0).normalized() if not side else Vector3(-1.0, 0.12, 0.25).normalized()
		camera.position = middle + from * maxf(far, 1.0)
		camera.look_at(middle)
		for k in 3:
			await process_frame
		await RenderingServer.frame_post_draw
		var picture := root.get_texture().get_image()
		picture.convert(Image.FORMAT_RGB8)
		pictures.append(picture)
		var triangles := 0
		for s in mesh.get_surface_count():
			triangles += (mesh.surface_get_array_index_len(s) if mesh.surface_get_array_index_len(s) > 0 else mesh.surface_get_array_len(s)) / 3
		print("%s: %d triangles, %d surfaces, from %s to %s" % [names[i], triangles, mesh.get_surface_count(), box.position, box.end])
		many.free()
		if penguin:
			penguin.free()
	var one := pictures[0].get_size()
	var sheet := Image.create(one.x * columns, one.y * ceili(float(names.size()) / columns), false, Image.FORMAT_RGB8)
	for i in pictures.size():
		sheet.blit_rect(pictures[i], Rect2i(Vector2i.ZERO, one), Vector2i(i % columns, i / columns) * one)
	sheet.save_png(args[0])
	quit()
