class_name RaceRound
extends RefCounted
## The rules of the belly race: four penguins on a RaceTrack, presents with powers, obstacles, bumps, places. No pictures and no nodes but the
## track itself; race.gd listens to the signals. The one in front gets things to defend itself, the last ones what brings them back.

signal coin(who: Racer, thing: Dictionary)
signal opened(who: Racer, thing: Dictionary)
signal got(who: Racer, what: String)
signal used(who: Racer, what: String)
signal boosted(who: Racer, thing: Dictionary)
signal jumped(who: Racer)
signal landed(who: Racer)
signal crashed(who: Racer, thing: Dictionary)
## by = snowball, slime, ball, rocket, snowman.
signal hit(who: Racer, by: String)
signal guarded(who: Racer, by: String)
signal bumped(one: Racer, other: Racer)
signal overtook(who: Racer, other: Racer)
signal thrown(shot: Dictionary)
signal gone(shot: Dictionary)
signal finished(who: Racer)

const COUNT := 4
const CRUISE := 15.0
const FASTER := 2.6
const BOOST := 6.0
const ROCKET := 10.5
const FLY := 5.5
const LIFT := 2.3
const ROLL := 0.9
const COINS_MAX := 10
## Every coin makes a bit faster, up to COINS_MAX.
const COIN_SPEED := 0.05
const SECONDS: Dictionary[String, float] = {"rocket": 2.3, "bubble": 9.0, "magnet": 6.0, "wings": 3.6, "storm": 2.6}
## How likely each power is for the first, for the middle and for the last.
const LUCK: Dictionary[String, Vector3] = {
	"bubble": Vector3(3, 2, 0), "slime": Vector3(4, 1, 0), "snowball": Vector3(1, 4, 2), "magnet": Vector3(2, 2, 1),
	"ball": Vector3(0, 2, 2), "rocket": Vector3(0, 2, 4), "wings": Vector3(0, 1, 3), "storm": Vector3(0, 0.5, 3),
}
## The way back into the race: speed for every metre behind the player (or in front, minus), at most.
const BAND := 0.045
const BAND_MOST := 1.7

var track: RaceTrack
var random := RandomNumberGenerator.new()
var racers: Array[Racer] = []
var me: Racer
var time := 0.0
## Snowballs, slime and great balls: {kind, s, u, h, speed, by, to, life, marks (who has been hit)}.
var shots: Array[Dictionary] = []
var over := false
var _done := 0
var _bumps: Dictionary[int, float] = {}
var _passed: Dictionary[int, float] = {}


## species: the player first, then the others. level: 0 (for the first races) .. 1.
func _init(way: RaceTrack, who: Array[String], level: float, race_seed: int) -> void:
	track = way
	random.seed = race_seed
	var grid := range(who.size())
	for k in range(grid.size() - 1, 0, -1):
		var other := random.randi_range(0, k)
		var kept: int = grid[k]
		grid[k] = grid[other]
		grid[other] = kept
	for i in who.size():
		var one := Racer.new()
		one.index = i
		one.species = who[i]
		one.human = i == 0
		one.s = RaceTrack.GRID
		one.u = (float(grid[i]) - (who.size() - 1) / 2.0) * 2.1
		one.goal = one.u
		one.lane = random.randf_range(-3.0, 3.0)
		one.skill = clampf(lerpf(0.05, 0.85, level) + (i - 2) * 0.15, 0.0, 1.0)
		racers.append(one)
	me = racers[0]
	_rank(true)


func step(delta: float) -> void:
	time += delta
	for who in racers:
		if not who.human or who.done():
			RaceBrain.think(self, who, delta)
		_move(who, delta)
		if not who.done():
			_meet(who)
	_bump()
	_fly_shots(delta)
	_rank()


# --- moving ---

func wanted_speed(who: Racer) -> float:
	var speed := CRUISE + FASTER * clampf(who.s / RaceTrack.FINISH, 0.0, 1.0) + COIN_SPEED * mini(who.coins, COINS_MAX)
	if who.done():
		return speed * 0.75
	if who.rocket > 0.0:
		speed += ROCKET
	elif who.wings > 0.0:
		speed += FLY
	elif who.boost > 0.0:
		speed += BOOST
	if who.magnet > 0.0 and _ahead(who, 35.0) != null:
		speed += 2.0
	if who.human:
		# the last ones get a little wind from behind
		speed += 0.3 * (who.place - 1)
	else:
		speed += -0.9 + 1.5 * who.skill + clampf((me.s - who.s) * BAND, -BAND_MOST * (1.15 - who.skill * 0.5), BAND_MOST)
	if who.slow > 0.0 and not who.strong():
		speed *= 0.72
	if who.slip > 0.0:
		speed *= 0.38
	return speed


