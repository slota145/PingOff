extends SceneTree
## The snowman king against the computer: how long, how often everybody is a snowman and what is thrown.
## godot --headless --path . -s res://tools/floe/boss_balance.gd -- [fights] [level] [lazy: the player only stands about]


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var many := int(args[0]) if args.size() > 0 else 4
	var level := float(args[1]) if args.size() > 1 else 0.5
	var lazy := args.size() > 2
	var species: Array[String] = []
	species.assign(Catalog.RARITY.keys())
	for i in many:
		var game := FloeBoss.new(species.slice(0, 8), level, i + 1, "boss", "boss")
		var count := {"down": 0, "me down": 0, "hurt me": 0, "imps": 0, "popped": 0, "cannon": 0, "dizzy": 0, "weak": 0, "body": 0}
		var by: Array[float] = []
		by.resize(8)
		var acts := {}
		var half := [0.0]
		game.downed.connect(func(who: FloeFighter, _by: FloeFighter) -> void:
			count["down"] += 1
			if who == game.me:
				count["me down"] += 1)
		game.hurt.connect(func(who: FloeFighter, _by: FloeFighter, _much: float) -> void: count["hurt me"] += int(who == game.me))
		game.imp_came.connect(func(_imp: FloeFighter) -> void: count["imps"] += 1)
		game.imp_gone.connect(func(_imp: FloeFighter, _by: FloeFighter) -> void: count["popped"] += 1)
		game.cannon_shot.connect(func(_i: int) -> void: count["cannon"] += 1)
		game.stage_done.connect(func(stage: int) -> void:
			if stage == 1:
				half[0] = game.time)
		game.acted.connect(func(kind: String) -> void: acts[kind] = int(acts.get(kind, 0)) + 1)
		game.king_hit.connect(func(who: FloeFighter, weak: bool, _at: Vector3, much: float) -> void:
			count["weak" if weak else "body"] += 1
			by[who.index] += much)
		var begun := Time.get_ticks_usec()
		var steps := 0
		while not game.over and steps < 9000:
			if game.me.state == "play" and not lazy:
				game.me.brain.think(1.0 / 30.0)
			game.step(1.0 / 30.0)
			steps += 1
		print("fight %d: %d s (armour %d s), place %d, king %d %%, %d us a step, %s, %s, by %s" % [i, game.time, half[0], game.me.place, 100.0 * game.power(), (Time.get_ticks_usec() - begun) / steps, count, acts,
			by.map(func(x: float) -> int: return int(x))])
		game.close()
	quit()
