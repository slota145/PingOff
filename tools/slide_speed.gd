extends SceneTree
## How the speed of the belly slide looks, and the shot from the cannon, picture after picture on one sheet. Under Vulkan about a minute:
## xvfb-run -a -s "-screen 0 960x540x24" godot --path . --fixed-fps 30 -s res://tools/slide_speed.gd -- <folder> cannon:<climate>[:<frame>,<frame>...] | fast:<climate>[:<m/s>,...]
## <moment>:<climate>[:<0-1>,...] = a great moment for who comes with 165 km/h, at these parts of its way.
## A fourth part, :fast = with turbo through the cannon, too; :left = the calm way of a fork, otherwise through the gate.
## cannon: frames counted from the moment it swallows the penguin. fast: -52 = just after the bang of 52 m/s.


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	root.size = Vector2i(960, 540)
	var save: Node = root.get_node("Save")
	save.path = "user://speed.json"
	for arg in args.slice(1):
		var what := arg.split(":")
		var gun := what[0] == "cannon"
		save.powers = {} as Dictionary[String, int]
		seed(5)
		load("res://scripts/world/slide_track.gd").only = "" if what[0] == "fast" else what[0]
		load("res://scripts/world/slide.gd").first_climate = maxi(0, SlideTheme.ORDER.find(what[1]))
		change_scene_to_file("res://scenes/slide.tscn")
		await process_frame
		await process_frame
		var ride := current_scene
		RenderingServer.render_loop_enabled = false
		ride.start()
		var spot: Dictionary = ride.track.spots[0]
		var other := not gun and what[0] != "fast"
		var last := what[3] if what.size() > 3 else ""
		if other or last == "fast":
			ride.track.quick = 46.0 / lerpf(0.35, 1.0, smoothstep(0.0, 1200.0, spot.from))
		while ride.s < 14.0:
			await process_frame
		ride.s = spot.from - 40.0 if gun or other else 60.0
		if other or last == "fast":
			ride.speed = 46.0
		var stops := Array((what[2] if what.size() > 2 else "3,14,20,27,44,60,71,73,76,80,86,94" if gun else "0.2,0.35,0.5,0.65,0.8,0.95" if other else "24,30,-41,44,-52,54").split(",")).map(func(part: String) -> float: return part.to_float())
		var sheet := Image.create_empty(1920, 540 * ceili(stops.size() / 2.0), false, Image.FORMAT_RGB8)
		var frame := -1
		for i in stops.size():
			var stop: float = stops[i]
			if not gun and not other:
				ride.track.quick = absf(stop) - ride.track.speed_at(ride.s)
				ride.track.quick /= lerpf(0.35, 1.0, smoothstep(0.0, 1200.0, ride.s))
				ride.s = maxf(ride.s, 60.0)
			var there := 0
			while true:
				ride._safe = 1.0
				ride.goal = 1.6 * sin(ride.s * 0.05)
				if what[0] == "fork" and (not ride.moments.now or ride.moments.now.role == "split"):
					ride.goal = -2.0 if last == "left" else 2.0
				await process_frame
				if what[0] == "fork":
					if ride.s > lerpf(spot.from, spot.to, stop):
						break
				elif other:
					if ride.moments.now and ride.moments.q > stop * ride.moments.now.long or not ride.moments.now and ride.s > spot.from + 9.0:
						break
				elif gun:
					if ride.moments.now and ride.moments.q > ride.moments.now._in:
						frame += 1
					if frame >= int(stop):
						break
				else:
					there += int(ride.speed > absf(stop) - 0.8)
					if there > (3 if stop < 0.0 else 16) or ride.moments.now:
						break
			RenderingServer.render_loop_enabled = true
			await process_frame
			await RenderingServer.frame_post_draw
			frame += 1
			var shot := root.get_texture().get_image()
			shot.convert(Image.FORMAT_RGB8)
			if shot.get_size() != Vector2i(960, 540):
				shot.resize(960, 540)
			sheet.blit_rect(shot, Rect2i(0, 0, 960, 540), Vector2i(i % 2 * 960, i / 2 * 540))
			RenderingServer.render_loop_enabled = false
			print("%s %s: %.0f m/s, tier %d, %d draws" % [arg, stop, ride.speed, ride.rush.tier, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)])
		sheet.save_png(args[0].path_join("%s_%s.png" % [what[0], what[1]]))
	quit()
