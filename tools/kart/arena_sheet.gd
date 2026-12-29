extends SceneTree
## Pictures of an arena of the balloon battle: tools/kart/arena_sheet.gd -- <id> <folder> [wish ...]
## Wishes: picture (from the front as on docs/references/kart_arenas.jpg), above (straight down), rules (straight down with obstacles red, starts blue, presents yellow,
## coins orange and the ways of the computer white drawn over it), start:<nr> (the camera of the game behind a kart), ramp:<nr> (on top of a ramp), bridge:<nr>,
## at:<x>,<z>,<yaw in degrees>, look:<x>,<y>,<z>,<tx>,<ty>,<tz>, noshadows. Prints triangles and draw calls of every picture.
## xvfb-run -a -s "-screen 0 1280x720x24" godot --path . --fixed-fps 30 --audio-driver Dummy -s res://tools/kart/arena_sheet.gd -- snow /tmp/pictures picture rules start:0

const FILE := "res://assets/models/kart/arena_%s.glb"

var _camera: Camera3D
var _kart: MeshInstance3D
var _data: Dictionary
var _drawn: MeshInstance3D


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	var id := args[0]
	var wishes := Array(args.slice(2))
	DirAccess.make_dir_recursive_absolute(args[1])
	root.size = Vector2i(1280, 720)
	root.msaa_3d = Viewport.MSAA_2X
	(load("res://scripts/core/shader_warm.gd") as GDScript).call("run")
	_data = (JSON.parse_string(FileAccess.get_file_as_string("res://assets/models/kart/arenas.json")) as Dictionary)[id]
	_build(id, not wishes.has("noshadows"))
	wishes.erase("noshadows")
	_camera = Camera3D.new()
	_camera.far = 900
	root.add_child(_camera)
	_kart = MeshInstance3D.new()
	var box := BoxMesh.new()
	box.size = Vector3(1.85, 1.1, 2.9)
	_kart.mesh = box
	var red := StandardMaterial3D.new()
	red.albedo_color = Color("#e5433f")
	_kart.material_override = red
	root.add_child(_kart)
	if wishes.is_empty():
		wishes = ["picture", "above", "rules", "start:0", "start:3", "ramp:0"]
	for wish: String in wishes:
		_wish(wish)
		for i in 5:
			await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s/%s_%s.png" % [args[1], id, wish.replace(":", "_").replace(",", "_")])
		print("%s: %d triangles, %d draws" % [wish, _info(RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME), _info(RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME)])
		if _drawn:
			_drawn.free()
			_drawn = null
	quit()


## The arena in the world of the karts: the same light, sky, sea and moving things.
func _build(id: String, shadows: bool) -> void:
	var world: Node3D = (load("res://scripts/world/kart/kart_world.gd") as GDScript).new()
	world.set("shadows", shadows)
	world.set("data", _data)
	root.add_child(world)
	var model := (load(FILE % id) as PackedScene).instantiate() as Node3D
	world.add_child(model)
	world.call("painted", model)
	for part: GeometryInstance3D in model.find_children("*", "GeometryInstance3D", true, false):
		for flat: String in ["Ground", "Far", "Sea", "Cloth"]:
			if part.name.begins_with(flat):
				part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for step: String in ["_make_glass", "_fill_sea", "_find_movers", "_find_convoys", "_hang_cloth"]:
		world.call(step, model)
	world.call("_air")


func _wish(wish: String) -> void:
	for far: Node3D in root.find_children("Far", "Node3D", true, false):
		far.visible = not wish in ["above", "rules"]  # there may be a ceiling
	_kart.show()
	_camera.projection = Camera3D.PROJECTION_PERSPECTIVE
	_camera.fov = 62
	var word := wish.get_slice(":", 0)
	var p := wish.get_slice(":", 1).split_floats(",") if ":" in wish else PackedFloat64Array()
	match word:
		"picture":
			_kart.hide()
			_camera.fov = 40
			_camera.position = Vector3(0, 66, 122)
			_camera.look_at(Vector3(0, -1, 3))
		"above", "rules":
			_kart.hide()
			_camera.projection = Camera3D.PROJECTION_ORTHOGONAL
			_camera.size = 112
			_camera.position = Vector3(0, 220, 0)
			_camera.rotation = Vector3(-PI / 2, 0, 0)
			if word == "rules":
				_draw_rules()
		"start":
			var start: Array = _data.starts[int(p[0])]
			_drive(start[0], start[1], start[2])
		"ramp", "bridge":
			var ramp: Array = _data["ramps" if word == "ramp" else "bridges"][int(p[0])]
			_drive(ramp[0], ramp[1], ramp[2])
		"at":
			_drive(p[0], p[1], deg_to_rad(p[2]))
		"look":
			_camera.position = Vector3(p[0], p[1], p[2])
			_camera.look_at(Vector3(p[3], p[4], p[5]))


