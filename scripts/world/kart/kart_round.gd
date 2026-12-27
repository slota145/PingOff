class_name KartRound
extends RefCounted
## The rules of the kart race: five karts, two laps, presents with powers. No pictures; kart.gd listens to the signals.
## Made so that nobody gets angry: the barriers only slow a little, nobody can push the player, a hit slows it for a moment and then it is safe.

signal coin(who: KartRacer, thing: Dictionary)
signal opened(who: KartRacer, thing: Dictionary)
signal got(who: KartRacer, what: String)
signal used(who: KartRacer, what: String)
## how: strip, blue, gold, landing, start
signal boosted(who: KartRacer, how: String)
signal jumped(who: KartRacer)
signal landed(who: KartRacer)
signal hit(who: KartRacer, by: String)
signal guarded(who: KartRacer, by: String)
signal rubbed(who: KartRacer)
signal honked(who: KartRacer)
signal squashed(who: KartRacer, by: KartRacer)
signal overtook(who: KartRacer, other: KartRacer)
signal lapped(who: KartRacer, lap: int)
signal thrown(shot: Dictionary)
signal gone(shot: Dictionary)
signal finished(who: KartRacer)

const COUNT := 5
const LAPS := 2
const TOP := 19.0
const PUSH := 9.0
const COAST := 5.5
const TURN := 0.92
const DRIFT_TURN := 1.12
## How much of every bend the kart follows by itself.
const HELP := 0.40
const MOST := 0.85
const WIDE := 0.95
const GRAVITY := 17.0
const BLUE := 0.5
const GOLD := 1.25
const BOOST := 6.0
const COINS_MAX := 10
const COIN_SPEED := 0.05
const POWERS: Array[String] = ["chili", "bubble", "snowball", "fish", "magnet", "cloud", "rainbow", "giant"]
const SECONDS: Dictionary[String, float] = {"chili": 2.2, "bubble": 9.0, "magnet": 6.0, "rainbow": 4.0, "giant": 5.0}
## How likely each power is for the first, for the middle and for the last.
const LUCK: Dictionary[String, Vector3] = {
	"bubble": Vector3(3, 2, 0), "fish": Vector3(4, 1, 0), "magnet": Vector3(3, 2, 1), "snowball": Vector3(1, 4, 2),
	"chili": Vector3(1, 3, 4), "cloud": Vector3(0, 1, 3), "rainbow": Vector3(0, 1, 3), "giant": Vector3(0, 2, 3),
}
## The computer's karts stay near the player: m/s for every metre between them, and at most.
const BAND := 0.10
const BAND_MOST := 3.0

var track: KartTrack
var random := RandomNumberGenerator.new()
var racers: Array[KartRacer] = []
var me: KartRacer
var time := 0.0
var level := 0.0
## Before the start: karts stand, the pedal may be pressed.
var waiting := true
## {id, kind: snowball or fish, s, u, speed, to, by, life}
var shots: Array[Dictionary] = []
## id of present or coin -> time when it is back.
var _taken: Dictionary[int, float] = {}
var _coins: Dictionary[int, float] = {}
var over := false
var _done := 0
var _next := 1
var _pedal := -1.0


## who: species, the player first; cars likewise.
func _init(way: KartTrack, who: Array[String], cars: Array[String], hard: float, race_seed: int) -> void:
	track = way
	level = hard
	random.seed = race_seed
	for i in who.size():
		var one := KartRacer.new()
		one.index = i
		one.species = who[i]
		one.car = cars[i]
		one.human = i == 0
		# the player starts in the middle, a bit behind: somebody to overtake
		one.s = -6.5 if i == 0 else [-3.2, -3.2, -0.6, -0.6][(i - 1) % 4]
		one.u = [0.0, -2.8, 2.8, -5.4, 5.4][i % 5]
		one.lane = one.u
		one.skill = clampf(lerpf(0.05, 0.9, level) + (i - 2.5) * 0.12, 0.0, 1.0)
		racers.append(one)
	me = racers[0]
	_rank(true)


func lap_of(who: KartRacer) -> int:
	return clampi(int(floorf(who.s / track.long)) + 1, 1, LAPS)


func finish() -> float:
	return track.long * LAPS


## The green light. Who has pressed the pedal in the last moment gets a push.
func start() -> void:
	waiting = false
	if me.gas and _pedal >= 0.0 and _pedal < 1.3:
		me.boost = 1.1
		me.speed = 9.0
		boosted.emit(me, "start")