func _move(who: Racer, delta: float) -> void:
	for what: String in ["boost", "rocket", "bubble", "magnet", "slip", "slow", "safe"]:
		who.set(what, maxf(0.0, float(who.get(what)) - delta))
	if who.wings > 0.0:
		who.wings = maxf(0.0, who.wings - delta)
		if who.wings == 0.0:
			who.flying = true
			who.climb = 0.0
	if who.rolling > 0.0:
		who.rolling -= delta
		if who.rolling <= 0.0:
			who.power = _draw(who)
			who.before = who.power
			who.held = 0.0
			who.patience = random.randf_range(0.6, 3.5)
			got.emit(who, who.power)
	elif who.power != "":
		who.held += delta
	var wanted := wanted_speed(who)
	who.speed = move_toward(who.speed, wanted, (24.0 if wanted < who.speed or who.strong() or who.boost > 0.0 else 8.5) * delta)
	who.s += who.speed * delta
	# to the side
	var before := who.u
	if who.slip <= 0.0:
		var quick := 15.0 if who.human else 5.5
		who.u = move_toward(who.u, lerpf(who.u, who.goal, 1.0 - exp(-(14.0 if who.human else 5.0) * delta)), quick * delta)
	who.u += who.shove * delta
	who.shove = move_toward(who.shove, 0.0, 16.0 * delta)
	_keep_in(who)
	who.swerve = lerpf(who.swerve, (who.u - before) / maxf(delta, 0.001), 1.0 - exp(-10.0 * delta))
	_height(who, delta)
	if who.s >= RaceTrack.FINISH and not who.done():
		who.time = time
		_done += 1
		who.place = _done
		finished.emit(who)
		if _done == racers.size():
			over = true


## The banks and the islands: nobody gets through.
func _keep_in(who: Racer) -> void:
	var most := track.half_at(who.s) - 0.5
	var island := track.island(who.s)
	if island > 0.0 and not who.high():
		if who.side == 0:
			who.side = -1 if who.u < 0.0 else 1
		var least := island + 0.55
		if who.side < 0:
			who.u = clampf(who.u, -most, -least)
			who.goal = clampf(who.goal, -most, -least)
		else:
			who.u = clampf(who.u, least, most)
			who.goal = clampf(who.goal, least, most)
	else:
		who.side = 0
		who.u = clampf(who.u, -most, most)
		who.goal = clampf(who.goal, -most, most)


func _height(who: Racer, delta: float) -> void:
	if who.wings > 0.0:
		who.h = lerpf(who.h, LIFT, 1.0 - exp(-5.0 * delta))
		who.flying = false
		return
	var ground := track.ramp_height(who.s, who.u)
	if who.flying:
		who.climb -= SlideTrack.GRAVITY * delta
		who.h += who.climb * delta
		if who.h <= ground and who.climb < 0.0:
			who.flying = false
			who.h = ground
			landed.emit(who)
	elif ground < who.h - 0.25:
		who.flying = true
		who.climb = SlideTrack.LAUNCH
		who.jumps += 1
		jumped.emit(who)
	else:
		who.h = lerpf(who.h, ground, 1.0 - exp(-25.0 * delta))


# --- what lies on the way ---

## Where a thing is now: some snowmen skate.
func side_of(thing: Dictionary) -> float:
	return float(thing.skate) * sin(time * 1.5 + float(thing.phase)) if thing.has("skate") else float(thing.u)


## The first thing not further back than s.
func first_from(s: float) -> int:
	var low := 0
	var high := track.things.size()
	while low < high:
		var middle := (low + high) / 2
		if float(track.things[middle].s) < s:
			low = middle + 1
		else:
			high = middle
	return low


