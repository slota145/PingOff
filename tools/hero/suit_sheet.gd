extends SceneTree
## Penguins as heroes: tools/hero/suit_sheet.gd -- <file.png> <hero ...> <species ...> [turn=<degrees>]


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	root.msaa_3d = Viewport.MSAA_4X
	(load("res://scripts/core/shader_warm.gd") as GDScript).call("run")
	var suits: Dictionary = (load("res://scripts/world/hero/hero_suit.gd") as GDScript).get_script_constant_map()["SUITS"]
	var heroes: Array[String] = []
	var species: Array[String] = []
	var turn := 0.0
	for arg in args.slice(1):
		if arg.begins_with("turn="):
			turn = float(arg.substr(5))
		elif suits.has(arg):
			heroes.append(arg)
		else:
			species.append(arg)
	var air := Environment.new()
	air.background_mode = Environment.BG_COLOR
	air.background_color = Color("#dfe5ec")
	air.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	air.ambient_light_color = Color("#c3d8f5")
	air.ambient_light_energy = 0.65
	var world := WorldEnvironment.new()
	world.environment = air
	root.add_child(world)
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(-0.75, 0.5, 0)
	sun.light_energy = 0.9
	root.add_child(sun)
	for j in heroes.size():
		for i in species.size():
			var who: Node3D = (load("res://scripts/world/slide.gd") as GDScript).call("_penguin", species[i])
			who.set("playful", false)
			root.add_child(who)
			who.position = Vector3(i * 1.75, -j * 2.15, 0)
			who.rotation.y = deg_to_rad(turn)
			(load("res://scripts/world/hero/hero_suit.gd") as GDScript).call("wear", who, heroes[j])
	var camera := Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = maxf(heroes.size() * 2.2, species.size() * 1.75 * root.size.y / root.size.x)
	root.add_child(camera)
	camera.position = Vector3((species.size() - 1) * 0.875, -(heroes.size() - 1) * 1.07 + 0.95, 12)
	for k in 8:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(args[0])
	quit()
