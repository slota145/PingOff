extends SceneTree
## Pictures of all penguins for the album (assets/ui/penguin_<species>.png). Run after changing the models:
## xvfb-run godot --path . -s res://tools/portraits.gd

## Who holds something far out to the side.
const WIDER := {"domka": 1.22}


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var view := SubViewport.new()
	view.size = Vector2i(440, 520)
	view.transparent_bg = true
	view.own_world_3d = true
	view.msaa_3d = Viewport.MSAA_4X
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(view)
	var world := WorldEnvironment.new()
	world.environment = Environment.new()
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
	view.add_child(camera)
	var shapes: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/models/penguins.json"))
	for species: String in shapes:
		var model: Node3D = (load("res://assets/models/penguin_%s.glb" % species) as PackedScene).instantiate()
		view.add_child(model)
		for part: String in ["HappyL", "HappyR"]:
			(model.find_child(part) as Node3D).hide()
		model.rotation.y = 0.28
		var top: float = shapes[species].top
		camera.size = maxf(top + 0.24, (float(shapes[species].body[0]) * 2.0 + 0.55) * 1.18) * float(WIDER.get(species, 1.0))
		camera.position = Vector3(0, top / 2.0 + 0.5, 5)
		camera.look_at(Vector3(0, top / 2.0, 0))
		if model.find_child("Hold*", true, false):  # a thing in the wing needs room on the left
			camera.size *= 1.12
			camera.position.x = -0.14
			camera.look_at(Vector3(-0.14, top / 2.0, 0))
		for i in 3:
			await process_frame
		await RenderingServer.frame_post_draw
		var picture := view.get_texture().get_image()
		picture.resize(220, 260, Image.INTERPOLATE_LANCZOS)
		picture.save_png("res://assets/ui/penguin_%s.png" % species)
		view.remove_child(model)
		model.queue_free()
	# Kaniek on his belly, for the button of the slide (tools/ui/make_ui.py)
	var slider: Node3D = (load("res://assets/models/penguin_kaniek.glb") as PackedScene).instantiate()
	view.add_child(slider)
	for part: String in ["EyeL", "EyeR"]:
		(slider.find_child(part) as Node3D).hide()
	(slider.find_child("Head") as Node3D).rotation.x = -0.95
	(slider.find_child("Jaw") as Node3D).rotation.x = 0.4
	(slider.find_child("WingL") as Node3D).rotate_z(-0.75)
	(slider.find_child("WingR") as Node3D).rotate_z(0.75)
	slider.basis = Basis(Vector3.UP, -0.75) * Basis(Vector3.RIGHT, 1.25)
	view.size = Vector2i(800, 600)
	camera.size = 2.0
	camera.position = Vector3(-0.45, 1.6, 5)
	camera.look_at(Vector3(-0.45, 0.25, 0))
	for i in 3:
		await process_frame
	await RenderingServer.frame_post_draw
	view.get_texture().get_image().save_png("res://build/slide_art.png")
	print("portraits: %d" % shapes.size())
	quit()
