class_name RaceBrain
extends RefCounted
## How the computer races: it looks a bit ahead, takes the lane with the nicest things and the least trouble, and uses its present after a while.
## A less skilled one looks later, likes its own lane more and sometimes does not see a snowman.


static func think(race: RaceRound, who: Racer, delta: float) -> void:
	who.think -= delta
	if who.done():
		who.goal = lerpf(who.goal, -3.0 + 1.2 * who.place, 0.02)
		return
	if who.power != "" and who.held > who.patience and _good_moment(race, who):
		race.use(who)
	if who.think > 0.0:
		return
	who.think = lerpf(0.45, 0.16, who.skill) * race.random.randf_range(0.8, 1.2)
	if race.random.randf() < 0.12:
		who.lane = race.random.randf_range(-3.6, 3.6)
	var track := race.track
	var far := who.speed * lerpf(0.75, 1.25, who.skill)
	var seen: Array[Vector3] = []  # s ahead, u, how good (+) or bad (-)
	var i := race.first_from(who.s + 0.5)
	while i < track.things.size() and float(track.things[i].s) < who.s + far:
		var thing := track.things[i]
		i += 1
		if race.time < float(thing.back) - 0.3:
			continue
		var worth := 0.0
		match thing.kind:
			"snowman":
				worth = -7.0 if not who.strong() else 0.0
			"gift":
				worth = 3.0 if who.power == "" and who.rolling <= 0.0 else 0.0
			"boost":
				worth = 2.4 * who.skill
			"ramp":
				worth = 0.6
			"coin", "great":
				worth = 0.35
		if worth != 0.0:
			seen.append(Vector3(float(thing.s) - who.s, race.side_of(thing), worth))
	for shot in race.shots:
		var ahead := float(shot.s) - who.s
		if shot.kind == "slime" and ahead > 0.3 and ahead < far or shot.kind == "ball" and ahead < 0.0 and ahead > -9.0 and who.skill > 0.4:
			seen.append(Vector3(maxf(ahead, 1.0), shot.u, -6.0))
	for other in race.racers:
		var ahead := other.s - who.s
		if other != who and ahead > 0.2 and ahead < 5.0 and other.speed < who.speed + 0.5:
			seen.append(Vector3(ahead, other.u, -1.6))
		elif other != who and other.human and not other.done() and absf(ahead) < 4.0:  # room for the player beside it
			seen.append(Vector3(0.0, other.u, -5.0))
	var most := track.half_at(who.s + 6.0) - 0.7
	var island := track.island(who.s + 7.0)
	var best := who.goal
	var most_joy := -INF
	for k in 15:
		var u := lerpf(-most, most, k / 14.0)
		if island > 0.0 and absf(u) < island + 0.7 or who.side != 0 and signf(u) != who.side:
			continue
		var joy := -0.10 * absf(u - who.lane) - 0.22 * absf(u - who.u)
		for one in seen:
			var aside := absf(one.y - u)
			var width := 1.35 if one.z < 0.0 else 0.8
			if aside < width:
				joy += one.z * (1.0 - 0.4 * aside / width) * (1.0 - 0.3 * one.x / far)
		if joy > most_joy:
			most_joy = joy
			best = u
	who.goal = best


static func _good_moment(race: RaceRound, who: Racer) -> bool:
	if who.held > 9.0:
		return true
	match who.power:
		"snowball":
			var to := race._ahead(who, 40.0)
			# beginners' opponents spare the player
			return to != null and (not to.human or to.safe <= 0.0 and race.random.randf() < 0.01 + 0.04 * who.skill)
		"slime":
			return race.racers.any(func(other: Racer) -> bool: return other.s < who.s - 2.0 and other.s > who.s - 25.0)
		"ball":
			return race._ahead(who, 60.0) != null
		"bubble":
			return true
	return race.track.island(who.s + 5.0) == 0.0 or who.power != "wings"
