extends SceneTree
## How long the second roads take beside the main one: tools/kart/ways_balance.gd -- [tracks ...]. Prints for KartShape.WAYS what "quick" has to be: [forwards, the other way round].

const STEP := 1.0 / 30.0


func _initialize() -> void:
	var only := OS.get_cmdline_user_args()
	for id: String in KartShape.WAYS:
		if not only.is_empty() and not id in only:
			continue
		for road in range(2, KartShape.WAYS[id].size() + 2):
			var quick: Array[float] = []
			var text := ""
			for back: bool in [false, true]:
				var main := 0.0
				for i in 5:
					main += float(drive(id, back, road, false, i * 7 + 5).time) / 5.0
				var wanted: float = KartTrack.new(id, back).sides[road - 1].quick
				var side := 0.0
				for turn in 5:
					side = 0.0
					for i in 5:
						side += float(drive(id, back, road, true, i * 7 + 5, wanted).time) / 5.0
					if absf(side - main) < 0.06:
						break
					wanted = clampf(wanted * pow(side / main, 1.4), 0.85, 1.5)
				quick.append(snappedf(wanted, 0.01))
				text += " %.1f s (main road %.1f s)" % [side, main]
			print("%s %d quick %s%s" % [id, road - 2, quick, text])
	quit()


## One kart alone past a side road or over it: {time, jerk (metres it was moved suddenly), there (frames on it), rub (frames at its barriers)}
static func drive(id: String, back: bool, road: int, over: bool, race_seed := 5, quick := 0.0) -> Dictionary:
	var race := KartRound.new(KartTrack.new(id, back), ["kaniek"] as Array[String], ["red"] as Array[String], 0.5, race_seed)
	race.start()
	race.movers.clear()
	var me := race.me
	var track := race.track
	var side := track.sides[road - 1]
	if quick > 0.0:
		side.quick = quick
	me.s = maxf(side.from - 25.0, 3.0)
	me.speed = 24.0
	var out := {"time": 0.0, "jerk": 0.0, "there": 0, "rub": 0}
	var old := track.at(me.s, me.u)
	while me.s < side.to + 20.0 and out.time < 25.0:
		me.planned = Vector2i(int(floorf(me.s / track.long)), track.next_side(me.s, 30.0))
		me.sly = over and me.planned.y == road
		me.power = ""
		KartBrain.think(race, me, STEP)
		race.step(STEP)
		out.time += STEP
		out.there += int(me.cut == road)
		out.rub += int(me.rubbing and me.cut == road)
		var now := track.at(me.s, me.u, me.cut)
		out.jerk = maxf(out.jerk, old.distance_to(now) - me.speed * STEP)
		old = now
	return out
