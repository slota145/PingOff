class_name KartMelee
extends RefCounted
## The rules of the balloon battle: eight karts in an arena, three balloons each; popping one of somebody else is a point. Who loses the last one gets
## three new ones and drives on. No pictures: kart_balloons.gd listens to the signals. As in the race nobody can push or stop the player.

signal coin(who: KartFighter, id: int)
signal opened(who: KartFighter, id: int)
signal got(who: KartFighter, what: String)
signal used(who: KartFighter, what: String)
signal boosted(who: KartFighter, how: String)
signal jumped(who: KartFighter)
signal landed(who: KartFighter)
signal tricked(who: KartFighter)
signal glowed(who: KartFighter, glow: int)
## by = null: nobody's.
signal popped(who: KartFighter, by: KartFighter, how: String)
signal refilled(who: KartFighter)
signal guarded(who: KartFighter)
signal rubbed(who: KartFighter, hard: float)
signal honked(who: KartFighter)
signal thrown(shot: Dictionary)
signal gone(shot: Dictionary)
signal ended

const COUNT := 8
const SECONDS := 90.0
const TOP := 19.0
const TURN := 2.1
const DRIFT_TURN := 1.15
const DRIFT_MORE := 0.95
const POWERS: Array[String] = ["snowball", "fish", "chili", "bubble", "giant", "rainbow"]
const LUCK: Array[float] = [5.0, 2.0, 2.0, 1.4, 1.3, 1.0]
const BALLS := 3
const LASTS: Dictionary[String, float] = {"chili": 4.0, "bubble": 9.0, "giant": 6.0, "rainbow": 5.0}
## So wide and so far looks the thrower: the snowball flies to whoever is there.
const CONE := 0.62
const REACH := 42.0
const BALL_SPEED := 36.0
const AGAIN := 4.0

var arena: KartArena
var teams := false
var level := 0.0
var random := RandomNumberGenerator.new()
var fighters: Array[KartFighter] = []
var me: KartFighter
var left := SECONDS
var time := 0.0
var waiting := true
var over := false
## {id, kind, at, y, to_way, to, by, life}
var shots: Array[Dictionary] = []
var _taken: Dictionary[int, float] = {}
var _coins: Dictionary[int, float] = {}
var _next := 1


func _init(where: KartArena, who: Array[String], cars: Array[String], hard: float, two_teams: bool, seed_: int) -> void:
	arena = where
	level = hard
	teams = two_teams
	random.seed = seed_
	for i in who.size():
		var one := KartFighter.new()
		one.index = i
		one.species = who[i]
		one.car = cars[i]
		one.human = i == 0
		one.team = i % 2 if teams else i
		# a team starts side by side
		var place := i if not teams else (i / 2 + (4 if i % 2 == 1 else 0))
		var from := arena.starts[place % arena.starts.size()]
		one.at = Vector2(from.x, from.y)
		one.last_at = one.at
		one.turn = from.z
		one.way = from.z
		one.high = arena.height(one.at)
		one.skill = clampf(lerpf(0.05, 0.85, level) + (i - 4.0) * 0.06, 0.0, 1.0)
		one.patience = random.randf_range(0.5, 2.0)
		fighters.append(one)
	me = fighters[0]
	rank()


func friends(a: KartFighter, b: KartFighter) -> bool:
	return a.team == b.team


func start() -> void:
	waiting = false


func step(delta: float) -> void:
	if waiting or over:
		return
	time += delta
	left = maxf(0.0, left - delta)
	for who in fighters:
		if not who.human:
			KartHunter.think(self, who, delta)
		_move(who, delta)
		_collect(who)
	_touch(delta)
	_fly(delta)
	rank()
	if left <= 0.0:
		over = true
		ended.emit()


# --- driving ---

func top_speed(who: KartFighter) -> float:
	var speed := TOP + 0.35 * who.engine
	if who.chili > 0.0:
		speed += 9.0
	elif who.rainbow > 0.0:
		speed += 7.0
	elif who.boost > 0.0:
		speed += 7.0 + 0.4 * who.turbo
	elif who.giant > 0.0:
		speed += 2.0
	if not who.human:
		speed += lerpf(-4.5, 0.0, level) + 1.4 * who.skill
	if who.drift == 0:
		speed *= 1.0 - 0.10 * who.wheel * who.wheel
	if who.spun > 0.0:
		speed *= 0.45
	return speed


