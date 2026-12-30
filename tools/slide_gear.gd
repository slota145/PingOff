extends SceneTree
## Pictures of what the penguin slides on and of the workshop: godot --path . --fixed-fps 30 -s res://tools/slide_gear.gd -- <folder> [who:<species>] [at:<climate>] <gear>[:<frames>,...] ... | choose:<gear> | end:<gear> | work:<gear> | parts


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var out := args[0]
	DirAccess.make_dir_recursive_absolute(out)
	var save: Node = root.get_node("Save")
	save.path = "user://slide_gear.json"
	save.coins = 1240
	var who := "kaniek"
	var climate := 0
	for arg in args.slice(1):
		if arg.begins_with("who:"):
			who = arg.trim_prefix("who:")
			if not who in save.penguins:
				save.penguins.append(who)
			continue
		if arg.begins_with("at:"):
			climate = SlideTheme.ORDER.find(arg.trim_prefix("at:"))
			continue
		var mode := arg.get_slice(":", 0)
		var id := arg.get_slice(":", 1) if mode in ["choose", "end", "work"] else mode
		seed(6)
		save.slide = {"gear": id if id != "parts" else "tub", "own": ["ring", "tray", "tub", "surf", id], "parts": {"speed": 2, "heart": 2, "coin": 1} if mode in ["work", "parts"] else {}}
		load("res://scripts/world/slide.gd").first_climate = climate
		load("res://scripts/world/slide.gd").favourite = who
		change_scene_to_file("res://scenes/slide.tscn")
		for i in 3:
			await process_frame
		var ride := current_scene
		if mode in ["work", "parts"]:
			ride._hud.open_workshop()
			await process_frame
			if mode == "parts":
				ride._hud._window.page = "parts"
				ride._hud._window._fill()
			elif id != "belly":
				ride._hud._window._on_gear("cloud" if arg.get_slice(":", 2) == "try" else id)
			await _shot(out, arg.replace(":", "_"), 24)
			continue
		if mode == "choose":
			await _shot(out, "choose_" + id, 24)
			continue
		ride.start()
		root.disable_3d = true
		while ride.s < 56.0:
			ride._safe = 9.0
			await process_frame
		if mode == "end":
			ride._finish()
			await _shot(out, "end_" + id, 62)
			continue
		var frames: Array = [20, 62]
		if ":" in arg:
			frames = Array(arg.get_slice(":", 1).split(",")).map(func(t: String) -> int: return int(t))
		else:
			ride.track._ramp(ride.s + 24.0, 0.0, false)
			ride.track._add("snowman", ride.s + 14.0, 1.2)
		var gone := 0
		for f: int in frames:
			while gone < f:
				ride._safe = maxf(ride._safe, 0.1)
				ride.goal = 0.0
				await process_frame
				gone += 1
			await _shot(out, "%s_%s_%03d" % [who, id, f], 0)
	quit()


func _shot(out: String, shot: String, frames: int) -> void:
	for i in frames:
		await process_frame
	root.disable_3d = false
	for i in 2:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out.path_join(shot + ".png"))
	root.disable_3d = true
