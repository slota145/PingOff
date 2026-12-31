extends SceneTree
## Pictures of the great start and of the speedometer: godot --path . --fixed-fps 30 -s res://tools/slide_start.gd -- <folder> [parts:<start>,<speed>] [at:<climate>]
## choose | count:<frames>,... | dash:<metres>,... | cruise:<metres> | end | parts   (choose:0 = nothing bought)


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var out := args[0]
	DirAccess.make_dir_recursive_absolute(out)
	var save: Node = root.get_node("Save")
	save.path = "user://slide_start.json"
	save.coins = 1240
	var parts := {"start": 3, "speed": 3}
	for arg in args.slice(1):
		var mode := arg.get_slice(":", 0)
		var rest := arg.get_slice(":", 1) if ":" in arg else ""
		if mode == "parts" and rest != "":
			parts = {"start": int(rest.get_slice(",", 0)), "speed": int(rest.get_slice(",", 1))}
			continue
		if mode == "at":
			load("res://scripts/world/slide.gd").first_climate = SlideTheme.ORDER.find(rest)
			continue
		seed(6)
		save.slide = {"gear": "belly", "own": [], "parts": {} if mode == "choose" and rest == "0" else parts.duplicate()}
		change_scene_to_file("res://scenes/slide.tscn")
		for i in 3:
			await process_frame
		var ride := current_scene
		root.disable_3d = true
		match mode:
			"choose":
				await _shot(out, "choose" + rest, 20)
			"parts":
				ride._hud.open_workshop()
				await process_frame
				ride._hud._window.show_part("start")
				await _shot(out, "parts", 24)
			"count", "dash":
				ride.count_down()
				var gone := 0
				for stop: String in rest.split(","):
					while gone < int(stop) if mode == "count" else ride.s < float(stop):
						await process_frame
						gone += 1
					await _shot(out, "%s_%s" % [mode, stop], 0)
			"cruise", "end":
				ride.start()
				while ride.s < (float(rest) if mode == "cruise" else 420.0):
					ride._safe = 9.0
					await process_frame
				if mode == "end":
					ride._finish()
				await _shot(out, mode + rest, 130 if mode == "end" else 0)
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
