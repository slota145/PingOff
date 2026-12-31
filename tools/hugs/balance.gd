extends SceneTree
## Whole rounds of the hug game without pictures: tools/hugs/balance.gd -- [skill 0..1] [land] [level of the land] [rounds] [bought parts 0..5] [seconds]
## godot --headless --path . -s res://tools/hugs/balance.gd -- 0.2 meadow 0 8


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var skill := float(args[0]) if args.size() > 0 else 0.5
	var land: String = args[1] if args.size() > 1 else "meadow"
	var level := int(args[2]) if args.size() > 2 else 0
	var rounds := int(args[3]) if args.size() > 3 else 6
	var bought := int(args[4]) if args.size() > 4 else 0
	var limit := float(args[5]) if args.size() > 5 else 240.0
	var parts := {}
	for id: String in Catalog.HUGS_PARTS:
		parts[id] = mini(bought, Catalog.HUGS_PARTS[id].size())
	var species := Catalog.THROWS.keys()
	var wins := 0
	var steps := 0
	var spent := 0
	for i in rounds:
		var who: String = species[(i * 7) % species.size()]
		var play := HugsRound.new(who, land, HugsField.new(land, i + 1), level, parts, "king" if i % 3 == 2 else "", i + 1)
		var brain := HugsBrain.new(skill, i + 3)
		var lost: Array[int] = []
		var came := [0.0, 0.0]
		var levels: Array[String] = []
		play.hugged.connect(func(_foe: HugsFoe) -> void: lost.append(int(play.time)))
		play.giant_came.connect(func(_foe: HugsFoe) -> void: came[0] = play.time)
		play.giant_gone.connect(func(_foe: HugsFoe) -> void: came[1] = play.time)
		play.level_came.connect(func() -> void: levels.append(str(int(play.time))))
		var most := 0
		var peak := 0
		while not play.over and play.time < limit:
			brain.lead(play, 1.0 / 30.0)
			var from := Time.get_ticks_usec()
			play.step(1.0 / 30.0)
			var took := Time.get_ticks_usec() - from
			spent += took
			peak = maxi(peak, took)
			steps += 1
			most = maxi(most, play.foes.size())
			if play.calm and play.time > float(came[1]) + 3.0:
				play.go_on()
		if play.giants > 0:
			wins += 1
		print("%s: %d s, %d hugs, level %d, %d coins, hearts lost at %s, giant %d..%d s, most %d, peak %.1f ms, levels at %s, %s %s" % [who, play.time, play.hugs, play.level, play.coins, lost, came[0], came[1], most, peak / 1000.0, " ".join(levels), play.powers, play.boosts])
	print("skill %.1f %s level %d parts %d: the giant beaten in %d of %d; one step %.2f ms" % [skill, land, level, bought, wins, rounds, spent / 1000.0 / maxi(1, steps)])
	quit()