func _move(who: KartFighter, delta: float) -> void:
	for what: String in ["boost", "chili", "bubble", "rainbow", "giant", "spun", "safe"]:
		who.set(what, maxf(0.0, float(who.get(what)) - delta))
	if who.fresh > 0.0:
		who.fresh -= delta
		if who.fresh <= 0.0:
			who.balloons = KartFighter.BALLOONS
			who.safe = 2.5
			refilled.emit(who)
	if who.rolling > 0.0:
		who.rolling -= delta
		if who.rolling <= 0.0:
			who.power = _draw()
			who.balls = BALLS if who.power == "snowball" else 0
			who.held = 0.0
			got.emit(who, who.power)
	elif who.power != "":
		who.held += delta
	var pushed := who.boost > 0.0 or who.chili > 0.0 or who.rainbow > 0.0
	var wanted := top_speed(who) if who.gas or pushed else 0.0
	who.speed = move_toward(who.speed, wanted, (28.0 if pushed else 14.0 * (1.0 + 0.16 * who.start) if wanted > who.speed else 10.0) * delta)
	_steer(who, delta)
	var before := who.at
	var to := who.at + KartArena.way(who.way) * who.speed * delta
	who.at = arena.push_out(to, KartArena.ROOM, who.high)
	var pushed_by := who.at - to
	var rub := pushed_by.length_squared() > 0.00001
	if rub:
		_along(who, pushed_by.normalized(), delta)
	who.rubbing = rub
	_height(who, before, delta)


## Nothing stops a kart: it turns along the wall by itself.
func _along(who: KartFighter, out: Vector2, delta: float) -> void:
	var into := -KartArena.way(who.way).dot(out)
	if into <= 0.0:
		return
	if not who.rubbing and into * who.speed > 4.0:
		who.speed *= 1.0 - 0.35 * into
		rubbed.emit(who, clampf(into * who.speed / 14.0, 0.0, 1.0))
	var side := Vector2(-out.y, out.x)
	var nose := KartArena.way(who.turn)
	if nose.dot(side) < 0.0 or (absf(nose.dot(side)) < 0.05 and who.index % 2 == 1):
		side = -side
	var angle := atan2((side + out * 0.12).x, (side + out * 0.12).y)
	who.way = lerp_angle(who.way, angle, 1.0 - exp(-14.0 * delta))
	if -nose.dot(out) > 0.0:
		who.turn = lerp_angle(who.turn, angle, 1.0 - exp(-7.0 * delta))


func _steer(who: KartFighter, delta: float) -> void:
	who.wheel = lerpf(who.wheel, clampf(who.steer, -1.0, 1.0), 1.0 - exp(-13.0 * delta))
	if who.drift == 0:
		if who.slip and absf(who.steer) > 0.25 and who.speed > TOP * 0.45 and not who.flying:
			who.drift = int(signf(who.steer))
			who.sparks = 0.0
	else:
		var before := who.glow()
		if not who.flying:
			who.sparks += delta * (1.0 + 0.09 * who.tyres) * (0.9 + 0.35 * clampf(who.wheel * who.drift, 0.0, 1.0))
		if who.glow() > before:
			glowed.emit(who, who.glow())
		if who.spun > 0.0 or who.speed < TOP * 0.3:
			who.drift = 0
		elif not who.slip and not who.flying:
			var glow := who.glow()
			who.drift = 0
			if glow > 0:
				who.push(KartRound.PUSHES[glow])
				boosted.emit(who, ["", "blue", "gold", "pink"][glow])
	var by := who.drift * (DRIFT_TURN + DRIFT_MORE * who.wheel * who.drift) if who.drift != 0 else who.wheel * TURN
	who.turn = wrapf(who.turn - by * clampf(who.speed / 7.0, 0.0, 1.0) * (0.5 if who.flying else 1.0) * delta, -PI, PI)
	who.way = lerp_angle(who.way, who.turn, 1.0 - exp(-(1.0 if who.flying else 4.5 if who.drift != 0 else 9.0) * delta))


