class_name BattleRoyal
extends RefCounted
## The last penguin on the snow (rules without any picture; battle_round.gd owns one when its goal is 0): crates with stars that make a penguin
## stronger until the end of the round, a snowstorm that comes from all sides. Everybody gets up once; in a pair as often as the friend still plays.
## What one sees of it: battle_royal_view.gd.

signal crate_hit(crate: Crate)
signal crate_broken(crate: Crate)
signal star_out(star: Star)
signal star_taken(star: Star, who: BattleFighter)
signal storm_began
signal gone(who: BattleFighter)

## Seconds: the storm waits, it has come as near as LAST metres, nothing is left free.
const CALM := 20.0
const CLOSE := 96.0
const GONE := 122.0
const LAST := 3.6
## Snow lost in a second out there, the player's less.
const BITE := 0.85
const GENTLE := 0.55
const CRATES := 16
const STARS := 48
## Stars that still count, and what each of them does: harder hits, hits that hurt less.
const MOST := 8
const HARDER := 0.10
const TOUGHER := 0.07
## Seconds until a friend digs somebody out, and hits a crate stands.
const DIG := 7.0
const HITS := 2
const WIDE := 0.52

class Crate:
	var number: int
	var at: Vector2
	var hits := HITS
	var stars := 1
	var alive := true
	var turn := 0.0
	var shaken := 9.0
	var wall: BattleArena.Wall

class Star:
	var number: int
	var alive := false
	var from: Vector2
	var at: Vector2
	var age := 0.0

	func lying() -> bool:
		return alive and age >= 0.5

var battle: BattleRound
var crates: Array[Crate] = []
var stars: Array[Star] = []
## Where it stays calm longest.
var middle: Vector2
var _start := 20.0
## Hits on their way: [seconds, crate, how many].
var _coming: Array[Array] = []
var _moving := false
## The player is hit so hard: on easy levels only half as hard, one does not notice it.
var kind := 1.0


func _init(battle_: BattleRound) -> void:
	battle = battle_
	var arena := battle.arena
	middle = arena._middle
	for i in 60:
		var at := arena._middle + Vector2.from_angle(battle.random.randf() * TAU) * arena.size * 0.42 * sqrt(battle.random.randf())
		if arena.roomy(at, 1.5) and arena._open(at):
			middle = at
			break
	for at in arena.edge:
		_start = maxf(_start, at.distance_to(middle) + 1.5)
	for i in STARS:
		stars.append(Star.new())
		stars[i].number = i
	for i in 900:
		if crates.size() == CRATES:
			break
		var at := arena._middle + Vector2.from_angle(battle.random.randf() * TAU) * arena.size * 0.92 * sqrt(battle.random.randf())
		if _free(at):
			_put(at)


func close() -> void:
	battle = null
	_coming.clear()


func _free(at: Vector2) -> bool:
	var arena := battle.arena
	if at.distance_to(middle) < 2.5 or not arena.roomy(at, 1.05) or not arena._open(at) or arena.bush_at(at) >= 0 or arena.drift(at) != Vector2.ZERO:
		return false
	for pad in arena.pads:
		if pad.to.distance_to(at) < 2.0:
			return false
	for other in crates:
		if other.at.distance_to(at) < 3.4:
			return false
	return battle.fighters.all(func(who: BattleFighter) -> bool: return who.at.distance_to(at) > 2.2)


func _put(at: Vector2) -> void:
	var crate := Crate.new()
	crate.number = crates.size()
	crate.at = at
	crate.stars = 2 if crate.number % 4 == 0 else 1
	crate.turn = battle.random.randf_range(-0.5, 0.5)
	crate.wall = BattleArena.Wall.new()
	crate.wall.at = at
	crate.wall.radius = WIDE
	crate.wall.high = 1.0
	battle.arena.walls.append(crate.wall)  # behind the standing ones, like everything that does not stay
	crates.append(crate)


# --- the storm ---

