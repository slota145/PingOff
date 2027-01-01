extends SceneTree
## Pictures of the shipyard: tools/sea/yard_shots.gd -- <folder> <ship> ["choose to:<place> page:<parts|sail|figure|flag|paint> try:<kind>:<id> wear:<kind>=<id>,... sea"].
## wear = the ship has it on, sea = on the water.


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	DirAccess.make_dir_recursive_absolute(args[0])
	var ship := args[1]
	var save := root.get_node("Save")
	save.path = "user://screenshot_yard_%s_%d.json" % [ship, OS.get_process_id()]
	save.coins = 640
	save.penguins.assign(["pirate", "kaniek", "chef", "blue", "viking", "propeller", "rainbow", "robot", "king"])
	save.sea.ships = ["sloop", ship]
	save.sea.ship = ship
	save.sea.crew = ["pirate", "kaniek", "chef", "blue", "viking", "propeller"]
	save.sea.parts = {"sail": 2, "guns": 5, "hull": 0}
	save.sea.looks = ["sail_bones", "sail_heart", "flag_star", "paint_blue"]
	var wishes := (args[2] if args.size() > 2 else "choose page:parts").split(" ", false)
	for wish in wishes:
		if wish.begins_with("wear:"):
			save.sea.wear[ship] = {}
			for one in wish.trim_prefix("wear:").split(","):
				save.sea.wear[ship][one.get_slice("=", 0)] = one.get_slice("=", 1)
				save.sea.looks.append("%s_%s" % [one.get_slice("=", 0), one.get_slice("=", 1)])
	change_scene_to_file("res://scenes/sea.tscn")
	await process_frame
	await process_frame
	var game: Node = current_scene
	var nr := 0
	for wish in wishes:
		nr += 1
		var path := "%s/%s_%02d.png" % [args[0], ship, nr]
		if wish == "choose":
			await _shot(path, 20)
		elif wish == "sea":
			if is_instance_valid(game.hud._window):
				game.hud.close_window()
			await _wait(4)
			game.start()
			await _shot(path, 130)
			game._look.x = 2.2
			await _shot(path.replace(".png", "b.png"), 25)
		elif wish.begins_with("to:"):  # full sails towards a place of the chart
			if game.state == "choose":
				game.start()
			var place: Vector2 = load("res://scripts/world/sea/sea_chart.gd").at(wish.get_slice(":", 1))
			game.voyage.storm.waits = 9999.0
			game.voyage.me.at = place + Vector2(-8, -75)
			game.voyage.me.yaw = 0.0
			game._jump = true
			for i in 5:
				await _shot(path.replace(".png", "_%d.png" % i), 34)
		elif wish.begins_with("page:") or wish.begins_with("try:"):
			if not game.hud.window_open():
				game.open_yard()
				await _wait(3)
			game.hud._window.open_page(wish.get_slice(":", 1))
			if wish.begins_with("try:"):
				game.hud._window._on_look(wish.get_slice(":", 1), wish.get_slice(":", 2))
			await _shot(path, 14)
	quit()


func _wait(frames: int) -> void:
	for i in frames:
		await process_frame


func _shot(path: String, frames: int) -> void:
	await _wait(frames)
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(path)
