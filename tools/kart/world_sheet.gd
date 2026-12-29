extends SceneTree
## Pictures of a kart world as the race shows it: tools/kart/world_sheet.gd -- <id> <folder> [sample ... | cut:<metre of the shortcut> | way:<which, from 0>,<metre> | above | above_near:<x>,<z>,<height> | look:<x>,<y>,<z>,<tx>,<ty>,<tz> | noshadows]
## Writes <folder>/<id>_<place>.png and prints triangles and draw calls of every picture (with the box that stands for the kart; the shadows are not in them).
## Numbers for the whole lap without pictures: count:<step>
## xvfb-run -a -s "-screen 0 1000x450x24" godot --path . --fixed-fps 30 --audio-driver Dummy -s res://tools/kart/world_sheet.gd -- town /tmp/pictures 0 80 160

var _camera: Camera3D
var _kart: MeshInstance3D
var _samples: Array = []
var _cut: Array = []
var _ways: Array = []


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	var id := args[0]
	var folder := args[1]
	var wishes := Array(args.slice(2))
	DirAccess.make_dir_recursive_absolute(folder)
	root.size = Vector2i(1000, 450)
	root.msaa_3d = Viewport.MSAA_2X
	(load("res://scripts/core/shader_warm.gd") as GDScript).call("run")
	var world: Node3D = (load("res://scripts/world/kart/kart_world.gd") as GDScript).new()
	world.set("shadows", not wishes.has("noshadows"))
	wishes.erase("noshadows")
	root.add_child(world)
	world.call("build", id)
	var track: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/models/kart/track_%s.json" % world.get("id")))
	_samples = track.samples
	if track.has("cut"):
		_cut = track.cut.samples
	_ways = track.ways
	_camera = Camera3D.new()
	_camera.fov = 62
	_camera.far = 700
	root.add_child(_camera)
	_kart = MeshInstance3D.new()
	var box := BoxMesh.new()
	box.size = Vector3(1.7, 1.0, 2.5)
	_kart.mesh = box
	var red := StandardMaterial3D.new()
	red.albedo_color = Color("#e5433f")
	_kart.material_override = red
	root.add_child(_kart)
	if wishes.is_empty():
		for k in 8:
			wishes.append(str(k * _samples.size() / 8))
		wishes.append("above")
	for wish: String in wishes:
		if wish.begins_with("count:"):
			await _count(int(wish.get_slice(":", 1)))
			continue
		if wish == "above":
			_camera.position = Vector3(8, 235, 60)
			_camera.look_at(Vector3(8, 0, 0))
		elif wish.begins_with("above_near:"):
			var p := wish.get_slice(":", 1).split_floats(",")
			_camera.position = Vector3(p[0], p[2], p[1] + p[2] * 0.5)
			_camera.look_at(Vector3(p[0], 0, p[1]))
		elif wish.begins_with("cut:"):
			_drive(int(wish.get_slice(":", 1)), _cut)
		elif wish.begins_with("way:"):
			var p := wish.get_slice(":", 1).split(",")
			_drive(int(p[1]), _ways[int(p[0])].samples)
		elif wish.begins_with("look:"):
			var p := wish.get_slice(":", 1).split_floats(",")
			_camera.position = Vector3(p[0], p[1], p[2])
			_camera.look_at(Vector3(p[3], p[4], p[5]))
		else:
			_drive(int(wish))
		for i in 4:
			await process_frame
		await RenderingServer.frame_post_draw
		var name := wish.replace(":", "_").replace(",", "_")
		root.get_texture().get_image().save_png("%s/%s_%s.png" % [folder, id, name])
		print("%s: %s" % [wish, _numbers()])
	quit()


## The kart in the middle of the road at this sample, the camera behind it as in the race.
func _drive(at: int, road := _samples) -> void:
	var p: Array = road[posmod(at, road.size())]
	var here := Vector3(p[0], p[1], p[2])
	var way := Vector3(p[3], 0, p[4]).normalized()
	var ahead: Array = road[mini(at + 9, road.size() - 1) if road != _samples else posmod(at + 9, road.size())]
	_kart.position = here + Vector3.UP * 0.6
	_kart.rotation.y = atan2(way.x, way.z)
	_camera.position = here - way * 6.5 + Vector3.UP * 3.2
	_camera.look_at(Vector3(ahead[0], float(ahead[1]) + 0.9, ahead[2]))


func _count(step: int) -> void:
	var most := Vector2i.ZERO
	for at in range(0, _samples.size(), step):
		_drive(at)
		for i in 3:
			await process_frame
		await RenderingServer.frame_post_draw
		var here := Vector2i(_info(RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME), _info(RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME))
		most = Vector2i(maxi(most.x, here.x), maxi(most.y, here.y))
		print("  at %d: %d triangles, %d draw calls" % [at, here.x, here.y])
	print("most: %d triangles, %d draw calls" % [most.x, most.y])


func _info(what: RenderingServer.ViewportRenderInfo) -> int:
	return RenderingServer.viewport_get_render_info(root.get_viewport_rid(), RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, what)


func _numbers() -> String:
	return "%d triangles, %d draw calls" % [_info(RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME), _info(RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME)]
