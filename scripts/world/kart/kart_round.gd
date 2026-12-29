class_name KartRound
extends RefCounted
## The rules of the kart race: eight karts, two laps, presents with powers, a shortcut and second roads, big things that move, more to boost in the last lap. No pictures; kart.gd listens to the signals.
## Made so that nobody gets angry: the barriers only slow a little, nobody can push the player, a hit slows it for a moment and then it is safe.

signal coin(who: KartRacer, thing: Dictionary)
signal opened(who: KartRacer, thing: Dictionary)
signal got(who: KartRacer, what: String)
signal used(who: KartRacer, what: String)
## how: strip, blue, gold, landing, start
signal boosted(who: KartRacer, how: String)
signal jumped(who: KartRacer)
signal landed(who: KartRacer)
## In the air, after the button.
signal tricked(who: KartRacer)
## The sparks of the drift got a new colour.
signal glowed(who: KartRacer, glow: int)
signal hit(who: KartRacer, by: String)
signal guarded(who: KartRacer, by: String)
## hard: 0..1, how straight into the barrier.
signal rubbed(who: KartRacer, hard: float)
## Into something big that moves; strong: it flies away instead.
signal bumped(who: KartRacer, mover: KartMover, strong: bool)
## The light of the saucer has thrown it forward.
signal lifted(who: KartRacer, mover: KartMover)
## The player has begun the last lap.
signal finale
signal turned_off(who: KartRacer)
signal honked(who: KartRacer)
signal screwed(who: KartRacer, one: Dictionary)
signal squashed(who: KartRacer, by: KartRacer)
signal overtook(who: KartRacer, other: KartRacer)
signal lapped(who: KartRacer, lap: int)
signal thrown(shot: Dictionary)
signal gone(shot: Dictionary)
signal finished(who: KartRacer)

const COUNT := 8
const LAPS := 2
const TOP := 24.5
const PUSH := 11.0
const COAST := 7.0
## The wheel turned all the way: so far the nose turns in a second. Nothing turns by itself: a bend has to be steered.
const TURN := 1.65
## On a drift the nose turns all the time, less or more with the wheel. With the thumb in the middle it goes round a bend of 38 metres, as most of ours
## are; turned away from the bend it goes straight on, so one can slide as long as the bend is.
const DRIFT_TURN := 0.64
const DRIFT_MORE := 0.68
## How quickly the kart goes where the nose points: rolling, on a drift, in the air.
const GRIP := 8.5
const SLIP := 4.2
const AIR := 0.4
## With the option "help in bends": so much of every bend the kart follows by itself.
const HELP := 0.40
const MOST := 1.0
const WIDE := 0.95
const GRAVITY := 17.0
const BLUE := 0.4
const GOLD := 1.1
const PINK := 2.2
## Pushes after a drift: seconds.
const PUSHES: Array[float] = [0.0, 0.8, 1.4, 2.1]
const BOOST := 7.5
## What one step of a part is worth: m/s.
## Where the champions of the career stand.
const CHAMPIONS: Array[int] = [4, 5, 6, 1]
## Where the only opponent of a duel stands.
const DUEL := 1
const ENGINE := 0.55
const TURBO := 0.45
## In the wind of somebody in front: from, to (metres), how far aside, seconds until it shoots out.
const DRAFT := Vector2(2.5, 17.0)
const DRAFT_SIDE := 1.7
const DRAFT_TIME := 1.1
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
const BAND_MOST := 5.0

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
var movers: Array[KartMover] = []
## The strips of the last lap shine.
var last := false
var _taken: Dictionary[int, float] = {}
var _coins: Dictionary[int, float] = {}
var over := false
## Golden screws on the road of the career: {id, s (from the first start), u, cut}; each only once.
var screws: Array[Dictionary] = []
## 0 = the player steers alone, HELP = the kart helps in bends.
var help := 0.0
var _done := 0
var _next := 1
var _pedal := -1.0


## who: species, the player first; cars likewise.
func _init(way: KartTrack, who: Array[String], cars: Array[String], hard: float, race_seed: int) -> void:
	track = way
	level = hard
	random.seed = race_seed
	movers = track.movers()
	for i in who.size():
		var one := KartRacer.new()
		one.index = i
		one.species = who[i]
		one.car = cars[i]
		one.human = i == 0
		# the player starts in the middle, a bit behind: somebody to overtake
		one.s = [-8.0, -4.4, -4.4, -4.4, -0.8, -0.8, -0.8, -8.0][i % 8]
		one.u = [0.0, -3.6, 3.6, 0.0, -3.6, 3.6, 0.0, 3.6][i % 8]
		one.lane = one.u
		one.skill = clampf(lerpf(0.05, 0.9, level) + (i - 4.0) * 0.08, 0.0, 1.0)
		racers.append(one)
	me = racers[0]
	_rank(true)


