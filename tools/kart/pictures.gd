extends SceneTree
## Pictures of the karts for the garage (assets/ui/kart_car_*.png) and of cups (kart_cup_*.png). Run after changing them:
## xvfb-run godot --path . --audio-driver Dummy -s res://tools/kart/pictures.gd [-- red cup_candy ...]   (without names: all karts)


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var view := SubViewport.new()
	view.size = Vector2i(760, 560)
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
	sun.light_energy = 0.8
	view.add_child(sun)
	var camera := Camera3D.new()
	camera.fov = 22
	view.add_child(camera)
	var wanted: Array = OS.get_cmdline_user_args()
	for id: String in wanted.filter(func(one: String) -> bool: return one.begins_with("cup_")):
		var cup: Node3D = load("res://scripts/world/kart/kart_kit.gd").model(id)
		view.add_child(cup)
		camera.position = Vector3(0.9, 2.3, 7.4)
		camera.look_at(Vector3(0, 0.68, 0))
		for i in 4:
			await process_frame
		await RenderingServer.frame_post_draw
		var picture := view.get_texture().get_image()
		var spot := picture.get_used_rect()
		var side := maxi(spot.size.x, spot.size.y) + 12
		var square := Image.create(side, side, false, picture.get_format())
		square.blit_rect(picture, spot, (Vector2i(side, side) - spot.size) / 2)
		square.resize(256, 256, Image.INTERPOLATE_LANCZOS)
		square.save_png("res://assets/ui/kart_%s.png" % id)
		cup.free()
	for id: String in load("res://scripts/world/kart/kart_car.gd").IDS:
		if not wanted.is_empty() and not id in wanted:
			continue
		camera.position = Vector3(5.4, 3.9, 7.4)
		camera.look_at(Vector3(0, 0.6, 0))
		var car: Node3D = load("res://scripts/world/kart/kart_car.gd").make(id)
		view.add_child(car)
		for i in 4:
			await process_frame
		await RenderingServer.frame_post_draw
		var picture := view.get_texture().get_image()
		if car.get("_haze"):  # the soft light below: a see-through picture has it mixed with black
			for y in picture.get_height():
				for x in picture.get_width():
					var dot := picture.get_pixel(x, y)
					if dot.a > 0.0 and dot.a < 1.0:
						picture.set_pixel(x, y, Color(minf(dot.r / dot.a, 1.0), minf(dot.g / dot.a, 1.0), minf(dot.b / dot.a, 1.0), dot.a))
		picture = picture.get_region(picture.get_used_rect().grow(6).intersection(Rect2i(Vector2i.ZERO, picture.get_size())))
		picture.resize(240, 240 * picture.get_height() / picture.get_width(), Image.INTERPOLATE_LANCZOS)
		picture.save_png("res://assets/ui/kart_car_%s.png" % id)
		print(id, picture.get_size())
		car.queue_free()
	quit()
