extends SceneTree
## Pictures of the models of the building site: tools/site/sheet.gd -- <folder> <picture ...>
## A picture = names joined with "+", standing in a row; ":look:<x>,<y>,<z>,<tx>,<ty>,<tz>" behind it = from anywhere, ":near:0.6" = from nearer, ":turn:2.2" = the things turned, ":grid" = with tiles of 1 m under it.
## "house_of_<id>" = an old house of scripts/world/site/site_plans.gd put together.
## xvfb-run -a -s "-screen 0 1000x600x24" godot --path . --fixed-fps 30 --audio-driver Dummy -s res://tools/site/sheet.gd -- /tmp/p b_plain+b_door house_of_shed+house_of_brick t_flats:grid

const DIR := "res://assets/models/site/"
var _camera: Camera3D
var _stage: Node3D


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	DirAccess.make_dir_recursive_absolute(args[0])
	root.size = Vector2i(1000, 600)
	root.msaa_3d = Viewport.MSAA_2X
	(load("res://scripts/core/shader_warm.gd") as GDScript).call("run")
	_camera = Camera3D.new()
	_camera.far = 600
	root.add_child(_camera)
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(-0.95, 0.65, 0)
	sun.light_color = Color("#fff1dc")
	sun.light_energy = 0.8
	sun.light_specular = 0.3
	sun.shadow_enabled = true
	sun.shadow_opacity = 0.6
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sun.directional_shadow_max_distance = 90.0
	root.add_child(sun)
	var air := Environment.new()
	air.background_mode = Environment.BG_COLOR
	air.background_color = Color("#dde3ea")
	air.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	air.ambient_light_color = Color("#c9dcf7")
	air.ambient_light_energy = 0.62
	var world := WorldEnvironment.new()
	world.environment = air
	root.add_child(world)
	for wish: String in args.slice(1):
		var parts := wish.split(":")
		if _stage:
			_stage.free()
		_stage = Node3D.new()
		root.add_child(_stage)
		_show(parts[0].split("+"), parts)
		for i in 3:
			await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg("%s/%s.jpg" % [args[0], wish.replace(":", "_").replace(",", "_").left(80)], 0.92)
	quit()


func _house(id: String) -> Node3D:
	var house := Node3D.new()
	_stage.add_child(house)
	var plans := load("res://scripts/world/site/site_plans.gd") as GDScript
	var box := AABB(Vector3.ZERO, Vector3.ZERO)
	for block: Dictionary in plans.call("blocks", id):
		var path: String = DIR + str(block.piece) + ".glb"
		if not ResourceLoader.exists(path):
			print("missing ", block.piece)
			continue
		var model: Node3D = (load(path) as PackedScene).instantiate()
		(load("res://scripts/world/kart/kart_world.gd") as GDScript).call("painted", model)
		house.add_child(model)
		model.position = block.at
		model.rotation.y = int(block.turn) * PI / 2
		box = box.merge(AABB(Vector3(block.at) - Vector3.ONE * 0.8, Vector3.ONE * 1.6))
		if block.tint != Color.WHITE:
			for part: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
				var paint := (part.get_active_material(0) as BaseMaterial3D).duplicate() as BaseMaterial3D
				paint.albedo_color = block.tint
				part.material_override = paint
	house.set_meta("box", box)
	return house


func _show(names: PackedStringArray, parts: PackedStringArray) -> void:
	var x := 0.0
	var all := AABB()
	for id in names:
		if id.begins_with("house_of_"):  # an old house put together of its blocks
			var house := _house(id.trim_prefix("house_of_"))
			house.position.x = x - house.get_meta("box").position.x
			x += house.get_meta("box").size.x + 1.5
			all = AABB(Vector3(0, 0, -house.get_meta("box").size.z / 2), Vector3(x - 1.5, maxf(all.end.y, house.get_meta("box").size.y), house.get_meta("box").size.z))
			continue
		if not ResourceLoader.exists(DIR + id + ".glb"):
			print("missing ", id)
			continue
		var model: Node3D = (load(DIR + id + ".glb") as PackedScene).instantiate()
		(load("res://scripts/world/kart/kart_world.gd") as GDScript).call("painted", model)
		_stage.add_child(model)
		var size := AABB()
		var count := 0
		var draws := 0
		for part: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
			var here := part.global_transform * part.get_aabb()
			size = here if size.size == Vector3.ZERO else size.merge(here)
			for i in part.mesh.get_surface_count():
				count += (part.mesh.surface_get_arrays(i)[Mesh.ARRAY_INDEX] as PackedInt32Array).size() / 3
				draws += 1
		print("%s: %d triangles, %d surfaces, box %s .. %s, nodes %s" % [id, count, draws, size.position, size.end, ", ".join(model.find_children("*", "Node3D", true, false).map(func(n: Node) -> String: return str(n.name)))])
		if names.size() > 1:
			model.position.x = x - size.position.x
			size.position.x = x
			x += size.size.x + 0.35
		all = size if all.size == Vector3.ZERO else all.merge(size)
	if parts.has("grid"):
		for i in 26:
			for k in 16:
				var tile := MeshInstance3D.new()
				var flat := PlaneMesh.new()
				flat.size = Vector2(0.94, 0.94)
				tile.mesh = flat
				tile.position = Vector3(i + 0.5, 0.02, k + 0.5)
				_stage.add_child(tile)
	if parts.has("turn"):
		for model: Node3D in _stage.get_children():
			model.rotation.y = float(parts[parts.find("turn") + 1])
	var look := parts.find("look")
	_camera.fov = 30
	if look >= 0:
		var p := parts[look + 1].split_floats(",")
		_camera.position = Vector3(p[0], p[1], p[2])
		_camera.look_at(Vector3(p[3], p[4], p[5]))
		return
	var ball := maxf(all.size.length() * 0.5, 0.4)
	var near := float(parts[parts.find("near") + 1]) if parts.has("near") else 1.0
	var way := Vector3(0.42, 0.62, 0.8).normalized()
	_camera.position = all.get_center() + way * ball / sin(deg_to_rad(15.0)) * (0.62 if all.size.x > all.size.y * 2.5 else 0.86) * near
	_camera.look_at(all.get_center())
