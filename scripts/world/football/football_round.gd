class_name FootballRound
extends RefCounted
## A match of penguin football, three against three and two goalkeepers, without pictures: call step(delta) every frame.
## Places are Vector2(x, z), see FootballPitch. Nobody can knock the player's penguin over: it can only lose the ball.

signal kicked(who: FootballPlayer, what: String)
signal scored(team: int, by: FootballPlayer, shot: String)
signal saved(team: int, caught: bool, shot: String)
signal thrown(team: int)
signal bounced(at: Vector3, power: float)
signal bumped(number: int)
signal stolen(by: FootballPlayer, from: FootballPlayer)
signal tumbled(who: FootballPlayer)
signal froze(who: FootballPlayer)
signal picked(who: FootballPlayer, what: String)
signal charged(team: int)
## kickoff, play, windup, goal, over
signal turned(phase: String)
signal golden

const TIME := 100.0
const KICKOFF := 1.5
const WINDUP := 1.1
const CELEBRATE := 3.4
const EXTRA := 30.0
const RUN := 5.4
const REACH := 0.75
const SHOT := 15.0
const GIFTS: Array[String] = ["boot", "fish", "big", "freeze"]
## What stands on which pitch: bumpers [x, z] and speed strips [x, z, way].
const THINGS: Dictionary[String, Dictionary] = {
	"snow": {"bumpers": [], "strips": []},
	"aurora": {"bumpers": [], "strips": [[-3.6, -3.9, 1.0], [3.6, 3.9, -1.0], [-3.6, 3.9, 1.0], [3.6, -3.9, -1.0]]},
	"candy": {"bumpers": [[0.0, -3.3], [0.0, 3.3]], "strips": []},
	"pirate": {"bumpers": [[-4.6, 0.0], [4.6, 0.0]], "strips": [[0.0, -4.6, 1.0], [0.0, 4.6, -1.0]]},
}
const BUMPER := 0.75

var random := RandomNumberGenerator.new()
var players: Array[FootballPlayer] = []
var phase := "kickoff"
## Seconds of the phase; seconds of the match left.
var age := 0.0
var left := TIME
var extra := 0.0
var goals: Array[int] = [0, 0]
## The super shot fills up, 0..1.
var charge: Array[float] = [0.0, 0.0]
## 0 = the opponents are gentle, 1 = good.
var level := 0.0
var stadium := "snow"
var time := 0.0

# the ball
var ball := Vector2.ZERO
var high := 0.0
var roll := Vector2.ZERO
var rise := 0.0
var owner: FootballPlayer
var by: FootballPlayer
var aimed: FootballPlayer
## Seconds the kicker cannot take it back.
var loose := 0.0
## A super shot on its way: kind, from, to, high, way, scores.
var flight: Dictionary = {}
var big := 0.0
var big_team := 0
## Is a shot at a goal on its way, and has the keeper decided already?
var shot := false
var decided := false

# the goalkeepers: across the goal, seconds of a dive, frozen, holding
var keeper: Array[Vector2] = [Vector2(0.6 - FootballPitch.LONG, 0), Vector2(FootballPitch.LONG - 0.6, 0)]
var keeper_dive: Array[float] = [0.0, 0.0]
var keeper_frozen: Array[float] = [0.0, 0.0]
var keeper_holds := -1
var asleep := false
var _hold := 0.0
var _starts := 0
var _star: FootballPlayer
var _switched := 0.0

## {id, at, what, left}
var gifts: Array[Dictionary] = []
## {at, team, left}
var puddles: Array[Dictionary] = []
var _next_gift := 7.0
var _ids := 0


## three = our species, the first is the player's favourite.
func set_up(ours: Array[String], theirs: Array[String], where: String, good: float, seed_: int) -> void:
	random.seed = seed_
	stadium = where
	level = good
	for team in 2:
		for i in 3:
			var who := FootballPlayer.new()
			who.index = players.size()
			who.team = team
			who.role = [1, 0, 2][i]
			who.species = (ours if team == 0 else theirs)[i]
			who.brain = FootballBrain.new(self, who)
			players.append(who)
	_line_up()


