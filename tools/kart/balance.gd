extends SceneTree
## Many kart races without pictures: tools/kart/balance.gd -- [races] [level] [style]. The player: "good" steers like the computer of skill 0.6, "small"
## child: only holds the gas and steers late and roughly.


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var count := int(args[0]) if args.size() > 0 else 12
	var levels: Array[float] = [0.0, 0.5, 1.0]
	if args.size() > 1:
		levels = [float(args[1])]
	var styles: Array[String] = ["good", "child", "small", "none"]
	if args.size() > 2:
		styles = [args[2]]
	for style in styles:
		for level in levels:
			var places := [0, 0, 0, 0, 0, 0, 0, 0]
			var time := 0.0
			var last := 0.0
			var rub := 0.0
			var counts := {}
			for i in count:
				var track := KartTrack.new(KartShape.TRACKS.keys()[i % KartShape.TRACKS.size()])
				var game := KartRound.new(track, ["kaniek", "chick", "king", "ninja", "bee", "gentoo", "olek", "ola"] as Array[String], ["red", "red", "red", "red", "red", "red", "red", "red"] as Array[String], level, i * 7 + 1)
				for one: String in ["boosted", "hit", "used", "rubbed", "coin", "bumped", "lifted", "turned_off"]:
					game.connect(one, func(who: KartRacer, what: Variant = "", _more: Variant = null) -> void:
						if who.human:
							var key := one + (":" + str(what) if what is String and what != "" else "")
							counts[key] = counts.get(key, 0) + 1)
				game.start()
				var t := 0.0
				var hold := 0.0
				while not game.me.done() and t < 300.0:
					t += 1.0 / 30.0
					drive(game, style, t)
					rub += float(game.me.rubbing) / 30.0
					game.step(1.0 / 30.0)
				places[game.me.place - 1] += 1
				time += t / count
				while not game.over and t < 300.0:
					t += 1.0 / 30.0
					game.step(1.0 / 30.0)
				last += t / count
			print("%s level %.1f: places %s, %.0f s, last %.0f s, at the barrier %.1f s" % [style, level, places, time, last, rub / count])
			for key in counts:
				counts[key] = snappedf(counts[key] / float(count), 0.1)
			print("   ", counts)
	quit()


static var _late := 0.0


static func drive(game: KartRound, style: String, t: float) -> void:
	var me := game.me
	me.gas = true
	match style:
		"good":
			KartBrain.think(game, me, 1.0 / 30.0)
		"small", "child":  # looks only now and then; small: all or nothing, child: three positions and a little quicker
			me.slip = false
			if int(t * 30.0) % (8 if style == "small" else 5) == 0:
				var want := game.track.bend_at(me.s + 7.0) * 22.0 - me.u * 0.10 - me.turn * 2.4
				me.steer = _late
				_late = (signf(want) if absf(want) > 0.45 else 0.0) if style == "small" else roundf(clampf(want, -1.0, 1.0) * 2.0) / 2.0  # the thumb is always a moment too late
			if me.power != "" and me.held > 3.0:
				game.press(me)
		"none":
			me.steer = 0.0