func radius() -> float:
	var t := battle.time
	if t < CLOSE:
		return lerpf(_start, LAST, clampf((t - CALM) / (CLOSE - CALM), 0.0, 1.0))
	return LAST * clampf((GONE - t) / (GONE - CLOSE), 0.0, 1.0)


func inside(at: Vector2, room := 0.0) -> bool:
	return at.distance_to(middle) <= radius() - room


## The nearest calm place.
func calm(at: Vector2, room := 1.4) -> Vector2:
	return at if inside(at, room) else battle.arena.keep(middle + (at - middle).limit_length(maxf(0.0, radius() - room)), 0.5)


# --- every step ---

func step(delta: float) -> void:
	if not _moving and battle.time >= CALM:
		_moving = true
		storm_began.emit()
	for crate in crates:
		crate.shaken += delta
	for i in range(_coming.size() - 1, -1, -1):
		_coming[i][0] -= delta
		if _coming[i][0] <= 0.0:
			var one := _coming[i]
			_coming.remove_at(i)
			_crack(one[1], one[2])
	for star in stars:
		if star.alive:
			_shine(star, delta)
	for who in battle.fighters:
		if not who.out and who.snowman > 0.5 and _dug(who):  # a friend beside it digs
			who.snowman -= delta * 3.0
		if who.playing() and who.leap <= 0.0 and not inside(who.at):
			who.rest = minf(who.rest, 1.0)
			who.health -= BITE * (GENTLE if who.human else 1.0) * (1.0 + maxf(0.0, battle.time - CLOSE) * 0.05) * delta
			if who.health <= 0.01:
				battle._cover(who, who)
	_judge()


func _shine(star: Star, delta: float) -> void:
	star.age += delta
	if not star.lying():
		return
	var best: BattleFighter = null
	var least := 1.9
	for who in battle.fighters:
		if who.playing() and who.at.distance_to(star.at) < least:
			least = who.at.distance_to(star.at)
			best = who
	if best == null:
		return
	star.at = star.at.move_toward(best.at, delta * 7.0)  # it wants to be taken
	if least < 0.6:
		star.alive = false
		best.power += 1
		best.star = minf(1.0, best.star + 0.12)
		if best.health < best.most:
			best.health = minf(best.most, best.health + best.most / 6.0)
			battle.healed.emit(best)
		star_taken.emit(star, best)


# --- crates ---

func _crack(crate: Crate, hits: int) -> void:
	if not crate.alive:
		return
	crate.hits -= hits
	crate.shaken = 0.0
	if crate.hits > 0:
		crate_hit.emit(crate)
		return
	crate.alive = false
	battle.arena.walls.erase(crate.wall)
	crate_broken.emit(crate)
	_spill(crate.at, crate.stars)
	if crate.number % 3 == 1:
		var at := battle.arena.keep(crate.at + Vector2.from_angle(battle.random.randf() * TAU), 0.5)
		battle._jump_out(crate.at, at, 0.5, 1.2)


func _spill(at: Vector2, count: int) -> void:
	var from := battle.random.randf() * TAU
	for star in stars:
		if count <= 0:
			return
		if star.alive:
			continue
		count -= 1
		star.alive = true
		star.age = 0.0
		star.from = at
		star.at = battle.arena.keep(calm(at + Vector2.from_angle(from + count * 2.4) * battle.random.randf_range(0.8, 1.3), 0.8), 0.45)
		star_out.emit(star)


## Somebody throws (or shows the star) that way. Whatever it throws: two throws break a crate, a star show breaks it at once.
func thrown(who: BattleFighter, way: Vector2, far: float, star: bool) -> void:
	var best: Crate = null
	var least := INF
	for crate in crates:
		var wait := meets(battle, who, way, far, star, crate.at, WIDE) if crate.alive else -1.0
		if wait < 0.0:
			continue
		if star:
			_coming.append([wait, crate, HITS])
		elif crate.at.distance_to(who.at) < least:
			least = crate.at.distance_to(who.at)
			best = crate
	if best:
		_coming.append([meets(battle, who, way, far, false, best.at, WIDE), best, 1])