func me() -> FootballPlayer:
	for who in players:
		if who.human:
			return who
	return players[0]


func mates(who: FootballPlayer) -> Array[FootballPlayer]:
	return players.filter(func(one: FootballPlayer) -> bool: return one.team == who.team and one != who)


func foes(who: FootballPlayer) -> Array[FootballPlayer]:
	return players.filter(func(one: FootballPlayer) -> bool: return one.team != who.team)


func goal_of(team: int) -> Vector2:
	return Vector2(-FootballPitch.LONG if team == 0 else FootballPitch.LONG, 0)


func _turn(to: String) -> void:
	phase = to
	age = 0.0
	turned.emit(to)


func _line_up() -> void:
	owner = null
	aimed = null
	by = null
	flight = {}
	shot = false
	ball = Vector2.ZERO
	roll = Vector2.ZERO
	high = 0.0
	rise = 0.0
	big = 0.0
	keeper_holds = -1
	for team in 2:
		keeper[team] = goal_of(team) * 0.94
		keeper_dive[team] = 0.0
		keeper_frozen[team] = 0.0
	for who in players:
		var side := -who.forward()
		who.at = [Vector2(side * 5.5, 0), Vector2(side * 2.6, -2.4), Vector2(side * 2.6, 2.4)][who.role]
		if who.team == _starts and who.role == 1:
			who.at = Vector2(side * 0.9, 0)
		who.move = Vector2.ZERO
		who.yaw = who.forward() * PI / 2.0
		for what: String in ["sliding", "tired", "down", "frozen", "safe", "quick", "slow", "pressed"]:
			who.set(what, 0.0)
	_give_thumbs(players[0])
	_turn("kickoff")


# --- every frame ---

func step(delta: float) -> void:
	time += delta
	age += delta
	match phase:
		"kickoff":
			if age > KICKOFF:
				_turn("play")
				var first := players.filter(func(one: FootballPlayer) -> bool: return one.team == _starts and one.role == 1)[0] as FootballPlayer
				_take(first)
		"windup":
			if age > WINDUP:
				_let_fly()
			return
		"goal":
			if age > CELEBRATE:
				if left <= 0.0 and goals[0] != goals[1]:
					_turn("over")
				else:
					_line_up()
			_ball(delta)
			return
		"over":
			return
	if phase == "kickoff":
		return
	_clock(delta)
	if phase == "over":
		return
	_choose_human(delta)
	for who in players:
		if not who.human:
			who.brain.think(delta)
	for who in players:
		_walk(who, delta)
	_apart()
	for who in players:
		_act(who)
		if phase != "play":
			return
	_steal(delta)
	_keepers(delta)
	_ball(delta)
	if phase != "play":
		return
	_pick_up()
	_gifts(delta)


func _clock(delta: float) -> void:
	for team in 2:
		if charge[team] < 1.0:
			_charge(team, delta * ((0.019 + (0.012 if owner and owner.team == team else 0.0)) * (1.0 if team == 0 else 0.55 + 0.25 * level)))
	if left > 0.0:
		left = maxf(0.0, left - delta)
		if left <= 0.0 and flight.is_empty():
			if goals[0] != goals[1]:
				_turn("over")
			else:
				golden.emit()
	elif goals[0] != goals[1] and flight.is_empty():
		_turn("over")
	elif goals[0] == goals[1]:
		extra += delta
		if extra > EXTRA:
			asleep = true  # sooner or later somebody scores


func _charge(team: int, much: float) -> void:
	if charge[team] >= 1.0:
		return
	charge[team] = minf(1.0, charge[team] + much)
	if charge[team] >= 1.0:
		charged.emit(team)


## The thumbs hold the one with the ball, the one it flies to, or the nearest one.
func _choose_human(delta: float) -> void:
	_switched += delta
	var now := me()
	if owner and owner.team == 0:
		_give_thumbs(owner)
	elif aimed and aimed.team == 0 and not owner:
		_give_thumbs(aimed)
	elif _switched > 0.6 and now.sliding <= 0.0:
		var goal := ball + roll * 0.35
		var best := now
		for who in players:
			if who.team == 0 and who.able() and who.at.distance_to(goal) < best.at.distance_to(goal) - (1.3 if best == now else 0.0):
				best = who
		_give_thumbs(best)


