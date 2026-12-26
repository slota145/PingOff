extends SceneTree
## Penguins in clothes (rows: species, columns: things), to check how everything fits. A view of the row: front, side, back, quarter;
## a pose: stand, belly, wave (or any trick, caught in the middle).
## xvfb-run godot --path . --fixed-fps 30 -s res://tools/wear_sheet.gd -- <output.png> <view> <pose> <ids,ids> <species> [species ...]
## Several things on one penguin: glasses+tophat.


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var things := args[3].split(",")
	var names := args.slice(4)
	var view := SubViewport.new()
	view.size = Vector2i(230 * things.size(), 270 * names.size())
	view.own_world_3d = true
	view.msaa_3d = Viewport.MSAA_4X
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.disable_3d = true
	root.add_child(view)
	var world := WorldEnvironment.new()
	world.environment = Environment.new()
	world.environment.background_mode = Environment.BG_COLOR
	world.environment.background_color = Color("#c9d3e0")
	world.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	world.environment.ambient_light_color = Color(0.80, 0.88, 1)
	world.environment.ambient_light_energy = 0.65
	view.add_child(world)
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(-0.7, -0.5, 0)
	sun.light_energy = 0.75
	view.add_child(sun)
	var camera := Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = 2.6 * names.size()
	view.add_child(camera)
	camera.position = Vector3(0, camera.size / 2.0 - 0.15, 20)
	var wear: GDScript = load("res://scripts/world/wear.gd")
	var all: Array[Node3D] = []
	for row in names.size():
		for i in things.size():
			var who: Node3D = (load("res://scripts/world/penguin.gd") as GDScript).new()
			who.species = names[row]
			who.playful = false
			view.add_child(who)
			who.position = Vector3((i - (things.size() - 1) / 2.0) * 2.215, (names.size() - 1 - row) * 2.6, 0)
			who.rotation.y = {"front": 0.0, "quarter": -0.7, "side": -PI / 2, "back": PI}[args[1]]
			wear.dress(who, Array(things[i].split("+")).filter(func(id: String) -> bool: return id != "none"))
			all.append(who)
	RenderingServer.render_loop_enabled = false
	for i in 5:
		await process_frame
	for who in all:
		who._next_blink = 99.0
		if args[2] in ["belly", "swim", "float", "nap"]:
			who.stance = args[2]
		elif args[2] != "stand":
			who.trick(args[2])
	for i in 24:
		await process_frame
	RenderingServer.render_loop_enabled = true
	for i in 2:
		await process_frame
	await RenderingServer.frame_post_draw
	view.get_texture().get_image().save_png(args[0])
	print("saved %s" % args[0])
	quit()
