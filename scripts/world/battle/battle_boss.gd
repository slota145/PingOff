class_name BattleBoss
extends RefCounted
## The big yeti in his valley (rules without any picture; battle_round.gd owns one when its goal is YETI): three penguins tire him out until he falls asleep.
## Everything he does is shown on the snow before it happens (Mark). After a few pranks he sits there dizzy: then every hit counts twice.
## He never wins: when the time is up he goes to bed by himself. What one sees of it: battle_boss_view.gd.

signal yeti_hit(much: float, by: BattleFighter, double: bool)
## A prank begins (the marks lie on the snow), a mark's time has come, a kid has been hit or bumps into somebody, he gets into another mood.
signal prank_began(kind: String)
signal landed(mark: Mark)
signal kid_down(kid: Kid, by: BattleFighter)
signal mood_changed(stage: int)
signal got_dizzy
signal cup_taken(at: Vector2, who: BattleFighter)

const YETI := -2
## The valley (tools/blender/arena_yeti.py).
const VALLEY := 10
const TIME := 120.0
const WIDE := 1.15
## What he can take, on the easiest and on the hardest level, and how much of it is left when he gets angry, when he gets sleepy.
const STRONG := Vector2(88.0, 230.0)
const MOODS: Array[float] = [0.68, 0.34]
const STAR := 4.0
const FRIENDS := 0.55
## Where he walks: half of an oval in the middle.
const WALK := Vector2(4.6, 2.5)
const RISE := 2.2
const CHANGE := 2.4
const DIZZY: Array[float] = [3.6, 3.4, 4.2]
## So many pranks, then he is dizzy.
const TIRED: Array[int] = [2, 3, 3]
const FAST: Array[float] = [1.0, 1.55, 1.1]
const WAVE_FAST := 7.0
const WAVE_FAR := 8.6
const SLIPPER_FAR := 9.0
const SLIPPER_FAST := 9.5
const KID_HEALTH := 1.6
const CUP_EVERY := 15.0

## A red place on the snow. disc: at, radius; wedge: from him, way, angle (half), radius = how far; lane: from him, way, radius = half of its width, long.
class Mark:
	var kind := "disc"
	var prank := ""
	var at: Vector2
	var radius := 1.0
	var way := Vector2.RIGHT
	var angle := 0.5
	var long := 0.0
	var left := 1.0
	var total := 1.0
	## Stays a little longer than its time (the slipper comes back).
	var stay := 0.0
	var done := false

	func has(point: Vector2, more := 0.0) -> bool:
		var to := point - at
		match kind:
			"wedge":
				return to.length() < radius + more and (to.length() < 0.8 or absf(way.angle_to(to)) < angle + more / maxf(to.length(), 0.8))
			"lane":
				var far := to.dot(way)
				return far > -more and far < long + more and absf(to.cross(way)) < radius + more
		return to.length() < radius + more

## The snow wave of a stomp: only inside its wedges.
class Wave:
	var at: Vector2
	var gone := 1.0
	var wedges: Array[Mark] = []
	var hit := 0

class Slipper:
	var from: Vector2
	var way: Vector2
	var gone := 0.0
	var back := false
	var hit := 0

	func at() -> Vector2:
		return from + way * gone

class Kid:
	var at: Vector2
	var health := KID_HEALTH
	var way := Vector2.DOWN
	## run, aim (lies down, a lane shows where), slide, home (hit: laughs and runs away), gone.
	var does := "run"
	var age := 0.0
	var number := 0
	var hit := 0
	var lane: Mark

class Cup:
	var at: Vector2
	var age := 0.0
	var alive := false

var battle: BattleRound
var at: Vector2
var wall: BattleArena.Wall
var health := 60.0
var most := 60.0
var stage := 0
## rise, walk, prank, dizzy, change, asleep
var act := "rise"
var age := 0.0
var long := RISE
var prank := ""
var facing := Vector2.DOWN
var velocity := Vector2.ZERO
var marks: Array[Mark] = []
var wave: Wave
var slipper: Slipper
var kids: Array[Kid] = []
var cup := Cup.new()
## He has been put to bed by the penguins, not by the clock.
var beaten := false
var shaken := 9.0
## The snow thrown by him comes from this one (it plays nowhere).
var ghost: BattleFighter
## How hard and how quick he is: 0..1.
var hard := 0.5
## The player takes less on easy levels.
var kind := 1.0
var _goal := Vector2.ZERO
var _count := 0
var _bag: Array[String] = []
var _coming: Array[Array] = []
var _next_cup := 9.0
var _home := Vector2(0.4, -6.4)
var _number := 0


