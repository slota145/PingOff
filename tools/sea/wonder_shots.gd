extends SceneTree
## Pictures of the surprises and of pirate fame: tools/sea/wonder_shots.gd -- <folder> [ship] [what: some of "dolphins rainbow whirl", each with :frames:frames..., "deck", "fame:<stars>" (the window),
## "medal:<stars>:frames...", "foam:<id>:frames..."].

var _out := ""


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	_out = args[0]
	var ship := args[1] if args.size() > 1 else "galleon"
	DirAccess.make_dir_recursive_absolute(_out)
	var save := root.get_node("Save")
	save.path = "user://screenshot_wonder_%s_%d.json" % [ship, OS.get_process_id()]
	save.penguins.assign(["pirate", "kaniek", "chef", "blue", "viking", "propeller"])
	save.sea.ships = ["sloop", ship]
	save.sea.ship = ship
	save.sea.crew = ["pirate", "kaniek", "chef", "blue", "viking", "propeller"]
	save.sea.voyage = {"at": [-60.0, 200.0, 1.2], "level": 0.0}
	seed(4)
	var wishes := args[2].split(" ")
	if wishes[0].begins_with("fame"):
		save.sea.fame = int(wishes[0].get_slice(":", 1))
		save.sea.medal = save.sea_rank().rank
	change_scene_to_file("res://scenes/sea.tscn")
	await process_frame
	await process_frame
	var game: Node = current_scene
	if wishes[0].begins_with("fame"):
		await _shot("choice", 20)
		game.hud.open_fame()
		await _shot("fame", 20)
		quit()
		return
	game.start()
	var me: RefCounted = game.voyage.me
	var wonders: RefCounted = game.voyage.wonders
	wonders.random.seed = 3
	wonders.waits = 999.0
	game.voyage.kraken.state = "away"
	game.voyage.kraken.waits = 9999.0
	game.voyage.storm.waits = 9999.0
	for rival: RefCounted in game.voyage.rivals:
		rival.home = Vector2(-600, -300)
		rival.at = rival.home
	await _skip(40)
	for wish: String in wishes:
		var what := wish.get_slice(":", 0)
		var parts := Array(wish.split(":")).slice(1)
		if what == "deck":
			game.press("steps")
			continue
		if what == "foam":
			game._foam.set_kind(parts.pop_front())
		elif what == "medal":
			save.sea.fame = int(parts.pop_front())
			save.sea.medal = save.sea_rank().rank - 1
			game._medals = 0.0
		else:
			while not wonders.begin(game.voyage, what):
				me.at = Vector2(-60, 200)
			await _shot(what + "_seen", 75)
			while wonders.state == "there":
				_steer(game, wonders.at)
				await process_frame
		var i := 0
		for n: String in parts if not parts.is_empty() else ["40"]:
			for k in int(n) - 3:
				if what == "dolphins" and not wonders.hoops.is_empty():
					_steer(game, wonders.hoops[0].at)
				await process_frame
			await _shot("%s_%d" % [what, i], 3)
			i += 1
	print("draws ", root.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME), " triangles ", root.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME))
	quit()


func _steer(game: Node, goal: Vector2) -> void:
	if game.state == "sail":
		game.voyage.me.head_for(goal)
		game.hud.pad.steer = game.voyage.me.steer
	else:
		game.course = goal


func _skip(frames: int) -> void:
	for i in frames:
		await process_frame


func _shot(what: String, frames: int) -> void:
	await _skip(frames - 3)
	RenderingServer.render_loop_enabled = true  # only what is saved is drawn (needs --fixed-fps)
	await _skip(3)
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(_out.path_join(what + ".png"))
	RenderingServer.render_loop_enabled = false
