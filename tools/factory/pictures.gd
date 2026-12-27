extends SceneTree
## Pictures of the things of the factory for its cards and bubbles (assets/ui/factory_*.png). Run after changing the models:
## xvfb-run godot --path . --audio-driver Dummy -s res://tools/factory/pictures.gd [-- names]

const SIZE := 176


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var book: GDScript = load("res://scripts/world/factory/factory_book.gd")
	var kit: GDScript = load("res://scripts/world/factory/factory_kit.gd")
	var view := SubViewport.new()
	view.size = Vector2i(640, 640)
	view.transparent_bg = true
	view.own_world_3d = true
	view.msaa_3d = Viewport.MSAA_4X
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(view)
	var world := WorldEnvironment.new()
	world.environment = Environment.new()
	world.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	world.environment.ambient_light_color = Color(0.84, 0.90, 1)
	world.environment.ambient_light_energy = 0.75
	view.add_child(world)
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(-0.85, 0.5, 0)
	sun.light_energy = 0.8
	view.add_child(sun)
	var camera := Camera3D.new()
	camera.fov = 22
	view.add_child(camera)
	var files: Dictionary[String, String] = {}
	for kind: String in book.KINDS:
		if not kind in ["belt", "arm", "bridge", "plate", "tunnel_out"]:
			files[kind] = {"fork": "splitter"}.get(kind, kind)
	for what: String in book.RECIPES:
		files["good_" + what] = what if book.INVENTIONS.has(what) else "good_" + what
	var only := OS.get_cmdline_user_args()
	for name: String in files:
		if not kit.has(files[name]) or not only.is_empty() and not name in only:
			if only.is_empty():
				print("missing ", files[name])
			continue
		var model: Node3D = kit.model(files[name])
		view.add_child(model)
		if name == "tunnel":  # both ends
			model.position.x = -1.0
			var end: Node3D = kit.model("tunnel")
			end.rotation.y = PI
			end.position.x = 2.0
			model.add_child(end)
		if name.begins_with("arm"):
			for part: String in ["ClawShut"]:
				(model.find_child(part, true, false) as Node3D).hide()
		if book.INVENTIONS.has(files[name]):
			model.rotation.y = -2.2
		var box := AABB()
		for part: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
			var here := part.global_transform * part.get_aabb()
			box = here if box.size == Vector3.ZERO else box.merge(here)
		var way := Vector3(0.40, 0.62, 0.8).normalized()
		camera.position = box.get_center() + way * box.size.length() * 0.5 / sin(deg_to_rad(11.0)) * 1.05
		camera.look_at(box.get_center())
		for i in 3:
			await process_frame
		await RenderingServer.frame_post_draw
		var shot := view.get_texture().get_image()
		shot = shot.get_region(shot.get_used_rect())
		var side := maxi(shot.get_width(), shot.get_height())
		var picture := Image.create_empty(side + 8, side + 8, false, Image.FORMAT_RGBA8)
		picture.blit_rect(shot, Rect2i(Vector2i.ZERO, shot.get_size()), Vector2i((side + 8 - shot.get_width()) / 2, (side + 8 - shot.get_height()) / 2))
		picture.resize(SIZE, SIZE, Image.INTERPOLATE_LANCZOS)
		picture.save_png("res://assets/ui/factory_%s.png" % name)
		model.free()
	quit()
