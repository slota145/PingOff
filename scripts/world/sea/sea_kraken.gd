class_name SeaKraken
extends RefCounted
## The Kraken, the rules without any picture: a huge friendly octopus that wants to play. It sleeps somewhere in the sea with one arm out of the water. Who comes near
## wakes it: then it has three rounds. Its arms and its head are covered with snow, and it slaps, makes waves and squirts ink; everything that comes is marked red on the
## water first. Nothing can be lost: a ship full of snow is only lifted up and shaken. In the end it gives a high five with all eight arms and can be called for ever.

## What happens, for the picture. what: wake, up (it is there), down (it dives), round, mark (a prank begins), slam, wave, ride, ink, barrel, arm (one has had enough), saved (the arm
## that wanted to slap), hit (the ship), missed, dizzy, clear (not dizzy any more), lift, put, beaten, happy, five, friend, bye, bump, tickle
signal happened(what: String, at: Vector2, arm: int)

const DENS: Array[Vector2] = [Vector2(40, 240), Vector2(-10, -240), Vector2(-600, -40), Vector2(570, 15), Vector2(-300, 300), Vector2(-620, -270)]
const WAKES := 46.0
const LEAVES := 120.0
const REST := 200.0
const ROUNDS := 3
## So many arms are out of the water in each round, and in this order.
const ARMS: Array[int] = [4, 6, 8]
const ORDER: Array[int] = [0, 7, 2, 5, 1, 6, 3, 4]
const RING := 7.2
const HEAD := 6.5
## Snow it carries altogether, with one gun and for every gun more.
const HOLDS := Vector2(27.0, 13.0)
## The part of a round that the arms take.
const ARM_PART := 0.62
const RISE := 2.4
const DIZZY := 8.5
const SINKS := 1.3
const LIFT := 4.6
const SLAP := 2.9
const LANE := Vector2(2.7, 17.0)
const BLOB := 3.7
const WAVE_SPEED := 17.0
const KEEP := 15.0
const FIVES := 8
const COINS := 150
const FIRST_COINS := 300

## den (one arm waves), away (nobody knows where), rise, fight, dizzy, sink (it comes up somewhere else), lift, beaten, five, friends
var state := "den"
var at := DENS[0]
var yaw := 0.0
## Metres per second.
## The captain is below the deck: it lets him finish his soup.
var calm := false
var drift := Vector2.ZERO
var time := 0.0
var round_ := 0
## Snow of this round, and how much one round is.
var snow := 0.0
var holds := 9.0
## [{angle (round the head, 0 = front, to its left), snow, holds, state: up, slap, flat, down (under the water), out, at, time}]
var arms: Array[Dictionary] = []
## [{kind: slap, ink, wave; at, yaw, time, long, arm}]
var pranks: Array[Dictionary] = []
## Waves on their way: [{at, far, past}]
var waves: Array[Dictionary] = []
var fives := 0
var waits := 0.0
## How often it was beaten before: a little quicker every time.
var wins := 0
var den := 0
var _next := 0.0
var _last := ""
var _far := 0.0
var _bump := 0.0


func _init() -> void:
	for k in 8:
		arms.append({"angle": TAU * (k + 0.5) / 8.0, "snow": 0.0, "holds": 1.0, "state": "down", "at": at, "time": 0.0})


## It plays: nobody else begins anything now.
func busy() -> bool:
	return state not in ["den", "away"]


## One can hit it.
func open() -> bool:
	return state in ["fight", "dizzy"]


## 0..1 of everything.
func covered() -> float:
	return clampf((round_ + minf(1.0, snow / holds)) / ROUNDS, 0.0, 1.0) if state not in ["beaten", "five", "friends"] else 1.0


func ahead() -> Vector2:
	return Vector2(sin(yaw), cos(yaw))


## Where an arm of the ring comes out of the water.
func root(k: int) -> Vector2:
	var turn := yaw + float(arms[k].angle)
	return at + Vector2(sin(turn), cos(turn)) * RING


# --- a moment ---