## A race of the career: champions sit at the front, screws lie on the road, everybody is as quick as the stop wants.
func make_career(stop: int, fails: int, season: int, parts := 0) -> void:
	var champions := KartCareer.rivals(stop)
	for who in racers:
		if not who.human:
			who.extra = KartCareer.extra(stop, fails, season, parts)
	for i in champions.size():
		var who := racers[CHAMPIONS[i] if racers.size() > 2 else DUEL]
		who.champion = champions[i]
		who.skill = clampf(who.skill + 0.15, 0.0, 1.0)
		who.extra += 0.9
	for i in KartCareer.ON_ROAD:
		var s := track.long * LAPS * (i + 0.6 + random.randf_range(-0.2, 0.2)) / KartCareer.ON_ROAD
		var on := fposmod(s, track.long)
		if track.no_road(on) or track.no_road(on + 4.0) or track.no_road(on - 4.0):
			s += 45.0
			on = fposmod(s, track.long)
		# on a side road, where the two run side by side
		var cut := 0
		for k in track.sides.size():
			if on > track.sides[k].split + 12.0 and on < track.sides[k].join - 12.0 and i % 2 == 0:
				cut = k + 1
		screws.append({"id": i, "s": s, "u": random.randf_range(-2.0, 2.0) if cut > 0 else random.randf_range(-4.2, 4.2), "cut": cut})


## A free race: whoever has many parts (all steps together) meets quicker opponents, but only the good drivers.
func keep_up(steps: int) -> void:
	for who in racers:
		if not who.human:
			who.extra = 0.2 * steps * level


## Places of the champions.
func champion_places() -> Array[int]:
	_rank(true)
	var out: Array[int] = []
	for who in racers:
		if who.champion != "":
			out.append(who.place)
	return out


func lap_of(who: KartRacer) -> int:
	return clampi(int(floorf(who.s / track.long)) + 1, 1, LAPS)


func finish() -> float:
	return track.long * LAPS


## The green light. Who has pressed the pedal in the last moment gets a push.
func start() -> void:
	waiting = false
	if me.gas and _pedal >= 0.0 and _pedal < 1.3 + 0.3 * me.start:
		me.push(1.1 + 0.15 * me.start)
		me.speed = 12.0 + 1.4 * me.start
		boosted.emit(me, "start")


func step(delta: float) -> void:
	if waiting:
		_pedal = -1.0 if not me.gas else maxf(_pedal, 0.0) + delta
		for who in racers:
			who.wheel = lerpf(who.wheel, who.steer, 1.0 - exp(-12.0 * delta))
		return
	time += delta
	for mover in movers:
		mover.go(time)
	for who in racers:
		if not who.human or who.done():
			KartBrain.think(self, who, delta)
		_wind(who, delta)
		_move(who, delta)
		if not who.done():
			_meet(who)
	_apart(delta)
	_fly(delta)
	_rank()


# --- driving ---

func top_speed(who: KartRacer) -> float:
	var speed := TOP + COIN_SPEED * mini(who.coins, COINS_MAX) + ENGINE * who.engine
	if who.done():
		return speed * 0.7
	if who.chili > 0.0:
		speed += 12.0
	elif who.rainbow > 0.0:
		speed += 8.5
	elif who.boost > 0.0:
		speed += TURBO * who.turbo + BOOST * (1.0 if who.human else lerpf(0.35, 0.95, level))  # they drift too, on easy it hardly helps them
	elif who.giant > 0.0:
		speed += 3.5
	if who.magnet > 0.0:
		speed += 1.0
	if who.drift == 0:
		speed *= 1.0 - (0.09 - 0.013 * who.tyres) * who.wheel * who.wheel  # a hard turn costs a bit, a drift does not
	if who.cut > 0:
		if track.sides[who.cut - 1].kind == "":  # so a shortcut is always worth it, also against a long drift
			speed += 3.0
		else:
			speed *= track.sides[who.cut - 1].quick
	else:  # in the mouths of a second road, beside the main one
		speed *= track.quick_at(who.s, who.u)
	if who.draft > 0.0:
		speed += 1.5
	if who.human:
		speed += 0.35 * (who.place - 1)
	else:
		speed += who.extra - 2.3 + 3.2 * who.skill + clampf((me.s - who.s) * lerpf(0.30, BAND, sqrt(level)), -BAND_MOST * lerpf(2.4, 0.5, sqrt(level)), BAND_MOST * 0.7)
	if who.snowed > 0.0 and not who.strong():
		speed *= 0.76
	if who.spun > 0.0:
		speed *= 0.42
	if who.rubbing:
		speed *= 0.82 + 0.02 * who.tyres
	return speed


