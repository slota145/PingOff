extends SceneTree
## Battles at sea played by the computer: how often and how quickly the player wins. godot --headless --path . -s res://tools/sea/balance.gd [-- skill 0..1 [kind,kind...]]
## A small child fires seldom (0.3), a good player as soon as the guns are loaded (1).


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	for skill: float in ([float(args[0])] if not args.is_empty() else [0.3, 1.0]):
		for pair: Array in [["boat", ["kaniek", "chick", "blue"]], ["galleon", ["pirate", "viking", "chef", "gentoo", "propeller"]], ["royal", ["pirate", "viking", "chef", "gentoo", "propeller", "bee"]]]:
			for kind: String in (args[1].split(",") if args.size() > 1 else PackedStringArray(["gull", "crab", "walrus", "bear", "fox", "octopus"])):
				for level: float in [0.0, 0.5, 1.0]:
					var wins := 0
					var time := 0.0
					var snow := 0.0
					var count := 6
					for k in count:
						var out := _duel(kind, pair[0], pair[1], level, k + 3, skill)
						wins += int(out.win)
						time += out.time / count
						snow += out.snow / count
					print("skill %.1f  %-8s %-8s level %.1f: %d/%d  %3.0f s  snow %.2f" % [skill, pair[0], kind, level, wins, count, time, snow])
	quit()


func _duel(kind: String, ship: String, crew: Array, level: float, seed_: int, skill: float) -> Dictionary:
	var trip: RefCounted = load("res://scripts/world/sea/sea_voyage.gd").new(ship, crew, {"level": level}, seed_)
	for one: RefCounted in trip.rivals.duplicate():
		if one.kind != kind or trip.rivals.size() > 1 and trip.rivals.any(func(other: RefCounted) -> bool: return other.kind == kind and other.id < one.id):
			trip.rivals.erase(one)
	var foe: RefCounted = trip.rivals[0]
	trip.me.at = Vector2(60, 200)
	foe.at = Vector2(95, 200)
	foe.home = foe.at
	var end := []
	trip.won.connect(func(_one: RefCounted) -> void: end.append(true))
	trip.lost.connect(func(_one: RefCounted) -> void: end.append(false))
	trip.mate = true
	var i := 0
	while end.is_empty() and i < 30 * 240:
		i += 1
		trip.course = foe.at + (trip.me.at - foe.at).normalized().rotated(0.5) * 26.0
		if trip.me.loaded >= 1.0 and trip.random.randf() < 0.03 + 0.3 * skill * skill:
			trip.fire()
		trip.step(1.0 / 30.0)
	return {"win": not end.is_empty() and end[0], "time": i / 30.0, "snow": trip.me.covered()}
