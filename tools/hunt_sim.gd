extends RefCounted
## The work of hunt_balance.gd (its own file: autoloads exist only after the start).

const STEP := 1.0 / 30.0


## Runs to the nearest penguin of another team it can walk to, taps now and then; does not aim, hide or go for fish on purpose unless one is near.
class Child:
	var little := false
	var dream := 0.0
	var tap := 1.0
	var way := PackedVector2Array()
	var think := 0.0
	var step := 0

	func play(battle: BattleRound, delta: float) -> void:
		var who := battle.fighters[0]
		if not who.playing():
			return
		think -= delta
		if think <= 0.0:
			think = 0.5
			var best := who.at
			var least := INF
			if battle.heist:  # to the other safe, unless somebody stands in the way
				var safe := battle.heist.other(0)
				if battle.target(who, 3.0) == null:
					least = 0.0
					best = battle.arena.keep(safe.at + Vector2(-1, 0) * clampf(who.reach * 0.6, 1.7, 5.0), 0.5)
			if battle.boss:  # to him, off the red places when it is awake
				least = 0.0
				var out := (who.at - battle.boss.at).normalized().rotated(randf_range(-0.5, 0.5))
				best = battle.arena.keep(battle.boss.at + out * clampf(who.reach * 0.7 + 0.8, 2.0, 5.0), 0.5)
				if battle.boss.risky(who.at, 2.0) and randf() < (0.45 if little else 0.8):
					best = battle.boss.refuge(who.at)
			if battle.royal:
				if not battle.royal.inside(who.at, 0.0 if little else 1.0):  # a child runs when it snows on its head
					way = battle.arena.way(who.at, battle.royal.calm(who.at, 3.5))
					step = 1
					dream = 0.0
					return
				var star := battle.royal.star_near(who.at, 5.0)
				var crate := battle.royal.crate_near(who.at, 7.0)
				if star:
					least = 0.0
					best = star.at
				elif crate and battle.royal.inside(crate.at, 1.0):
					least = 4.0
					best = battle.arena.keep(crate.at + (who.at - crate.at).normalized() * maxf(1.1, who.reach * 0.6), 0.5)
			for one in battle.fishes:
				if one.lying() and one.at.distance_to(who.at) < 5.0 and one.at.distance_to(who.at) < least:
					least = one.at.distance_to(who.at)
					best = one.at
			if least == INF or battle.royal and least == 4.0 and battle.target(who, 5.0):
				least = INF
				for other in battle.fighters:
					if other.team != who.team and other.playing() and other.at.distance_to(who.at) < least:
						least = other.at.distance_to(who.at)
						best = other.at
				if least < 3.5:
					best = battle.arena.keep(who.at + Vector2.from_angle(randf() * TAU) * 2.5, 0.5)
			way = battle.arena.way(who.at, best)
			step = 1
		while step < way.size() and who.at.distance_squared_to(way[step]) < 0.16:
			step += 1
		who.want = (way[step] - who.at).normalized() if step < way.size() else Vector2.ZERO
		if little:
			dream -= delta
			if dream < -1.4:
				dream = randf_range(0.8, 2.0)
			if dream > 0.0:
				who.want = Vector2.ZERO
		tap -= delta
		if tap <= 0.0:
			tap = randf_range(1.6, 3.6) if little else randf_range(0.7, 1.6)
			if battle.heist == null and battle.boss == null and battle.target(who, who.reach + 1.0) == null and (battle.royal == null or battle.royal.crate_near(who.at, who.reach) == null):
				return
			if who.gadget.charge >= 1.0 and randf() < 0.5:
				battle.use_gadget(who)
			var aim := battle.easy_aim(who, who.star >= 1.0)
			if who.star >= 1.0:
				battle.use_star(who, aim, aim.length())
			else:
				battle.throw(who, aim, aim.length())


func run(args: PackedStringArray) -> void:
	var modes: Array = Catalog.BATTLE_MODES.keys().filter(func(id: String) -> bool: return id != "fish") if args.size() < 1 or args[0] == "all" else [args[0]]
	var lands: Array = BattleArena.lands() if args.size() < 2 or args[1] == "all" else [BattleArena.FIRST_LAND + BattleArena.LANDS.find(args[1])]
	var rounds := int(args[2]) if args.size() > 2 else 20
	var levels: Array = [0.0, 2.0, 5.0, 8.0] if args.size() < 4 or args[3] == "-" else [float(args[3])]
	var kinds: Array = [args[4] == "little"] if args.size() > 4 else [true, false]
	seed(int(args[5]) if args.size() > 5 else 7)
	for mode: String in modes:
		for level: float in levels:
			for little: bool in kinds:
				_many(mode, lands, rounds, level, little)


func _many(mode: String, lands: Array, rounds: int, level: float, little: bool) -> void:
	var how: Dictionary = Catalog.BATTLE_MODES[mode]
	var places := PackedInt32Array()
	places.resize(how.get("teams", 2))
	var time := 0.0
	var longest := 0.0
	var over := 0
	var falls := 0
	var points := 0
	var pads := [0]
	var cracks := 0
	var steps := 0
	var from := Time.get_ticks_usec()
	for turn in rounds:
		var all: Array = Catalog.THROWS.keys()
		var each: int = how.get("together", 3)
		if not how.has("teams"):
			lands = [int(how.arena)] if how.has("arena") else [1, 2, 3]
		all.shuffle()
		var battle := BattleRound.new(BattleArena.new(lands[turn % lands.size()]), all.slice(0, each), all.slice(each, each * int(how.get("teams", 1 if how.has("arena") else 2))),
			Catalog.battle_skill(level) * float(how.get("ease", 1.0)), Catalog.BATTLE_FRIENDS, true, randi(), [] as Array[int], how.get("together", 0), how.goal)
		battle.launched.connect(func(_who: BattleFighter) -> void: pads[0] += 1)
		var child := Child.new()
		child.little = little
		while not battle.over and battle.time < 240.0:
			child.play(battle, STEP)
			battle.step(STEP)
			steps += 1
		places[0 if battle.boss and battle.boss.beaten else 1 if battle.boss else battle.ranking().find(0) if not battle.heist else 0 if battle.winner == 0 else 1] += 1
		cracks += battle.fighters[0].cracks
		time += battle.time
		longest = maxf(longest, battle.time)
		over += int(battle.overtime)
		falls += battle.fighters[0].falls
		points += battle.fighters[0].points
		battle.close()
	var line := PackedStringArray()
	for count in places:
		line.append("%d%%" % roundi(100.0 * count / rounds))
	print("%-5s level %d %-6s places %s | %.0f s (longest %.0f, overtime %d%%), snowman %.1f, points %.1f, thrown up %.1f, cracks %.1f, step %.2f ms" % [mode, level, "little" if little else "child", " ".join(line), time / rounds, longest,
		roundi(100.0 * over / rounds), float(falls) / rounds, float(points) / rounds, float(pads[0]) / rounds, float(cracks) / rounds, (Time.get_ticks_usec() - from) / 1000.0 / steps])
