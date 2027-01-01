class_name SeaWonders
extends RefCounted
## Surprises of the open sea, without pictures: dolphins that lead through rings of bubbles, a rainbow to sail over and a whirlpool that spins the ship, swallows it and
## shoots it high into the sky. One at a time, every minute or so, never in a battle, a storm or while the Kraken plays. Nothing can be lost.

## what: seen, gone, on (it begins), hoop (number = which in a row), miss, leap (the last jump), over, up (the ship starts to climb), top, splash (down again), down (under the water), shot (out of it)
signal happened(what: String, at: Vector2, number: int)

const KINDS: Array[String] = ["dolphins", "rainbow", "whirl"]
## Seconds: before the first one, between two of them, and how long one waits for the ship.
const FIRST := 14.0
const REST := Vector2(32.0, 50.0)
const STAYS := 110.0
const NEAR := Vector2(70.0, 105.0)
const LEFT := 230.0
## The whirlpool: metres wide and deep; seconds of going round, under water and in the air.
const WHIRL := 27.0
const DEEP := 9.0
const ROUND := 5.2
const SINK := 0.8
const UNDER := 0.5
const SHOT := 2.9
const SHOT_HIGH := 27.0
const SHOT_FAR := 62.0
## The rainbow from foot to foot, how high and how wide.
const LONG := 104.0
const HIGH := 23.0
const WIDE := 11.0
## Coins on the rainbow and round the whirlpool.
const GOLD := 12
const GOLD_COINS := 2
## Rings of the dolphins: how many, how far from each other, how near is through it.
const HOOPS := 9
const HOOP_FAR := 27.0
const HOOP_NEAR := 5.5
const HOOP_COINS := 3
const FAST := 6.0
const END_COINS := 10

var kind := ""
## away, there (it waits), ride (with the ship), end (it goes away)
var state := "away"
var at := Vector2.ZERO
## Where the rainbow goes, a unit.
var way := Vector2(0, 1)
var waits := FIRST
## Seconds of this state.
var time := 0.0
## The captain is below the deck: nothing begins.
var calm := false
## Of the ride: metres over the rainbow, or the angle round the whirlpool.
var s := 0.0
var spin := 1.0
var taken := 0
## The next two rings: {at, yaw}.
var hoops: Array[Dictionary] = []
var done := 0
var hits := 0
var random := RandomNumberGenerator.new()
var _order: Array[String] = ["dolphins", "rainbow", "whirl"]
var _from := Vector2.ZERO
var _yaw := 0.0
var _far := 0.0
var _goal := Vector2.ZERO
var _step := 0


## The ship is carried: nobody steers it and nobody else moves.
func riding() -> bool:
	return state == "ride" and kind != "dolphins"


func leading() -> bool:
	return state == "ride" and kind == "dolphins"


## 0..1: how deep the whirlpool is now.
func deep() -> float:
	if kind != "whirl":
		return 0.0
	match state:
		"there":
			return smoothstep(0.0, 3.0, time)
		"ride":
			return 1.0 - smoothstep(0.0, 2.0, time - ROUND - SINK - UNDER)
	return 0.0


func step(trip: SeaVoyage, delta: float) -> void:
	time += delta
	var me := trip.me
	if not leading():
		me.fast = move_toward(me.fast, 0.0, delta * 3.0)
	match state:
		"away":
			if not _quiet(trip):
				return
			waits -= delta
			if waits <= 0.0:
				begin(trip, _order[0])
		"there":
			if trip.kraken.busy() or trip.storm.state in ["in", "near"] or time > STAYS or me.at.distance_to(at) > LEFT:
				_leave("gone")
			elif _quiet(trip) and trip.foe == null and not calm and _reached(me):
				_start(trip)
		"ride":
			match kind:
				"whirl":
					_whirl(trip)
				"rainbow":
					_climb(trip, delta)
				"dolphins":
					_lead(trip, delta)
		"end":
			if time > 3.5:
				state = "away"
				kind = ""
				waits = random.randf_range(REST.x, REST.y)
	SeaWaves.whirl = Vector4(at.x, at.y, WHIRL, DEEP * deep())


func _quiet(trip: SeaVoyage) -> bool:
	return not trip.paused and not trip.kraken.busy() and trip.storm.state == "away"


## Something comes up in front of the ship. False = there is no room for it here.
func begin(trip: SeaVoyage, what: String) -> bool:
	waits = 4.0
	for i in 40:
		var wide := 0.35 + 0.05 * i
		var there := trip.me.at + trip.me.ahead().rotated(random.randf_range(-wide, wide)) * random.randf_range(NEAR.x, NEAR.y)
		var to := (there - trip.me.at).normalized().rotated(random.randf_range(-0.5, 0.5))
		if not _fits(trip, what, there, to):
			continue
		kind = what
		at = there
		way = to
		state = "there"
		time = 0.0
		taken = 0
		_order.erase(what)
		if _order.is_empty():
			_order.assign(KINDS)
			_order.erase(what)
			if random.randf() < 0.5:
				_order.reverse()
			_order.append(what)
		happened.emit("seen", at, -1)
		trip.marks_changed.emit()
		return true
	return false


