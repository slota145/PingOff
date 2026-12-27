extends SceneTree
## Pictures of the tiny penguins (tools/blender/tiny.py) in a crowd: from behind as in the game, and close from the front.
## xvfb-run -a godot --path . --fixed-fps 30 -s res://tools/flock/crowd_sheet.gd -- <folder> [species ...]


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var species := Array(args.slice(1))
	if species.is_empty():
		species = Array(DirAccess.get_files_at("res://assets/models/flock")).filter(func(f: String) -> bool: return f.begins_with("penguin_") and f.ends_with(".glb")).map(func(f: String) -> String: return f.trim_prefix("penguin_").trim_suffix(".glb"))
	root.size = Vector2i(1280, 720)
	var world := Node3D.new()
	root.add_child(world)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-50, 40, 0)
	world.add_child(sun)
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color("#cfe4f2")
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color("#9ec7ff")
	env.environment.ambient_light_energy = 0.6
	world.add_child(env)
	var camera := Camera3D.new()
	world.add_child(camera)
	var look := ShaderMaterial.new()
	look.shader = load("res://assets/shaders/flock.gdshader")
	var i := 0
	for who: String in species:
		var many := MultiMesh.new()
		many.transform_format = MultiMesh.TRANSFORM_3D
		many.use_custom_data = true
		var node := (load("res://assets/models/flock/penguin_%s.glb" % who) as PackedScene).instantiate()
		many.mesh = (node.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).mesh
		many.mesh.surface_set_material(0, look)
		many.instance_count = maxi(1, 48 / species.size())
		for k in many.instance_count:
			many.set_instance_transform(k, Transform3D(Basis(), Vector3(i % 8 * 1.25 - 4.4, 0, i / 8 * -1.5)))
			many.set_instance_custom_data(k, Color(i * 1.9, 1.0, 1.0 if i % 7 == 3 else 0.0, 0.0))
			i += 1
		var crowd := MultiMeshInstance3D.new()
		crowd.multimesh = many
		world.add_child(crowd)
		node.free()
	for view: Array in [["front", Vector3(0, 3.2, 7.5), Vector3(0, 0.6, -1.5)], ["back", Vector3(0, 7, -17.0), Vector3(0, 0.6, -3)], ["near", Vector3(-2.5, 1.4, 3.4), Vector3(-2.2, 0.8, 0)]]:
		camera.look_at_from_position(view[1], view[2])
		for f in 4:
			await process_frame
		root.get_texture().get_image().save_png("%s/%s.png" % [args[0], view[0]])
	quit()
