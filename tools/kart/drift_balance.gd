extends SceneTree
## How long people can drift, without pictures: tools/kart/drift_balance.gd. Three drivers with slow thumbs alone on every track, who hold the drift button
## in every bend: "smooth" moves the wheel a bit, "rough" only knows left, middle and right,
## "hard" pushes the thumb all the way into the bend until the barrier is near. Prints how long the drifts were and which sparks came.

const STEP := 1.0 / 30.0


func _initialize() -> void:
	for style: String in ["smooth", "rough", "hard"]:
		var all := {"drifts": 0, "none": 0, "blue": 0, "gold": 0, "pink": 0, "rub": 0.0, "slide": 0.0, "time": 0.0}
		for id: String in KartShape.TRACKS:
			var glows := [0, 0, 0, 0]
			var random := RandomNumberGenerator.new()
			random.seed = 5
			var race := KartRound.new(KartTrack.new(id), ["kaniek"] as Array[String], ["red"] as Array[String], 0.0, 3)
			race.movers.clear()
			race.start()
			var me := race.me
			me.gas = true
			var think := 0.0
			var top := 0
			var was := 0
			while not me.done() and race.time < 150.0:
				think -= STEP
				if think <= 0.0:
					think = random.randf_range(0.16, 0.3)
					var ahead := race.track.bend_at(me.s + 14.0, me.cut)
					var wish := -(me.u * 0.07 + me.way * 1.7) + random.randf_range(-0.2, 0.2)
					me.steer = clampf(wish, -1.0, 1.0) if style == "smooth" else signf(wish) if absf(wish) > 0.35 else 0.0
					if style == "hard" and me.drift != 0:
						me.steer = me.drift if (me.u + me.speed * 0.5 * me.way) * me.drift < 3.0 else -me.drift
					if me.slip:
						me.slip = race.track.bend_at(me.s + 4.0, me.cut) * me.drift > 0.008 and (me.u + me.speed * 0.4 * me.way) * me.drift < race.track.half_at(me.s, me.cut) - 1.5  # they let go in front of the barrier
					elif absf(ahead) > 0.014:
						me.slip = true
						me.steer = signf(ahead) * maxf(absf(me.steer), 0.5)
				race.step(STEP)
				all.time += STEP
				all.rub += STEP * float(me.rubbing)
				all.slide += STEP * float(me.drift != 0)
				if me.drift != 0:
					top = maxi(top, me.glow())
				elif was != 0:
					glows[top] += 1
					top = 0
				was = me.drift
			all.drifts += glows[0] + glows[1] + glows[2] + glows[3]
			for k in 4:
				all[["none", "blue", "gold", "pink"][k]] += glows[k]
		print("%s: %.0f s for all tracks, at the barrier %.1f%%, sliding %.0f%%, drifts %d: no sparks %d, blue %d, golden %d, pink %d" % [style, all.time, 100.0 * all.rub / all.time, 100.0 * all.slide / all.time, all.drifts, all.none, all.blue, all.gold, all.pink])
	quit()
