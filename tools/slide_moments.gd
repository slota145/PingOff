extends SceneTree
## The great moments of the belly slide in pictures, six of each on one sheet; prints triangles and draw calls.
## Under Vulkan one of them takes about a minute.
## xvfb-run -a -s "-screen 0 960x540x24" godot --path . --fixed-fps 30 -s res://tools/slide_moments.gd -- <folder> <kind>[:<climate>[:<power>]] ...
## left = the calm way where the slide forks (otherwise through the gate). away = over the arrows, away from the giant ball (chase); ends = also just before it and after it, at:0.1,0.5 = other places (0..1, at most six).


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var ends := args.has("ends")
	root.size = Vector2i(960, 540)
	var save: Node = root.get_node("Save")
	save.path = "user://moments.json"
	save.penguins.append_array(["blue", "rockhopper", "chick", "beanie", "adelie"])
	var places: Array = []
	for arg in args.slice(1):
		if arg in ["ends", "away", "left"]:
			continue
		if arg.begins_with("at:"):
			places = Array(arg.trim_prefix("at:").split(",")).map(func(part: String) -> float: return part.to_float())
			continue
		var what := arg.split(":")
		seed(5)
		load("res://scripts/world/slide_track.gd").only = what[0]
		load("res://scripts/world/slide.gd").first_climate = maxi(0, SlideTheme.ORDER.find(what[1])) if what.size() > 1 else 0
		change_scene_to_file("res://scenes/slide.tscn")
		await process_frame
		await process_frame
		var ride := current_scene
		var sheet := Image.create_empty(1920, 1620, false, Image.FORMAT_RGB8)
		RenderingServer.render_loop_enabled = false
		ride.start()
		var spot: Dictionary = ride.track.spots[0]
		while ride.s < 14.0:
			await process_frame
		ride.s = spot.from - 45.0
		var parts: Array = [-6.0, 0.02, 0.35, 0.7, 0.97, 6.0] if ends else [0.12, 0.28, 0.42, 0.56, 0.70, 0.86]
		if not places.is_empty():
			parts = places
		for i in parts.size():
			var part: float = parts[i]
			while true:
				ride._safe = 1.0
				ride.goal = 2.4 * sin(ride.s * 0.09)
				if what[0] == "fork" and (not ride.moments.now or ride.moments.now.role == "split"):
					ride.goal = -2.0 if args.has("left") else 2.0
				if args.has("away") and ride.moments.now:
					ride.goal = 0.0
					for spot_: Vector2 in ride.moments.now.arrows:
						if spot_.x > ride.moments.q - 1.0:
							ride.goal = spot_.y
							break
				if i == 0 and what.size() > 2 and ride.s > spot.from - 25.0 and ride.powers[what[2]] <= 0.0:
					ride._full[what[2]] = 5.0
					ride.powers[what[2]] = 5.0
					ride.kit.begin(what[2], 5.0)
				await process_frame
				if part < 0.0 and ride.s > spot.from + part or part > 1.0 and ride.s > spot.to + part:
					break
				if part >= 0.0 and part <= 1.0 and (ride.moments.now and (ride.s >= lerpf(spot.from, spot.to, part) if what[0] == "fork" else ride.moments.q >= ride.moments.now.long * part) or ride.s > spot.to):
					break
			RenderingServer.render_loop_enabled = true
			await process_frame
			await RenderingServer.frame_post_draw
			var shot := root.get_texture().get_image()
			shot.convert(Image.FORMAT_RGB8)
			sheet.blit_rect(shot, Rect2i(0, 0, 960, 540), Vector2i(i % 2 * 960, i / 2 * 540))
			print(arg, " ", part, ": ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), " triangles, ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), " draws, fps speed ", snappedf(ride.speed, 0.1))
			RenderingServer.render_loop_enabled = false
		sheet.save_png(args[0].path_join(arg.replace(":", "_") + ("_left" if args.has("left") else "") + ".png"))
		RenderingServer.render_loop_enabled = true
	quit()