func step(trip: SeaVoyage, delta: float) -> void:
	time += delta
	var me := trip.me
	_bump -= delta
	match state:
		"away":
			waits -= delta
			if waits <= 0.0 and me.at.distance_to(DENS[den]) > 150.0:
				state = "den"
				at = DENS[den]
				trip.marks_changed.emit()
			return
		"den":
			yaw = _turn_to(me.at)
			if not calm and me.at.distance_to(at) < WAKES and trip.foe == null and not trip.paused:
				wake(trip)
			return
		"rise":
			if time > RISE:
				_go("fight")
				_next = 1.6
				happened.emit("up", at, -1)
		"fight", "dizzy":
			_play(trip, delta)
		"sink":
			if time > SINKS:
				_come_up(trip)
		"lift":
			me.speed = 0.0
			me.surf = 0.0
			me.yaw = wrapf(me.yaw + delta * TAU / 2.6 * smoothstep(0.3, 1.0, time) * smoothstep(LIFT - 0.5, LIFT - 1.4, time), -PI, PI)
			me.lift = 8.5 * smoothstep(0.0, 1.1, time) * (1.0 - pow(smoothstep(LIFT - 0.75, LIFT, time), 2.0))
			me.snow = me.holds * (1.0 - smoothstep(1.0, LIFT - 1.0, time))
			if time >= LIFT:
				me.lift = 0.0
				me.snow = 0.0
				me.calm = 9.0
				_go("fight")
				_next = 3.5
				happened.emit("put", me.at, -1)
		"beaten":
			if time > 2.6:
				_go("five")
				_beside(me)
				fives = 0
				happened.emit("happy", at, -1)
		"five":
			trip.storm.power = move_toward(trip.storm.power, 0.0, delta * 0.09)  # the sun comes out
			_beside(me)
			if time > 3.0 and fives < FIVES:  # nobody has to do anything
				five()
		"friends":
			trip.storm.power = move_toward(trip.storm.power, 0.0, delta * 0.12)
			_beside(me)
			if time > 3.4:
				happened.emit("bye", at, -1)
				_leave(trip, REST)
				trip.paused = false
	if state in ["fight", "dizzy", "rise", "lift"]:
		_float(trip, delta)
	_keep_apart(trip, delta)


func wake(trip: SeaVoyage) -> void:
	round_ = 0
	snow = 0.0
	holds = (HOLDS.x + HOLDS.y * (trip.me.guns - 1)) / ROUNDS
	pranks.clear()
	waves.clear()
	_go("rise")
	_arms_up()
	trip.storm.take(at)
	trip.marks_changed.emit()
	happened.emit("wake", at, -1)


func _go(next: String) -> void:
	state = next
	time = 0.0


func _leave(trip: SeaVoyage, rest: float) -> void:
	_go("away")
	waits = rest
	pranks.clear()
	waves.clear()
	drift = Vector2.ZERO
	for arm in arms:
		arm.state = "down"
	trip.storm.release()
	trip.marks_changed.emit()


func _turn_to(there: Vector2) -> float:
	var off := there - at
	return atan2(off.x, off.y)


## All arms of this round come out of the water.
func _arms_up() -> void:
	var many := ARMS[round_]
	for i in 8:
		var arm := arms[ORDER[i]]
		arm.snow = 0.0
		arm.holds = holds * ARM_PART / many
		arm.state = "up" if i < many else "down"
		arm.time = -0.1 * i
		arm.at = root(ORDER[i])


## It swims along beside the ship, always with its face to it.
func _float(trip: SeaVoyage, delta: float) -> void:
	var me := trip.me
	var off := at - me.at
	var far := off.length()
	var want := KEEP + 5.0 + float(me.numbers.long) * 0.5
	var goal := Vector2.ZERO
	if state == "fight" or state == "dizzy":
		goal = me.ahead() * me.rush() * smoothstep(want - 2.0, want + 12.0, far)
		if state == "dizzy":
			goal *= 0.8
		goal += off.normalized() * clampf((want - far) * 0.5, -5.0, 6.0)
	drift = drift.lerp(goal.limit_length(15.5), 1.0 - exp(-1.8 * delta))
	at += drift * delta
	var near := trip.shore.off(at, 15.0)
	if float(near.far) < 14.0:
		at += (near.way as Vector2) * minf(14.0 - float(near.far), 16.0 * delta)
	at = at.clamp(SeaChart.EDGE.position + Vector2(14, 14), SeaChart.EDGE.end - Vector2(14, 14))
	yaw = lerp_angle(yaw, _turn_to(me.at), 1.0 - exp(-3.0 * delta))
	for k in 8:
		if arms[k].state in ["up", "down", "out"]:
			arms[k].at = root(k)


