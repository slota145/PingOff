extends SceneTree
## How big the crowd gets when the computer plays: tools/flock/balance.gd -- [runs]
## godot --headless --path . -s res://tools/flock/balance.gd -- 12


func _initialize() -> void:
	var runs := int(OS.get_cmdline_user_args()[0]) if not OS.get_cmdline_user_args().is_empty() else 8
	for skill: float in [1.0, 0.5, 0.15, 0.0]:
		var ends: Array[int] = []
		var tops: Array[int] = []
		var money: Array[int] = []
		var lost := 0
		var sum := 0.0
		for i in runs:
			var run := FlockRun.new(FlockRoad.new(i * 71 + 5, i, ["kaniek", "king", "chick", "gentoo", "rockhopper", "fairy", "pirate"]), "kaniek")
			var tally := {"lost": 0}
			run.fell.connect(func(_w: String, _a: Vector2, _i: FlockItem) -> void: tally.lost += 1)
			var brain := FlockBrain.new(skill, i)
			var marks: Array[int] = []
			while not run.over:
				brain.lead(run, 1.0 / 30.0)
				run.step(1.0 / 30.0)
				if marks.size() < int(run.s / 200.0):
					marks.append(run.count())
			ends.append(run.count())
			tops.append(run.best)
			money.append(run.coins)
			lost += int(tally.lost)
			sum += run.time
			if i < 3:
				print("   ", marks)
		print("skill %.2f: end %s  top %s  coins %s  lost %d  seconds %.0f" % [skill, ends, tops, money, lost / runs, sum / runs])
	quit()