## The drift button in the air: a trick.
func hop(who: KartFighter) -> void:
	who.wish = 0.4


func _height(who: KartFighter, before: Vector2, delta: float) -> void:
	var ground := arena.height(who.at)
	who.wish = maxf(0.0, who.wish - delta)
	if who.flying and who.trick == 0 and who.wish > 0.0:
		who.wish = 0.0
		who.tricks += 1
		who.trick = who.tricks
		tricked.emit(who)
	if who.flying:
		who.climb -= KartRound.GRAVITY * delta
		who.high += who.climb * delta
		if who.high <= ground:
			who.high = ground
			who.flying = false
			landed.emit(who)
			if who.trick > 0:
				who.push(1.2)
				boosted.emit(who, "trick")
			who.trick = 0
	elif ground < who.high - 0.28:
		who.flying = true
		who.climb = clampf(who.climb, 1.0, 7.5)
		if not who.human and random.randf() < 0.2 + 0.6 * who.skill:
			hop(who)
		jumped.emit(who)
	else:
		who.climb = lerpf(who.climb, (ground - arena.height(before)) / maxf(delta, 0.001), 0.4)
		who.high = ground


# --- presents and powers ---

func there(id: int) -> bool:
	return time >= _taken.get(id, 0.0)


func coin_there(id: int) -> bool:
	return time >= _coins.get(id, 0.0)


func _collect(who: KartFighter) -> void:
	var wide := 1.0 if who.giant > 0.0 else 0.0
	for i in arena.boxes.size():
		if there(i) and who.at.distance_squared_to(arena.boxes[i]) < pow(2.1 + wide, 2.0) and absf(who.high - arena.height(arena.boxes[i])) < 2.2:
			_taken[i] = time + AGAIN
			if who.power == "" and who.rolling <= 0.0:
				who.rolling = 0.7 if who.human else 1.2
			opened.emit(who, i)
	if who.human:  # the others leave the coins to the player
		for i in arena.coins.size():
			if coin_there(i) and who.at.distance_squared_to(arena.coins[i]) < pow(1.9 + wide, 2.0) and absf(who.high - arena.height(arena.coins[i])) < 2.2:
				_coins[i] = time + 25.0
				who.coins += 1
				coin.emit(who, i)


func _draw() -> String:
	var sum := 0.0
	for one in LUCK:
		sum += one
	var pick := random.randf() * sum
	for i in POWERS.size():
		pick -= LUCK[i]
		if pick < 0.0:
			return POWERS[i]
	return "snowball"


## Whom a snowball thrown now would fly to: close and straight ahead.
func target(who: KartFighter) -> KartFighter:
	var best: KartFighter = null
	var good := INF
	var wide := CONE if who.human else CONE * 0.7
	for other in fighters:
		if friends(who, other) or other.balloons <= 0 or other.safe > 0.6:
			continue
		var to := other.at - who.at
		var far := to.length()
		var off := absf(wrapf(atan2(to.x, to.y) - who.turn, -PI, PI))
		if far > REACH or (off > wide and far > 5.0) or off > 1.4:
			continue
		var worth := far * (1.0 + 2.2 * off)
		if worth < good and arena.clear(who.at, other.at, 0.35, maxf(who.high, other.high) + 0.6):
			good = worth
			best = other
	return best


func press(who: KartFighter) -> void:
	if waiting or over:
		return
	if who.power == "":
		if who.rolling <= 0.0:
			honked.emit(who)
		return
	var what := who.power
	match what:
		"snowball":
			who.balls -= 1
			var nose := KartArena.way(who.turn)
			_throw({"kind": what, "at": who.at + nose * 1.9, "y": who.high, "angle": who.turn, "to": target(who), "life": 2.4}, who)
			if who.balls > 0:
				who.held = 0.0
				used.emit(who, what)
				return
		"fish":
			_throw({"kind": what, "at": who.at - KartArena.way(who.turn) * 2.6, "y": arena.height(who.at - KartArena.way(who.turn) * 2.6), "angle": who.turn, "to": null, "life": 18.0}, who)
		_:
			who.set(what, LASTS[what])
	who.power = ""
	used.emit(who, what)


