extends SceneTree
## The small things of the kart race side by side: tools/kart/things_sheet.gd -- <picture.png> <name> [name ...]


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	var names := args.slice(1)
	root.size = Vector2i(1200, 540)
	root.msaa_3d = Viewport.MSAA_4X
	var world := WorldEnvironment.new()
	world.environment = Environment.new()
	world.environment.background_mode = Environment.BG_COLOR
	world.environment.background_color = Color("#d9dde4")
	world.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	world.environment.ambient_light_color = Color("#c4dcfa")
	world.environment.ambient_light_energy = 0.62
	root.add_child(world)
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(-0.95, 0.6, 0)
	sun.light_color = Color("#fff1dc")
	sun.light_energy = 0.72
	root.add_child(sun)
	var camera := Camera3D.new()
	camera.fov = 25
	root.add_child(camera)
	var columns := mini(4, names.size())
	var one := Vector2i(520, 480)
	var sheet := Image.create(one.x * columns, one.y * ceili(names.size() / 4.0), false, Image.FORMAT_RGB8)
	for i in names.size():
		var model: Node3D = (load("res://assets/models/kart/%s.glb" % names[i]) as PackedScene).instantiate()
		(load("res://scripts/world/football/football_stadium.gd") as GDScript).call("painted", model)
		model.rotation.y = 0.45 + PI * float(names[i] in ["lights", "strip", "rainbow", "gate"])
		root.add_child(model)
		var box := AABB()
		for part: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
			box = box.merge(part.global_transform * part.get_aabb())
		var middle := box.get_center()
		camera.position = middle + Vector3(0, 0.7, 1).normalized() * box.size.length() * 2.35
		camera.look_at(middle)
		for k in 3:
			await process_frame
		await RenderingServer.frame_post_draw
		var picture := root.get_texture().get_image()
		picture.convert(Image.FORMAT_RGB8)
		sheet.blit_rect(picture, Rect2i((picture.get_size() - one) / 2, one), Vector2i(i % 4, i / 4) * one)
		print("%s: %s" % [names[i], box])
		model.free()
	sheet.save_png(args[0])
	quit()