func _drive(x: float, z: float, yaw: float) -> void:
	var here := Vector3(x, _level(x, z), z)
	var way := Vector3(sin(yaw), 0, cos(yaw))
	_kart.position = here + Vector3.UP * 0.65
	_kart.rotation.y = yaw
	_camera.position = here - way * 7.0 + Vector3.UP * 3.5
	_camera.look_at(here + way * 9.0 + Vector3.UP * 0.9)


## The height of the ground between four numbers of the grid.
func _level(x: float, z: float) -> float:
	var size := int(_data.size)
	var i := clampf(x / float(_data.step) + (size - 1) / 2.0, 0.0, size - 1.001)
	var j := clampf(z / float(_data.step) + (size - 1) / 2.0, 0.0, size - 1.001)
	var a := int(i)
	var b := int(j)
	var ground: Array = _data.ground
	return lerpf(lerpf(ground[b * size + a], ground[b * size + a + 1], i - a), lerpf(ground[(b + 1) * size + a], ground[(b + 1) * size + a + 1], i - a), j - b) / 100.0


func _draw_rules() -> void:
	var mesh := ImmediateMesh.new()
	var look := StandardMaterial3D.new()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.vertex_color_use_as_albedo = true
	look.vertex_color_is_srgb = true
	look.no_depth_test = true
	look.cull_mode = BaseMaterial3D.CULL_DISABLED
	mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLES, look)
	for link: Array in _data.links:
		var a := Vector2(_data.nav[link[0]][0], _data.nav[link[0]][1])
		var b := Vector2(_data.nav[link[1]][0], _data.nav[link[1]][1])
		var n := (b - a).normalized().orthogonal() * 0.12
		_shape(mesh, [a - n, b - n, b + n, a + n], Color.BLACK)
	for solid: Array in _data.solids:
		var at := Vector2(solid[1], solid[2])
		var points: Array = []
		if solid[0] == "disc":
			for k in 24:
				points.append(at + Vector2.from_angle(TAU * k / 24) * float(solid[3]))
		else:
			for q: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
				for k in 4:
					var turn := q.angle() + (k - 1.5) / 3.0 * PI / 2
					var u := q * (Vector2(solid[3], solid[4]) - Vector2.ONE * float(solid[7])) + Vector2.from_angle(turn) * float(solid[7])
					points.append(at + Vector2(u.x * cos(solid[5]) + u.y * sin(solid[5]), -u.x * sin(solid[5]) + u.y * cos(solid[5])))
		_shape(mesh, points, Color(0.9, 0.1, 0.1))
	for k in 72:
		var a := Vector2.from_angle(TAU * k / 72) * float(_data.radius)
		var b := Vector2.from_angle(TAU * (k + 1) / 72) * float(_data.radius)
		_shape(mesh, [a, b, b * 1.006, a * 1.006], Color(0.9, 0.1, 0.1))
	for spot: Array in _data.nav:
		_dot(mesh, spot, 0.5, Color.BLACK)
	for spot: Array in _data.coins:
		_dot(mesh, spot, 0.6, Color(1.0, 0.5, 0.0))
	for spot: Array in _data.boxes:
		_dot(mesh, spot, 1.1, Color(1.0, 0.95, 0.0))
	for start: Array in _data.starts:
		var at := Vector2(start[0], start[1])
		var way := Vector2(sin(start[2]), cos(start[2]))
		_shape(mesh, [at - way * 1.5 - way.orthogonal() * 1.2, at + way * 3.0, at - way * 1.5 + way.orthogonal() * 1.2], Color(0.1, 0.2, 1.0))
	mesh.surface_end()
	_drawn = MeshInstance3D.new()
	_drawn.mesh = mesh
	root.add_child(_drawn)


func _dot(mesh: ImmediateMesh, at: Array, radius: float, color: Color) -> void:
	var points: Array = []
	for k in 10:
		points.append(Vector2(at[0], at[1]) + Vector2.from_angle(TAU * k / 10) * radius)
	_shape(mesh, points, color)


func _shape(mesh: ImmediateMesh, points: Array, color: Color) -> void:
	for k in range(1, points.size() - 1):
		for p: Vector2 in [points[0], points[k], points[k + 1]]:
			mesh.surface_set_color(color)
			mesh.surface_add_vertex(Vector3(p.x, 40, p.y))


func _info(what: RenderingServer.ViewportRenderInfo) -> int:
	return RenderingServer.viewport_get_render_info(root.get_viewport_rid(), RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, what)
