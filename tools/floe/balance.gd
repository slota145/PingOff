extends SceneTree
## Whole matches without a picture: how long, who wins, how often the "player" (a computer with the skill of a beginner) comes where, how much time one
## step takes. godot --headless --path . -s res://tools/floe/balance.gd -- [matches] [level] [penguins in a team: 2 or 3] [first seed]


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var many := int(args[0]) if args.size() > 0 else 6
	var level := float(args[1]) if args.size() > 1 else 0.1
	var species: Array[String] = []
	for one: String in Catalog.RARITY:
		species.append(one)
	var pals := int(args[2]) if args.size() > 2 else 2
	var first := int(args[3]) if args.size() > 3 else 1
	var places: Array[int] = []
	places.resize(FloeRound.TEAMS[pals])
	for i in many:
		var begun := Time.get_ticks_msec()
		var game := FloeRound.new(species.slice(0, FloeRound.TEAMS[pals] * pals), level, i + first, "last", "", pals)
		var built := Time.get_ticks_msec() - begun
		var counts := {"downed": 0, "helped": 0, "splashed": 0, "bounced": 0, "chests": 0, "shots": 0, "rides": 0, "spouts": 0, "lifts": 0}
		game.rode.connect(func(_a: FloeFighter, on: bool) -> void: counts.rides += int(on))
		game.spouted.connect(func(_a: FloeFighter, _b: bool) -> void: counts.spouts += 1)
		game.lifted.connect(func(_a: FloeFighter) -> void: counts.lifts += 1)
		game.downed.connect(func(_a: FloeFighter, _b: FloeFighter) -> void: counts.downed += 1)
		game.helped.connect(func(_a: FloeFighter, _b: FloeFighter) -> void: counts.helped += 1)
		game.splashed.connect(func(_a: FloeFighter) -> void: counts.splashed += 1)
		game.bounced.connect(func(_a: FloeFighter) -> void: counts.bounced += 1)
		game.chest_opened.connect(func(_i: int) -> void: counts.chests += 1)
		game.shot.connect(func(_a: FloeFighter, _k: String) -> void: counts.shots += 1)
		begun = Time.get_ticks_usec()
		var steps := 0
		var left := []
		while not game.over and game.time < 300.0:
			if game.me.state != "out":  # the computer is the player's thumbs, with everything that makes it easier for the player
				game.me.brain.think(1.0 / 30.0)
			game.step(1.0 / 30.0)
			steps += 1
			if steps % 900 == 0:
				left.append(game.people_left())
		game.close()
		places[clampi(game.me.place - 1, 0, places.size() - 1)] += 1
		print("match %d: built %d ms, %d s, place %d, cubes %d, %d us per step, left every 30 s %s, %s" % [i, built, game.time, game.me.place, game.me.knocked, (Time.get_ticks_usec() - begun) / steps, left, counts])
	print("places ", places)
	quit()
