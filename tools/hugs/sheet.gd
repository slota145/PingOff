extends SceneTree
## Pictures of the loving snowmen: the crowd through its shader, and the giants in their poses.
## tools/hugs/sheet.gd -- <folder> <picture ...>; a picture: "front", "side", "back", "game", "ids:<id>+<id>..." (big), "giant:<id>:<what>:<seconds>[:<front|side|game|back>]" (what "-" = stands, "walk" = walks)
## xvfb-run -a -s "-screen 0 1280x720x24" godot --path . --fixed-fps 30 --audio-driver Dummy -s res://tools/hugs/sheet.gd -- /tmp/p front game giant:granny:reach:1.2

const IDS := ["plain", "baby", "hat", "fat", "ski", "spring", "flowers", "box", "pot", "sleepy", "wings", "ice"]
const FILE := "res://assets/models/hugs/%s.glb"
var _camera: Camera3D
var _stage: Node3D
var _look: ShaderMaterial


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	DirAccess.make_dir_recursive_absolute(args[0])
	root.size = Vector2i(1280, 720)
	root.msaa_3d = Viewport.MSAA_2X
	(load("res://scripts/core/shader_warm.gd") as GDScript).call("run")
	_look = ShaderMaterial.new()
	_look.shader = load("res://assets/shaders/hugs.gdshader")
	_camera = Camera3D.new()
	root.add_child(_camera)
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(-0.95, 0.65, 0)
	sun.light_color = Color("#fff1dc")
	sun.light_energy = 0.55
	sun.light_specular = 0.3
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 60.0
	root.add_child(sun)
	var air := Environment.new()
	air.background_mode = Environment.BG_COLOR
	air.background_color = Color("#cfe2f3")
	air.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	air.ambient_light_color = Color("#a9ccff")
	air.ambient_light_energy = 0.62
	var world := WorldEnvironment.new()
	world.environment = air
	root.add_child(world)
	var floor_ := MeshInstance3D.new()
	var flat := PlaneMesh.new()
	flat.size = Vector2(80, 80)
	var snow := StandardMaterial3D.new()
	snow.albedo_color = Color("#e6f1fb")
	flat.material = snow
	floor_.mesh = flat
	root.add_child(floor_)
	for wish: String in args.slice(1):
		if _stage:
			_stage.free()
		_stage = Node3D.new()
		root.add_child(_stage)
		var parts := wish.split(":")
		if parts[0] == "giant":
			await _giant(parts)
		else:
			_crowd(parts)
			for i in 3:
				await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s/%s.png" % [args[0], wish.replace(":", "_").replace("+", "_").left(60)])
	quit()


func _many(id: String, places: Array[Transform3D], data: Array[Color]) -> void:
	var node := (load(FILE % ("snowman_" + id)) as PackedScene).instantiate()
	var mesh := (node.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).mesh
	node.free()
	mesh.surface_set_material(0, _look)
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_colors = true  # white: without colours the GL renderer (phones without Vulkan) paints the crowd with its custom data
	many.use_custom_data = true
	many.mesh = mesh
	many.instance_count = places.size()
	var points := PackedFloat32Array()
	for i in places.size():
		var b := places[i].basis
		var o := places[i].origin
		var d := data[i]
		points.append_array([b.x.x, b.y.x, b.z.x, o.x, b.x.y, b.y.y, b.z.y, o.y, b.x.z, b.y.z, b.z.z, o.z, 1.0, 1.0, 1.0, 1.0, d.r, d.g, d.b, d.a])
	var show := MultiMeshInstance3D.new()
	show.multimesh = many
	_stage.add_child(show)
	many.buffer = points


func _crowd(parts: PackedStringArray) -> void:
	var ids: Array = Array(parts[1].split("+")) if parts[0] == "ids" else IDS
	if parts[0] == "game":  # rows: standing, three moments of a hop, hugging, white, frozen
		var poses: Array[Color] = [Color(0, 0, 0, 0), Color(0.5, 1, 0, 0), Color(1.57, 1, 0, 0), Color(2.6, 1, 0.5, 0), Color(3.3, 0.6, 1, 0), Color(1, 0, 0, 0.8), Color(1, 0, 0, -1)]
		for k in ids.size():
			var places: Array[Transform3D] = []
			for i in poses.size():
				places.append(Transform3D(Basis(Vector3.UP, 0.25 * sin(k * 7.0 + i)), Vector3((k - 5.5) * 1.5, 0, (i - 3) * 1.55)))
			_many(ids[k], places, poses)
		_camera.fov = 50
		_camera.position = Vector3(0, 11.0, 8.6)
		_camera.look_at(Vector3(0, 0.3, 0.4))
		var hero: Node3D = (load("res://assets/models/penguin_kaniek.glb") as PackedScene).instantiate()
		hero.position = Vector3(0.75, 0, 0.8)
		_stage.add_child(hero)
		return
	var turn: float = {"side": 1.2, "back": PI}.get(parts[0], 0.0)
	var wide := 6 if ids.size() > 6 else ids.size()
	for k in ids.size():
		_many(ids[k], [Transform3D(Basis(Vector3.UP, turn), Vector3((k % wide - (wide - 1) / 2.0) * 2.0, 0, 0 if k < wide else 2.6))], [Color(0, 0, 0, 0)])
	_camera.fov = 30
	var far := 1.05 * wide * 2.0 if wide < 6 else 15.0
	_camera.position = Vector3(0, far * 0.36, far)
	_camera.look_at(Vector3(0, 0.75 if wide < 6 else 0.3, 0 if wide < 6 else 1.3))


func _giant(parts: PackedStringArray) -> void:
	var giant: Node3D = (load("res://scripts/world/hugs/hugs_giant.gd") as GDScript).new()
	_stage.add_child(giant)
	giant.call("build", parts[1])
	_many("plain", [Transform3D(Basis(), Vector3(3.2, 0, 2.0))], [Color(0, 0, 0, 0)])
	var what := parts[2] if parts.size() > 2 else "-"
	if not what in ["-", "walk"]:
		giant.call("play", what)
	for i in int(float(parts[3]) * 30.0) if parts.size() > 3 else 2:
		giant.call("frame", 1.0 / 30.0, 1.0 if what == "walk" else 0.0)
	for i in 3:
		await process_frame
	var view := parts[4] if parts.size() > 4 else "front"
	_camera.fov = 34
	_camera.position = {"front": Vector3(0, 4.6, 12.5), "side": Vector3(12.0, 4.6, 3.0), "back": Vector3(-3, 5.5, -12.0), "game": Vector3(0, 13.0, 9.5)}[view]
	_camera.look_at(Vector3(0, 2.3, 0))
