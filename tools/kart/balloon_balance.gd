extends SceneTree
## The balloon battle without pictures: how many balloons the player (played by the computer, or lazily) pops and loses.
## godot --headless --path . -s res://tools/kart/balloon_balance.gd -- <arena> [level 0..1] [solo|team] [how many]


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var arena := KartArena.new(args[0] if args.size() > 0 else "snow")
	var level := float(args[1]) if args.size() > 1 else 0.3
	var teams := args.size() > 2 and args[2] == "team"
	var count := int(args[3]) if args.size() > 3 else 12
	for skill: float in [0.0, 0.35, 0.8]:
		var points := 0
		var lost := [0]
		var places := 0
		var all := 0
		var wins := 0
		var ram := [0]
		var turned := 0.0
		var worst := 0.0
		for n in count:
			var game := KartMelee.new(arena, ["kaniek", "chick", "king", "ninja", "bee", "olek", "ola", "gentoo"] as Array[String], ["red", "fish", "egg", "bath", "dino", "donut", "fire", "royal"] as Array[String], level, teams, n)
			game.popped.connect(func(who: KartFighter, by: KartFighter, how: String) -> void:
				lost[0] += int(who == game.me)
				ram[0] += int(by == game.me and how == "ram"))
			game.me.skill = skill
			game.start()
			var from := Time.get_ticks_usec()
			var steps := 0
			while not game.over:
				KartHunter.think(game, game.me, 1.0 / 30.0)
				game.step(1.0 / 30.0)
				steps += 1
				for who in game.fighters:
					if who.at.length() > arena.radius + 1.0 or is_nan(who.at.x):
						print("outside: ", who.at)
			turned += (Time.get_ticks_usec() - from) / 1000.0 / steps
			points += game.me.points
			places += game.me.place
			wins += int(game.me.place == 1)
			for who in game.fighters:
				all += who.points
				worst = maxf(worst, who.points)
		print("skill %.2f: pops %.1f (rams %.1f), loses %.1f, place %.1f, wins %d/%d, others pop %.1f, best ever %d, %.2f ms a step" % [skill, float(points) / count, float(ram[0]) / count, float(lost[0]) / count, float(places) / count, wins, count, float(all - points) / count / 7.0, worst, turned / count])
	quit()
