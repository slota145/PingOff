extends SceneTree
## Pictures of the empty city of the heroes: tools/hero/town_sheet.gd -- <folder> x,y,z:x,y,z ... (the eye and what it looks at; no eye = some fixed ones)

const VIEWS: Array[String] = ["-100,75,170:20,30,-60", "0,3,42:0,25,-80", "-84,6,-20:-84,8,-120", "40,60,420:0,30,0", "0,240,300:0,0,-20", "70,14,300:-30,20,100"]


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	DirAccess.make_dir_recursive_absolute(args[0])
	root.msaa_3d = Viewport.MSAA_2X
	(load("res://scripts/core/shader_warm.gd") as GDScript).call("run")
	var t := Time.get_ticks_msec()
	var town: Node3D = (load("res://scripts/world/hero/hero_town.gd") as GDScript).new()
	root.add_child(town)
	town.call("build", (load("res://scripts/world/hero/hero_city.gd") as GDScript).new())
	print("built in ", Time.get_ticks_msec() - t, " ms")
	var camera := Camera3D.new()
	camera.fov = 62.0
	camera.far = 1200.0
	root.add_child(camera)
	var n := 0
	for view: String in args.slice(1) if args.size() > 1 else VIEWS:
		var p := view.split(":")
		var a := p[0].split_floats(",")
		var b := p[1].split_floats(",")
		camera.position = Vector3(a[0], a[1], a[2])
		camera.look_at(Vector3(b[0], b[1], b[2]))
		town.call("follow", camera.position)
		for i in 3:
			await process_frame
		await RenderingServer.frame_post_draw
		print(n, ": draws ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), ", triangles ",
				RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
		root.get_texture().get_image().save_png("%s/town_%d.png" % [args[0], n])
		n += 1
	quit()
