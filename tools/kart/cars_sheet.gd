extends SceneTree
## Pictures of the karts with penguins in them: tools/kart/cars_sheet.gd -- <picture.png> <front|back|close_front|close_back|chase|empty|fit> [kart ...]
## fit: penguins of all shapes in the karts, from behind. chase: from the camera of the game, with sparks, flames and dust.

const RIDERS: Array[String] = ["kaniek", "chubby", "king", "chick", "dragon", "emperor", "pirate", "rockhopper", "dino", "firefighter", "robot", "vampire"]


func _initialize() -> void:
	_go.call_deferred()


## Scripts by their path: with the class names they would be compiled before the autoloads exist.
static func rider(species: String) -> Node3D:
	var script: GDScript = load("res://scripts/world/penguin.gd")
	var who: Node3D = script.new()
	who.set("species", species)
	who.set("playful", false)
	var shape: Dictionary = script.get("SHAPES")[species]
	who.scale = Vector3.ONE * (1.5 / (float(shape.head_z) + float(shape.head)))
	who.set("wings", 0.35)
	return who


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	var close := args[1].begins_with("close_")
	var mode := args[1].trim_prefix("close_")
	var names: Array[String] = []
	names.assign(args.slice(2))
	if names.is_empty():
		names = KartCar.IDS.duplicate()
	root.size = Vector2i(1000, 450)
	root.msaa_3d = Viewport.MSAA_4X
	var world := WorldEnvironment.new()
	world.environment = Environment.new()
	world.environment.background_mode = Environment.BG_COLOR
	world.environment.background_color = Color("#d3dfec")
	world.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	world.environment.ambient_light_color = Color("#c4dcfa")
	world.environment.ambient_light_energy = 0.62
	root.add_child(world)
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(-0.95, 0.6 if mode in ["front", "empty"] else 2.5, 0)
	sun.light_color = Color("#fff1dc")
	sun.light_energy = 0.85
	sun.shadow_enabled = true
	root.add_child(sun)
	var floor_mesh := MeshInstance3D.new()
	floor_mesh.mesh = PlaneMesh.new()
	(floor_mesh.mesh as PlaneMesh).size = Vector2(300, 300)
	var white := StandardMaterial3D.new()
	white.albedo_color = Color("#dde6f1")
	floor_mesh.material_override = white
	root.add_child(floor_mesh)
	var camera := Camera3D.new()
	root.add_child(camera)
	var spaced := 4.0 if mode != "chase" else 3.4
	var shown: Array[Vector2] = []  # kart, rider
	for i in names.size():
		if mode == "fit":
			for k in RIDERS.size():
				shown.append(Vector2(i, k))
		else:
			shown.append(Vector2(i, KartCar.IDS.find(names[i]) % RIDERS.size()))
	var columns := 2 if close else 3
	var rows := 1 if close else 2
	var pictures: Array[Image] = []
	for page in ceili(shown.size() / float(columns * rows)):
		var cars: Array[KartCar] = []
		for k in columns * rows:
			var at := page * columns * rows + k
			if at >= shown.size():
				break
			var car := KartCar.make(names[int(shown[at].x)])
			root.add_child(car)
			car.position = Vector3((k % columns - (columns - 1) / 2.0) * spaced * (1 if mode in ["front", "empty"] else -1), 0, 0.0 if k < columns else (3.9 if mode in ["front", "empty"] else -4.5))
			if mode != "empty":
				car.seat().add_child(rider(RIDERS[int(shown[at].y)]))
			if mode != "chase":
				car.rotation.y = -0.62
			else:
				car.speed = 0.0
				car.drift = 1 + k % 2 if k < 3 else 0
				car.steer = [-0.8, 0.0, 0.8][k % 3]
				car.lean = car.steer
				car.boost = 1.0 if k >= 3 else 0.0
				car.snow = Color("#ffffff")
			cars.append(car)
		if mode == "chase":
			for car in cars:
				car.position.z = 0.0 if car.boost == 0.0 else 7.0
			camera.fov = 62
			camera.position = Vector3(0, 3.2, -6.5)
			camera.look_at(Vector3(0, 0.9, 1.0))
			for car in cars:
				car.speed = 19.0
			for pair: Array in [[-0.8, "left"], [0.8, "right"]]:  # a check: which way the wheels and the body turn
				cars[0].steer = pair[0]
				cars[0].lean = pair[0]
				for k in 12:
					await process_frame
				var way: Vector3 = (cars[0].get("_body") as Node3D).rotation
				print("%s: body %.3f, front wheels %s" % [pair[1], way.z, ((cars[0].get("_wheels") as Array[Node3D]).map(func(w: Node3D) -> Vector3: return w.basis.x.normalized().snappedf(0.01)))])
		elif mode in ["front", "empty"]:
			camera.fov = 25
			camera.position = Vector3(0, 7.9, 14.2)
			camera.look_at(Vector3(0, 0.5, 1.8))
		else:
			camera.fov = 25
			camera.position = Vector3(0, 6.9, -15.0)
			camera.look_at(Vector3(0, 0.5, -2.1))
		if close:
			camera.position *= 0.62
			camera.look_at(Vector3(0, 0.75, 0))
		for k in 24 if mode == "chase" else 4:
			await process_frame
		await RenderingServer.frame_post_draw
		var picture := root.get_texture().get_image()
		picture.convert(Image.FORMAT_RGB8)
		pictures.append(picture)
		if page == 0:
			print("draw calls %d, triangles %d" % [RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)])
		for car in cars:
			car.free()
	var sheet := Image.create(1000, 450 * pictures.size(), false, Image.FORMAT_RGB8)
	for i in pictures.size():
		sheet.blit_rect(pictures[i], Rect2i(0, 0, 1000, 450), Vector2i(0, 450 * i))
	sheet.save_png(args[0])
	quit()
