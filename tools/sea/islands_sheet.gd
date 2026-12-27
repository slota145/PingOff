extends SceneTree
## Pictures of the islands, the scenery and the things of the sea: tools/sea/islands_sheet.gd -- <folder> <picture ...>
## things            all small things in rows
## <name>            as on docs/references/sea_islands.jpg
## <name>:ship       from the ship's camera, 60 m from the shore in front of the pier
## <name>:far        near and simple version side by side, from 140 m
## <name>:walk       from above with a dot on every place where a penguin may walk, treasures (red), stops (blue)
## <name>:look:<x>,<y>,<z>,<tx>,<ty>,<tz>   from anywhere, with a figure as tall as a penguin on the pier and at every stop
## :night behind any of them: dark. Folders of scripts/sea of the game are not needed.
## xvfb-run -a -s "-screen 0 1000x500x24" godot --path . --fixed-fps 30 --audio-driver Dummy -s res://tools/sea/islands_sheet.gd -- /tmp/pictures things harbor harbor:ship

const DIR := "res://assets/models/sea/"
const THINGS: Array[String] = ["barrel", "chest", "bottle", "snowball", "ring", "buoy", "pier", "cross", "wind_swirl", "floe", "parcel", "shovel", "net", "crate"]

var _camera: Camera3D
var _sun: DirectionalLight3D
var _air: Environment
var _sea: MeshInstance3D
var _stage: Node3D
var _data: Dictionary = {}


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	var folder := args[0]
	DirAccess.make_dir_recursive_absolute(folder)
	root.size = Vector2i(1000, 500)
	root.msaa_3d = Viewport.MSAA_2X
	(load("res://scripts/core/shader_warm.gd") as GDScript).call("run")
	if FileAccess.file_exists(DIR + "islands.json"):
		_data = JSON.parse_string(FileAccess.get_file_as_string(DIR + "islands.json"))
	_build()
	for wish: String in args.slice(1):
		var parts := wish.split(":")
		if _stage:
			_stage.free()
		_stage = Node3D.new()
		root.add_child(_stage)
		_light(parts.has("night"))
		var what := parts[1] if parts.size() > 1 and parts[1] != "night" else ""
		_sea.position.y = -4.0 if parts[0] == "coral" else 0.0  # what lies under water is shown without it
		if parts[0] == "things":
			_things()
		else:
			_island(parts[0], what, parts[2] if parts.size() > 2 else "")
		for i in 4:
			await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg("%s/%s.jpg" % [folder, wish.replace(":", "_").replace(",", "_")], 0.92)
		print("%s: %d triangles, %d draw calls" % [wish, _info(RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME), _info(RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME)])
	quit()


func _build() -> void:
	_camera = Camera3D.new()
	_camera.far = 900
	root.add_child(_camera)
	_sun = DirectionalLight3D.new()
	_sun.rotation = Vector3(-0.85, 0.6, 0)
	_sun.light_specular = 0.35
	_sun.shadow_enabled = true
	_sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	_sun.directional_shadow_max_distance = 130.0
	_sun.shadow_opacity = 0.6
	root.add_child(_sun)
	_air = Environment.new()
	_air.background_mode = Environment.BG_COLOR
	_air.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	var world := WorldEnvironment.new()
	world.environment = _air
	root.add_child(world)
	_sea = MeshInstance3D.new()
	var flat := PlaneMesh.new()
	flat.size = Vector2(1600, 1600)
	_sea.mesh = flat
	var look := StandardMaterial3D.new()
	look.roughness = 0.4
	_sea.material_override = look
	root.add_child(_sea)


func _light(night: bool) -> void:
	_air.background_color = Color("#23295e") if night else Color("#a9d8f5")
	_air.ambient_light_color = Color("#7d86d8") if night else Color("#c4dcfa")
	_air.ambient_light_energy = 0.55 if night else 0.6
	_sun.light_color = Color("#a9b8ff") if night else Color("#fff1dc")
	_sun.light_energy = 0.4 if night else 0.8
	(_sea.material_override as StandardMaterial3D).albedo_color = Color("#1f3f86") if night else Color("#35b6cf")


func _model(id: String, at: Vector3, turn := 0.0, parts: Array[String] = []) -> Node3D:
	var model: Node3D = (load(DIR + id + ".glb") as PackedScene).instantiate()
	(load("res://scripts/world/kart/kart_world.gd") as GDScript).call("painted", model)
	model.position = at
	model.rotation.y = turn
	_stage.add_child(model)
	for other: String in parts:
		var node := model.find_child(other, true, false) as Node3D
		if node:
			node.visible = false
	return model