func _init(battle_: BattleRound, skill: float) -> void:
	battle = battle_
	hard = clampf(remap(skill, 0.1, 0.8, 0.0, 1.0), 0.0, 1.0)
	kind = lerpf(0.55, 1.0, minf(1.0, hard * 2.0))
	most = lerpf(STRONG.x, STRONG.y, hard)
	health = most
	if battle.arena.data.has("home"):
		_home = BattleArena._point(battle.arena.data.home)
	at = _home
	wall = BattleArena.Wall.new()
	wall.at = at
	wall.radius = WIDE
	wall.high = 2.5
	battle.arena.walls.append(wall)
	ghost = BattleFighter.new(99, 1, "kaniek")


func close() -> void:
	battle = null
	_coming.clear()
	if ghost:
		ghost.gadget.close()
		ghost.gadget = null
		if ghost.kit:
			ghost.kit.me = null
		ghost.kit = null
	ghost = null


func part() -> float:
	return clampf(health / most, 0.0, 1.0)


func dizzy() -> bool:
	return act == "dizzy"


## Hits count only while he plays.
func open() -> bool:
	return act in ["walk", "prank", "dizzy"]


func step(delta: float) -> void:
	age += delta
	shaken += delta
	_hits(delta)
	if battle.over:
		return
	match act:
		"rise":
			at = _home.lerp(Vector2(0, -0.6), smoothstep(0.35, 0.95, age / long))
			facing = Vector2.DOWN
		"walk":
			_walk(delta)
		"prank":
			velocity = Vector2.ZERO
		"dizzy", "change":
			velocity = Vector2.ZERO
	if act in ["rise", "dizzy", "change"] and age >= long:
		_walk_on()
	wall.at = at
	_marks(delta)
	if wave:
		_roll(delta)
	if slipper:
		_spin(delta)
	for i in range(kids.size() - 1, -1, -1):
		_play(kids[i], delta)
		if kids[i].does == "gone":
			kids.remove_at(i)
	if act == "prank" and wave == null and slipper == null and age > (1.3 if prank == "kids" else 0.5) and not marks.any(func(one: Mark) -> bool: return one.prank != "kids"):
		_count += 1
		if _count >= TIRED[stage]:
			_count = 0
			_do("dizzy", DIZZY[stage] * lerpf(1.25, 0.9, hard))
			got_dizzy.emit()
		else:
			_walk_on()
	_drink(delta)
	if battle.time >= TIME and not battle.over:
		_sleep(false)


func _do(what: String, seconds := 1.0) -> void:
	act = what
	age = 0.0
	long = seconds


# --- walking and pranks ---

func _walk_on() -> void:
	_do("walk", lerpf(1.5, 0.75, hard) * [1.0, 0.75, 1.15][stage] * battle.random.randf_range(0.85, 1.2))
	var who := _victim()
	var to := who.at if who else Vector2.from_angle(battle.random.randf() * TAU) * 2.0
	_goal = (at + at.direction_to(to) * minf(2.4, maxf(0.0, at.distance_to(to) - 2.6))) / WALK
	_goal = _goal.limit_length() * WALK


func _walk(delta: float) -> void:
	var to := _goal - at
	velocity = velocity.lerp(to.limit_length() * FAST[stage] * lerpf(0.9, 1.25, hard), 1.0 - exp(-6.0 * delta))
	at += velocity * delta
	var who := _victim()
	if who:
		facing = Vector2.from_angle(rotate_toward(facing.angle(), at.direction_to(who.at).angle(), 2.6 * delta))
	if age >= long:
		start(_choose())


## Whom he looks at: anybody, a bit more often the nearest.
func _victim() -> BattleFighter:
	var best: BattleFighter = null
	var least := INF
	for who in battle.fighters:
		if who.playing() and who.at.distance_to(at) * (1.0 + 0.5 * fmod(who.index * 0.37 + battle.time * 0.11, 1.0)) < least:
			least = who.at.distance_to(at) * (1.0 + 0.5 * fmod(who.index * 0.37 + battle.time * 0.11, 1.0))
			best = who
	return best


## Everything once, then again in another order.
func _choose() -> String:
	if _bag.is_empty():
		_bag.assign([["ball", "stomp", "ball"], ["ball", "icicles", "slipper", "stomp"], ["kids", "ball", "slipper", "icicles", "stomp"]][stage])
		for i in range(_bag.size() - 1, 0, -1):
			var k := battle.random.randi_range(0, i)
			var other := _bag[i]
			_bag[i] = _bag[k]
			_bag[k] = other
		if _bag.back() == prank:
			_bag.push_front(_bag.pop_back())
	return _bag.pop_back()


