extends SceneTree
## Short matches of the computer against itself (the player is driven like the others, but with everything that helps the player):
## godot --headless --path . -s res://tools/floe/match_balance.gd -- <team|solo> <castle|port|candy> [matches] [level]


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var many := int(args[2]) if args.size() > 2 else 6
	var level := float(args[3]) if args.size() > 3 else 0.5
	var species: Array[String] = []
	species.assign(Catalog.RARITY.keys())
	var places := PackedInt32Array()
	for i in many:
		var game := FloeMatch.new(species.slice(0, 8), level, i + 1, args[0], args[1])
		var up := 0.0
		var wet := 0.0
		var stuck := 0
		var seen: Dictionary[Vector3i, int] = {}
		var was: Array[Vector3] = []
		was.resize(8)
		var taken := [0]
		game.got.connect(func(_who: FloeFighter, _what: Dictionary) -> void: taken[0] += 1)
		var begun := Time.get_ticks_usec()
		var steps := 0
		while not game.over and steps < 12000:
			if game.me.state == "play":
				game.me.brain.think(1.0 / 30.0)
			game.step(1.0 / 30.0)
			steps += 1
			for who in game.fighters:
				if who.at.y > 2.6 and who.state == "play":
					up += 1.0
				if who.swims:
					wet += 1.0
				if steps % 150 == 0:
					if who.state == "play" and who.at.distance_to(was[who.index]) < 0.6:
						stuck += 1
					was[who.index] = who.at
		places.append(game.me.place)
		print("match %d: %d s, points %s, mine %d, place %d, %d us per step, high up %d %%, wet %d %%, standing still %d, found %d" % [i, game.time, game.points, game.me.knocked, game.me.place,
			(Time.get_ticks_usec() - begun) / steps, 100.0 * up / steps / 8, 100.0 * wet / steps / 8, stuck, taken[0]])
		game.close()
	print("places ", places)
	quit()