func _fits(trip: SeaVoyage, what: String, there: Vector2, to: Vector2) -> bool:
	var room := 24.0 if what == "dolphins" else 15.0 if what == "rainbow" else WHIRL + 3.0
	for k in (8 if what == "rainbow" else 1):
		var spot := there + to * LONG * k / 7.0
		if not SeaChart.EDGE.grow(-26.0).has_point(spot) or float(trip.shore.off(spot, room + 1.0).far) < room or spot.distance_to(trip.whale) < 34.0:
			return false
	return trip.kraken.state != "den" or there.distance_to(trip.kraken.at) > 85.0


func _reached(me: SeaShip) -> bool:
	match kind:
		"whirl":
			return me.at.distance_to(at) < WHIRL * 0.9
		"dolphins":
			return me.at.distance_to(at) < 27.0
	return minf(me.at.distance_to(at), me.at.distance_to(at + way * LONG)) < 11.0 + float(me.numbers.long) * 0.25


func _start(trip: SeaVoyage) -> void:
	var me := trip.me
	state = "ride"
	time = 0.0
	taken = 0
	_step = 0
	_from = me.at
	_yaw = me.yaw
	match kind:
		"whirl":
			trip.paused = true
			var off := me.at - at
			_far = off.length()
			s = off.angle()
			spin = 1.0 if off.orthogonal().dot(me.ahead()) < 0.0 else -1.0
		"rainbow":
			trip.paused = true
			if me.at.distance_to(at) > me.at.distance_to(at + way * LONG):  # from the other side
				at += way * LONG
				way = -way
			s = (me.at - at).dot(way)
		"dolphins":
			done = 0
			hits = 0
			hoops.clear()
			_more(trip)
	me.surf = 0.0
	me.air = 0.0
	me.steer = 0.0
	happened.emit("on", at, -1)


func _leave(what := "over") -> void:
	state = "end"
	time = 0.0
	hoops.clear()
	happened.emit(what, at, -1)


## The ship has its sails and its waves again.
func _let_go(trip: SeaVoyage) -> void:
	var me := trip.me
	me.high = NAN
	me.steep = NAN
	me.sail = 1.0
	me.speed = me.top
	me.fast = FAST
	trip.paused = false


## The next coin of the ride.
func _coin(trip: SeaVoyage) -> void:
	taken += 1
	trip.picked.emit({"kind": "gold", "at": trip.me.at, "coins": GOLD_COINS})


# --- the whirlpool ---

func _whirl(trip: SeaVoyage) -> void:
	var me := trip.me
	var delta := trip.tick
	me.lift = move_toward(me.lift, 0.0, delta * 9.0)
	if time < ROUND:  # faster and faster, nearer and nearer
		var k := time / ROUND
		var r := lerpf(_far, 4.0, k * k * (1.6 - 0.6 * k))
		s += spin * delta * lerpf(0.45, 4.4, k * k)
		var there := at + Vector2.from_angle(s) * r
		me.at = me.at.lerp(there, clampf(time * 1.5, 0.05, 1.0))
		var to := Vector2.from_angle(s).orthogonal() * -spin
		me.yaw = lerp_angle(me.yaw, atan2(to.x, to.y), 1.0 - exp(-5.0 * delta))
		me.speed = lerpf(me.top * 0.7, me.top * 1.3, k)
		if taken < GOLD and k > (taken + 1.0) / (GOLD + 2.0):
			_coin(trip)
		return
	var t := time - ROUND
	if t < SINK:
		if _step == 0:
			_step = 1
			happened.emit("down", at, -1)
		me.yaw = wrapf(me.yaw - spin * delta * 5.0, -PI, PI)
		me.at = me.at.lerp(at, 1.0 - exp(-6.0 * delta))
		me.high = -DEEP - 17.0 * pow(t / SINK, 2.0)
		me.steep = 0.0
		return
	t -= SINK
	if t < UNDER:
		me.high = -40.0
		return
	t = (t - UNDER) / SHOT
	if _step == 1:
		_step = 2
		_yaw = me.yaw
		_from = at
		_goal = _landing(trip, _yaw)
		happened.emit("shot", at, -1)
	var to := _goal - _from
	me.yaw = lerp_angle(_yaw, atan2(to.x, to.y), smoothstep(0.0, 0.5, t))
	me.at = _from.lerp(_goal, t)
	var rises := 4.0 * SHOT_HIGH
	me.high = lerpf(-DEEP, SeaWaves.height(me.at, trip.storm.clock), t) + rises * t * (1.0 - t)
	me.steep = -atan2(rises * (1.0 - 2.0 * t), to.length()) * 0.55
	me.air = 1.0
	if t >= 1.0:
		me.air = 0.0
		_let_go(trip)
		happened.emit("splash", me.at, 1)
		_leave()