func _move(who: KartRacer, delta: float) -> void:
	for what: String in ["boost", "chili", "bubble", "magnet", "rainbow", "giant", "snowed", "spun", "safe", "polite", "bumped", "loose"]:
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
	var pull := COAST if not who.gas and not pushed else 30.0 if wanted < who.speed - 1.0 and who.spun > 0.0 else 26.0 if pushed else PUSH * (1.0 + 0.16 * who.start) if wanted > who.speed else 8.0
	who.speed = move_toward(who.speed, wanted, pull * delta)
	_steer(who, delta)
	var bend := track.bend_at(who.s, who.cut)
	var along := who.speed * cos(who.way) / maxf(0.55, 1.0 - who.u * bend)
	var before := who.s
	who.s = track.go(who.s, along * delta, who.cut)
	who.u += who.speed * sin(who.way) * delta
	var by := along * bend * (1.0 - (help if who.human else 0.0)) * delta
	who.turn -= by
	who.way -= by
	_fork(who, before, delta)
	var most := track.room_at(who.s, signf(who.u), who.cut) - WIDE
	if who.loose > 0.0:  # just off the shortcut: the wall is behind it
		most = maxf(most, absf(who.u))
	var rub := absf(who.u) > most
	if rub:
		who.u = move_toward(who.u, clampf(who.u, -most, most), 26.0 * delta)  # never a jerk
		# the soft barrier turns it along the road
		if signf(who.way) == signf(who.u):
			var hard := sin(absf(who.way)) * who.speed
			if not who.rubbing and hard > 2.0:
				who.speed *= 1.0 - 0.22 * clampf(hard / 14.0, 0.0, 1.0)
				rubbed.emit(who, clampf(hard / 14.0, 0.0, 1.0))
			who.way = lerpf(who.way, -signf(who.u) * 0.05, 1.0 - exp(-14.0 * delta))
		if signf(who.turn) == signf(who.u):
			who.turn = lerpf(who.turn, -signf(who.u) * 0.05, 1.0 - exp(-(5.0 if who.drift != 0 else 9.0) * delta))
	who.rubbing = rub
	_height(who, before, delta)
	if not who.done():
		if who == me and not last and lap_of(who) == LAPS:
			last = true
			finale.emit()
		if int(floorf(who.s / track.long)) > int(floorf(before / track.long)) and before > 0.0 and who.s < finish():
			lapped.emit(who, lap_of(who))
		if who.s >= finish():
			_done += 1
			who.time = maxf(time, 0.01)
			who.place = _done
			finished.emit(who)
			if _done == racers.size():
				over = true


## Off to a side road and back again.
func _fork(who: KartRacer, before: float, delta: float) -> void:
	var on := fposmod(who.s, track.long)
	var was := on - (who.s - before)
	if who.cut > 0:
		var join := track.sides[who.cut - 1].join
		var back_push := track.sides[who.cut - 1].kind != ""
		if on >= join and was < join:
			_change(who, 0)
			if back_push:
				who.push(1.0)
		return
	for i in track.sides.size():
		var road := track.sides[i]
		if was >= road.split or on < road.split - 11.0 or who.u * road.side <= 0.0:
			continue
		# in front of the wall between the two: softly to the nearer side
		var wall := track.half_at(who.s) + 0.3
		var by := who.u * road.side - wall
		if absf(by) < WIDE + 0.4:
			who.u += (6.0 if by > 0.0 else -6.0) * delta * road.side
		if on >= road.split - 1.5 and by > 0.0:
			_change(who, i + 1)
			who.push(1.3)
			turned_off.emit(who)
			return


