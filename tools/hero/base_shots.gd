extends SceneTree
## Pictures of the base of the heroes (under Vulkan): tools/hero/base_shots.gd -- <folder> [fish=<n>] [helps=<n>] [gems=<n>] [who=<penguin>] <what>[:<frames>] ...
## all, suit-<n>, robot-<n>, shift-<n> (it has changed its shape), mech, list (the penguins for the stage), slide (on the way down), weigh

var scene: Node
var folder := ""
var number := 0
var have := {"fish": 12, "helps": 9, "gems": 25, "who": "kaniek"}


func _initialize() -> void:
	_go.call_deferred()


func _wait(frames: int) -> void:
	for k in frames:
		await process_frame


func _shot(name: String) -> void:
	RenderingServer.render_loop_enabled = true
	await _wait(3)
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_jpg("%s/%02d_%s.jpg" % [folder, number, name.replace(":", "_")], 0.9)
	number += 1
	if "weigh" in name:
		print("triangles ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), " draws ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
	RenderingServer.render_loop_enabled = false


func _open() -> void:
	if is_instance_valid(scene):
		scene.free()
	var save := root.get_node("Save")
	var book := (load("res://scripts/world/hero/hero_book.gd") as GDScript).get_script_constant_map()
	save.set("hero", {"found": (book["FISH"] as Dictionary).keys().slice(0, int(have.fish)), "hero": "captain", "stars": {}, "helps": int(have.helps), "gems": (book["CRYSTALS"] as Dictionary).keys().slice(0, int(have.gems))})
	(save.get("penguins") as Array).assign(["kaniek", "king", "chef", "pirate", "diver", "knight", have.who])
	(load("res://scripts/world/hero.gd") as GDScript).set("favourite", have.who)
	scene = (load("res://scenes/hero_base.tscn") as PackedScene).instantiate()
	root.add_child(scene)
	current_scene = scene


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	folder = args[0]
	DirAccess.make_dir_recursive_absolute(folder)
	root.get_node("Save").set("path", "user://shots.json")
	RenderingServer.render_loop_enabled = false
	for what in args.slice(1):
		if "=" in what:
			have[what.get_slice("=", 0)] = what.get_slice("=", 1)
			continue
		var word := what.get_slice(":", 0)
		var frames := int(what.get_slice(":", 1)) if ":" in what else 40
		_open()
		await _wait(25 if word == "slide" else 90)
		var n := int(word.get_slice("-", 1))
		match word.get_slice("-", 0):
			"suit":
				scene.call("_open", "suit", n)
			"robot":
				scene.call("_open", "robot", n)
			"shift":
				scene.call("_open", "robot", n)
				await _wait(30)
				scene.call("shift", n)
			"mech":
				scene.call("_open", "mech", 0)
			"list":
				scene.get_node("Hud").call("open_list", 1, "king")
		if word != "slide":
			await _wait(frames)
		await _shot(what)
	quit()