## Ships do not go through it: it makes room, and it finds that funny.
func _keep_apart(trip: SeaVoyage, delta: float) -> void:
	if state in ["den", "away", "sink", "lift"]:
		return
	for ship: SeaShip in [trip.me] + trip.rivals:
		var off := at - ship.at
		var room := HEAD + 2.0 + float(ship.numbers.long) * 0.36
		if off.length() > room or ship.aloft():
			continue
		if ship != trip.me:
			ship.at -= off.normalized() * minf(room - off.length(), 9.0 * delta)
			continue
		if state in ["five", "friends", "beaten"]:
			continue
		at += off.normalized() * minf(room - off.length(), 14.0 * delta)
		if _bump <= 0.0 and open() and ship.rush() > 6.0 and ship.ahead().dot(off.normalized()) > 0.6:
			_bump = 2.5
			drift += off.normalized() * 12.0
			happened.emit("bump", ship.at + ship.ahead() * float(ship.numbers.long) * 0.5, -1)
			_on_head(trip, SeaVoyage.RAM * float(ship.numbers.get("rams", 1.0)))


# --- what it is up to ---

func _play(trip: SeaVoyage, delta: float) -> void:
	var me := trip.me
	for arm in arms:
		arm.time += delta
		if arm.state == "flat" and arm.time > 1.1:
			arm.state = "up"
			arm.time = -0.5
	_pranks_go_on(trip, delta)
	if state not in ["fight", "dizzy"]:
		return
	var far := at.distance_to(me.at)
	if far > LEAVES:  # somebody had enough: it waves good-bye
		happened.emit("bye", at, -1)
		den = _nearest_den(me.at)
		_leave(trip, 15.0)
		return
	_far = _far + delta if far > 56.0 else 0.0
	if _far > 1.5:
		_dive()
		return
	if state == "dizzy":
		if time > DIZZY:
			for arm in arms:
				if arm.state == "out":
					arm.state = "down"
			var some := 0
			for k in ORDER:
				if some < ARMS[round_] / 2:
					arms[k].merge({"state": "up", "snow": 0.0, "time": -0.3}, true)
					some += 1
			_go("fight")
			_next = 2.0
			happened.emit("clear", at, -1)
		return
	_next -= delta
	if _next <= 0.0 and pranks.size() < 2:
		_next = lerpf(5.2, 3.3, float(round_) / (ROUNDS - 1)) * (1.0 - 0.06 * mini(wins, 5)) * trip.random.randf_range(0.9, 1.15)
		_begin(trip)


func _begin(trip: SeaVoyage) -> void:
	var some: Array = [["slap", "slap", "wave"], ["slap", "ink", "wave", "barrel"], ["slaps", "ink", "wave", "barrel"]][round_].filter(func(one: String) -> bool: return one != _last or one == "slap" and round_ == 0)
	prank(trip, some[trip.random.randi() % some.size()])


## Begins one of its pranks at once.
func prank(trip: SeaVoyage, what: String) -> void:
	_last = what
	var me := trip.me
	match what:
		"slap":
			_slap(trip, 0.0)
		"slaps":
			_slap(trip, -7.0)
			_slap(trip, 8.0, 0.75)
		"ink":
			var middle := me.at + me.ahead() * me.rush() * 2.4
			for i in 3 + round_:
				var there := middle + (Vector2.ZERO if i == 0 else Vector2.from_angle(TAU * i / (2 + round_) + trip.random.randf()) * trip.random.randf_range(6.0, 11.0))
				pranks.append({"kind": "ink", "at": there, "yaw": 0.0, "time": -0.16 * i, "long": 2.5, "arm": -1, "from": at})
			happened.emit("mark", middle, -2)
		"wave":
			pranks.append({"kind": "wave", "at": at, "yaw": yaw, "time": 0.0, "long": 1.5, "arm": -1})
			happened.emit("mark", at, -3)
		"barrel":
			for side: float in [-1.0, 1.0]:
				var there := at + (me.at - at).normalized().rotated(side * 0.7) * 11.0
				trip.drop("boom", there, 0)
				happened.emit("barrel", there, -1)


## One arm dives, comes up beside the place where the ship will be and falls across it.
func _slap(trip: SeaVoyage, along: float, later := 0.0) -> void:
	var me := trip.me
	var best := -1
	for k in 8:
		if arms[k].state == "up" and (best < 0 or root(k).distance_to(me.at) < root(best).distance_to(me.at)):
			best = k
	if best < 0:
		return
	var middle := me.at + me.ahead() * (me.rush() * (SLAP + later) * 0.94 + along)
	var way := me.left() * (1.0 if (at - me.at).dot(me.left()) > 0.0 else -1.0)
	var foot := middle + way * (float(me.numbers.wide) * 0.5 + 4.5)
	arms[best].merge({"state": "slap", "time": 0.0, "at": foot}, true)
	pranks.append({"kind": "slap", "at": foot, "yaw": atan2(-way.x, -way.y), "time": -later, "long": SLAP, "arm": best})
	happened.emit("mark", foot, best)


