extends SceneTree
## Pictures for the shop (assets/ui/shop_*.png) and of the stall for its button (build/shop_art.png, then tools/ui/make_ui.py).
## Run after changing the toys or the bay: xvfb-run godot --path . -s res://tools/shop_pictures.gd

var _view: SubViewport
var _camera: Camera3D


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	_view = SubViewport.new()
	_view.size = Vector2i(1200, 640)
	_view.transparent_bg = true
	_view.own_world_3d = true
	_view.msaa_3d = Viewport.MSAA_4X
	_view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(_view)
	var world := WorldEnvironment.new()
	world.environment = Environment.new()
	world.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	world.environment.ambient_light_color = Color(0.80, 0.88, 1)
	world.environment.ambient_light_energy = 0.65
	_view.add_child(world)
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(-0.8, -0.5, 0)
	sun.light_energy = 0.8
	sun.shadow_enabled = true
	_view.add_child(sun)
	_camera = Camera3D.new()
	_camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	_view.add_child(_camera)
	var toys: Node3D = (load("res://assets/models/toys.glb") as PackedScene).instantiate()
	_view.add_child(toys)
	for toy: Node3D in toys.get_children():
		toy.hide()
	(toys.find_child("CannonBarrel") as Node3D).rotation.x = 0.72
	for what: Array in [["Trampoline", 1.5, 0.3, 0.3], ["Radio", 1.75, 0.76, 0.35], ["Bubbles", 1.35, 0.55, 0.3], ["Carousel", 4.0, 1.65, 0.5], ["Cannon", 2.35, 0.85, 1.0]]:
		var toy := toys.find_child(what[0]) as Node3D
		toy.show()
		toy.rotation.y = what[3]
		await _take(Vector3(0, what[2], 0), what[1], 0.38, "res://assets/ui/shop_%s.png" % str(what[0]).to_lower())
		toy.hide()
	var stall := toys.find_child("Stall") as Node3D
	stall.show()
	stall.rotation.y = 0.35
	await _take(Vector3(0, 0.95, 0), 2.3, 0.25, "res://build/shop_art.png")
	toys.queue_free()
	for size: int in [1, 2]:
		var land: Node3D = (load("res://assets/models/enclosure_%d.glb" % size) as PackedScene).instantiate()
		for mesh: MeshInstance3D in land.find_children("*", "MeshInstance3D"):
			if mesh.name == "Island":
				(mesh.mesh.surface_get_material(0) as StandardMaterial3D).vertex_color_use_as_albedo = true
		_view.add_child(land)
		await _take(Vector3(11.6 if size == 1 else -11.6, 0.5, -0.6), 8.2, 0.75, "res://assets/ui/shop_bay_%d.png" % size)
		land.queue_free()
		_view.remove_child(land)
	quit()


func _take(at: Vector3, tall: float, tilt: float, file: String) -> void:
	_camera.size = tall
	_camera.position = at + Vector3(0, sin(tilt), cos(tilt)) * 20.0
	_camera.look_at(at)
	for i in 3:
		await process_frame
	await RenderingServer.frame_post_draw
	var picture := _view.get_texture().get_image()
	picture.resize(600, 320, Image.INTERPOLATE_LANCZOS)
	picture.save_png(file)
	print("picture %s" % file)
