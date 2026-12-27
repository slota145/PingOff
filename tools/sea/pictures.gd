extends SceneTree
## Pictures of the ships for the harbour (assets/ui/sea_ship_*.png). Run after changing them:
## xvfb-run godot --path . --audio-driver Dummy -s res://tools/sea/pictures.gd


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
	camera.fov = 26
	view.add_child(camera)
		for id: String in load("res://scripts/world/sea/sea_ship.gd").OWN:
		var car: Node3D = load("res://scripts/world/sea/sea_kit.gd").model("ship_" + id)
		view.add_child(car)
		for snow: Node3D in car.find_children("Snow*", "Node3D", true, false):
			snow.hide()
		var long: float = load("res://scripts/world/sea/sea_ship.gd").OWN[id].long
		camera.position = Vector3(1.9, 0.75, 1.75) * long
		camera.look_at(Vector3(0, long * 0.36, 0))
		for i in 4:
			await process_frame
		await RenderingServer.frame_post_draw
		var picture := view.get_texture().get_image()
		picture = picture.get_region(picture.get_used_rect().grow(6).intersection(Rect2i(Vector2i.ZERO, picture.get_size())))
		picture.resize(240, 240 * picture.get_height() / picture.get_width(), Image.INTERPOLATE_LANCZOS)
		picture.save_png("res://assets/ui/sea_ship_%s.png" % id)
		print(id, picture.get_size())
		car.queue_free()
	quit()
