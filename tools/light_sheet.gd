extends SceneTree
## Full penguins next to their light twins (tools/blender/light.py), as big as on the screen of a phone (1080 points high, lens of 70 degrees).
## Four pictures of a species: full, light, full from the back, light from the back. Prints triangles and draw calls.
## xvfb-run godot --path . --fixed-fps 30 -s res://tools/light_sheet.gd -- <folder> [6|15|...] [species ...]     sheets at 6 m and 15 m
## xvfb-run godot --path . --fixed-fps 30 -s res://tools/light_sheet.gd -- measure                              12 walking penguins
## A pose of the penguins: pose=belly, pose=sleep, pose=signature (after the distance).

const HIGH := 1080.0
const LENS := 70.0

var _penguin: GDScript
var _view: SubViewport


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	_penguin = load("res://scripts/world/penguin.gd")
	var args := Array(OS.get_cmdline_user_args())
	if args.is_empty() or args[0] == "measure":
		await _measure()
		quit()
		return
	var folder: String = args.pop_front()
	DirAccess.make_dir_recursive_absolute(folder)
	var ways: Array[float] = []
	var pose := "stand"
	var species: Array[String] = []
	for arg: String in args:
		if arg.is_valid_float():
			ways.append(float(arg))
		elif arg.begins_with("pose="):
			pose = arg.trim_prefix("pose=")
		else:
			species.append(arg)
	if species.is_empty():
		species.assign((load("res://scripts/core/catalog.gd") as GDScript).get_script_constant_map()["RARITY"].keys())
	if ways.is_empty():
		ways = [6.0, 15.0]
	_numbers(species)
	for far in ways:
		var wide := 2 if far < 10.0 else 5
		var page := 8 if far < 10.0 else 45
		for from in range(0, species.size(), page):
			await _sheet("%s/light_%dm_%s%d.png" % [folder, far, "" if pose == "stand" else pose + "_", from / page], species.slice(from, from + page), far, wide, pose)
	quit()


func _new_view(size: Vector2i) -> void:
	if _view:
		_view.free()
	_view = SubViewport.new()
	_view.size = size
	_view.own_world_3d = true
	_view.msaa_3d = Viewport.MSAA_2X
	_view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.disable_3d = true
	root.add_child(_view)
	var world := WorldEnvironment.new()
	world.environment = Environment.new()
	world.environment.background_mode = Environment.BG_COLOR
	world.environment.background_color = Color("#c9d3e0")
	world.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	world.environment.ambient_light_color = Color(0.80, 0.88, 1)
	world.environment.ambient_light_energy = 0.65
	_view.add_child(world)
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(-0.7, -0.5, 0)
	sun.light_energy = 0.75
	_view.add_child(sun)


func _new_penguin(species: String, kind: String) -> Node3D:
	var who: Node3D = _penguin.new()
	who.species = species
	who.playful = false
	who.light = kind == "light"
	who.adaptive = kind == "adaptive"
	_view.add_child(who)
	return who


## Triangles and draw calls of what is seen of a penguin that stands still.
func _count(who: Node3D) -> Vector2i:
	var out := Vector2i.ZERO
	for node: MeshInstance3D in who.find_children("*", "MeshInstance3D", true, false):
		if not node.is_visible_in_tree():
			continue
		for i in node.mesh.get_surface_count():
			var index: PackedInt32Array = node.mesh.surface_get_arrays(i)[Mesh.ARRAY_INDEX]
			out += Vector2i(index.size() / 3, 1)
	return out


func _numbers(species: Array[String]) -> void:
	_new_view(Vector2i(16, 16))
	var sums: Array[Vector2i] = [Vector2i.ZERO, Vector2i.ZERO]
	for what in species:
		var line := "%-12s" % what
		for i in 2:
			var who := _new_penguin(what, ["full", "light"][i])
			who._process(0.001)
			var count := _count(who)
			sums[i] += count
			line += "  %s %5d triangles %2d draw calls" % [["full", "light"][i], count.x, count.y]
			who.free()
		print(line)
	print("on average: full %d triangles %.1f draw calls, light %d triangles %.1f draw calls" % [sums[0].x / species.size(),
		sums[0].y / float(species.size()), sums[1].x / species.size(), sums[1].y / float(species.size())])


