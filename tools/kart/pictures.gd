extends SceneTree
## Pictures of the karts for the garage (assets/ui/kart_car_*.png). Run after changing them:
## xvfb-run godot --path . --audio-driver Dummy -s res://tools/kart/pictures.gd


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
	camera.position = Vector3(5.4, 3.9, 7.4)
	camera.look_at(Vector3(0, 0.6, 0))
	for id: String in load("res://scripts/world/kart/kart_car.gd").IDS:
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
