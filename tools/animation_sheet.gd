extends SceneTree
## Draws tricks and stances as rows of 8 moments, to judge the poses:
## xvfb-run godot --path . --fixed-fps 30 -s res://tools/animation_sheet.gd -- <output.png> <species> <what> [what ...]
## what = a trick (hop, signature, ...), a stance (belly, swim, float, nap), idle, walk or run. An ending of a view may follow:
## "hop:side", "walk:back"; without it from the front, a little from the side.

const MOMENTS := 8
const CELL := Vector2i(250, 260)
const VIEWS: Dictionary[String, float] = {"": 0.35, "front": 0.0, "side": 1.45, "back": PI - 0.35}


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var species := args[1]
	var rows := args.slice(2)
	var view := SubViewport.new()
	view.size = CELL
	view.own_world_3d = true
	view.msaa_3d = Viewport.MSAA_4X
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(view)
	var world := WorldEnvironment.new()
	world.environment = Environment.new()
	world.environment.background_mode = Environment.BG_COLOR
	world.environment.background_color = Color("#d9dce3")
	world.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	world.environment.ambient_light_color = Color(0.80, 0.88, 1)
	world.environment.ambient_light_energy = 0.65
	view.add_child(world)
	var sun := DirectionalLight3D.new()
	sun.rotation = Vector3(-0.7, -0.5, 0)
	sun.light_energy = 0.75
	sun.shadow_enabled = true
	view.add_child(sun)
	var ground := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(30, 30)
	var snow := StandardMaterial3D.new()
	snow.albedo_color = Color("#b9cbd8")
	plane.material = snow
	ground.mesh = plane
	view.add_child(ground)
	var camera := Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	view.add_child(camera)

	var sheet := Image.create_empty(CELL.x * MOMENTS, CELL.y * rows.size(), false, Image.FORMAT_RGBA8)
	var script: GDScript = load("res://scripts/world/penguin.gd")
	for row in rows.size():
		var what := rows[row].get_slice(":", 0)
		var angle: float = VIEWS[rows[row].get_slice(":", 1) if ":" in rows[row] else ""]
		var penguin: Node3D = script.new()
		penguin.species = species
		penguin.playful = false
		view.add_child(penguin)
		penguin.rotation.y = angle
		var top: float = maxf(penguin.tall(), 1.3)
		camera.size = top * 1.62
		camera.position = Vector3(0, top * 0.55 + 2.0, 10)
		camera.look_at(Vector3(0, top * 0.55, 0))
		for i in 20:
			await process_frame
		var stance: bool = what in ["belly", "swim", "float", "nap"]
		ground.visible = not what in ["swim", "float"]
		var length := 2.4
		var speed := {"walk": 1.0, "run": 2.4}.get(what, 0.0) as float
		if stance:
			penguin.stance = what
			if what == "nap":
				penguin.eyes = "sleep"
			length = 1.6
			for i in 30:
				await process_frame
		elif speed > 0.0:
			length = 0.7 if speed < 2.0 else 0.4
		elif what != "idle":
			penguin.trick(what)
			length = penguin._move.length if penguin._move else 1.0
		var frames := maxi(MOMENTS, roundi(length * 30.0))
		var taken := 0
		for frame in frames + (60 if speed > 0.0 else 0):
			if speed > 0.0:
				penguin.waddle = 1.0
				penguin.walked += speed / 30.0
				if frame < 60:
					await process_frame
					continue
			await process_frame
			var now := frame - (60 if speed > 0.0 else 0)
			if taken < MOMENTS and now >= roundi((taken + 0.5) * frames / MOMENTS):
				await RenderingServer.frame_post_draw
				var picture := view.get_texture().get_image()
				picture.convert(Image.FORMAT_RGBA8)
				sheet.blit_rect(picture, Rect2i(Vector2i.ZERO, CELL), Vector2i(taken * CELL.x, row * CELL.y))
				taken += 1
		print("%s %s: %.2f s" % [species, what, length])
		view.remove_child(penguin)
		penguin.queue_free()
	DirAccess.make_dir_recursive_absolute(args[0].get_base_dir())
	sheet.save_png(args[0])
	print("saved %s" % args[0])
	quit()