func step(delta: float) -> void:
	if waiting:
		_pedal = -1.0 if not me.gas else maxf(_pedal, 0.0) + delta
		for who in racers:
			who.wheel = lerpf(who.wheel, who.steer, 1.0 - exp(-12.0 * delta))
		return
	time += delta
	for who in racers:
		if not who.human or who.done():
			KartBrain.think(self, who, delta)
		_move(who, delta)
		if not who.done():
			_meet(who)
	_apart(delta)
	_fly(delta)
	_rank()


# --- driving ---

func top_speed(who: KartRacer) -> float:
	var speed := TOP + COIN_SPEED * mini(who.coins, COINS_MAX)
	if who.done():
		return speed * 0.7
	if who.chili > 0.0:
		speed += 10.0
	elif who.rainbow > 0.0:
		speed += 7.0
	elif who.boost > 0.0:
		speed += BOOST
	elif who.giant > 0.0:
		speed += 3.0
	if who.magnet > 0.0:
		speed += 1.0
	if who.human:
		speed += 0.35 * (who.place - 1)
	else:
		speed += -2.3 + 3.2 * who.skill + clampf((me.s - who.s) * BAND, -BAND_MOST * (1.2 - 0.6 * level), BAND_MOST)
	if who.snowed > 0.0 and not who.strong():
		speed *= 0.76
	if who.spun > 0.0:
		speed *= 0.42
	if who.rubbing:
		speed *= 0.82
	return speed


func _move(who: KartRacer, delta: float) -> void:
	for what: String in ["boost", "chili", "bubble", "magnet", "rainbow", "giant", "snowed", "spun", "safe", "polite"]:
		who.set(what, maxf(0.0, float(who.get(what)) - delta))
	if who.rolling > 0.0:
		who.rolling -= delta
		if who.rolling <= 0.0:
			who.power = _draw(who)
			who.held = 0.0
			who.patience = random.randf_range(0.8, 4.0)
			got.emit(who, who.power)
	elif who.power != "":
		who.held += delta
	var pushed := who.boost > 0.0 or who.chili > 0.0 or who.rainbow > 0.0
	var wanted := top_speed(who) if who.gas or pushed else 0.0
	var pull := COAST if not who.gas and not pushed else 26.0 if wanted < who.speed - 1.0 and who.spun > 0.0 else 22.0 if pushed else PUSH if wanted > who.speed else 8.0
	who.speed = move_toward(who.speed, wanted, pull * delta)
	_steer(who, delta)
	var bend := track.bend_at(who.s)
	var along := who.speed * cos(who.turn) / maxf(0.55, 1.0 - who.u * bend)
	var before := who.s
	who.s += along * delta
	who.u += who.speed * sin(who.turn) * delta
	who.turn -= along * bend * (1.0 - HELP) * delta
	var most := track.half_at(who.s) - WIDE
	var rub := absf(who.u) > most
	if rub:
		who.u = clampf(who.u, -most, most)
		# the soft barrier turns it along the road
		if signf(who.turn) == signf(who.u):
			if not who.rubbing and absf(who.turn) * who.speed > 2.0:
				rubbed.emit(who)
			who.turn = lerpf(who.turn, -signf(who.u) * 0.06, 1.0 - exp(-14.0 * delta))
	who.rubbing = rub
	_height(who, before, delta)
	if not who.done():
		if int(floorf(who.s / track.long)) > int(floorf(before / track.long)) and before > 0.0 and who.s < finish():
			lapped.emit(who, lap_of(who))
		if who.s >= finish():
			_done += 1
			who.time = maxf(time, 0.01)
			who.place = _done
			finished.emit(who)
			if _done == racers.size():
				over = true


func _steer(who: KartRacer, delta: float) -> void:
	who.wheel = lerpf(who.wheel, clampf(who.steer, -1.0, 1.0), 1.0 - exp(-11.0 * delta))
	var fast := clampf(who.speed / 9.0, 0.0, 1.0)
	var side := int(signf(who.steer)) if absf(who.steer) > 0.5 else 0
	if who.drift == 0:
		who._held = who._held + delta if side != 0 and who.gas and who.speed > 11.0 and not who.flying and who.spun <= 0.0 else 0.0
		if who._held > 0.22:
			who.drift = side
			who.sparks = 0.0
	else:
		if not who.flying:
			who.sparks += delta
		if who.spun > 0.0 or who.speed < 8.0:
			who.drift = 0
		elif who.steer * who.drift < 0.3 or not who.gas:
			var glow := who.glow()
			who.drift = 0
			if glow > 0:
				who.boost = maxf(who.boost, 0.75 if glow == 1 else 1.5)
				boosted.emit(who, "blue" if glow == 1 else "gold")
	if who.spun <= 0.0:
		who.turn += who.wheel * (DRIFT_TURN if who.drift != 0 else TURN) * fast * (0.35 if who.flying else 1.0) * delta
	if absf(who.steer) < 0.2:
		who.turn *= exp(-2.6 * delta)
	who.turn = clampf(who.turn, -MOST, MOST)