func _give_thumbs(to: FootballPlayer) -> void:
	if to.human:
		return
	for who in players:
		who.human = false
	to.human = true
	to.down = 0.0
	to.frozen = 0.0
	_switched = 0.0


func _walk(who: FootballPlayer, delta: float) -> void:
	for what: String in ["tired", "down", "frozen", "safe", "quick", "slow"]:
		who.set(what, maxf(0.0, float(who.get(what)) - delta))
	var top := RUN
	if who.team == 1:
		top *= 0.80 + 0.14 * level
	elif not who.human:
		top *= 0.95
	if owner == who:
		top *= 0.92
	if who.quick > 0.0:
		top *= 1.45
	if who.slow > 0.0:
		top *= 0.6
	if who.sliding > 0.0:
		who.sliding -= delta
		who.move = who.ahead() * 9.0 * clampf(0.35 + who.sliding * 2.2, 0.0, 1.0)
		if who.sliding <= 0.0:
			who.tired = 0.25 if who.human else 0.6
	elif not who.able():
		who.move = who.move.lerp(Vector2.ZERO, 1.0 - exp(-4.0 * delta))
	else:
		var goal := who.want.limit_length(1.0) * top * (0.35 if who.tired > 0.0 else 1.0)
		who.move = who.move.lerp(goal, 1.0 - exp(-(11.0 if who.human else 8.0) * delta))
		if who.want.length() > 0.15:
			who.yaw = lerp_angle(who.yaw, atan2(who.want.x, who.want.y), 1.0 - exp(-13.0 * delta))
	who.at += who.move * delta
	who.walked += who.move.length() * delta
	who.at = FootballPitch.keep(who.at, 0.45)[0]
	for one: Array in THINGS[stadium].bumpers:
		var to := who.at - Vector2(one[0], one[1])
		if to.length() < BUMPER + 0.4:
			who.at = Vector2(one[0], one[1]) + to.normalized() * (BUMPER + 0.4)
	for one: Array in THINGS[stadium].strips:
		if absf(who.at.x - one[0]) < 0.9 and absf(who.at.y - one[1]) < 0.65 and who.able():
			who.quick = maxf(who.quick, 0.9)
	for team in 2:  # not into the keepers
		var to := who.at - keeper[team]
		if to.length() < 1.0:
			who.at = keeper[team] + (to.normalized() if to.length() > 0.01 else Vector2.RIGHT) * 1.0


## They do not stand in each other. The player's penguin moves the others, never the other way round.
func _apart() -> void:
	for i in players.size():
		for j in range(i + 1, players.size()):
			var a := players[i]
			var b := players[j]
			var to := b.at - a.at
			var deep := 0.8 - to.length()
			if deep <= 0.0:
				continue
			var way := to.normalized() if to.length() > 0.01 else Vector2.RIGHT
			var share := 0.0 if a.human else 1.0 if b.human else 0.5
			a.at = FootballPitch.keep(a.at - way * deep * share, 0.45)[0]
			b.at = FootballPitch.keep(b.at + way * deep * (1.0 - share), 0.45)[0]


func _act(who: FootballPlayer) -> void:
	var kick := who.kick
	var give := who.give
	var star := who.star
	var dive := who.dive
	who.kick = false
	who.give = false
	who.star = false
	who.dive = false
	if not who.able():
		return
	if owner == who:
		if star and charge[who.team] >= 1.0:
			_wind_up(who)
		elif kick:
			shoot(who)
		elif give:
			pass_on(who)
	elif (dive or kick) and who.sliding <= 0.0 and who.tired <= 0.0:
		who.sliding = 0.42
		# towards the ball when it is near and before us
		var to := ball - who.at
		if to.length() < 3.6 and (who.human or absf(angle_difference(who.yaw, atan2(to.x, to.y))) < 1.2):
			var where := to + (owner.move if owner else roll) * minf(0.2, to.length() * 0.08)
			who.yaw = atan2(where.x, where.y)
		kicked.emit(who, "slide")


# --- kicking ---

