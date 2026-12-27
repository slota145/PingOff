extends SceneTree
## Pictures of a run while the computer plays: tools/flock/shots.gd -- <folder> <first land 0..3> <finale 0 tower, 1 walrus> <seconds of the run ...>
## "end" instead of a second: pictures of the finale; "start": the choice of the penguin.
## xvfb-run -a -s "-screen 0 1280x720x24" godot --path . --fixed-fps 30 --audio-driver Dummy -s res://tools/flock/shots.gd -- /tmp/p 0 0 start 5 20 60 end


func _initialize() -> void:
	_go.call_deferred()


func _shot(file: String) -> void:
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(file)


## Quickly to a moment of the run: only the rules, no pictures.
func _skip(scene: Node3D, until: float) -> void:
	var run: RefCounted = scene.get("run")
	var brain: RefCounted = scene.get("brain")
	while float(run.get("time")) < until and not run.get("over"):
		brain.call("lead", run, 1.0 / 30.0)
		run.call("step", 1.0 / 30.0)
	for i in 20:
		scene.call("_see", 1.0)


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	DirAccess.make_dir_recursive_absolute(args[0])
	root.size = Vector2i(1280, 720)
	for i in 3:
		await process_frame
	var save: Node = root.get_node("Save")
	save.set("path", "user://flock_shots.save")
	var known: Array[String] = ["kaniek", "king", "chick", "gentoo", "rockhopper", "fairy", "pirate", "wizard", "macaroni", "viking"]
	save.set("penguins", known.filter(func(who: String) -> bool: return ResourceLoader.exists("res://assets/models/penguin_%s.glb" % who)))
	var record: Dictionary = save.get("flock")
	record.runs = int(args[2])
	record.best = 57
	var script: GDScript = load("res://scripts/world/flock.gd")
	script.set("first_land", int(args[1]))
	seed(5)
	var scene: Node3D = (load("res://scenes/flock.tscn") as PackedScene).instantiate()
	root.add_child(scene)
	for i in 12:
		await process_frame
	scene.set("robot", true)
	for wish: String in args.slice(3):
		print(wish, " at ", Time.get_ticks_msec(), " ms")
		if wish == "start":
			await _shot("%s/start.png" % args[0])
			continue
		scene.call("start")
		var run: RefCounted = scene.get("run")
		if wish != "end":
			_skip(scene, float(wish) - float(OS.get_environment("LEAD") if OS.has_environment("LEAD") else "1"))
			while float(run.get("time")) < float(wish):
				await process_frame
			print(wish, " s: ", run.call("count"), " penguins, ", run.get("coins"), " coins, ", int(run.get("s")), " m, draws ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), ", triangles ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
			await _shot("%s/run_%03d.png" % [args[0], int(wish)])
			continue
		_skip(scene, 9999.0)
		for k in 9:
			RenderingServer.render_loop_enabled = false  # needs --fixed-fps
			for i in 34:
				await process_frame
			RenderingServer.render_loop_enabled = true
			for i in 6:
				await process_frame
			await _shot("%s/end_%d.png" % [args[0], k])
	print("ended ", Time.get_ticks_msec())
	quit()
