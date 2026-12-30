extends SceneTree
## A climate of the slide in eight pictures: on the way to its gate, in the gate, five places inside, and leaving it.
## xvfb-run -a -s "-screen 0 960x540x24" godot --path . --fixed-fps 30 -s res://tools/climate_sheet.gd -- <folder> <climate> [first]
## "at:100,120,...": eight places of your own. "bump": somebody goes home in the last picture. "first": the ride begins here (the hill at the start). "turns": eight turns, high on the bank and low. Prints how many triangles and draw calls the pictures had.


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var id := args[1]
	root.size = Vector2i(960, 540)
	var save: Node = root.get_node("Save")
	save.path = "user://climate_%s.json" % id
	save.penguins.append_array(["blue", "rockhopper", "chick", "beanie", "adelie"])
	seed(5)
	var order: Array[String] = SlideTheme.ORDER
	var first := args.has("first")
	var turns := args.has("turns")
	load("res://scripts/world/slide.gd").first_climate = posmod(order.find(id) - (0 if first else 1), order.size())
	change_scene_to_file("res://scenes/slide.tscn")
	await process_frame
	await process_frame
	var ride := current_scene
	ride.get_node("%Hud").visible = false
	var sheet := Image.create_empty(1920, 2160, false, Image.FORMAT_RGB8)
	var gate: float = SlideTrack.gate(1)
	var places: Array = [gate - 45.0, gate - 7.0, gate + 14.0, gate + 70.0, gate + 130.0, gate + 200.0, gate + 270.0, gate + 317.0]
	if first:
		places = [3.0, 20.0, 45.0, 90.0, 140.0, 200.0, 270.0, 317.0]
	if turns:
		places = []
		var s := gate + 20.0
		while places.size() < 8 and s < gate + 320.0:
			if absf(ride.track.lean(s)) > 0.9:
				places.append(s)
				s += 26.0
			s += 2.0
	for arg in args:
		if arg.begins_with("at:"):  # these metres of the way
			places = Array(arg.trim_prefix("at:").split(",")).map(func(text: String) -> float: return float(text))
	for i in places.size():
		RenderingServer.render_loop_enabled = false  # needs --fixed-fps
		if i > 0 or not first:
			if ride.state == "choose":
				ride.start()
			ride.level = SlideTrack.level(places[i] - 6.0)
			var theme: SlideTheme = ride.track.theme_at(places[i] - 6.0)
			if ride.s < places[i] - 12.0 or ride.s >= places[i]:  # near the last one: just goes on, so that one sees how something moves
				ride.s = places[i] - 12.0
			ride.climate.go(theme)
			ride.climate._part = 0.98
			var bumped := not (args.has("bump") and i == places.size() - 1)
			while ride.s < float(places[i]):
				if not bumped and ride.s > places[i] - 7.0:  # what sits in the obstacles goes home
					bumped = true
					ride._hatch(ride.track.items.filter(func(item: Dictionary) -> bool: return item.s > ride.s + 7.0)[0].node)
				ride._safe = 9.0
				ride.hearts = 3
				if turns:
					ride.goal = signf(ride.track.lean(places[i])) * [3.2, 3.2, 1.8, -2.0][i % 4]
				await process_frame
		else:
			for k in 60:
				await process_frame
		RenderingServer.render_loop_enabled = true
		for k in 3:
			await process_frame
		await RenderingServer.frame_post_draw
		var picture := root.get_texture().get_image()
		picture.convert(Image.FORMAT_RGB8)
		sheet.blit_rect(picture, Rect2i(0, 0, 960, 540), Vector2i(i % 2 * 960, i / 2 * 540))
		print("s %d: %d triangles, %d draws" % [places[i], RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME),
			RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)])
	DirAccess.make_dir_recursive_absolute(args[0])
	sheet.save_png("%s/%s%s.png" % [args[0], id, "_first" if first else "_turns" if turns else ""])
	quit()
