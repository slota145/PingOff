extends SceneTree
## Pictures for the hug game: tools/hugs/land_sheet.gd -- <folder> <picture ...>
## things = all the things on one sheet; models:<land> = every model of a land in a row; <land>[:<x>,<z>] = the land as the player sees it from there, with a crowd of capsules.
## xvfb-run -a -s "-screen 0 1280x720x24" godot --path . --fixed-fps 30 --audio-driver Dummy -s res://tools/hugs/land_sheet.gd -- /tmp/p things meadow fair:30,12

const DIR := "res://assets/models/hugs/"
var _camera: Camera3D
var _stage: Node3D


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	DirAccess.make_dir_recursive_absolute(args[0])
	root.size = Vector2i(1280, 720)
	root.msaa_3d = Viewport.MSAA_2X
	(load("res://scripts/core/shader_warm.gd") as GDScript).call("run")
	_camera = Camera3D.new()
	root.add_child(_camera)
	for wish: String in args.slice(1):
		if _stage:
			_stage.free()
		_stage = Node3D.new()
		root.add_child(_stage)
		var parts := wish.split(":")
		if parts[0] == "things" or parts[0] == "models":
			_sheet("" if parts[0] == "things" else parts[1] + "_")
		else:
			await _land(parts[0], parts[1].split_floats(",") if parts.size() > 1 else PackedFloat64Array([0.0, 0.0]))
		for i in 4:
			await process_frame
		await RenderingServer.frame_post_draw
		print(wish, ": draws ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), ", triangles ",
				RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), " (with shadows)")
		root.get_texture().get_image().save_png("%s/%s.png" % [args[0], wish.replace(":", "_").replace(",", "_")])
	quit()


func _model(file: String) -> Node3D:
	var model: Node3D = (load(DIR + file) as PackedScene).instantiate()
	(load("res://scripts/world/kart/kart_world.gd") as GDScript).call("painted", model)
	return model


## From the same height above the ground as in the game.
func _sheet(start: String) -> void:
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(-0.95, 0.65, 0)
	sun.light_color = Color("#fff1dc")
	sun.light_energy = 0.8
	sun.shadow_enabled = true
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	_stage.add_child(sun)
	var air := Environment.new()
	air.background_mode = Environment.BG_COLOR
	air.background_color = Color("#dde3ea")
	air.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	air.ambient_light_color = Color("#c9dcf7")
	air.ambient_light_energy = 0.62
	var world := WorldEnvironment.new()
	world.environment = air
	_stage.add_child(world)
	var lands: Array[String] = ["meadow_", "fair_", "candy_", "beach_", "room_", "moon_", "snowman_", "giant_"]
	var x := 0.0
	var z := 0.0
	var row := 0.0
	var wide := 12.5 if start == "" else 26.0
	var most := 0.0
	for file in DirAccess.get_files_at(DIR):
		if not file.ends_with(".glb") or (not file.begins_with(start) if start != "" else lands.any(func(land: String) -> bool: return file.begins_with(land))):
			continue
		var model := _model(file)
		_stage.add_child(model)
		var size := AABB()
		var surfaces := 0
		for part: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
			surfaces += part.mesh.get_surface_count()
			var here := part.global_transform * part.get_aabb()
			size = here if size.size == Vector3.ZERO else size.merge(here)
		if x + size.size.x > wide:
			x = 0.0
			z += row + (0.35 if start == "" else 1.6)
			row = 0.0
		model.position = Vector3(x - size.position.x, maxf(0.0, -size.position.y), z - size.position.z)
		x += size.size.x + (0.35 if start == "" else 0.8)
		most = maxf(most, x)
		row = maxf(row, size.size.z + size.size.y * 0.5)
		if start != "":
			print(file, " box ", size.position, " .. ", size.end, " surfaces ", surfaces)
	z += row
	_camera.fov = 30
	var far := maxf(most / 16.0 * 9.0, z * 0.9) / 2.0 / tan(deg_to_rad(15.0)) * 1.08
	var middle := Vector3(most / 2.0, 0.2, z / 2.0)
	_camera.look_at_from_position(middle + Vector3(0, sin(0.96), cos(0.96)) * far, middle)


func _land(id: String, where: PackedFloat64Array) -> void:
	var field: RefCounted = (load("res://scripts/world/hugs/hugs_field.gd") as GDScript).new(id, 7)
	var land: Node3D = (load("res://scripts/world/hugs/hugs_land.gd") as GDScript).new()
	_stage.add_child(land)
	land.call("build", field)
	var at := Vector2(where[0], where[1])
	land.call("frame", at, 0.1)
	for i in 3:
		await process_frame
	at = field.call("push_out", at, 0.4)
	_camera.fov = 50
	var here := Vector3(at.x, 0, at.y)
	for i in 3:
		await process_frame
	print(id, " alone: draws ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), ", triangles ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
	_camera.look_at_from_position(here + Vector3(0, sin(deg_to_rad(55.0)), cos(deg_to_rad(55.0))) * 13.0, here + Vector3(0, 0.4, 0))
	var penguin: Node3D = (load("res://assets/models/penguin_kaniek.glb") as PackedScene).instantiate()
	penguin.position = here
	_stage.add_child(penguin)
	var body := CapsuleMesh.new()
	body.radius = 0.36
	body.height = 1.2
	var white := StandardMaterial3D.new()
	white.albedo_color = Color("#fbfdff")
	body.material = white
	for i in 40:
		var a := i * 2.4
		var spot := at + Vector2(sin(a) * 1.4, cos(a)) * (3.2 + 0.18 * i)
		if field.call("is_free", spot, 0.4):
			var man := MeshInstance3D.new()
			man.mesh = body
			man.position = Vector3(spot.x, 0.6, spot.y)
			_stage.add_child(man)
	for i in 40:
		land.call("frame", at, 1.0 / 30.0)
	await process_frame