func _kick(who: FootballPlayer, to: Vector2, speed: float, up: float) -> void:
	owner = null
	by = who
	loose = 0.35
	roll = (to - ball).normalized() * speed
	who.yaw = atan2(roll.x, roll.y)
	rise = up
	high = maxf(high, 0.1)
	decided = false


## Always at the other goal. The stick chooses the corner, otherwise it is the one farther from the keeper.
func shoot(who: FootballPlayer) -> void:
	var goal := goal_of(1 - who.team)
	var guard := keeper[1 - who.team].y
	var side := -signf(guard) if absf(guard) > 0.05 else (1.0 if random.randf() < 0.5 else -1.0)
	if who.human and absf(who.want.y) > 0.45:
		side = signf(who.want.y)
	var far := ball.distance_to(goal)
	var wild := 0.16 + 0.035 * far if who.human else 0.5 + 0.06 * far - 0.25 * level
	var to := Vector2(goal.x, side * 1.35 + random.randfn(0.0, wild))
	var speed := SHOT + (2.0 if who.quick > 0.0 else 0.0)
	var up := random.randf_range(0.6, 1.9) + 6.0 * far / speed * 0.55
	aimed = null
	_kick(who, to, speed, up)
	shot = true
	kicked.emit(who, "shot")


func pass_on(who: FootballPlayer) -> void:
	var to := best_mate(who, who.want if who.human else Vector2.ZERO)
	var far := who.at.distance_to(to.at)
	var speed := clampf(6.5 + far * 0.75, 8.0, 13.0)
	aimed = to
	_kick(who, to.at + to.move * far / speed * 0.8, speed, 1.2 if far < 6.0 else 2.6)
	shot = false
	kicked.emit(who, "pass")


## The mate the stick points at, else the freest one in front.
func best_mate(who: FootballPlayer, way: Vector2) -> FootballPlayer:
	var best: FootballPlayer
	var most := -INF
	for one in mates(who):
		var to := one.at - who.at
		var good := 0.0
		if way.length() > 0.3:
			good = to.normalized().dot(way.normalized()) * 6.0
		good += one.forward() * to.x * 0.25
		for foe in foes(who):
			good -= maxf(0.0, 2.2 - foe.at.distance_to(one.at)) + maxf(0.0, 1.2 - Geometry2D.get_closest_point_to_segment(foe.at, who.at, one.at).distance_to(foe.at)) * 1.5
		if not one.able():
			good -= 5.0
		if good > most:
			most = good
			best = one
	return best


func _wind_up(who: FootballPlayer) -> void:
	charge[who.team] = 0.0
	_star = who
	who.move = Vector2.ZERO
	who.yaw = who.forward() * PI / 2.0
	_turn("windup")
	kicked.emit(who, "windup")


func star_player() -> FootballPlayer:
	return _star


func _let_fly() -> void:
	var goal := goal_of(1 - _star.team)
	var kind := FootballShots.of(_star.species)
	var guard := keeper[1 - _star.team].y
	var side := -signf(guard) if absf(guard) > 0.1 else (1.0 if random.randf() < 0.5 else -1.0)
	_turn("play")
	owner = null
	by = _star
	aimed = null
	shot = true
	decided = true
	var beats := random.randf() > (0.06 if _star.team == 0 else 0.5 - 0.15 * level)
	flight = {"kind": kind, "from": ball, "to": Vector2(goal.x + signf(goal.x) * 0.9, side * random.randf_range(0.4, 1.2)), "high": random.randf_range(0.6, 1.5), "way": 0.0, "scores": beats, "hit": []}
	kicked.emit(_star, "super")


# --- the ball ---

func _take(who: FootballPlayer) -> void:
	who.sliding = 0.0
	var was := owner
	if aimed == who and by and by != who and by.team == who.team:
		_charge(who.team, 0.10)
	owner = who
	by = who
	aimed = null
	shot = false
	high = 0.0
	rise = 0.0
	who.pressed = 0.0
	who.safe = maxf(who.safe, 1.1 if who.human or who.team == 0 else 0.45)
	if was and was != who:
		stolen.emit(who, was)