func _meet(who: Racer) -> void:
	var i := first_from(who.s - 1.0)
	while i < track.things.size():
		var thing := track.things[i]
		i += 1
		var ahead := float(thing.s) - who.s
		if ahead > 1.0 and not (who.magnet > 0.0 and ahead < 9.0):
			break
		if time < float(thing.back):
			continue
		var aside := absf(side_of(thing) - who.u)
		match thing.kind:
			"coin", "great":
				if ahead < 1.0 and aside < 0.95 and absf(float(thing.h) - who.h) < 1.3 or who.magnet > 0.0 and aside < 5.0:
					_coin(who, thing)
			"gift":
				if absf(ahead) < 0.9 and aside < 1.05 and who.h < 1.6:
					thing.back = time + 1.6  # those behind find another one
					opened.emit(who, thing)
					if who.power == "" and who.rolling <= 0.0 and who.s < RaceTrack.FINISH - 25.0:
						who.rolling = ROLL
			"boost":
				if absf(ahead) < 0.9 and aside < 1.3 and who.h < 0.4 and who.boost < 0.7:
					who.boost = 1.3
					boosted.emit(who, thing)
			"snowman":
				if absf(ahead) < 0.7 and aside < (1.6 if who.rocket > 0.0 else 0.88) and who.h < 1.0:
					if who.safe > 0.0 and not who.strong():
						continue
					thing.back = time + 7.0
					crashed.emit(who, thing)
					if not who.strong():
						_hurt(who, "snowman")


## Computers count their coins too, but leave them on the ice for the player.
func _coin(who: Racer, thing: Dictionary) -> void:
	if who.human:
		thing.back = INF
		who.coins += 3 if thing.kind == "great" else 1
		coin.emit(who, thing)
	elif int(thing.get("eaten", 0)) & (1 << who.index) == 0:
		thing["eaten"] = int(thing.get("eaten", 0)) | (1 << who.index)
		who.coins += 1


func _hurt(who: Racer, by: String) -> bool:
	if who.strong() or who.safe > 0.0 or who.done():
		return false
	if who.bubble > 0.0:
		who.bubble = 0.0
		who.safe = 0.8
		guarded.emit(who, by)
		return false
	who.slip = 0.85
	who.boost = 0.0
	# a child should never be hit again and again
	who.safe = 3.4 if who.human else 2.2
	hit.emit(who, by)
	return true


# --- powers ---

func rank(who: Racer) -> float:
	return float(who.place - 1) / maxf(1.0, racers.size() - 1)


func _draw(who: Racer) -> String:
	var r := rank(who)
	var chances: Dictionary[String, float] = {}
	var sum := 0.0
	for what in LUCK:
		var luck := LUCK[what]
		var here := lerpf(luck.x, luck.y, r * 2.0) if r < 0.5 else lerpf(luck.y, luck.z, r * 2.0 - 1.0)
		if what == who.before:
			here *= 0.2
		chances[what] = here
		sum += here
	var roll := random.randf() * sum
	for what in chances:
		roll -= chances[what]
		if roll <= 0.0:
			return what
	return "snowball"


## The button. False = there is nothing to use.
func use(who: Racer) -> bool:
	if who.power == "" or who.done() or who.slip > 0.0:
		return false
	var what := who.power
	who.power = ""
	match what:
		"rocket", "bubble", "magnet", "wings":
			who.set(what, SECONDS[what])
			who.slow = 0.0
		"snowball":
			var to := _ahead(who, 48.0)
			_shoot("snowball", who, who.s + 1.2, who.u, who.speed + 17.0, to)
		"slime":
			_shoot("slime", who, who.s - 1.8, who.u, 0.0, null)
		"ball":
			_shoot("ball", who, who.s + 2.5, who.u, who.speed + 13.0, null)
		"storm":
			for other in racers:
				if other.s > who.s and not other.done() and other != who:
					if other.bubble > 0.0:
						other.bubble = 0.0
						guarded.emit(other, "storm")
					elif not other.strong():
						other.slow = SECONDS.storm
	used.emit(who, what)
	return true


## The next one in front, not further than so many metres.
func _ahead(who: Racer, far: float) -> Racer:
	var best: Racer = null
	for other in racers:
		if other != who and other.s > who.s + 0.5 and other.s < who.s + far and not other.done() and (best == null or other.s < best.s):
			best = other
	return best


func _shoot(kind: String, by: Racer, s: float, u: float, speed: float, to: Racer) -> void:
	var shot := {"kind": kind, "s": s, "u": u, "h": 0.5, "speed": speed, "by": by, "to": to, "marks": 1 << by.index,
		"life": {"snowball": 3.0, "slime": 24.0, "ball": 4.2}[kind], "age": 0.0}
	shots.append(shot)
	thrown.emit(shot)


