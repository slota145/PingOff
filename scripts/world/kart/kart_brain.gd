class_name KartBrain
extends RefCounted
## Drives the karts of the computer (and the player's kart behind the finish): chooses a lane, looks for presents, goes round puddles.


static func think(game: KartRound, who: KartRacer, delta: float) -> void:
	var track := game.track
	who.gas = true
	who.think -= delta
	if who.think <= 0.0 and who.polite <= 0.0:
		who.think = game.random.randf_range(0.5, 1.3)
		_choose(game, who)
	var goal := who.lane
	# not into somebody slower and not over puddles
	for other in game.racers:
		var far := other.s - who.s
		if other != who and other.cut == who.cut and far > 0.5 and far < 9.0 and absf(other.u - goal) < 2.0 and other.speed < who.speed + 1.0:
			goal = other.u + (2.6 if goal >= other.u else -2.6)
			if absf(goal) > 6.0:
				goal = other.u - signf(goal) * 2.8
	for shot in game.shots:
		var far := track.ahead(who.s, shot.s)
		if shot.kind == "fish" and shot.cut == who.cut and far > 0.0 and far < 16.0 and absf(float(shot.u) - goal) < 1.8 and game.level > 0.15 * (who.index % 4):
			goal = float(shot.u) + (2.4 if goal >= float(shot.u) else -2.4)
	if who.cut == 0:
		for mover in game.movers:
			var far := track.ahead(who.s, mover.s)
			var wide: float = KartMover.KINDS[mover.kind].wide
			if far > 0.0 and far < 26.0 and mover.there(game.time):
				var there := mover.u + (signf(sin(mover.turn)) * mover.speed * far / maxf(who.speed, 8.0) if KartMover.KINDS[mover.kind].way != "roll" else 0.0)
				if mover.helps():
					goal = mover.u if absf(mover.u - who.u) < 4.0 and who.skill > 0.4 else goal
				elif absf(there - goal) < wide + 1.6:
					goal = there + (wide + 1.9) * (1.0 if goal >= there and there < 2.5 or there < -2.5 else -1.0)
	var most := track.half_at(who.s, who.cut) - 1.5
	goal = clampf(goal, -most, most)
	var next := track.next_side(who.s, 30.0) if who.cut == 0 else 0
	if next > 0 and who.polite <= 0.0:
		var road := track.sides[next - 1]
		var on := fposmod(who.s, track.long)
		var lap := Vector2i(int(floorf(who.s / track.long)), next)
		if who.planned != lap:
			who.planned = lap
			who.sly = game.random.randf() < (0.15 + 0.5 * who.skill if road.kind == "" else 0.5)  # a second road is as good as the main one
		if who.sly:
			goal = clampf(track.door(maxf(on + 13.0, road.from + 9.0), next), -most - 9.0, most + 9.0)
		elif goal * road.side > 1.5 and on > road.from:
			goal = 1.5 * road.side
	var wanted := clampf((goal - who.u) * 0.16, -0.42, 0.42)
	var bend := track.bend_at(who.s + who.speed * 0.12 * track.pace(who.s, who.cut), who.cut)
	# the nose turns as quickly as the road, and a bit more or less to get back to the lane
	var by := (wanted - who.turn) * 4.5 + bend * who.speed
	var need := bend * who.speed * signf(who.drift if who.drift != 0 else bend)
	var leaving := who.sly and next > 0
	who.slip = not leaving and (need > 0.4 if who.drift != 0 else need > 0.62 and signf(by) == signf(bend))
	who.steer = clampf(by / KartRound.TURN if who.drift == 0 else (by - who.drift * KartRound.DRIFT_TURN) / KartRound.DRIFT_MORE, -1.0, 1.0)
	if who.power != "" and who.held > who.patience and not who.done():
		_use(game, who)


static func _choose(game: KartRound, who: KartRacer) -> void:
	var track := game.track
	var bend := track.bend_at(who.s + 24.0)
	if who.cut > 0:
		who.lane = game.random.randf_range(-1.8, 1.8)
		for cube in track.cubes:
			var far := track.ahead(who.s, cube.s)
			if cube.cut == who.cut and far > 4.0 and far < 40.0 and game.there(cube) and who.power == "" and (int(cube.id) + who.index) % 3 == 0:
				who.lane = cube.u
		return
	# good drivers take the inside of a bend
	who.lane = signf(bend) * 4.0 * who.skill if absf(bend) > 0.012 else clampf(who.lane + game.random.randf_range(-2.4, 2.4), -5.2, 5.2)
	var best := 45.0
	if who.power == "" and who.rolling <= 0.0:
		for cube in track.cubes:
			var far := track.ahead(who.s, cube.s)
			if cube.cut == 0 and far > 4.0 and far < best and game.there(cube) and absf(float(cube.u) - who.u) < far * 0.4 and (int(cube.id) + who.index) % 2 == 0:
				best = far
				who.lane = cube.u
	if best >= 45.0 and game.random.randf() < 0.3 + 0.6 * who.skill:
		for strip in track.strips:
			var far := track.ahead(who.s, strip.s)
			if strip.cut == 0 and far > 4.0 and far < 34.0:
				who.lane = float(strip.u) + game.random.randf_range(-0.8, 0.8)


static func _use(game: KartRound, who: KartRacer) -> void:
	match who.power:
		"snowball":
			var to := game._before(who)
			# the player is left alone while there is somebody else, and in the easy races
			if to == null or (to.human and (to.safe > 0.0 or game.random.randf() > 0.25 + 0.5 * game.level)):
				who.patience = who.held + 2.0
				return
		"cloud":
			if who.place == 1:
				who.power = ""
				return
	game.press(who)