func _height(who: KartRacer, before: float, delta: float) -> void:
	var ground := track.ramp_at(who.s)
	if who.flying:
		who.climb -= GRAVITY * delta
		who.high += who.climb * delta
		if who.high <= ground:
			who.high = ground
			who.flying = false
			landed.emit(who)
			who.boost = maxf(who.boost, 0.55)
			boosted.emit(who, "landing")
	elif ground < who.high - 0.3:
		who.flying = true
		who.climb = clampf(who.speed * 0.30, 3.0, 7.0)
		jumped.emit(who)
	else:
		who.climb = (ground - track.ramp_at(before)) / maxf(delta, 0.001)
		who.high = ground


# --- things on the road ---

func there(cube: Dictionary) -> bool:
	return time >= _taken.get(cube.id, 0.0)


func coin_there(one: Dictionary) -> bool:
	return time >= _coins.get(one.id, 0.0)


func _meet(who: KartRacer) -> void:
	var wide := 1.0 if who.giant > 0.0 else 0.0
	for cube in track.cubes:
		if absf(track.ahead(who.s, cube.s)) < 1.4 and absf(who.u - float(cube.u)) < 1.5 + wide and who.high < 2.0 and there(cube):
			_taken[cube.id] = time + 2.6
			if who.power == "" and who.rolling <= 0.0:
				who.rolling = 1.0 if who.human else 1.6
			opened.emit(who, cube)
	var near := 5.0 if who.magnet > 0.0 else 1.35 + wide
	for one in track.coins:
		if absf(track.ahead(who.s, one.s)) < (5.0 if who.magnet > 0.0 else 1.3) and absf(who.u - float(one.u)) < near and coin_there(one):
			_coins[one.id] = time + 12.0
			who.coins += 1
			coin.emit(who, one)
	for strip in track.strips:
		if absf(track.ahead(who.s, strip.s)) < 1.6 and absf(who.u - float(strip.u)) < 2.1 and who.high < 0.4 and who.boost < 0.8:
			who.boost = 1.1
			boosted.emit(who, "strip")


func _draw(who: KartRacer) -> String:
	var t := (who.place - 1.0) / maxf(1.0, racers.size() - 1.0)
	var parts: Array[float] = []
	var sum := 0.0
	for what in POWERS:
		var luck := LUCK[what]
		var much := lerpf(luck.x, luck.y, t * 2.0) if t < 0.5 else lerpf(luck.y, luck.z, t * 2.0 - 1.0)
		parts.append(much)
		sum += much
	var pick := random.randf() * sum
	for i in parts.size():
		pick -= parts[i]
		if pick < 0.0:
			return POWERS[i]
	return "chili"


## The big button: the power from the present, or the horn.
func press(who: KartRacer) -> void:
	if who.done() or waiting:
		if waiting:
			honk(who)
		return
	if who.power == "":
		if who.rolling <= 0.0:
			honk(who)
		return
	var what := who.power
	who.power = ""
	match what:
		"snowball":
			_throw({"kind": "snowball", "s": who.s + 2.4, "u": who.u, "speed": who.speed + 15.0, "to": _before(who), "life": 3.2}, who)
		"fish":
			_throw({"kind": "fish", "s": who.s - 2.6, "u": who.u, "speed": 0.0, "to": null, "life": 16.0}, who)
		"cloud":
			for other in racers:
				if other != who and other.place < who.place and not other.done() and absf(other.s - who.s) < 160.0:
					_strike(other, "cloud")
		_:
			who.set(what, SECONDS[what])
			if what in ["chili", "rainbow"]:
				who.spun = 0.0
				who.snowed = 0.0
	used.emit(who, what)


