extends SceneTree
## Pictures of the gliders for the shop (assets/ui/<glider>.png), of the catfish launcher and of the sledge (assets/ui/floe_<name>.png). Run after changing the models:
## xvfb-run godot --path . --audio-driver Dummy -s res://tools/floe/pictures.gd [-- <folder>]   (a folder: big pictures from the front and the back)


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	var view := SubViewport.new()
	view.size = Vector2i(720, 720)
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
	sun.rotation = Vector3(-0.85, 0.35, 0)
	sun.light_energy = 0.8
	view.add_child(sun)
	var camera := Camera3D.new()
	camera.fov = 24
	view.add_child(camera)
	for id: String in load("res://scripts/core/catalog.gd").GLIDERS.keys() + ["catfish", "sledge"]:
		var node := MeshInstance3D.new()
		node.mesh = load("res://scripts/world/floe/floe_scenery.gd").mesh(id)
		view.add_child(node)
		var other := id in ["catfish", "sledge"]
		if id == "sledge":
			var prop := MeshInstance3D.new()
			prop.mesh = load("res://scripts/world/floe/floe_scenery.gd").mesh("sledge_prop")
			prop.position = Vector3(0, 1.25, -1.72)
			node.add_child(prop)
		var middle := node.mesh.get_aabb().get_center()
		for back in 2 if args.size() > 0 else 1:
			camera.position = middle + Vector3(2.6, 2.3, 6.2 if (back == 0) != (id == "glider_pizza") else -6.2)  # the pizza lies towards the one who flies
			if other:
				camera.position = middle + (Vector3(-2.3, 1.0, 2.6) if id == "catfish" else Vector3(-7.5, 4.0, 7.5))
			camera.look_at(middle)
			for i in 4:
				await process_frame
			await RenderingServer.frame_post_draw
			var picture := view.get_texture().get_image()
			picture = picture.get_region(picture.get_used_rect().grow(6).intersection(Rect2i(Vector2i.ZERO, picture.get_size())))
			if args.size() > 0:
				picture.save_png("%s/%s_%d.png" % [args[0], id, back])
				continue
			var most := maxi(picture.get_width(), picture.get_height())
			picture.resize(224 * picture.get_width() / most, 224 * picture.get_height() / most, Image.INTERPOLATE_LANCZOS)
			picture.save_png("res://assets/ui/%s.png" % (("floe_" if other else "") + id))
		node.queue_free()
	quit()
