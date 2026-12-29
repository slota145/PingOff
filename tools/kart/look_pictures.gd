extends SceneTree
## Cards of the wheels and tails that KartLook paints anew (assets/ui/kart_wheel_*.png, kart_tail_*.png). Needs Vulkan, otherwise the colours are too dark:
## godot --path . --rendering-method mobile -s res://tools/kart/look_pictures.gd


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var view := SubViewport.new()
	view.size = Vector2i(600, 600)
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
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	view.add_child(camera)
	var kinds: GDScript = load("res://scripts/world/kart/kart_look.gd")
	for id: String in kinds.DYES:
		var kind := id.get_slice("_", 0)
		var node: Node3D = kinds.model(kind, id.trim_prefix(kind + "_"))
		view.add_child(node)
		load("res://scripts/world/kart/kart_world.gd").painted(node)
		var box := AABB()
		for part: MeshInstance3D in node.find_children("*", "MeshInstance3D", true, false) + ([node] if node is MeshInstance3D else []):
			var one := part.global_transform * part.get_aabb()
			box = one if box.size == Vector3.ZERO else box.merge(one)
		camera.size = box.size.length() * 1.05
		camera.position = box.get_center() + (Vector3(6, 2.2, 3.6) if kind == "wheel" else Vector3(-4.0, 2.4, 6.0) if "wings" in id else Vector3(6, 2.4, 2.0))
		camera.look_at(box.get_center())
		for i in 4:
			await process_frame
		await RenderingServer.frame_post_draw
		var picture := view.get_texture().get_image()
		picture = picture.get_region(picture.get_used_rect().grow(4).intersection(Rect2i(Vector2i.ZERO, picture.get_size())))
		var big := maxi(picture.get_width(), picture.get_height())
		var square := Image.create(big, big, false, picture.get_format())
		square.blit_rect(picture, Rect2i(Vector2i.ZERO, picture.get_size()), (Vector2i(big, big) - picture.get_size()) / 2)
		square.resize(224, 224, Image.INTERPOLATE_LANCZOS)
		square.save_png("res://assets/ui/kart_%s.png" % id)
		print(id, picture.get_size())
		node.queue_free()
	quit()