## Open water somewhere round here to come down on.
func _landing(trip: SeaVoyage, yaw: float) -> Vector2:
	var best := at
	var least := -INF
	for i in 16:
		var a := yaw + (i + 1) / 2 * (1.0 if i % 2 == 0 else -1.0) * TAU / 16.0
		var spot := at + Vector2(sin(a), cos(a)) * SHOT_FAR
		if not SeaChart.EDGE.grow(-20.0).has_point(spot):
			continue
		var free := minf(float(trip.shore.off(spot, 22.0).far), 20.0) - i * 0.05
		if free > least:
			least = free
			best = spot
	return best


# --- the rainbow ---

## Height of the road so many metres from its first foot.
static func road(far: float) -> float:
	return HIGH * sin(clampf(far / LONG, 0.0, 1.0) * PI)


func _climb(trip: SeaVoyage, delta: float) -> void:
	var me := trip.me
	me.lift = move_toward(me.lift, 0.0, delta * 9.0)
	var was := s
	var half := float(me.numbers.long) * 0.4
	s += delta * lerpf(maxf(me.top, 13.0), 25.0, smoothstep(LONG * 0.30, LONG * 0.85, s))
	me.at = (_from + way * (s - (_from - at).dot(way))).lerp(at + way * s, smoothstep(0.0, 1.1, time))
	me.yaw = lerp_angle(_yaw, atan2(way.x, way.y), smoothstep(0.0, 0.9, time))
	me.speed = me.top
	var wet := SeaWaves.height(me.at, trip.storm.clock)
	var bow := maxf(road(s + half), wet)
	var stern := maxf(road(s - half), wet)
	me.high = maxf((bow + stern) * 0.5, road(s)) + 0.9 * smoothstep(0.0, 4.0, road(s))
	me.steep = -atan2(bow - stern, half * 2.0)
	if was < half and s >= half:
		happened.emit("up", me.at, -1)
	if was < LONG * 0.5 and s >= LONG * 0.5:
		happened.emit("top", me.at, -1)
	if taken < GOLD and s > gold_at(taken):
		_coin(trip)
	if s > LONG + half:
		_let_go(trip)
		happened.emit("splash", me.at, 0)
		_leave()


## Where a coin lies on the rainbow, metres from the first foot.
static func gold_at(which: int) -> float:
	return LONG * (0.14 + 0.72 * which / (GOLD - 1.0))


# --- the dolphins ---

## Two rings are always there.
func _more(trip: SeaVoyage) -> void:
	while hoops.size() < 2 and done + hoops.size() < HOOPS:
		var from := trip.me.at
		var yaw := trip.me.yaw
		if not hoops.is_empty():
			from = hoops[-1].at
			yaw = hoops[-1].yaw
		var turn := random.randf_range(-0.34, 0.34)
		var best := {}
		var least := -INF
		for i in 15:  # a little to the side when there is land
			var a := yaw + turn + (i + 1) / 2 * (1.0 if i % 2 == 0 else -1.0) * 0.28
			var spot := from + Vector2(sin(a), cos(a)) * (HOOP_FAR if not hoops.is_empty() else HOOP_FAR + 9.0)
			var free := minf(float(trip.shore.off(spot, 14.0).far), 13.0) - 0.6 * i - (30.0 if not SeaChart.EDGE.grow(-18.0).has_point(spot) else 0.0)
			if free > least:
				least = free
				best = {"at": spot, "yaw": a}
		hoops.append(best)


func _lead(trip: SeaVoyage, delta: float) -> void:
	var me := trip.me
	if trip.busy() or trip.storm.state in ["near", "in"]:
		_leave("gone")
		return
	if trip.paused:  # ashore
		_leave("gone")
		return
	me.fast = move_toward(me.fast, FAST if me.sail > 0.5 else 0.0, delta * 5.0)
	at = me.at
	if hoops.is_empty():
		trip.picked.emit({"kind": "pod", "at": me.at, "coins": END_COINS + hits})
		happened.emit("leap", me.at, hits)
		_leave()
		return
	var next := hoops[0]
	var off: Vector2 = (next.at as Vector2) - me.at
	var through := false
	for k: float in [0.0, 0.4]:
		through = through or (off - me.ahead() * float(me.numbers.long) * k).length() < HOOP_NEAR + float(me.numbers.wide) * 0.35
	if through:
		hoops.pop_front()
		done += 1
		hits += 1
		time = 0.0
		trip.picked.emit({"kind": "hoop", "at": next.at, "coins": HOOP_COINS, "number": hits})
		happened.emit("hoop", next.at, hits)
		_more(trip)
	elif off.dot(Vector2(sin(next.yaw), cos(next.yaw))) < -9.0 and off.length() > 11.0 or time > 14.0:
		hoops.clear()  # never mind: new ones in front of the bow
		done += 1
		time = 0.0
		happened.emit("miss", next.at, -1)
		_more(trip)
