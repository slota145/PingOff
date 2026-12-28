extends SceneTree
## Pictures of a kart race driven by the computer: tools/kart/shots.gd -- <folder> [track] [car] [penguin] [metres between] [seed].

var _out := ""


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	_out = args[0]
	var where := args[1] if args.size() > 1 else "town"
	var car := args[2] if args.size() > 2 else "red"
	var who := args[3] if args.size() > 3 else "kaniek"
	var gap := float(args[4]) if args.size() > 4 else 60.0
	DirAccess.make_dir_recursive_absolute(_out)
	var save := root.get_node("Save")
	save.path = "user://screenshot_kart_%s.json" % where
	save.penguins.assign(["kaniek", "chick", "rainbow", "robot", "pirate", "king", who])
	save.kart.tracks = load("res://scripts/world/kart/kart_shape.gd").TRACKS.keys()
	save.kart.cars = ["fish", "bath", "egg", "donut", "pirate", "dino", "rocket", "fire", "monster", "royal"]
	save.kart.car = car
	save.kart.best = {"town": 1, "dino": 2, "room": 7}
	seed(int(args[5]) if args.size() > 5 else 4)
	change_scene_to_file("res://scenes/kart.tscn")
	await process_frame
	await process_frame
	var game: Node = current_scene
	game.choose(who)
	if where != "town":
		game.choose_track(where)
	await _shot("00_choose", 25)
	game.hud.open_garage()
	await _shot("01_garage", 20)
	game.go_back()
	await process_frame
	game.hud.open_tracks()
	await _shot("01_tracks", 20)
	game.go_back()
	game.robot = true
	game.start()
	await _shot("02_lamps", 58)
	var next := 14.0
	var powers: Array[String] = ["chili", "bubble", "magnet", "rainbow", "giant", "snowball", "fish", "cloud"]
	var i := 0
	while game.state != "card" and i < 6000:
		root.disable_3d = true
		await process_frame
		i += 1
		if game.state == "run" and game.me.s > next:
			next += gap
			if game.me.s > 60.0 and not powers.is_empty():
				game.me.power = powers.pop_front()
				var what: String = game.me.power
				if what == "magnet":
					game.me.steer = 1.0
				game.press()
				await _shot("%04d_%s" % [int(game.me.s), what], 12)
			else:
				await _shot("%04d" % int(game.me.s), 1)
		elif game.state == "finish" and game._age > 1.7 and game._age < 1.74:
			await _shot("90_finish", 0)
	await _shot("99_podium", 75)
	print("place ", game.me.place, " time ", game.me.time, " ", game.result)
	quit()


func _shot(name: String, frames: int) -> void:
	root.disable_3d = true
	for i in frames:
		await process_frame
	root.disable_3d = false
	for i in 2:
		await process_frame
	root.get_texture().get_image().save_png("%s/%s.png" % [_out, name])
