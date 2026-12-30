extends SceneTree
## Models of the battle gadgets on one picture, painted as in the game, from the front and a little above.
## godot --path . -s res://tools/gadget_sheet.gd -- <output.png> [name ...]   (gadget_<name>.glb; nothing = all; fun_<name> = a snowball of the season road)


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var names: Array = Array(args.slice(1))
	if names.is_empty():
		for file in DirAccess.get_files_at("res://assets/models/battle"):
			if file.begins_with("gadget_") and file.ends_with(".glb"):
				names.append(file.trim_prefix("gadget_").trim_suffix(".glb"))
	var rows := ceili(names.size() / 8.0)
	root.size = Vector2i(1600, 230 * rows)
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
	sun.rotation = Vector3(-0.8, -0.5, 0)
	sun.light_energy = 0.85
	scene.add_child(sun)
	var camera := Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = rows * 2.3
	camera.position = Vector3(8.0, -1.15 * rows, 20)
	scene.add_child(camera)
	var models: GDScript = load("res://scripts/world/battle/battle_model.gd")
	for i in names.size():
		var model: Node3D = models.make(names[i] if names[i].begins_with("fun_") else "gadget_" + names[i])
		var box := AABB()
		for part: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
			box = box.merge(part.transform * part.get_aabb()) if box.size != Vector3.ZERO else part.transform * part.get_aabb()
		var hold := Node3D.new()
		scene.add_child(hold)
		hold.position = Vector3(1.0 + i % 8 * 2.0, -1.15 - i / 8 * 2.3, 0)
		hold.rotation = Vector3(0.45, 0, 0)
		hold.scale = Vector3.ONE * 1.55 / box.size[box.size.max_axis_index()]
		var turn := Node3D.new()
		turn.rotation.y = -0.45
		hold.add_child(turn)
		turn.add_child(model)
		model.position = -box.get_center()
	for i in 6:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(args[0])
	print("saved %s: %s" % [args[0], ", ".join(names)])
	quit()