func _change(who: KartRacer, road: int) -> void:
	var lap := floorf(who.s / track.long) * track.long
	var on := fposmod(who.s, track.long)
	var to := track.other_road(on, who.u, who.cut, road)
	var by := track.turn_between(on, who.cut, to.x, road)
	who.s = lap + to.x
	who.u = to.y
	who.turn += by
	who.way += by
	who.cut = road
	who.loose = 0.0 if road > 0 else 0.4
	who.lane = 0.0 if road > 0 else clampf(who.u, -5.0, 5.0)


func _steer(who: KartRacer, delta: float) -> void:
	who.wheel = lerpf(who.wheel, clampf(who.steer, -1.0, 1.0), 1.0 - exp(-13.0 * delta))
	var fast := clampf(who.speed / 10.0, 0.0, 1.0)
	if who.drift == 0:
		if who.slip and absf(who.steer) > 0.25 and who.speed > TOP * 0.45 and not who.flying and who.spun <= 0.0:
			who.drift = int(signf(who.steer))
			who.sparks = 0.0
	else:
		var before := who.glow()
		if not who.flying:  # the more it turns, the quicker they grow
			who.sparks += delta * (1.0 + 0.09 * who.tyres) * (0.9 + 0.35 * clampf(who.wheel * who.drift, 0.0, 1.0))
		if who.glow() > before:
			glowed.emit(who, who.glow())
		if who.spun > 0.0 or who.speed < TOP * 0.32:
			who.drift = 0
		elif not who.slip and not who.flying:
			var glow := who.glow()
			who.drift = 0
			if glow > 0:
				who.push(PUSHES[glow])
				boosted.emit(who, ["", "blue", "gold", "pink"][glow])
	if who.spun <= 0.0:
		var by := who.drift * (DRIFT_TURN + DRIFT_MORE * who.wheel * who.drift) if who.drift != 0 else who.wheel * TURN
		who.turn += by * fast * (0.35 if who.flying else 1.0) * delta
	if who.human and help > 0.0 and absf(who.steer) < 0.2 and who.drift == 0:
		who.turn *= exp(-2.6 * delta)
	who.turn = clampf(who.turn, -MOST, MOST)
	who.way = lerpf(who.way, who.turn, 1.0 - exp(-(AIR if who.flying else SLIP if who.drift != 0 else GRIP) * delta))


## Somebody close in front takes the wind away: a moment there, and out it shoots.
func _wind(who: KartRacer, delta: float) -> void:
	if who.draft < 0.0:
		who.draft = minf(0.0, who.draft + delta * 0.4)
		return
	var there := false
	for other in racers:
		var far := other.s - who.s
		if other != who and other.cut == who.cut and far > DRAFT.x and far < DRAFT.y and absf(other.u - who.u) < DRAFT_SIDE:
			there = true
	if not there or who.boost > 0.0 or who.speed < TOP * 0.6:
		who.draft = maxf(0.0, who.draft - delta * 1.5)
		return
	who.draft += delta / DRAFT_TIME
	if who.draft >= 1.0:
		who.draft = -1.0
		who.push(1.0)
		boosted.emit(who, "draft")


## The drift button was pushed: in the air (or a moment before) it is a trick.
func hop(who: KartRacer) -> void:
	who.wish = 0.4


func _trick(who: KartRacer, delta: float) -> void:
	who.wish = maxf(0.0, who.wish - delta)
	if who.flying and who.trick == 0 and who.wish > 0.0:
		who.wish = 0.0
		who.tricks += 1
		who.trick = who.tricks
		tricked.emit(who)


func _height(who: KartRacer, before: float, delta: float) -> void:
	var ground := track.ramp_at(who.s, who.cut)
	var empty := who.cut == 0 and track.no_road(who.s)
	_trick(who, delta)
	if who.flying:
		who.climb -= GRAVITY * delta
		if empty:  # nobody ever falls into the canyon
			who.climb = maxf(who.climb, -3.0 if who.high > 1.4 else 0.0)
		who.high += who.climb * delta
		if who.high <= ground and not empty:
			who.high = ground
			who.flying = false
			landed.emit(who)
			who.push(1.2 if who.trick > 0 else 0.4)
			boosted.emit(who, "trick" if who.trick > 0 else "landing")
			who.trick = 0
	elif ground < who.high - 0.3 or track.crest(before, who.s, who.cut):
		who.flying = true
		who.climb = clampf(who.speed * 0.30, 3.0, 7.0)
		if not who.human and random.randf() < 0.2 + 0.6 * who.skill:
			hop(who)
		jumped.emit(who)
	else:
		who.climb = (ground - track.ramp_at(before, who.cut)) / maxf(delta, 0.001)
		who.high = ground