## Whoever is close in front politely moves to the side.
func honk(who: KartRacer) -> void:
	honked.emit(who)
	for other in racers:
		var far := other.s - who.s
		if not other.human and far > 0.0 and far < 16.0 and absf(other.u - who.u) < 3.2:
			other.polite = 1.6
			other.lane = clampf(who.u + (4.4 if other.u >= who.u else -4.4), -5.6, 5.6)
			if absf(other.lane - who.u) < 3.0:
				other.lane = -signf(who.u) * 3.5


func _before(who: KartRacer) -> KartRacer:
	var best: KartRacer = null
	for other in racers:
		if other != who and not other.done() and other.s > who.s and other.s - who.s < 70.0 and (best == null or other.s < best.s):
			best = other
	return best


func _throw(shot: Dictionary, who: KartRacer) -> void:
	shot.id = _next
	shot.by = who
	_next += 1
	shots.append(shot)
	thrown.emit(shot)


func _fly(delta: float) -> void:
	for i in range(shots.size() - 1, -1, -1):
		var shot := shots[i]
		shot.life -= delta
		shot.s += shot.speed * delta
		var to: KartRacer = shot.to
		if to:
			shot.u = move_toward(shot.u, to.u, 7.0 * delta)
		var ends: bool = shot.life <= 0.0
		for who in racers:
			if ends or who.done() or (who == shot.by and (shot.kind == "snowball" or shot.life > 14.8)):
				continue
			if absf(track.ahead(who.s, shot.s)) < 1.5 and absf(who.u - float(shot.u)) < 1.25 and who.high < 1.2:
				_strike(who, shot.kind)
				ends = true
		if ends:
			shots.remove_at(i)
			gone.emit(shot)


func _strike(who: KartRacer, by: String) -> void:
	if who.safe > 0.0 or who.done():
		return
	if who.strong() or who.chili > 0.0:
		if who.bubble > 0.0:
			who.bubble = 0.0
		who.safe = 1.0
		guarded.emit(who, by)
		return
	if by == "cloud":
		who.snowed = 1.6 if who.human else 3.2
	else:
		who.spun = 0.65 if who.human else 1.15
		who.drift = 0
	who.safe = 5.0 if who.human else 2.0
	hit.emit(who, by)


## Karts that touch: the player drives on as if nothing happened, the others make room.
func _apart(delta: float) -> void:
	for i in racers.size():
		for k in range(i + 1, racers.size()):
			var one := racers[i]
			var two := racers[k]
			var far := two.s - one.s
			var side := two.u - one.u
			var big := 1.0 if one.giant > 0.0 or two.giant > 0.0 else 0.0
			if absf(far) > 2.3 + big or absf(side) > 1.8 + big or absf(one.high - two.high) > 1.2:
				continue
			if one.giant > 0.0 and not two.strong() and two.safe <= 0.0 and not two.human:
				_squash(two, one)
			elif two.giant > 0.0 and not one.strong() and one.safe <= 0.0 and not one.human:
				_squash(one, two)
			var push := (1.8 + big - absf(side)) * (1.0 if side >= 0.0 else -1.0)
			var quick := 1.0 - exp(-9.0 * delta)
			if one.human:
				_aside(two, push * quick)
			elif two.human:
				_aside(one, -push * quick)
			else:
				_aside(two, push * quick * 0.5)
				_aside(one, -push * quick * 0.5)


func _aside(who: KartRacer, by: float) -> void:
	var most := track.half_at(who.s) - WIDE
	var to := who.u + by
	if absf(to) > most:  # no room: let the other one go first
		who.speed = maxf(0.0, who.speed - 0.35)
	who.u = clampf(to, -most, most)


func _squash(who: KartRacer, by: KartRacer) -> void:
	who.spun = 0.9
	who.safe = 2.5
	who.drift = 0
	squashed.emit(who, by)


func _rank(quiet := false) -> void:
	var order := racers.filter(func(one: KartRacer) -> bool: return not one.done())
	order.sort_custom(func(a: KartRacer, b: KartRacer) -> bool: return a.s > b.s if not is_equal_approx(a.s, b.s) else a.index < b.index)
	for i in order.size():
		var who: KartRacer = order[i]
		var now := _done + i + 1
		if now < who.place and not quiet:
			var other: KartRacer = null
			for one in racers:
				if one != who and one.place == now:
					other = one
			if other:
				overtook.emit(who, other)
		who.place = now


## Nobody waits for the last ones: they get their times at once.
func hurry() -> void:
	for who in racers.filter(func(one: KartRacer) -> bool: return not one.done()):
		who.time = time + (finish() - who.s) / TOP
	_done = racers.size()
	over = true