## He begins a prank: the marks lie on the snow, something comes when their time is over.
func start(what: String) -> void:
	prank = what
	_do("prank", 1.0)
	var slow := lerpf(1.35, 0.78, hard)  # how long the marks warn
	var who := _victim()
	var to := who.at if who else at + facing * 4.0
	if to.distance_to(at) > 0.1:
		facing = at.direction_to(to)
	match what:
		"ball":
			for i: int in [1, 3, 2][stage]:
				var goal := _soon(who, to)
				if i > 0:
					var other := battle.fighters[(i + (who.index if who else 0)) % battle.fighters.size()]
					goal = _soon(other, other.at) if other.playing() else to + Vector2.from_angle(battle.random.randf() * TAU) * 2.6
				_mark("disc", battle.arena.keep_in(goal, 0.8), 1.75, 1.5 * slow + 0.45 * i)
		"icicles":
			var count := 5 + roundi(3.0 * hard) + stage
			for i in count:
				var goal := battle.arena._middle + Vector2.from_angle((i + battle.random.randf()) * TAU / count) * battle.arena.size * battle.random.randf_range(0.3, 0.8)
				if i < battle.fighters.size() and battle.fighters[i].playing():
					goal = _soon(battle.fighters[i], battle.fighters[i].at)
				_mark("disc", battle.arena.keep_in(goal, 0.8), 1.05, 1.45 * slow + 0.12 * i)
		"stomp":
			var count: int = [3, 4, 3][stage]
			for i in count:
				var one := _mark("wedge", at, WAVE_FAR, 1.3 * slow)
				one.way = facing.rotated(i * TAU / count)
				one.angle = [0.46, 0.42, 0.52][stage]
				one.stay = WAVE_FAR / WAVE_FAST - 0.35
		"slipper":
			var one := _mark("lane", at, 0.85, 1.15 * slow)
			one.way = facing
			one.long = SLIPPER_FAR
			one.stay = 9.0
		"kids":
			_call_kids(2 + int(hard > 0.55))
	prank_began.emit(what)


## Where somebody will be who walks on: the stronger he is, the better he guesses.
func _soon(who: BattleFighter, otherwise: Vector2) -> Vector2:
	return who.at + who.want.limit_length() * 1.6 * hard if who else otherwise


func _mark(shape: String, where: Vector2, wide: float, seconds: float) -> Mark:
	var one := Mark.new()
	one.kind = shape
	one.prank = prank
	one.at = where
	one.radius = wide
	one.left = seconds
	one.total = seconds
	marks.append(one)
	return one


func _marks(delta: float) -> void:
	for i in range(marks.size() - 1, -1, -1):
		var one := marks[i]
		one.left -= delta
		if one.left <= 0.0 and not one.done:
			one.done = true
			_land(one)
			landed.emit(one)
		if one.left <= -one.stay and one.done:
			marks.erase(one)


func _land(one: Mark) -> void:
	match one.prank:
		"ball", "icicles":
			for who in battle.fighters:
				if who.playing() and not who.flying() and who.at.distance_to(one.at) < one.radius + 0.15:
					_bump(who, 2.0 if one.prank == "ball" else 1.6, who.at - one.at, 9.0 if one.prank == "ball" else 5.0)
		"stomp":
			if wave == null:
				wave = Wave.new()
				wave.at = one.at
			wave.wedges.append(one)
		"slipper":
			slipper = Slipper.new()
			slipper.from = one.at
			slipper.way = one.way


func _roll(delta: float) -> void:
	var before := wave.gone
	wave.gone += WAVE_FAST * delta
	for who in battle.fighters:
		var far := who.at.distance_to(wave.at)
		if not who.playing() or who.flying() or wave.hit & (1 << who.index) or far < before - 0.45 or far > wave.gone + 0.45:
			continue
		for one in wave.wedges:
			if one.has(who.at) and _free(wave.at, who.at):
				wave.hit |= 1 << who.index
				_bump(who, 1.8, who.at - wave.at, 10.0)
				break
	if wave.gone >= WAVE_FAR:
		wave = null


## Is there no wall between (he himself does not count)? Behind a wall nobody is caught.
func _free(from: Vector2, to: Vector2) -> bool:
	return battle.arena.clear(from, to)


