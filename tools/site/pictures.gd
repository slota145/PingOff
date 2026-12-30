extends SceneTree
## Pictures of the machines and bones of the building site: assets/ui/site_car_<machine>.png, site_<bone>.png, and raw ones for the round buttons (build/site/<id>.png).
## bash: xvfb-run godot --path . --audio-driver Dummy -s res://tools/site/pictures.gd [-- excavator skull chest ...], then python3 tools/ui/make_ui.py site

const CARS: Array[String] = ["excavator", "dozer", "truck", "crane", "roller", "jaws", "mixer", "drill", "tank", "magnet", "firetruck", "robot", "vacuum", "snowball", "monster"]
const BONES: Array[String] = ["skull", "ribs", "tail", "leg"]
const RAW: Array[String] = ["chest", "t_pool", "mixer", "b_brick"]
const TOYS: Array[String] = ["f_barrel", "f_rocket", "f_box", "f_button", "f_ramp", "f_jump", "f_trampoline", "f_cushion", "f_ball", "f_domino", "f_pump", "f_fire", "f_duck", "d_tree", "pine", "d_flowers", "d_fence", "d_lamp", "d_bench", "d_snowman", "d_flag", "d_fountain", "d_letters", "d_gate", "d_bridge"]
const RUINS: Array[String] = ["shed", "brick", "flats", "works", "water", "castle"]
const HOUSES: Array[String] = ["t_pizza", "t_cupcake", "t_icecream", "t_toys", "t_fire", "t_castle", "t_lighthouse", "t_windmill", "t_rocket", "t_wheel", "t_aquarium", "t_treehouse", "t_stars", "t_museum", "t_flats", "t_play", "t_pool", "t_fountain"]


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var view := SubViewport.new()
	view.size = Vector2i(800, 800)
	view.transparent_bg = true
	view.own_world_3d = true
	view.msaa_3d = Viewport.MSAA_4X
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(view)
	var world := WorldEnvironment.new()
	world.environment = Environment.new()
	world.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	world.environment.ambient_light_color = Color(0.80, 0.88, 1)
	world.environment.ambient_light_energy = 0.7
	view.add_child(world)
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(-0.85, 0.5, 0)
	sun.light_energy = 0.9
	view.add_child(sun)
	var camera := Camera3D.new()
	camera.fov = 24
	view.add_child(camera)
	DirAccess.make_dir_recursive_absolute("res://build/site")
	var models: GDScript = load("res://scripts/world/site/site_model.gd")
	var rules: GDScript = load("res://scripts/world/site/site_game.gd")
	var actors: GDScript = load("res://scripts/world/site/site_machine_actor.gd")
	for id: String in CARS + BONES + RAW + TOYS + HOUSES + RUINS:
		if not OS.get_cmdline_user_args().is_empty() and not id in OS.get_cmdline_user_args() or not models.has(id) and not id in RUINS:
			continue
		var thing: Node3D
		if id in CARS:  # with its tracks, in the pose it has in the game
			var game: Object = rules.new(0)
			game.machine.change(id)
			game.machine.at = Vector2.ZERO
			game.machine.yaw = 0.0
			game.ground.high.fill(0.0)
			game.machine.high = 0.0
			if id == "magnet":
				game.machine.ball = game.machine.hang() - Vector3(0, 3.6, 0)
			if id == "crane":
				game.machine.ball = Vector3(0, 2.6, game.machine.reach)
			thing = actors.new()
			view.add_child(thing)
			thing.build(game.machine)
			thing._smoke.hide()
		else:
			thing = models.make(id) if not id in RUINS else models.ruin(id)
			view.add_child(thing)
		await process_frame
		var box: AABB = models.box_of(thing if id not in CARS else thing._model)
		if id == "crane":
			box = box.expand(Vector3(0, 1.6, 5.6)).expand(Vector3(0, 6.4, 4.6))
		var way := Vector3(0.75, 0.42, 0.72) if id in CARS else Vector3(0.35, 0.45, 0.9)
		if id in ["f_ramp", "f_jump"]:
			way = Vector3(1.0, 0.65, -0.55)
		elif id == "d_letters":
			way = Vector3(-0.8, 0.4, 0.5)
		elif id in TOYS:
			way = Vector3(0.7, 0.55, 0.8) if id.begins_with("f_") else Vector3(0.5, 0.4, 0.9)
		var middle := box.get_center()
		camera.position = middle + way.normalized() * box.size.length() * 2.6
		camera.look_at(middle)
		for i in 4:
			await process_frame
		await RenderingServer.frame_post_draw
		var picture := view.get_texture().get_image()
		picture = picture.get_region(picture.get_used_rect().grow(6).intersection(Rect2i(Vector2i.ZERO, picture.get_size())))
		if id in RAW + TOYS:
			picture.save_png("res://build/site/%s.png" % id)
		if id != "chest":
			var k := 250.0 / maxi(picture.get_width(), picture.get_height())
			picture.resize(int(picture.get_width() * k), int(picture.get_height() * k), Image.INTERPOLATE_LANCZOS)
			var name_ := "site_car_" + id if id in CARS else "site_f_" + id.trim_prefix("d_") if id.begins_with("d_") or id == "pine" else "site_" + id
			picture.save_png("res://assets/ui/%s.png" % name_)
		print(id, picture.get_size())
		thing.queue_free()
	quit()
