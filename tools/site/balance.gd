extends SceneTree
## How long every machine needs for every old house (a clumsy driver): godot --headless --path . --audio-driver Dummy -s res://tools/site/balance.gd [-- machine ...]


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var rules: GDScript = load("res://scripts/world/site/site_game.gd")
	var plans: GDScript = load("res://scripts/world/site/site_plans.gd")
	var some := OS.get_cmdline_user_args()
	for kind: String in ["excavator", "dozer", "crane", "jaws", "drill", "tank", "truck", "robot", "vacuum", "monster"]:
		if not some.is_empty() and not kind in some:
			continue
		var line := kind.rpad(12)
		for id: String in plans.HOUSES:
			seed(3)
			var game: Object = rules.new(0)
			game.lots[1].old = id
			game.open()
			var lot: Object = game.lots[1]
			var m: Object = game.machine
			m.change(kind)
			m.at = lot.at + Vector2(0, 14.0 if kind == "tank" else 9.5)
			m.yaw = PI
			var used := 0.0
			var side := 0.0
			while lot.state == "old" and used < 90.0:
				m.held = kind not in ["dozer", "truck", "robot", "vacuum", "monster"]
				var goal: Vector2 = lot.at + Vector2(sin(used * 0.4) * 2.0, 0)
				var off: Vector2 = goal - m.at
				if kind in ["dozer", "truck", "robot", "vacuum", "monster"]:
					m.stick = off.normalized() if fmod(used, 3.2) < 2.2 else Vector2(0.15, 1)
				else:
					m.stick = off.normalized() * 0.6 if m.find(6.4 if kind != "tank" else 18.0, 0.8, 9.0, false) == null else Vector2.ZERO
				for i in 6:
					game.step(1.0 / 30)
				used += 0.2
			line += ("%s %.0f" % [id, used]).rpad(12)
		print(line)
	quit()