## Does a throw (or a star show) that way meet something round that stands there, wide = its radius? Seconds until then, or -1.
static func meets(battle_: BattleRound, who: BattleFighter, way: Vector2, far: float, star: bool, at: Vector2, wide: float) -> float:
	var more := wide - WIDE
	var reach := maxf(who.star_reach, 3.0) if star else who.reach + 0.6
	var there := who.at + way * minf(far, reach)
	var to := at - who.at
	var long := maxf(0.0, to.length() - more)
	var ahead := to.dot(way) > 0.0 and absf(to.cross(way)) < 0.95 + more and long < reach
	if star:
		return clampf(long / 12.0, 0.3, 0.8) if ahead or long < 3.0 or at.distance_to(there) < 2.6 + more else -1.0
	var met := ahead
	match who.numbers.aim as String:
		"around":
			met = long < reach
		"cone", "dash":
			met = long < reach and absf(to.angle_to(way)) < 0.65
		"spot":
			met = at.distance_to(there) < 1.4 + more
	if not met or who.numbers.aim != "spot" and not battle_.arena.clear(who.at, at):
		return -1.0
	return clampf(long / who.fly, 0.08, 0.9)


## The nearest whole crate, or null.
func crate_near(at: Vector2, reach: float) -> Crate:
	var best: Crate = null
	for crate in crates:
		if crate.alive and crate.at.distance_to(at) < reach:
			reach = crate.at.distance_to(at)
			best = crate
	return best


func star_near(at: Vector2, reach: float) -> Star:
	var best: Star = null
	for star in stars:
		if star.lying() and inside(star.at) and star.at.distance_to(at) < reach:
			reach = star.at.distance_to(at)
			best = star
	return best


# --- who is left ---

## Somebody has become a snowman: some of its stars jump out. Returns for how many seconds.
func fallen(who: BattleFighter) -> float:
	var lost := ceili(who.power / 2.0)
	who.power -= lost
	_spill(who.at, 1 + lost)
	if who.spare:
		who.spare = false
		return BattleFighter.SNOWMAN
	var mates := battle.fighters.filter(func(other: BattleFighter) -> bool: return other.team == who.team)
	if mates.any(func(other: BattleFighter) -> bool: return other != who and (other.playing() or other.snowman <= BattleFighter.SNOWMAN)):
		return DIG
	for other: BattleFighter in mates:
		if other != who:
			_out(other)
	_out(who)
	return BattleFighter.FOREVER


func _out(who: BattleFighter) -> void:
	if who.out:
		return
	who.out = true
	who.out_at = battle.time
	who.snowman = BattleFighter.FOREVER
	gone.emit(who)


func _dug(who: BattleFighter) -> bool:
	for other in battle.fighters:
		if other != who and other.team == who.team and other.playing() and other.at.distance_to(who.at) < 1.9:
			return true
	return false


## Beside the friend who has dug it out, or where it stood.
func home(who: BattleFighter) -> Vector2:
	for other in battle.fighters:
		if other != who and other.team == who.team and other.playing():
			return battle.arena.keep(other.at + Vector2(0.0, 0.95), 0.45)
	return calm(battle.arena.keep(who.at, 0.45), 2.5)


func left() -> int:
	return battle.fighters.filter(func(who: BattleFighter) -> bool: return not who.out).size()


func team_out(team: int) -> bool:
	return battle.fighters.all(func(who: BattleFighter) -> bool: return who.team != team or who.out)


## How good a team stands: whoever went last is better, and still playing is better than that.
func standing(team: int) -> float:
	var good := 0.0
	for who in battle.fighters:
		if who.team == team:
			good = maxf(good, who.out_at if who.out else 1000.0 + who.health + who.power * 2.0)
	return good


func _judge() -> void:
	var playing := 0
	for team in battle.teams():
		playing += int(not team_out(team))
	if playing > 1 and not team_out(0):
		return
	battle.over = true
	battle.winner = battle.ranking()[0]
	battle.finished.emit(battle.winner)
