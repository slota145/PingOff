extends SceneTree
## What the houses of the building site look like inside: every house half built (its parts pulled apart, seen from above and from below) and with a hole.
## tools/site/inside_sheet.gd -- <picture.png> <built|under|broken> <house ...>

const DIR := "res://assets/models/site/"


func _initialize() -> void:
	_go.call_deferred()


## The bricks in the very middle.
func _middle(model: Node3D, id: String) -> void:
	for one: Dictionary in (load("res://scripts/world/site/site_plans.gd") as GDScript).call("blocks", "t_" + id):
		if one.piece == "b_stuff":
			var bricks: Node3D = (load(DIR + "b_stuff.glb") as PackedScene).instantiate()
			(load("res://scripts/world/kart/kart_world.gd") as GDScript).call("painted", bricks)
			model.add_child(bricks)
			bricks.position = one.at
			for part: MeshInstance3D in bricks.find_children("*", "MeshInstance3D", true, false):
				var paint := (part.get_active_material(0) as BaseMaterial3D).duplicate() as BaseMaterial3D
				paint.albedo_color = one.tint
				part.material_override = paint


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	root.size = Vector2i(1500, 900)
	root.msaa_3d = Viewport.MSAA_2X
	var world := load("res://scripts/world/kart/kart_world.gd") as GDScript
	var stage := Node3D.new()
	root.add_child(stage)
	var sky := WorldEnvironment.new()
	sky.environment = Environment.new()
	sky.environment.background_mode = Environment.BG_COLOR
	sky.environment.background_color = Color("a9d3f0")
	sky.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	sky.environment.ambient_light_color = Color("cfe0ff")
	sky.environment.ambient_light_energy = 0.7
	stage.add_child(sky)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-50, 35, 0)
	stage.add_child(sun)
	var ids := args.slice(2)
	var wide := ceili(sqrt(ids.size() * 1.4))
	for i in ids.size():
		var model: Node3D = (load(DIR + ("c_" if args[1] == "broken" else "t_") + ids[i] + ".glb") as PackedScene).instantiate()
		world.call("painted", model)
		stage.add_child(model)
		@warning_ignore("integer_division")
		model.position = Vector3(i % wide * 11.0, 0, i / wide * 15.0)
		if args[1] != "broken" and ResourceLoader.exists(DIR + "i_" + ids[i] + ".glb"):
			var inner: Node3D = (load(DIR + "i_" + ids[i] + ".glb") as PackedScene).instantiate()
			world.call("painted", inner)
			for part: Node in inner.get_children():
				var home := model.find_child(str(part.name), true, false)
				inner.remove_child(part)
				part.name = "Inner"
				home.add_child(part)
				(part as Node3D).position = Vector3.ZERO
			inner.free()
		if args[1] == "broken":
			_middle(model, ids[i])
			var high := 0.0
			for part: Node in model.get_children():
				high = maxf(high, (part as Node3D).position.y)
			for part: Node in model.get_children():
				var at := (part as Node3D).position
				if at.x > -0.4 and at.z > -0.4 and at.y > 1.7 or at.y > high * 0.72 and at.x > -1.7:
					(part as Node3D).hide()
		else:
			for part: Node in model.find_children("Part*", "Node3D", true, false):
				(part as Node3D).position.y += str(part.name).trim_prefix("Part").to_int() * 2.6
	var camera := Camera3D.new()
	stage.add_child(camera)
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	@warning_ignore("integer_division")
	var mid := Vector3((wide - 1) * 5.5, 4.0 if args[1] == "broken" else 7.0, (ids.size() - 1) / wide * 7.5)
	camera.size = 13.0 + (ids.size() - 1) / wide * (15.0 if args[1] != "broken" else 11.0) + (6.0 if args[1] != "broken" else 0.0)
	camera.far = 300
	camera.look_at_from_position(mid + Vector3(18, -26 if args[1] == "under" else 42, 50), mid)
	for k in 6:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(args[0])
	quit()
