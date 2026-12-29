extends SceneTree
## A big map of the snowball battle from above and near, as the game shows it; "rules" draws walls (red), hiding places (green), water (blue),
## belts and pads (yellow), starts (white) over it.
## godot --path . --fixed-fps 30 -s res://tools/land_sheet.gd -- <picture.png> <meadow|factory|...> [all|rules|x,z ...]


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	root.size = Vector2i(1600, 900)
	var land: GDScript = load("res://scripts/world/battle/battle_arena.gd")
	var stage: Node3D = load("res://scripts/world/battle/battle_stage.gd").new()
	var scene: Node = (load("res://scenes/battle.tscn") as PackedScene).instantiate()
	scene.set_script(null)
	scene.get_node("Hud").free()
	root.add_child(scene)
	scene.add_child(stage)
	stage.build(land.FIRST_LAND + land.LANDS.find(args[1]))
	var theme: Dictionary = stage.arena.data.theme
	var sky := ((scene.get_node("Env") as WorldEnvironment).environment.sky.sky_material as ProceduralSkyMaterial)
	sky.sky_top_color = Color(theme.sky[0])
	sky.sky_horizon_color = Color(theme.sky[1])
	sky.ground_bottom_color = Color(theme.sky[1])
	sky.ground_horizon_color = Color(theme.sky[1])
	(scene.get_node("Sun") as DirectionalLight3D).light_color = Color(theme.sun)
	(scene.get_node("Env") as WorldEnvironment).environment.ambient_light_color = Color(theme.light)
	var camera := scene.get_node("Camera") as Camera3D
	var views := args.slice(2) if args.size() > 2 else PackedStringArray(["all", "rules"])
	if "rules" in views:
		views = PackedStringArray(Array(views).filter(func(one: String) -> bool: return one != "rules"))
		views.append("rules")
	for view in views:
		var at := Vector2.ZERO
		var far := 18.5
		if view in ["all", "rules"]:
			far = 47.0
		else:
			at = Vector2(float(view.get_slice(",", 0)), float(view.get_slice(",", 1)))
			stage.uncover(PackedVector2Array([at]))
		if view == "rules":
			_rules(stage)
		camera.rotation = Vector3(deg_to_rad(-53.0), 0, 0)
		camera.position = Vector3(at.x, 0, at.y) + Vector3(0, sin(deg_to_rad(53.0)), cos(deg_to_rad(53.0))) * far
		for i in 20:
			await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(args[0].get_basename() + "_" + view.replace(",", "_") + ".png")
		print("draws %d triangles %d" % [RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)])
	quit()


func _rules(stage: Node3D) -> void:
	var arena: Object = stage.arena
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_colors = true
	var dot := BoxMesh.new()
	dot.size = Vector3(0.16, 0.05, 0.16)
	var look := StandardMaterial3D.new()
	look.vertex_color_use_as_albedo = true
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.no_depth_test = true
	dot.material = look
	many.mesh = dot
	var spots: Array[Array] = []
	for x in range(-88, 89):
		for y in range(-58, 59):
			var at := Vector2(x, y) * 0.25
			if arena.outside(at):
				continue
			var color := Color.TRANSPARENT
			if arena.pad_at(at) or arena.drift(at) != Vector2.ZERO:
				color = Color.YELLOW
			elif arena.bush_at(at) >= 0:
				color = Color.GREEN
			for wall: Object in arena.walls:
				if wall.push(at, 0.01) != at:
					color = Color.RED if wall.high > 0.6 else Color.ORANGE
			for shore: PackedVector2Array in arena.water:
				if Geometry2D.is_point_in_polygon(at, shore):
					color = Color.BLUE
			for start: Vector2 in arena.starts:
				if start.distance_to(at) < 0.4:
					color = Color.WHITE
			if color != Color.TRANSPARENT:
				spots.append([at, color])
	many.instance_count = spots.size()
	for i in spots.size():
		many.set_instance_transform(i, Transform3D(Basis(), Vector3(spots[i][0].x, 0.12, spots[i][0].y)))
		many.set_instance_color(i, spots[i][1])
	var node := MultiMeshInstance3D.new()
	node.multimesh = many
	stage.add_child(node)