func _pranks_go_on(trip: SeaVoyage, delta: float) -> void:
	var me := trip.me
	for one in pranks.duplicate():
		one.time += delta
		if one.time < one.long or not one in pranks:
			continue
		pranks.erase(one)
		match one.kind:
			"slap":
				arms[one.arm].merge({"state": "flat", "time": 0.0}, true)
				happened.emit("slam", one.at, one.arm)
				var hit := false
				var way := Vector2(sin(one.yaw), cos(one.yaw))
				for i in 9:
					hit = hit or me.touches((one.at as Vector2) + way * (1.0 + i * 1.9), LANE.x - 0.9)
				_after(trip, hit, 0.17)
			"ink":
				var hit := me.touches(one.at, BLOB - 1.6)
				happened.emit("ink", one.at, 1 if hit else 0)
				if hit:
					_after(trip, true, 0.07)
			"wave":
				waves.append({"at": one.at, "far": 6.0, "past": false})
				happened.emit("wave", one.at, -1)
	for wave in waves.duplicate():
		wave.far += WAVE_SPEED * delta
		if not wave.past and float(wave.far) > (wave.at as Vector2).distance_to(me.at):
			wave.past = true
			me.surf = minf(9.0, me.surf + 5.0)
			happened.emit("ride", me.at, -1)
		if wave.far > 75.0:
			waves.erase(wave)


func _after(trip: SeaVoyage, hit: bool, much: float) -> void:
	var me := trip.me
	if not hit:
		happened.emit("missed", me.at, -1)
		return
	me.snow = minf(me.holds, me.snow + me.holds * much)
	me.calm = 0.0
	happened.emit("hit", me.at, -1)
	if me.full() and open():
		pranks.clear()
		waves.clear()
		for arm in arms:
			if arm.state in ["slap", "flat"]:
				arm.state = "up"
		snow = maxf(0.0, snow - holds * 0.15)
		_go("lift")
		happened.emit("lift", me.at, -1)


func _dive() -> void:
	_far = 0.0
	pranks.clear()
	for arm in arms:
		if arm.state in ["slap", "flat"]:
			arm.state = "up"
	_go("sink")
	happened.emit("down", at, -1)


func _come_up(trip: SeaVoyage) -> void:
	var me := trip.me
	var side := 1.0 if trip.random.randf() < 0.5 else -1.0
	for turn: float in [0.9 * side, -0.9 * side, 1.5 * side, -1.5 * side, 2.4, -2.4]:
		at = me.at + me.ahead() * me.rush() * 2.0 + me.ahead().rotated(turn) * (KEEP + 8.0 + float(me.numbers.long) * 0.5)
		if float(trip.shore.off(at, 15.0).far) >= 14.0:
			break
	drift = me.ahead() * me.rush()
	yaw = _turn_to(me.at)
	if not arms.any(func(arm: Dictionary) -> bool: return arm.state == "up"):
		_arms_up()
	_go("rise")
	time = RISE - 0.9
	happened.emit("down", at, -1)


func _nearest_den(here: Vector2) -> int:
	var best := 0
	for i in DENS.size():
		if DENS[i].distance_to(here) < DENS[best].distance_to(here):
			best = i
	return best


# --- snow on it ---

## Where the guns should look: an arm that wants to slap, a barrel beside it, the next arm, or the dizzy head.
func aim(trip: SeaVoyage) -> Vector2:
	var me := trip.me
	if state == "dizzy":
		return at
	for thing in trip.things:
		if thing.kind == "boom" and (thing.at as Vector2).distance_to(at) < 15.0 and me.at.distance_to(thing.at) < SeaShip.RANGE and me.at.distance_to(thing.at) > 12.0:
			return thing.at
	var best := at
	var least := INF
	for k in 8:
		if arms[k].state in ["up", "slap", "flat"]:
			var far := me.at.distance_to(arms[k].at) - (100.0 if arms[k].state == "slap" else 0.0)
			if far < least:
				least = far
				best = arms[k].at
	return best


## Does a shot that lands there hit it?
func meets(there: Vector2, wide: float) -> bool:
	return open() and (there.distance_to(at) < HEAD + wide * 0.5 or _arm_at(there, wide) >= 0)


