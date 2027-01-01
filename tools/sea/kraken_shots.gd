extends SceneTree
## Pictures of the Kraken: tools/sea/kraken_shots.gd -- <folder> [ship] [what: some of "map den wake rest slap wave ink barrel deck gun dizzy lift mad beaten five friend call yard", each with :frames:frames...].

var _out := ""


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	_out = args[0]
	var ship := args[1] if args.size() > 1 else "galleon"
	DirAccess.make_dir_recursive_absolute(_out)
	var save := root.get_node("Save")
	save.path = "user://screenshot_kraken_%s_%d.json" % [ship, OS.get_process_id()]
	save.penguins.assign(["pirate", "kaniek", "chef", "blue", "viking", "propeller"])
	save.sea.ships = ["sloop", ship]
	save.sea.ship = ship
	save.sea.crew = ["pirate", "kaniek", "chef", "blue", "viking", "propeller"]
	save.sea.voyage = {"at": [40.0, 175.0, 0.0], "level": 0.0}
	if "call" in args[2]:
		save.sea.kraken = 1
		save.sea.ammo = "kraken"
	seed(4)
	change_scene_to_file("res://scenes/sea.tscn")
	await process_frame
	await process_frame
	var game: Node = current_scene
	game.voyage.random.seed = 5
	game.start()
	var me: RefCounted = game.voyage.me
	var beast: RefCounted = game.voyage.kraken
	for rival: RefCounted in game.voyage.rivals:
		if not "call" in args[2]:
			rival.home = Vector2(-600, -300)
			rival.at = rival.home
	var fights := false
	for wish: String in args[2].split(" "):
		var what := wish.get_slice(":", 0)
		var frames: Array = Array(wish.split(":")).slice(1).map(func(one: String) -> int: return int(one))
		if what == "map":
			game.open_map()
			await _shot("map", 20)
			game.hud.close_window()
			continue
		if what == "den":
			me.at = beast.at + Vector2(-22, -56)
			me.sail = 0.3
			game._jump = true
		elif what == "call":
			var foe: RefCounted = game.voyage.rivals[4]
			foe.at = me.at + me.left() * 30.0 + me.ahead() * 12.0
			foe.yaw = me.yaw
			me.loaded = 1.0
			game.voyage.fire()
		elif what == "wake":
			me.at = beast.at + Vector2(-20, -40)
			game._jump = true
			fights = true
		else:
			if not fights:
				fights = true
				me.at = beast.at + Vector2(-24, -32)
				game.voyage.storm.power = 0.4
				beast.wake(game.voyage)
				beast.time = 1.5
				game._jump = true
				await _skip(70)
			beast._next = 99.0
			me.snow = 0.0
			match what:
				"slap", "wave", "ink", "barrel", "slaps":
					beast.pranks.clear()
					beast.prank(game.voyage, what)
				"deck":
					game.press("steps")
				"gun":
					game.press("steps")
					game._take_gun()
				"wheel":
					game._back_to_wheel()
				"dizzy":
					for k in 8:
						if beast.arms[k].state != "down":
							beast._on_arm(game.voyage, k, beast.arms[k].holds)
				"lift":
					me.snow = me.holds
					beast._after(game.voyage, true, 1.0)
				"mad":
					beast.round_ = 2
					beast._arms_up()
				"beaten":
					beast.round_ = 2
					beast._on_head(game.voyage, 999.0)
				"five":
					while beast.state != "five":
						await process_frame
				"friend":
					while beast.state != "friends":
						beast.five()
						await process_frame
		var i := 0
		for n: int in frames if not frames.is_empty() else [40]:
			await _shot("%s_%d" % [what, i], n)
			i += 1
	print("draws ", root.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME), " triangles ", root.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME))
	quit()


func _skip(frames: int) -> void:
	for i in frames:
		await process_frame


func _shot(what: String, frames: int) -> void:
	await _skip(frames)
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(_out.path_join(what + ".png"))
