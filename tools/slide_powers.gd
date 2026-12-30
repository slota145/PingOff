extends SceneTree
## Pictures of the powers of the belly slide: xvfb-run ... godot --path . --fixed-fps 30 -s res://tools/slide_powers.gd -- <folder> <power>[:<frames>,<frames>...] ... | shop
## Climates: at:<climate> before the powers. Without frames: five moments and what comes just after the end.


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var out := args[0]
	DirAccess.make_dir_recursive_absolute(out)
	var save: Node = root.get_node("Save")
	save.path = "user://slide_powers.json"
	save.coins = 640
	save.penguins.append_array(["blue", "rockhopper", "chick", "beanie", "adelie"])
	var climate := 0
	for arg in args.slice(1):
		if arg.begins_with("at:"):
			climate = SlideTheme.ORDER.find(arg.trim_prefix("at:"))
			continue
		var what := arg.get_slice(":", 0)
		seed(6)
		save.powers.assign({"heli": 1})
		if what == "shop":
			save.powers.assign({"heli": 2, "magnet": 5, "turbo": 1, "whale": 3})
		else:
			save.powers[what] = 3
		load("res://scripts/world/slide.gd").first_climate = climate
		change_scene_to_file("res://scenes/slide.tscn")
		for i in 3:
			await process_frame
		var ride := current_scene
		if what == "shop":
			ride._hud.open_shop()
			await _shot(out, "shop", 12)
			continue
		if what == "token":  # all of them in a row on the ice
			ride.start()
			var i := 0
			for id: String in SlideTheme.NEW_POWERS:
				ride.track._add(id, 14.0 + 2.0 * (i / 4), -2.7 + 1.8 * (i % 4) + 0.9 * (i / 4), 0.0)
				i += 1
			await _shot(out, "token", 16)
			continue
		ride.start()
		root.disable_3d = true
		while ride.s < 60.0:
			ride._safe = 9.0
			await process_frame
		for i in 3:
			ride.track._add("snowman", ride.s + 26.0 + i * 14.0, [-1.0, 1.6, 0.4][i])
		ride._switch_on(what)
		ride.kit.begin(what, ride.powers[what])
		var frames: Array = [6, 16, 40, 90, 150, -10]
		if ":" in arg:
			frames = Array(arg.get_slice(":", 1).split(",")).map(func(t: String) -> int: return int(t))
		var gone := 0
		for f: int in frames:
			if f < 0:
				while ride.powers[what] > 0.0:
					_steer(ride)
					await process_frame
				gone = 0
				f = -f
			while gone < f:
				_steer(ride)
				await process_frame
				gone += 1
			await _shot(out, "%s_%02d" % [what, frames.find(f if f in frames else -f)], 0)
	quit()


func _steer(ride: Node) -> void:
	ride._safe = maxf(ride._safe, 0.1)
	for item: Dictionary in ride.track.items:
		if item.s > ride.s + 1.0 and item.kind == "coin" and absf(item.h - ride.height) < 1.5 and not item.has("met"):
			ride.goal = item.u
			return


func _shot(out: String, shot: String, frames: int) -> void:
	for i in frames:
		await process_frame
	root.disable_3d = false
	for i in 2:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out.path_join(shot + ".png"))
	root.disable_3d = true