func _arm_at(there: Vector2, wide: float) -> int:
	var best := -1
	var least := 2.3 + wide
	for k in 8:
		if arms[k].state in ["up", "slap", "flat"]:
			var far := there.distance_to(arms[k].at)
			if arms[k].state == "flat":  # it lies on the water
				for one in pranks:
					if one.arm == k:
						far = minf(far, there.distance_to(one.at))
			if far < least:
				least = far
				best = k
	return best


## Snow comes down there. Gives the arm, or -1 for the head.
func struck(trip: SeaVoyage, there: Vector2, wide: float, much: float) -> int:
	var k := _arm_at(there, wide)
	if k >= 0 and state == "fight":
		_on_arm(trip, k, much)
	else:
		_on_head(trip, much * (1.3 if state == "dizzy" else 0.5))
	return k


## A barrel of fireworks goes off.
func blast(trip: SeaVoyage, there: Vector2) -> void:
	if not open() or there.distance_to(at) > SeaVoyage.BOOM_FAR + 4.0:
		return
	if state == "fight":
		for k in 8:
			if arms[k].state in ["up", "slap", "flat"] and (arms[k].at as Vector2).distance_to(there) < SeaVoyage.BOOM_FAR * 0.7 and state == "fight":
				_on_arm(trip, k, SeaVoyage.BOOM_SNOW * 0.7)
	if open():
		_on_head(trip, SeaVoyage.BOOM_SNOW * 0.6)


func _on_arm(trip: SeaVoyage, k: int, much: float) -> void:
	var arm := arms[k]
	var before: float = arm.snow
	arm.snow = minf(arm.holds, before + much)
	snow += float(arm.snow) - before
	if arm.snow < float(arm.holds) - 0.01:
		return
	var saved := false
	for one in pranks.duplicate():
		if one.arm == k:
			pranks.erase(one)
			saved = true
	arm.state = "out"
	arm.time = 0.0
	happened.emit("saved" if saved else "arm", arm.at, k)
	if _round_over(trip):
		return
	if not arms.any(func(one: Dictionary) -> bool: return one.state in ["up", "slap", "flat"]):
		pranks.clear()
		_go("dizzy")
		happened.emit("dizzy", at, -1)


func _on_head(trip: SeaVoyage, much: float) -> void:
	snow += much
	_round_over(trip)


func _round_over(trip: SeaVoyage) -> bool:
	if snow < holds - 0.01:
		return false
	pranks.clear()
	snow = 0.0
	if round_ >= ROUNDS - 1:
		waves.clear()
		for arm in arms:
			arm.state = "out"
			arm.snow = arm.holds
		trip.paused = true
		if not trip.me.aloft():
			trip.me.high = NAN  # nobody works out flights over the waves now
		_go("beaten")
		happened.emit("beaten", at, -1)
		return true
	round_ += 1
	for arm in arms:
		arm.state = "down"
	happened.emit("round", at, round_)
	_dive()
	return true


# --- the high five ---

const BEHIND := 0.24

## Beside the crew at the helm, where no sails are in the way; all arms along its side from the stern to the bow.
func _beside(me: SeaShip) -> void:
	var there := me.at + me.left() * (float(me.numbers.wide) * 0.5 + HEAD + 4.0) - me.ahead() * float(me.numbers.long) * BEHIND
	at = at.lerp(there, 0.06) if at.distance_to(there) < 60.0 else there
	yaw = lerp_angle(yaw, _turn_to(me.at), 0.1)
	for k in 8:
		var a := lerpf(-0.42, PI + 0.42, k / 7.0)
		arms[k].state = "up"
		arms[k].snow = 0.0
		var along := cos(a) * (float(me.numbers.long) * 0.5 + 2.6)
		var face := along + float(me.numbers.long) * BEHIND  # none in front of its face
		if absf(face) < HEAD:
			along += (HEAD if face > 0.0 else -HEAD) - face * 0.7
		arms[k].at = me.at + me.ahead() * along + me.left() * sin(a) * (float(me.numbers.wide) * 0.5 + 2.4) + me.left() * 0.6


## One more arm claps; by the thumb or by itself.
func five() -> void:
	if state != "five" or fives >= FIVES or time < 0.0:
		return
	happened.emit("five", arms[fives].at, fives)
	arms[fives].time = 0.0
	fives += 1
	time = 2.3
	if fives >= FIVES:
		_go("friends")
		wins += 1
		den = (den + 1) % DENS.size()
		happened.emit("friend", at, -1)