func _ball(delta: float) -> void:
	loose = maxf(0.0, loose - delta)
	big = maxf(0.0, big - delta)
	if not flight.is_empty():
		_fly(delta)
		return
	if keeper_holds >= 0:
		ball = keeper[keeper_holds] + Vector2(-signf(keeper[keeper_holds].x) * 0.7, 0)
		high = 0.9
		roll = Vector2.ZERO
		return
	if owner:
		var foot := owner.at + owner.ahead() * (0.62 + 0.10 * sin(owner.walked * 4.0))
		ball = ball.lerp(FootballPitch.keep(foot, FootballPitch.BALL)[0], 1.0 - exp(-22.0 * delta))
		roll = owner.move
		high = 0.0
		return
	var parts := maxi(1, ceili(roll.length() * delta / 0.25))
	for i in parts:
		ball += roll * delta / parts
		if phase == "goal":  # already in the net
			roll *= exp(-5.0 * delta / parts)
			ball = FootballPitch.keep(ball, FootballPitch.BALL, true)[0]
			continue
		if _at_goal():
			return
		var kept := FootballPitch.keep(ball, FootballPitch.BALL, high < FootballPitch.TALL - 0.2)
		ball = kept[0]
		if kept[1] != Vector2.ZERO and roll.dot(kept[1]) < 0.0:
			var power := -roll.dot(kept[1])
			roll = roll.bounce(kept[1]) * 0.78
			bounced.emit(Vector3(ball.x, high, ball.y), power)
			shot = false
			aimed = null
		for n in THINGS[stadium].bumpers.size():
			var middle := Vector2(THINGS[stadium].bumpers[n][0], THINGS[stadium].bumpers[n][1])
			var to := ball - middle
			if to.length() < BUMPER + FootballPitch.BALL and high < 0.9:
				var way := to.normalized() if to.length() > 0.01 else Vector2.RIGHT
				ball = middle + way * (BUMPER + FootballPitch.BALL)
				roll = roll.bounce(way) if roll.dot(way) < 0.0 else roll
				roll = roll.normalized() * maxf(9.0, roll.length())
				shot = false
				aimed = null
				bumped.emit(n)
	for one: Array in THINGS[stadium].strips:
		if absf(ball.x - one[0]) < 0.9 and absf(ball.y - one[1]) < 0.65 and high < 0.3:
			roll = roll.normalized() * minf(15.0, roll.length() + 40.0 * delta)
	high += rise * delta
	rise -= 12.0 * delta
	if high <= 0.0:
		high = 0.0
		if rise < -2.5:
			bounced.emit(Vector3(ball.x, 0, ball.y), -rise * 0.5)
		rise = -rise * 0.5 if rise < -1.6 else 0.0
	roll = roll.move_toward(Vector2.ZERO, (2.4 if high <= 0.05 else 0.3) * delta)


## Has the ball reached a goal? Decides between the keeper, the frame and a goal.
func _at_goal() -> bool:
	for team in 2:
		var line := keeper[team].x
		var goal := goal_of(team)
		if roll.x * goal.x <= 0.0 or absf(ball.y) > FootballPitch.MOUTH:
			continue
		if not decided and absf(ball.x) >= absf(line) - 0.35 and high < FootballPitch.TALL:
			decided = true
			if keeper_frozen[team] <= 0.0 and not asleep and random.randf() < save_chance(team):
				_save(team)
				return true
		if absf(ball.x) > FootballPitch.LONG + FootballPitch.BALL * 0.5:
			if high > FootballPitch.TALL - 0.1:
				continue
			_goal(1 - team, "")
			return true
	return false


## How likely the keeper reaches the ball that is passing it now.
func save_chance(team: int) -> float:
	var off := absf(ball.y - keeper[team].y)
	var good := clampf(1.15 - off * 0.62, 0.05, 0.96)
	if team == 0:
		good = good * 0.92 + 0.10
	else:
		good *= 0.72 + 0.20 * level
	if big > 0.0:
		good *= 0.35 if big_team != team else 1.0
	return good * clampf(1.35 - roll.length() / 45.0, 0.5, 1.1)


