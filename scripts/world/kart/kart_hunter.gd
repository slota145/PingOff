class_name KartHunter
extends RefCounted
## Drives the computer's karts in the balloon battle: fetch a present, look for somebody, aim, throw. Never all of them after the player.


static func think(game: KartMelee, who: KartFighter, delta: float) -> void:
	who.think -= delta
	_stuck(game, who, delta)
	if who.think <= 0.0:
		who.think = game.random.randf_range(0.5, 0.9)
		_choose(game, who)
	if who.goal == Vector2.INF:
		who.goal = game.arena.nav.get_point_position(game.random.randi() % game.arena.nav.get_point_count())
		who.road = game.arena.path(who.at, who.goal)
	while who.road.size() > 1 and who.at.distance_squared_to(who.road[0]) < 16.0:
		who.road.remove_at(0)
	var to := who.road[0] if not who.road.is_empty() else who.goal
	if who.at.distance_squared_to(to) < 9.0:
		who.goal = Vector2.INF
		who.think = 0.0
	# round puddles
	for shot in game.shots:
		var away: Vector2 = shot.at - who.at
		if shot.kind == "fish" and shot.by != who and away.length_squared() < 90.0 and KartArena.way(who.turn).dot(away.normalized()) > 0.93 and who.skill > 0.3:
			to = shot.at + Vector2(-away.y, away.x).normalized() * 4.0
	var want := to - who.at
	var off := wrapf(atan2(want.x, want.y) - who.turn, -PI, PI)
	who.steer = clampf(-off * 1.8, -1.0, 1.0)
	# off the gas in a sharp bend: else it would circle round a near present for ever
	who.gas = absf(off) < 0.9 or who.speed < (6.0 if want.length() < 12.0 else 10.0)
	who.slip = absf(off) > (0.7 if who.drift == 0 else 0.3) and who.skill > 0.45 and signf(-off) == (signf(float(who.drift)) if who.drift != 0 else signf(-off))
	if who.power != "" and who.held > who.patience:
		_use(game, who)


static func _stuck(game: KartMelee, who: KartFighter, delta: float) -> void:
	who.stuck += delta
	if who.stuck > 1.5:
		if who.at.distance_to(who.last_at) < 3.0:
			who.goal = game.arena.nav.get_point_position(game.random.randi() % game.arena.nav.get_point_count())
			who.road = game.arena.path(who.at, who.goal)
			who.think = 1.6
		who.stuck = 0.0
		who.last_at = who.at


static func _choose(game: KartMelee, who: KartFighter) -> void:
	var armed := who.power in ["snowball", "chili", "giant", "rainbow"] or who.rams()
	if not armed:
		if who.power == "" and who.rolling <= 0.0 and (who.goal == Vector2.INF or not _present_at(game, who.goal)):
			var near := INF
			for i in game.arena.boxes.size():
				var far := who.at.distance_to(game.arena.boxes[i]) * (1.0 + 0.4 * ((i * 7 + who.index * 3) % 5))  # not all to the same one
				if game.there(i) and far < near:
					near = far
					_go(game, who, game.arena.boxes[i])
		return
	who.prey = null
	var near := INF
	for other in game.fighters:
		if game.friends(who, other) or other.balloons <= 0 or other.safe > 1.0 or other.human and _hunters(game, who) >= roundi(lerpf(1.0, 3.0, game.level)):
			continue
		var far := who.at.distance_to(other.at) + (lerpf(16.0, 0.0, game.level) if other.human else 0.0)
		if far < near:
			near = far
			who.prey = other
	if who.prey:
		_go(game, who, who.prey.at + KartArena.way(who.prey.way) * who.prey.speed * 0.25)


static func _hunters(game: KartMelee, but: KartFighter) -> int:
	var many := 0
	for who in game.fighters:
		many += int(who != but and who.prey == game.me and who.power != "")
	return many


static func _present_at(game: KartMelee, at: Vector2) -> bool:
	var i := game.arena.boxes.find(at)
	return i >= 0 and game.there(i)


static func _go(game: KartMelee, who: KartFighter, at: Vector2) -> void:
	who.goal = at
	who.road = game.arena.path(who.at, at)


static func _use(game: KartMelee, who: KartFighter) -> void:
	who.patience = game.random.randf_range(0.5, 1.4) + 1.6 * (1.0 - who.skill) + 2.5 * maxf(0.0, 0.5 - game.level)
	match who.power:
		"snowball":
			var to := game.target(who)
			# the player is left alone now and then, in the easy battles often
			if to == null or to.human and game.random.randf() > 0.35 + 0.6 * game.level:
				who.held = who.patience - 0.4
				return
		"chili", "giant", "rainbow":
			if who.prey == null or who.at.distance_to(who.prey.at) > 26.0:
				who.held = who.patience - 0.4
				return
	game.press(who)