func _spin(delta: float) -> void:
	slipper.gone += SLIPPER_FAST * delta * (-1.0 if slipper.back else 1.0)
	if not slipper.back and (slipper.gone >= SLIPPER_FAR or battle.arena.outside(slipper.at() + slipper.way * 0.6)):
		slipper.back = true
		slipper.hit = 0
	var here := slipper.at()
	for who in battle.fighters:
		if who.playing() and not who.flying() and not slipper.hit & (1 << who.index) and who.at.distance_to(here) < 1.15:
			slipper.hit |= 1 << who.index
			_bump(who, 1.4, slipper.way * (-1.0 if slipper.back else 1.0) + (who.at - here).normalized(), 8.0)
	if slipper.back and slipper.gone <= 0.3:
		slipper = null
		for one in marks:
			one.stay = 0.0


## One of his pranks has caught somebody.
func _bump(who: BattleFighter, damage: float, way: Vector2, strong: float) -> void:
	battle._strike(who, damage * lerpf(1.35, 2.7, hard) * (kind if who.human else 1.0), way if way != Vector2.ZERO else Vector2.DOWN, strong, ghost, false)


# --- his kids ---

func _call_kids(count: int) -> void:
	for i in count:
		if kids.size() >= 4:
			return
		var kid := Kid.new()
		kid.at = _home + Vector2((i - (count - 1) / 2.0) * 1.3, 0.5)
		kid.number = _number
		kid.age = -0.25 * i
		_number += 1
		kids.append(kid)


func _play(kid: Kid, delta: float) -> void:
	kid.age += delta
	match kid.does:
		"run":
			var best: BattleFighter = null
			var least := INF
			for who in battle.fighters:
				if who.playing() and who.at.distance_to(kid.at) + 3.0 * float((who.index + kid.number) % 3) < least:
					least = who.at.distance_to(kid.at) + 3.0 * float((who.index + kid.number) % 3)
					best = who
			if best == null or kid.age < 0.0:
				return
			var to := best.at - kid.at
			kid.way = to.normalized()
			kid.at = battle.arena.keep(kid.at + kid.way * lerpf(2.3, 3.1, hard) * delta, 0.35)
			if to.length() < 4.0 and kid.age > 0.8 or kid.age > 5.0:
				kid.does = "aim"
				kid.age = 0.0
				var before := prank
				prank = "kids"
				kid.lane = _mark("lane", kid.at, 0.5, lerpf(1.1, 0.75, hard))
				prank = before
				kid.lane.way = kid.way
				kid.lane.long = 5.2
				kid.lane.stay = 0.7
		"aim":
			if kid.lane.done:
				kid.does = "slide"
				kid.age = 0.0
				kid.hit = 0
		"slide":
			kid.at = battle.arena.keep(kid.at + kid.way * 8.5 * delta, 0.35)
			for who in battle.fighters:
				if who.playing() and not who.flying() and not kid.hit & (1 << who.index) and who.at.distance_to(kid.at) < 0.85:
					kid.hit |= 1 << who.index
					_bump(who, 1.0, kid.way, 7.0)
			if kid.age > 0.62:
				kid.does = "run"
				kid.age = -0.6
		"home":
			if kid.age > 0.9:
				var to := _home - kid.at
				kid.way = to.normalized()
				kid.at += kid.way * 4.6 * delta
				if to.length() < 0.5:
					kid.does = "gone"


# --- what is thrown at him ---

## Somebody throws (or shows the star) that way.
func thrown(who: BattleFighter, way: Vector2, far: float, star: bool) -> void:
	var much := clampf(float(who.numbers.load) / 1.5, 0.75, 1.5) * (1.0 + 0.08 * (who.level - 1))
	if star:
		much = STAR * who.star_more
	var wide: bool = star or who.numbers.aim in ["around", "cone", "dash", "spot"]
	var near := INF
	var first: Kid = null
	for kid in kids:
		if kid.does in ["home", "gone"]:
			continue
		var wait := BattleRoyal.meets(battle, who, way, far, star, kid.at, 0.55)
		if wait < 0.0:
			continue
		if wide:
			_coming.append([wait, kid, much, who])
		elif wait < near:
			near = wait
			first = kid
	var wait := BattleRoyal.meets(battle, who, way, far, star, at, WIDE)
	if first and (wait < 0.0 or near < wait):
		_coming.append([near, first, much, who])
	elif wait >= 0.0:
		_coming.append([wait, null, much, who])


## A gadget that is thrown at enemies.
func gadget(who: BattleFighter) -> void:
	if who.gadget.own("AIM", "run") == "enemy" and at.distance_to(who.at) < 8.5:
		_coming.append([0.6, null, 2.0, who])