func _save(team: int) -> void:
	var catches := random.randf() < 0.55
	keeper_dive[team] = 0.7
	shot = false
	aimed = null
	if by and by.team != team:
		_charge(by.team, 0.08)
	if catches:
		keeper_holds = team
		_hold = 1.1
	else:
		roll = Vector2(-signf(goal_of(team).x) * random.randf_range(5.0, 8.0), random.randf_range(-6.0, 6.0))
		rise = random.randf_range(1.0, 4.0)
		loose = 0.0
	saved.emit(team, catches, "")


func _goal(team: int, kind: String) -> void:
	goals[team] += 1
	_starts = 1 - team
	flight = {}
	shot = false
	aimed = null
	owner = null
	if by and by.team == team:
		by.goals += 1
	roll = roll.limit_length(12.0)
	if roll.x * goal_of(1 - team).x <= 0.0:
		roll.x = signf(goal_of(1 - team).x) * 9.0
	rise = 0.0
	scored.emit(team, by if by and by.team == team else null, kind)
	_turn("goal")


func _fly(delta: float) -> void:
	var info := FootballShots.KINDS[flight.kind]
	var from: Vector2 = flight.from
	var to: Vector2 = flight.to
	var before := ball
	flight.way = minf(1.0, float(flight.way) + float(info.speed) * delta / maxf(3.0, from.distance_to(to)))
	var at := FootballShots.path(flight.kind, from, to, flight.high, flight.way)
	ball = Vector2(at.x, at.z)
	high = at.y
	roll = (ball - before) / maxf(delta, 0.001)
	if info.hit != "":
		for foe in foes(by):
			if foe.at.distance_to(ball) < float(info.wide) and not foe in flight.hit:
				flight.hit.append(foe)
				if foe.human:
					continue
				if info.hit == "freeze":
					foe.frozen = 2.5
					froze.emit(foe)
				else:
					_tumble(foe, 1.2, roll.normalized() * 6.0)
	var team := 1 - by.team
	if not flight.scores and absf(ball.x) > absf(keeper[team].x) - 0.5:
		var kind: String = flight.kind
		flight = {}
		keeper_dive[team] = 0.7
		roll = Vector2(-signf(goal_of(team).x) * 6.0, random.randf_range(-5.0, 5.0))
		rise = 4.0
		loose = 0.0
		shot = false
		saved.emit(team, false, kind)
	elif absf(ball.x) > FootballPitch.LONG + FootballPitch.BALL * 0.5:
		_goal(by.team, flight.kind)


func _pick_up() -> void:
	if owner or keeper_holds >= 0 or not flight.is_empty() or high > 1.1:
		return
	var best: FootballPlayer
	var near := INF
	for who in players:
		if not who.able() or who == by and loose > 0.0:
			continue
		var reach := REACH + (0.15 if who.human else 0.0) + (0.35 if who.sliding > 0.0 else 0.0) + (0.35 if big > 0.0 else 0.0)
		if roll.length() > 11.0 and by and by.team != who.team:
			reach *= 0.55  # a shot is hard to stop
		elif shot and by and by.team == who.team:
			continue  # one does not stop the shot of a mate
		var far := who.at.distance_to(ball)
		if far < reach and far < near:
			near = far
			best = who
	if best:
		var last := by
		_take(best)
		if last and last.team != best.team:
			stolen.emit(best, last)


func _steal(delta: float) -> void:
	if not owner:
		return
	var close := false
	for foe in foes(owner):
		if not foe.able():
			continue
		var far := foe.at.distance_to(ball)
		if foe.sliding > 0.0 and far < 0.85 and owner.safe <= 0.0:
			var victim := owner
			_charge(foe.team, 0.12)
			if not victim.human:
				_tumble(victim, 0.8, foe.move * 0.5)
			_take(foe)
			return
		if far < 0.72 and owner.safe <= 0.0:
			close = true
			owner.pressed += delta
			if owner.pressed > (0.28 if foe.human else 1.0 - 0.35 * level if owner.human else 0.6):
				_charge(foe.team, 0.08)
				foe.safe = 0.8
				_take(foe)
				return
	if not close:
		owner.pressed = maxf(0.0, owner.pressed - delta)