func _sheet(path: String, species: Array, far: float, wide: int, pose: String) -> void:
	var scale := HIGH / (2.0 * far * tan(deg_to_rad(LENS) / 2.0))  # points a metre
	var cell := Vector2(1.95, 2.35)
	var rows := ceili(species.size() / float(wide))
	_new_view(Vector2i(Vector2(cell.x * 4 * wide, cell.y * rows) * scale))
	var camera := Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = cell.y * rows
	_view.add_child(camera)
	camera.position = Vector3(cell.x * (4 * wide - 1) / 2.0, camera.size / 2.0 - 0.12, 30)
	RenderingServer.render_loop_enabled = false
	for k in species.size():
		for i in 4:
			var who := _new_penguin(species[k], "full" if i % 2 == 0 else "light")
			who.position = Vector3((k % wide * 4 + i) * cell.x, (rows - 1 - k / wide) * cell.y, 0)
			who.rotation.y = -0.5 if i < 2 else PI - 0.5
			who._time = 0.0
			who._next_blink = 99.0
			who._next_look = 99.0
			who._next_shift = 99.0
			if pose in ["belly", "swim", "float", "nap", "sit", "lie"]:
				who.stance = pose
			elif pose in ["sleep", "happy"]:
				who.eyes = pose
			elif pose != "stand":
				who.trick(pose)
	for i in 24:
		await process_frame
	RenderingServer.render_loop_enabled = true
	for i in 2:
		await process_frame
	await RenderingServer.frame_post_draw
	_view.get_texture().get_image().save_png(path)
	print("saved %s" % path)


# --- 12 penguins walking on a field ---

func _measure() -> void:
	var species: Array = (load("res://scripts/core/catalog.gd") as GDScript).get_script_constant_map()["RARITY"].keys()
	for kind: String in ["full", "adaptive", "light"]:
		_new_view(Vector2i(1600, 720))
		RenderingServer.viewport_set_measure_render_time(_view.get_viewport_rid(), true)
		(_view.get_child(1) as DirectionalLight3D).shadow_enabled = true
		var ground := MeshInstance3D.new()
		ground.mesh = PlaneMesh.new()
		(ground.mesh as PlaneMesh).size = Vector2(80, 80)
		_view.add_child(ground)
		var camera := Camera3D.new()
		camera.fov = LENS
		_view.add_child(camera)
		camera.position = Vector3(0, 2.4, 4.0)
		camera.rotation.x = -0.15
		seed(3)
		var all: Array[Node3D] = []
		for i in 12:
			var who := _new_penguin(species[i * 3 + 1], kind)
			var far: float = [0.0, 3.0, 5.0, 7.0, 9.0, 11.0, 13.0, 15.0, 18.0, 21.0, 25.0, 30.0][i]
			who.position = Vector3((0.0 if i == 0 else (1.0 if i % 2 else -1.0) * (0.8 + far * 0.35)), 0, -far)
			who.rotation.y = randf() * TAU
			who.waddle = 1.0
			who.set_process(false)  # this tool moves the time, to measure it
			all.append(who)
		var spent := 0
		var worst := 0
		var frames := 300
		for frame in frames:
			await process_frame
			for who in all:
				who.position += who.global_basis.z * 1.2 / 60.0 * (1.0 if frame % 120 < 60 else -1.0)
				who.walked += 1.2 / 60.0
			var start := Time.get_ticks_usec()
			for who in all:
				who._process(1.0 / 60.0)
			var took := Time.get_ticks_usec() - start
			spent += took
			worst = maxi(worst, took)
		await RenderingServer.frame_post_draw
		var numbers: Array[int] = []
		for type: int in [RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW]:
			for info: int in [RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME, RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME]:
				numbers.append(RenderingServer.viewport_get_render_info(_view.get_viewport_rid(), type, info))
		print("12 %-8s: picture %6d triangles %3d objects, shadows %6d triangles %3d objects; scripts %4d us a frame (worst %d); drawing, processor %.2f ms" % [kind,
			numbers[0], numbers[1], numbers[2], numbers[3], spent / frames, worst, RenderingServer.viewport_get_measured_render_time_cpu(_view.get_viewport_rid())])
		var calls := 0
		for who in all:
			calls += _count(who).y
		print("            %d surfaces of penguins to draw (the engine counts whole objects above)" % calls)
		await process_frame
		_view.get_texture().get_image().save_png("user://measure_%s.png" % kind)
