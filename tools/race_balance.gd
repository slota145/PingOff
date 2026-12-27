extends SceneTree
## Many races without pictures: who wins, how close they are, how long it takes. The "player" steers like a computer with the given skill and uses powers.
## godot --headless --path . -s res://tools/race_balance.gd -- <races> <player skill 0..1> <level 0..1> [seed]


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var places: Array[int] = [0, 0, 0, 0, 0, 0]
	var spread := 0.0
	var seconds := 0.0
	var counts: Dictionary[String, float] = {}
	var changes := 0.0
	var many := int(args[0])
	for i in many:
		var track := RaceTrack.new()
		track.set_theme(SlideTheme.new())
		track.random.seed = int(args[3]) * 1000 + i if args.size() > 3 else i
		track._phase = Vector3(i, i * 2, i * 3)
		track._plan()
		var race := RaceRound.new(track, ["kaniek", "blue", "king", "chick", "robot", "ola"], float(args[2]), i)
		race.me.skill = float(args[1])
		for what: String in ["hit", "used", "crashed", "opened", "boosted", "guarded"]:
			race.connect(what, func(who: Racer, _b: Variant) -> void: if who.human: counts[what] = counts.get(what, 0.0) + 1.0)
		var seen := [0.0]
		race.overtook.connect(func(who: Racer, other: Racer) -> void: if who.human or other.human: seen[0] += 1.0)
		while not race.me.done() and race.time < 200.0:
			RaceBrain.think(race, race.me, 1.0 / 30.0)
			race.step(1.0 / 30.0)
		places[race.me.place - 1] += 1
		seconds += race.me.time
		changes += seen[0]
		counts["coins"] = counts.get("coins", 0.0) + race.me.coins
		var far := race.racers.map(func(who: Racer) -> float: return who.s)
		spread += absf(far.max() - far.min())
		track.free()
	for what in counts:
		counts[what] = snappedf(counts[what] / many, 0.1)
	print("places %s  %.0f s  from the first to the last %.0f m  player overtakes or is overtaken %.1f times  %s" % [places, seconds / many, spread / many, changes / many, counts])
	quit()
