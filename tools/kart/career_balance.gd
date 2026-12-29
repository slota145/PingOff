extends SceneTree
## Plays the whole career without pictures: tools/kart/career_balance.gd -- [style of balance.gd] [seed] [most races]. Buys the cheapest part whenever there
## are screws for it. Prints every stop: how many races it took, the places, the parts then.


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	var style := args[0] if args.size() > 0 else "child"
	var seed_ := int(args[1]) if args.size() > 1 else 1
	var most := int(args[2]) if args.size() > 2 else 40
	var save := root.get_node("Save")
	save.path = "user://career_balance_%s_%d.json" % [style, seed_]
	var drive: GDScript = load("res://tools/kart/balance.gd")
	var races := 0
	var seasons := int(args[3]) if args.size() > 3 else 1  # so many seasons, one after the other
	var places: Array[int] = []
	var time := 0.0
	while races < most:
		var stop: int = save.career_stop()
		var career: Dictionary = save.kart.career
		if int(career.stars[KartCareer.FINAL]) > 0:
			if int(career.season) >= seasons:
				break
			print("--- season %d done, %d races, %.0f minutes, screws %d" % [career.season, races, time / 60.0, career.screws])
			save.new_season()
			continue
		var fails: int = career.fails
		var at := KartCareer.at(stop, career.season)
		if at.balloons:  # tools/kart/balloon_balance.gd measures these
			save.career_over(stop, 3, [] as Array[int], 0, 3)
			races += 1
			time += 90.0
			continue
		var game := KartRound.new(KartTrack.new(at.track, at.back), _some(["kaniek", "chick", "king", "ninja", "bee", "gentoo", "olek", "ola"], at.duel), _some(["red", "red", "red", "red", "red", "red", "red", "red"], at.duel),
			KartCareer.level(stop, fails, career.season), seed_ * 100 + races)
		game.make_career(stop, fails, career.season)
		for part: String in KartCareer.PARTS:
			game.me.set(part, int(career.parts[part]))
		game.start()
		var t := 0.0
		while not game.me.done() and t < 200.0:
			t += 1.0 / 30.0
			drive.drive(game, style, t)
			game.step(1.0 / 30.0)
		time += t
		places.append(game.me.place)
		game._rank(true)
		var end: Dictionary = save.career_over(stop, game.me.place, game.champion_places(), 0, game.me.screws)
		races += 1
		while save.can_buy_part():
			var best := ""
			for part: String in KartCareer.PARTS:
				if save.part_price(part) > 0 and (best == "" or save.part_price(part) < save.part_price(best)):
					best = part
			save.buy_part(best)
		if end.passed:
			print("%s %2d %-8s %s races %s, %.0f s, parts %s" % [style, stop, str(at.track) + ("<" if at.back else "") + str(at.sky) + (" 1:1" if at.duel else ""), "CHAMPION" if KartCareer.is_champion(stop) else "", places, t, career.parts.values()])
			places.clear()
	print("%s: %d races, %.0f minutes, cups %s, gold %d, waiting %s" % [style, races, time / 60.0, save.kart.career.cups, save.kart.career.gold, places])
	quit()


static func _some(all: Array, duel: bool) -> Array[String]:
	var out: Array[String] = []
	out.assign(all.slice(0, 2) if duel else all)
	return out
