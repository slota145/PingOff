extends SceneTree
## Many matches played by the computer without pictures: tools/football/balance.gd -- [matches] [level]. Our side is the computer, too.


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var count := int(args[0]) if args.size() > 0 else 20
	var levels: Array[float] = [0.0, 0.5, 1.0]
	if args.size() > 1:
		levels = [float(args[1])]
	for level in levels:
		var won := 0
		var sum := [0, 0]
		var notes := {}
		var long := 0.0
		for n in count:
			var game := FootballRound.new()
			var where: String = ["snow", "aurora", "candy", "pirate"][n % 4]
			game.set_up(["kaniek", "chick", "rainbow"], ["pirate", "ninja", "husky"], where, level, 100 + n)
			var note := func(what: String) -> void: notes[what] = int(notes.get(what, 0)) + 1
			game.kicked.connect(func(who: FootballPlayer, what: String) -> void: note.call(what + str(who.team)))
			game.saved.connect(func(team: int, caught: bool, _s: String) -> void: note.call("save%d%s" % [team, "+" if caught else ""]))
			game.scored.connect(func(team: int, _by: FootballPlayer, shot: String) -> void: note.call("goal%d%s" % [team, "*" if shot != "" else ""]))
			game.picked.connect(func(who: FootballPlayer, _w: String) -> void: note.call("gift%d" % who.team))
			game.stolen.connect(func(by: FootballPlayer, _f: FootballPlayer) -> void: note.call("steal%d" % by.team))
			var steps := 0
			while game.phase != "over" and steps < 30000:
				game.me().brain.think(1.0 / 30.0)
				game.step(1.0 / 30.0)
				steps += 1
				if not is_finite(game.ball.x) or absf(game.ball.x) > 12.0 or absf(game.ball.y) > 6.2:
					print("the ball is out: ", game.ball, " ", game.phase)
					break
			if steps >= 30000:
				print("never ends ", where)
			long += steps / 30.0
			won += int(game.goals[0] > game.goals[1])
			sum[0] += game.goals[0]
			sum[1] += game.goals[1]
		notes.sort()
		var each := {}
		for what: String in notes:
			each[what] = snappedf(float(notes[what]) / count, 0.1)
		print("level %.1f: won %d of %d, goals %.1f : %.1f, %.0f s\n  %s" % [level, won, count, float(sum[0]) / count, float(sum[1]) / count, long / count, each])
	quit()