func _things() -> void:
	for i in THINGS.size():
		var id := THINGS[i]
		if not ResourceLoader.exists(DIR + id + ".glb"):
			continue
		var at := Vector3((i % 7 - 3) * 5.0, 0, -6.5 if i < 7 else 1.5)
		if id == "wind_swirl":
			at = Vector3(-11.0, 0, -14.0)
		elif id == "floe":
			at = Vector3(0, 0, 1.0)
		elif id == "cross":
			at = Vector3(-15, 0.1, 1.5)
		elif id == "parcel" or id == "snowball" or id == "shovel":
			at.y = 0.5
		var model := _model(id, at, 0.4 if id != "net" else 1.3)
		if id == "chest":
			(model.find_child("Lid", true, false) as Node3D).rotation.x = -1.2
	_camera.fov = 40
	_camera.position = Vector3(0, 14, 24)
	_camera.look_at(Vector3(0, 0.5, -2.5))


func _figure(at: Vector3, color := Color("#e5433f"), tall := 1.5) -> void:
	var body := MeshInstance3D.new()
	var shape := CapsuleMesh.new()
	shape.radius = tall * 0.35
	shape.height = tall
	body.mesh = shape
	var paint := StandardMaterial3D.new()
	paint.albedo_color = color
	body.material_override = paint
	body.position = at + Vector3.UP * tall / 2
	_stage.add_child(body)


func _point(p: Array) -> Vector3:
	return Vector3(p[0], p[1], p[2])


func _island(id: String, what: String, more: String) -> void:
	var data: Dictionary = _data.get(id, {})
	var radius := float(data.get("radius", 30.0))
	_camera.fov = 60
	if what == "far":
		_model(id, Vector3(-radius * 1.15, 0, 0), 0, ["Low"])
		_model(id, Vector3(radius * 1.15, 0, 0), 0, ["Near"])
		_camera.fov = 40
		_camera.position = Vector3(0, 22, 150)
		_camera.look_at(Vector3(0, 8, 0))
		return
	_model(id, Vector3.ZERO, 0, ["Low"])
	if data.has("pier_top"):
		_figure(_point(data.pier_top))
		for stop: String in data.stops:
			_figure(_point(data.stops[stop]), Color("#ffb52e"))
	if what == "ship":
		var pier: Array = data.get("pier", [0, radius, 0])
		_camera.position = Vector3(float(pier[0]) + 14.0, 10, float(pier[1]) + 60.0)
		_camera.look_at(Vector3(0, 6, 0))
	elif what == "walk":
		var walk: Dictionary = data.walk
		var many := MultiMesh.new()
		many.transform_format = MultiMesh.TRANSFORM_3D
		var dot := BoxMesh.new()
		dot.size = Vector3(0.3, 0.06, 0.3)
		many.mesh = dot
		var places: Array[Vector3] = []
		for i: int in walk.y.size():
			if float(walk.y[i]) > -90.0:
				places.append(Vector3(float(walk.x0) + (i % int(walk.w)) * 0.5, float(walk.y[i]) + 0.1, float(walk.z0) + (i / int(walk.w)) * 0.5))
		many.instance_count = places.size()
		for i in places.size():
			many.set_instance_transform(i, Transform3D(Basis(), places[i]))
		var dots := MultiMeshInstance3D.new()
		dots.multimesh = many
		var pink := StandardMaterial3D.new()
		pink.albedo_color = Color("#ff3fc8")
		pink.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		dots.material_override = pink
		_stage.add_child(dots)
		for spot: Array in data.dig:
			_figure(_point(spot), Color.RED, 2.4)
		for stop: String in data.stops:
			_figure(_point(data.stops[stop]), Color.BLUE, 2.4)
		_camera.position = Vector3(0, 82, 26)
		_camera.look_at(Vector3(0, 0, 3))
	elif what == "look":
		var p := more.split_floats(",")
		_camera.position = Vector3(p[0], p[1], p[2])
		_camera.look_at(Vector3(p[3], p[4], p[5]))
	else:
		_camera.fov = 23
		var out := maxf(maxf(radius, 14.0) * 1.05 + 4.0, float(data.get("height", 5.0)) * 1.25)
		_camera.position = Vector3(out * 0.35, out * 1.75, out * 2.9)
		_camera.look_at(Vector3(0, maxf(out * 0.10, float(data.get("height", 5.0)) * (0.36 if not data.has("stops") else 0.0)), 3))


func _info(what: RenderingServer.ViewportRenderInfo) -> int:
	return RenderingServer.viewport_get_render_info(root.get_viewport_rid(), RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, what)