func _tumble(who: FootballPlayer, much: float, push: Vector2) -> void:
	if who.human:
		return
	who.down = much
	who.sliding = 0.0
	who.move = push
	tumbled.emit(who)


# --- the goalkeepers ---

func _keepers(delta: float) -> void:
	for team in 2:
		keeper_dive[team] = maxf(0.0, keeper_dive[team] - delta)
		keeper_frozen[team] = maxf(0.0, keeper_frozen[team] - delta)
		if keeper_frozen[team] > 0.0 or asleep:
			continue
		var goal := ball.y * 0.55
		var quick := 2.1 if team == 0 else 1.5 + 0.8 * level
		if shot and roll.x * goal_of(team).x > 0.0 and flight.is_empty():  # where it is going to cross the line
			var t := absf((keeper[team].x - ball.x) / roll.x) if absf(roll.x) > 0.5 else 0.0
			goal = ball.y + roll.y * t
			quick = 3.6 if team == 0 else 2.3 + 1.6 * level
		keeper[team].y = move_toward(keeper[team].y, clampf(goal, -1.45, 1.45), quick * delta)
	if keeper_holds >= 0:
		_hold -= delta
		if _hold <= 0.0 or asleep:
			_throw_out(keeper_holds)


func _throw_out(team: int) -> void:
	var best: FootballPlayer
	var most := -INF
	for who in players:
		if who.team != team:
			continue
		var good := 0.0
		for foe in foes(who):
			good += minf(4.0, foe.at.distance_to(who.at))
		if good > most:
			most = good
			best = who
	keeper_holds = -1
	by = null
	aimed = best
	shot = false
	decided = false
	var far := ball.distance_to(best.at)
	roll = (best.at + best.move * 0.4 - ball).normalized() * clampf(5.5 + far * 0.8, 8.0, 12.0)
	rise = 3.0
	thrown.emit(team)


# --- gifts ---

func _gifts(delta: float) -> void:
	_next_gift -= delta
	if _next_gift <= 0.0:
		_next_gift = random.randf_range(9.0, 13.0)
		if gifts.size() < 2:
			_ids += 1
			var spot := Vector2(random.randf_range(-6.0, 6.0), random.randf_range(-4.2, 4.2))
			for one: Array in THINGS[stadium].bumpers:
				if spot.distance_to(Vector2(one[0], one[1])) < 1.8:
					spot.x += 2.2
			gifts.append({"id": _ids, "at": spot, "what": GIFTS[random.randi() % GIFTS.size()], "left": 14.0})
	for one: Dictionary in gifts.duplicate():
		one.left -= delta
		if one.left <= 0.0:
			gifts.erase(one)
			continue
		for who in players:
			if who.able() and who.at.distance_to(one.at) < (1.1 if who.human else 0.85):
				gifts.erase(one)
				_open(who, one.what)
				break
	for one: Dictionary in puddles.duplicate():
		one.left -= delta
		if one.left <= 0.0:
			puddles.erase(one)
			continue
		for who in players:
			if who.team != one.team and who.able() and who.at.distance_to(one.at) < 0.85:
				if who.human:
					who.slow = 0.3
				elif who.down <= 0.0:
					if owner == who:
						owner = null
						roll = who.move.rotated(random.randf_range(-0.6, 0.6)) * 1.1
						loose = 0.4
					_tumble(who, 1.1, who.move)
					one.left = minf(one.left, 0.4)


func _open(who: FootballPlayer, what: String) -> void:
	match what:
		"boot":
			for one in players:
				if one.team == who.team:
					one.quick = 6.0
		"fish":
			for foe in foes(who):
				var spot := (foe.at + (ball - foe.at).limit_length(2.2)).clamp(Vector2(-8.5, -5.2), Vector2(8.5, 5.2))
				puddles.append({"at": spot, "team": who.team, "left": 9.0})
		"big":
			big = 8.0
			big_team = who.team
		"freeze":
			for foe in foes(who):
				if not foe.human:
					foe.frozen = 2.6
					froze.emit(foe)
			if who.team == 0:
				keeper_frozen[1] = 2.6
	picked.emit(who, what)
