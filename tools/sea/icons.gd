extends SceneTree
## Round buttons of the sea battles from our own models, in the ring of sea_steps.png -> assets/ui/sea_<id>.png.
## Under Vulkan: godot --path . --fixed-fps 30 -s res://tools/sea/icons.gd [-- <id> ...]

const SIZE := 192
const SKY: Dictionary[String, Array] = {"ammo_ball": ["#6cc6ff", "#2b7fd6"], "ammo_triple": ["#7fd6c8", "#1f9a8f"], "ammo_giant": ["#8f9bff", "#4a51c9"], "ammo_rocket": ["#ffcf6a", "#ef7f2c"],
	"ammo_bubble": ["#ffc2ee", "#c05fd0"], "sword": ["#ff9a7a", "#d8433f"], "board": ["#ffd46a", "#e8782e"], "fly": ["#9fe0ff", "#3b8fe0"]}


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var view := SubViewport.new()
	view.size = Vector2i(SIZE, SIZE) * 2
	view.transparent_bg = true
	view.own_world_3d = true
	view.msaa_3d = Viewport.MSAA_4X
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(view)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-42, 28, 0)
	sun.light_energy = 1.25
	view.add_child(sun)
	var air := WorldEnvironment.new()
	air.environment = Environment.new()
	air.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	air.environment.ambient_light_color = Color("#dcebff")
	air.environment.ambient_light_energy = 1.05
	view.add_child(air)
	var camera := Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	view.add_child(camera)
	var ring := (load("res://assets/ui/sea_steps.png") as Texture2D).get_image()
	if ring.is_compressed():
		ring.decompress()
	ring.convert(Image.FORMAT_RGBA8)
	var wanted := OS.get_cmdline_user_args()
	for id: String in SKY:
		if not wanted.is_empty() and not id in wanted:
			continue
		var stage := Node3D.new()
		view.add_child(stage)
		camera.size = _build(id, stage)
		camera.position = Vector3(0, 0, 40)
		for i in 12:
			await process_frame
		await RenderingServer.frame_post_draw
		var art := view.get_texture().get_image()
		art.convert(Image.FORMAT_RGBA8)
		art.resize(SIZE, SIZE, Image.INTERPOLATE_LANCZOS)
		var out := ring.duplicate() as Image
		for y in SIZE:
			for x in SIZE:
				var far := Vector2(x + 0.5, y + 0.5).distance_to(Vector2(SIZE, SIZE) / 2.0)
				var inside := clampf(SIZE * 0.5 * 0.80 - far + 0.5, 0.0, 1.0)
				if inside <= 0.0:
					continue
				var back := Color(SKY[id][0]).lerp(Color(SKY[id][1]), y / float(SIZE))
				var on := art.get_pixel(x, y)
				if on.a > 0.0:
					back = back.lerp(Color(on.r, on.g, on.b), on.a)
				var old := out.get_pixel(x, y)
				out.set_pixel(x, y, Color(old.lerp(back, inside), maxf(old.a, inside)))
		out.save_png("res://assets/ui/sea_%s.png" % id)
		print(id)
		stage.queue_free()
		await process_frame
	quit()


func _put(stage: Node3D, node: Node3D, at: Vector3, size: float, turn := Vector3.ZERO) -> Node3D:
	stage.add_child(node)
	node.position = at
	node.rotation = turn
	node.scale = Vector3.ONE * size
	return node


func _penguin(stage: Node3D, at: Vector3, turn: Vector3) -> Node3D:
	var who: Node3D = load("res://scripts/world/slide.gd")._penguin("pirate")
	_put(stage, who, at, 1.0, turn)
	return who


func _snow(stage: Node3D, at: Vector3) -> void:
	var ball := MeshInstance3D.new()
	var mesh := SphereMesh.new()
	mesh.radius = 0.5
	mesh.height = 1.0
	var look := StandardMaterial3D.new()
	look.albedo_color = Color("#eef6ff")
	look.roughness = 0.6
	mesh.material = look
	ball.mesh = mesh
	_put(stage, ball, at, 1.0)


## Returns how many metres are in the picture.
func _build(id: String, stage: Node3D) -> float:
	var kit: GDScript = load("res://scripts/world/sea/sea_kit.gd")
	match id:
		"ammo_ball":
			_snow(stage, Vector3.ZERO)
			return _fit(stage, 1.75)
		"ammo_triple":
			for at: Vector3 in [Vector3(-0.55, -0.35, 0), Vector3(0.55, -0.35, 0.1), Vector3(0, 0.55, -0.1)]:
				_snow(stage, at)
			return _fit(stage, 1.65)
		"ammo_giant":
			_snow(stage, Vector3.ZERO)
			var wide := _fit(stage, 1.25)
			var who := _penguin(stage, Vector3(0.0, -wide * 0.40, 4.0), Vector3(0, -0.3, 0))  # how big it is
			who.scale = Vector3.ONE * wide * 0.17
			who.wings = 1.0
			return wide
		"ammo_rocket":
			var rocket: Node3D = (load("res://assets/models/hugs/rocket.glb") as PackedScene).instantiate()
			load("res://scripts/world/kart/kart_world.gd").painted(rocket)
			_put(stage, rocket, Vector3.ZERO, 1.0, Vector3(-0.75, 0.95, 0))
			return _fit(stage, 1.35)
		"ammo_bubble":
			_put(stage, kit.light("ship_boat"), Vector3(0, -2.2, 0), 1.0, Vector3(0.1, 0.9, 0))
			var wide := _fit(stage, 1.3)
			var glass := MeshInstance3D.new()
			glass.mesh = load("res://scripts/world/sea/sea_blasts.gd").bubble()
			_put(stage, glass, Vector3(0, 0, 0), wide * 0.42)
			return wide
		"sword":
			_put(stage, kit.light("sword"), Vector3(0.35, -0.4, 0), 1.0, Vector3(0, 0, 0.75))
			_put(stage, kit.light("sword"), Vector3(-0.35, -0.4, -0.15), 1.0, Vector3(0, 0, -0.75))
			return _fit(stage, 1.5)
		"board":
			var who := _penguin(stage, Vector3.ZERO, Vector3(0, 0.35, 0))
			who.wings = 1.0
			_put(stage, kit.light("sword"), Vector3(-0.72, 0.75, 0.35), 1.25, Vector3(0, 0, 0.45))
			return _fit(stage, 1.42)
		"fly":
			var who := _penguin(stage, Vector3.ZERO, Vector3(0.3, 0.9, -0.5))
			who.wings = 1.0
			return _fit(stage, 1.5)
	return 2.0


## Everything in the middle; more = room around it.
func _fit(stage: Node3D, more: float) -> float:
	var box := AABB()
	var first := true
	for part: GeometryInstance3D in stage.find_children("*", "GeometryInstance3D", true, false):
		if not part.visible or part is CPUParticles3D:
			continue
		var one: AABB = part.global_transform * part.get_aabb()
		box = one if first else box.merge(one)
		first = false
	stage.position -= box.get_center()
	return maxf(box.size.x, box.size.y) * more