func _hits(delta: float) -> void:
	for i in range(_coming.size() - 1, -1, -1):
		_coming[i][0] -= delta
		if _coming[i][0] <= 0.0:
			var one := _coming[i]
			_coming.remove_at(i)
			if one[1] == null:
				hurt(one[2], one[3])
			else:
				_tickle(one[1], one[2], one[3])
			if battle.over:
				return


func _charge(who: BattleFighter, much: float) -> void:
	who.cracks += 1
	who.hits += much
	who.star = minf(1.0, who.star + minf(much, 1.5) / who.need)


func _tickle(kid: Kid, much: float, by: BattleFighter) -> void:
	if kid.does in ["home", "gone"]:
		return
	kid.health -= much
	_charge(by, much)
	if kid.health <= 0.0:
		kid.does = "home"
		kid.age = 0.0
		if kid.lane:
			marks.erase(kid.lane)
		battle._jump_out(kid.at, battle.arena.keep(kid.at + Vector2.from_angle(battle.random.randf() * TAU), 0.5), 0.55, 1.3)
	kid_down.emit(kid, by)


func hurt(much: float, by: BattleFighter) -> void:
	if not open() or battle.over:
		return
	_charge(by, much)
	var double := dizzy()
	if double:
		much *= 2.0
	if not by.human and battle.fighters[0].human:
		much *= FRIENDS
	health -= much
	shaken = 0.0
	var low := most * MOODS[stage] if stage < MOODS.size() else 0.0
	health = maxf(health, low)
	yeti_hit.emit(much, by, double)
	if health > low + 0.001:
		return
	if stage >= MOODS.size():
		_sleep(true)
		return
	stage += 1
	marks.clear()
	wave = null
	slipper = null
	_count = 0
	_bag.clear()
	_do("change", CHANGE)
	for i in 3:  # a snack for everybody
		var way := Vector2.from_angle((i + 0.5 * battle.random.randf()) * TAU / 3.0)
		battle._jump_out(at, battle.arena.keep(at + way * 2.6, 0.5), 0.8, 2.6)
	mood_changed.emit(stage)


func _sleep(by_them: bool) -> void:
	beaten = by_them
	cup.alive = false
	marks.clear()
	wave = null
	slipper = null
	for kid in kids:
		kid.does = "home"
		kid.age = 1.0
	_do("asleep", 1.0)
	battle.over = true
	battle.winner = 0
	battle.finished.emit(0)


# --- cocoa ---

## A mug of cocoa stands somewhere now and then: all hearts back and half a star.
func _drink(delta: float) -> void:
	cup.age += delta
	if not cup.alive:
		_next_cup -= delta
		if _next_cup <= 0.0:
			for i in 12:
				var spot := battle.arena.keep(Vector2.from_angle(battle.random.randf() * TAU) * battle.arena.size * battle.random.randf_range(0.5, 0.85), 0.7)
				if battle.arena.roomy(spot, 0.65) and spot.distance_to(at) > 3.0:
					cup.at = spot
					cup.age = 0.0
					cup.alive = true
					return
		return
	if cup.age < 0.5:
		return
	for who in battle.fighters:
		if who.playing() and who.at.distance_to(cup.at) < 0.95 and (who.human or who.health < who.most * 0.8):
			cup.alive = false
			_next_cup = CUP_EVERY
			who.health = who.most
			who.star = minf(1.0, who.star + 0.5)
			battle.healed.emit(who)
			cup_taken.emit(cup.at, who)
			return


# --- for whoever is steered by the computer ---

## Is this place about to be hit within so many seconds?
func risky(point: Vector2, seconds := 1.2, more := 0.55) -> bool:
	for one in marks:
		if one.left < seconds and one.has(point, more) and (one.kind != "wedge" or _free(one.at, point)):
			return true
	return false


## The nearest place where nothing falls.
func refuge(from: Vector2) -> Vector2:
	for far: float in [1.2, 2.0, 2.9, 3.9]:
		var best := Vector2.INF
		var least := INF
		for i in 12:
			var spot := from + Vector2.from_angle(i * TAU / 12.0) * far
			if not risky(spot, 9.0) and battle.arena.roomy(spot, 0.5):
				var good := absf(spot.distance_to(at) - 4.0)
				if good < least:
					least = good
					best = spot
		if best != Vector2.INF:
			return best
	return from


func kid_near(point: Vector2, reach: float) -> Kid:
	var best: Kid = null
	for kid in kids:
		if kid.does in ["run", "aim", "slide"] and kid.at.distance_to(point) < reach:
			reach = kid.at.distance_to(point)
			best = kid
	return best
