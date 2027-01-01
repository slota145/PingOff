extends SceneTree
## All models of the city whose names begin with something, in rows: tools/hero/sheet.gd -- <file.png> <beginning ...> [turn=<degrees>] [wide=<metres>]
## xvfb-run -a -s "-screen 0 1600x900x24" godot --path . --resolution 1600x900 --audio-driver Dummy -s res://tools/hero/sheet.gd -- /tmp/a.png h_

const DIR := "res://assets/models/city/"


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	root.msaa_3d = Viewport.MSAA_4X
	(load("res://scripts/core/shader_warm.gd") as GDScript).call("run")
	var turn := 25.0
	var starts: Array[String] = []
	for arg in args.slice(1):
		if arg.begins_with("turn="):
			turn = float(arg.substr(5))
		else:
			starts.append(arg)
	var names: Array[String] = []
	for start in starts:
		for file in DirAccess.get_files_at(DIR):
			var id := file.get_basename()
			if file.ends_with(".glb.import") and id.get_basename().begins_with(start) and not id.get_basename() in names:
				names.append(id.get_basename())
	var air := Environment.new()
	air.background_mode = Environment.BG_COLOR
	air.background_color = Color("#dfe5ec")
	air.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	air.ambient_light_color = Color("#c3d8f5")
	air.ambient_light_energy = 0.65
	var world := WorldEnvironment.new()
	world.environment = air
	root.add_child(world)
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(-0.85, 0.7, 0)
	sun.light_color = Color("#fff0d8")
	sun.light_energy = 0.85
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 900.0
	root.add_child(sun)
	var kit := load("res://scripts/world/hero/city_kit.gd") as GDScript
	var columns := ceili(sqrt(names.size() * 1.9))
	var x := 0.0
	var y := 0.0
	var row := 0.0
	var wide := 0.0
	var tall := 0.0
	var i := 0
	for id in names:  # every row stands in front of the one before it, lower in the picture
		var model: Node3D = kit.call("make", id)
		model.rotation.y = deg_to_rad(turn)
		root.add_child(model)
		var size: Array = kit.call("numbers", id).size
		var broad: float = maxf(size[0], size[2]) * 1.25
		model.position = Vector3(x + broad / 2.0, -y, 0)
		model.set_meta("row", y)
		x += broad + 1.0 * broad * 0.08
		row = maxf(row, float(size[1]) + broad * 0.35)
		wide = maxf(wide, x)
		i += 1
		if i % columns == 0 or i == names.size():
			for one in root.get_children():
				if one is Node3D and one.has_meta("row") and is_equal_approx(one.get_meta("row"), y):
					(one as Node3D).position.y = -y - row
			y += row * 1.08
			row = 0.0
			x = 0.0
	tall = y
	var camera := Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = maxf(tall * 1.06, wide * 1.04 * root.size.y / root.size.x)
	camera.far = 2000.0
	root.add_child(camera)
	var middle := Vector3(wide / 2.0, -tall / 2.0, 0)
	camera.position = middle + Vector3(0, 250, 900)
	camera.look_at(middle)
	for k in 6:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(args[0])
	print(names.size(), " models")
	quit()