# --- things on the road ---

func there(cube: Dictionary) -> bool:
	return time >= _taken.get(cube.id, 0.0)


func coin_there(one: Dictionary) -> bool:
	return time >= _coins.get(one.id, 0.0)


func _meet(who: KartRacer) -> void:
	var wide := 1.0 if who.giant > 0.0 else 0.0
	for cube in track.cubes:
		if cube.cut == who.cut and absf(track.ahead(who.s, cube.s)) < 1.4 and absf(who.u - float(cube.u)) < 1.5 + wide and who.high < 2.0 and there(cube):
			_taken[cube.id] = time + 2.6
			if who.power == "" and who.rolling <= 0.0:
				who.rolling = 1.0 if who.human else 1.6
			opened.emit(who, cube)
	var near := 5.0 if who.magnet > 0.0 else 1.35 + wide
	for one in track.coins:
		if one.cut == who.cut and absf(track.ahead(who.s, one.s)) < (5.0 if who.magnet > 0.0 else 1.3) and absf(who.u - float(one.u)) < near and coin_there(one):
			_coins[one.id] = time + 12.0
			who.coins += 1
			coin.emit(who, one)
	if who.human:
		for i in range(screws.size() - 1, -1, -1):
			var one := screws[i]
			if one.cut == who.cut and absf(who.s - float(one.s)) < (5.0 if who.magnet > 0.0 else 1.5) and absf(who.u - float(one.u)) < near + 0.5:
				screws.remove_at(i)
				who.screws += 1
				screwed.emit(who, one)
	for strip: Dictionary in (track.strips + track.late if last else track.strips):
		if strip.cut == who.cut and absf(track.ahead(who.s, strip.s)) < 1.6 and absf(who.u - float(strip.u)) < 2.1 and who.high < 0.4 and who.boost < 0.8:
			who.push(1.1)
			boosted.emit(who, "strip")
	if who.bumped <= 0.0 and who.cut == 0:
		for mover in movers:
			var kind: Dictionary = KartMover.KINDS[mover.kind]
			if absf(track.ahead(who.s, mover.s)) < float(kind.long) + 0.7 + wide and absf(who.u - mover.u) < float(kind.wide) + 0.5 + wide and (who.high < 1.7 or mover.helps()) and mover.there(time):
				_bump(who, mover)


func _bump(who: KartRacer, mover: KartMover) -> void:
	who.bumped = 2.2
	if mover.helps():
		who.push(1.6)
		lifted.emit(who, mover)
		return
	if who.strong() or who.chili > 0.0:
		mover.away = time + KartMover.FLOWN
		bumped.emit(who, mover, true)
		return
	who.speed *= 0.45
	who.boost = 0.0
	who.drift = 0
	who.spun = 0.35 if who.human else 0.7
	bumped.emit(who, mover, false)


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
			_throw({"kind": "snowball", "s": who.s + 2.4, "u": who.u, "cut": who.cut, "speed": maxf(who.speed, TOP * 0.9) + 16.0, "to": _before(who), "life": 3.2}, who)
		"fish":
			_throw({"kind": "fish", "s": who.s - 2.6, "u": who.u, "cut": who.cut, "speed": 0.0, "to": null, "life": 16.0}, who)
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
		if not other.human and other.cut == who.cut and far > 0.0 and far < 16.0 and absf(other.u - who.u) < 3.2:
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
			if shot.kind == "snowball" and shot.cut != to.cut and absf(to.s - float(shot.s)) < 12.0:
				shot.cut = to.cut
		if shot.cut > 0 and shot.kind == "snowball" and (fposmod(shot.s, track.long) > track.sides[shot.cut - 1].join or fposmod(shot.s, track.long) < track.sides[shot.cut - 1].split - 4.0):
			shot.cut = 0
		var ends: bool = shot.life <= 0.0
		for who in racers:
			if ends or who.done() or (who == shot.by and (shot.kind == "snowball" or shot.life > 14.8)):
				continue
			if shot.cut == who.cut and absf(track.ahead(who.s, shot.s)) < 1.5 and absf(who.u - float(shot.u)) < 1.25 and who.high < 1.2:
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
			if one.cut != two.cut or absf(far) > 2.3 + big or absf(side) > 1.8 + big or absf(one.high - two.high) > 1.2:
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
	var to := who.u + by
	var most := track.room_at(who.s, signf(to), who.cut) - WIDE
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