func _fly_shots(delta: float) -> void:
	for shot: Dictionary in shots.duplicate():
		shot.age = float(shot.age) + delta
		shot.life = float(shot.life) - delta
		shot.s = float(shot.s) + float(shot.speed) * delta
		var wide := 0.75
		match shot.kind:
			"snowball":
				var to: Racer = shot.to
				if to and not to.done():
					shot.u = move_toward(shot.u, to.u, 7.0 * delta)
					shot.h = move_toward(shot.h, to.h + 0.4, 3.0 * delta)
			"ball":  # rolls from side to side, so that it can be avoided
				var island := track.island(shot.s)
				var most := track.half_at(shot.s) - 1.1
				var u: float = float(shot.u) + 2.6 * sin(float(shot.age) * 2.2) * delta
				if island > 0.0:
					u = clampf(absf(u), island + 1.1, most) * (-1.0 if u < 0.0 else 1.0)
				shot.u = clampf(u, -most, most)
				wide = 1.45
			"slime":
				wide = 1.15
				if float(shot.age) > 0.5:
					shot.marks = 0  # also its owner may slip, but not at once
		for who in racers:
			if int(shot.marks) & (1 << who.index) or who.done():
				continue
			if absf(float(shot.s) - who.s) < (1.0 if shot.kind != "ball" else 1.3) and absf(float(shot.u) - who.u) < wide and (who.h < 0.5 if shot.kind == "slime" else who.h < 1.8):
				if who.rocket > 0.0 and shot.kind == "slime":
					continue
				shot.marks = int(shot.marks) | (1 << who.index)
				if who.safe > 0.0 and shot.kind != "snowball":
					continue
				_hurt(who, shot.kind)
				if shot.kind != "ball":
					shot.life = 0.0
					break
		if float(shot.life) <= 0.0 or float(shot.s) > RaceTrack.FINISH + 20.0:
			shots.erase(shot)
			gone.emit(shot)


# --- each other ---

## Computers give way to the player and are never able to push it (szef: "they keep shoving me and I can do nothing"); among themselves they jostle.
func _bump() -> void:
	for i in racers.size():
		for j in range(i + 1, racers.size()):
			var a := racers[i]
			var b := racers[j]
			var along := absf(a.s - b.s)
			var aside := absf(a.u - b.u)
			if along > 1.15 or aside > 0.95 or absf(a.h - b.h) > 0.9 or time < 1.5 or a.done() or b.done():
				continue
			if a.rocket > 0.0 != (b.rocket > 0.0):
				var weak := b if a.rocket > 0.0 else a
				if not weak.human:
					_hurt(weak, "rocket")
			var way := signf(a.u - b.u) if aside > 0.02 else (1.0 if a.index % 2 else -1.0)
			_push(a, way, b.human)
			_push(b, -way, a.human)
			var pair := i * 8 + j
			if time > _bumps.get(pair, 0.0):
				bumped.emit(a, b)
			_bumps[pair] = time + 1.2


func _push(who: Racer, way: float, by_player: bool) -> void:
	if who.human:
		return
	who.shove = maxf(absf(who.shove), 5.0 if by_player else 3.6) * way
	if by_player and absf(who.u + way * 0.3) > track.half_at(who.s) - 0.5:  # no room at the bank: it falls behind
		who.speed = minf(who.speed, me.speed * 0.8)


func _rank(quiet := false) -> void:
	var order := racers.filter(func(who: Racer) -> bool: return not who.done())
	order.sort_custom(func(a: Racer, b: Racer) -> bool: return a.s > b.s or a.s == b.s and a.index < b.index)
	for i in order.size():
		var who: Racer = order[i]
		var place := _done + i + 1
		if place < who.place and not quiet and time > 3.0:
			var other := racers.filter(func(one: Racer) -> bool: return one != who and one.place == place)
			if not other.is_empty() and time > _passed.get(who.index * 8 + (other[0] as Racer).index, 0.0):
				_passed[who.index * 8 + (other[0] as Racer).index] = time + 2.5
				_passed[(other[0] as Racer).index * 8 + who.index] = time + 1.0
				overtook.emit(who, other[0])
	for i in order.size():
		(order[i] as Racer).place = _done + i + 1


## Everybody by place.
func order() -> Array[Racer]:
	var all := racers.duplicate()
	all.sort_custom(func(a: Racer, b: Racer) -> bool: return a.place < b.place)
	return all


## The player is in the finish: the others keep the places they have now.
func settle() -> void:
	for who in order():
		if not who.done():
			who.time = time + (RaceTrack.FINISH - who.s) / CRUISE
			_done += 1
			who.place = _done
	over = true