func _throw(shot: Dictionary, who: KartFighter) -> void:
	shot.id = _next
	shot.by = who
	_next += 1
	shots.append(shot)
	thrown.emit(shot)


func _fly(delta: float) -> void:
	for i in range(shots.size() - 1, -1, -1):
		var shot := shots[i]
		shot.life -= delta
		var ends: bool = shot.life <= 0.0
		var by: KartFighter = shot.by
		if shot.kind == "snowball":
			var to: KartFighter = shot.to
			if to:
				var want := to.at - (shot.at as Vector2)
				shot.angle = rotate_toward(shot.angle, atan2(want.x, want.y), (3.4 if by.human else lerpf(0.5, 1.7, by.skill)) * delta)
			var next: Vector2 = shot.at + KartArena.way(shot.angle) * BALL_SPEED * delta
			var ground := arena.height(next)
			shot.y = maxf(ground, float(shot.y) - 7.0 * delta)
			if ground > float(shot.y) + 0.01 or arena.push_out(next, 0.3, float(shot.y) + 0.6) != next:
				ends = true
			shot.at = next
		if not ends:
			for who in fighters:
				if who == by and (shot.kind == "snowball" or shot.life > 16.5) or friends(who, by) and who != by:
					continue
				var wide := (2.0 if by.human else 1.6) + (0.7 if who.giant > 0.0 else 0.0)
				if who.at.distance_squared_to(shot.at) < wide * wide and absf(who.high - float(shot.y)) < 1.8:
					_strike(who, by if who != by else null, shot.kind)
					ends = true
					break
		if ends:
			shots.remove_at(i)
			gone.emit(shot)


## Somebody was hit: a balloon less.
func _strike(who: KartFighter, by: KartFighter, how: String) -> void:
	if who.safe > 0.0 or who.balloons <= 0:
		return
	if who.strong():
		who.bubble = 0.0
		who.safe = 1.0
		guarded.emit(who)
		return
	who.balloons -= 1
	who.safe = 3.0 if who.human else 1.6
	if not who.human:  # the player drives on as if nothing had happened
		who.spun = 0.7
		who.drift = 0
	if by:
		by.points += 1
	if who.balloons <= 0:
		who.fresh = 1.4
	popped.emit(who, by, how)


## Karts that touch: the others make room for the player; whoever is hot, big or just shot forward pops a balloon.
func _touch(delta: float) -> void:
	for i in fighters.size():
		for k in range(i + 1, fighters.size()):
			var one := fighters[i]
			var two := fighters[k]
			var away := two.at - one.at
			var room := 2.3 + (0.8 if one.giant > 0.0 else 0.0) + (0.8 if two.giant > 0.0 else 0.0)
			if away.length_squared() > room * room or absf(one.high - two.high) > 1.5:
				continue
			if not friends(one, two):
				_ram(one, two)
				_ram(two, one)
			var far := maxf(away.length(), 0.01)
			var push := away / far * (room - far) * (1.0 - exp(-10.0 * delta))
			if one.human:
				_aside(two, push)
			elif two.human:
				_aside(one, -push)
			else:
				_aside(two, push * 0.5)
				_aside(one, -push * 0.5)


func _ram(who: KartFighter, other: KartFighter) -> void:
	# a push from a drift or a jump is enough, but only the player can do that to others
	if (who.rams() or who.human and who.boost > 0.0) and not other.rams() and KartArena.way(who.way).dot(other.at - who.at) > 0.0:
		_strike(other, who, "ram")


func _aside(who: KartFighter, by: Vector2) -> void:
	who.at = arena.push_out(who.at + by, KartArena.ROOM, who.high)
	who.high = maxf(who.high, arena.height(who.at)) if who.flying else arena.height(who.at)


# --- the score ---

func points_of(team: int) -> int:
	var sum := 0
	for who in fighters:
		if who.team == team:
			sum += who.points
	return sum


## Places; with as many points as somebody else the player is in front.
func rank() -> void:
	if teams:
		var mine := points_of(0)
		var their := points_of(1)
		for who in fighters:
			who.place = 1 if (mine >= their) == (who.team == 0) else 2
		return
	for who in fighters:
		who.place = 1
		for other in fighters:
			if other != who and (other.points > who.points or other.points == who.points and other.index < who.index):
				who.place += 1
