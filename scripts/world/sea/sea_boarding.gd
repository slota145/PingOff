class_name SeaBoarding
extends RefCounted
## On the deck of another ship, the rules without any picture: wooden swords, snowballs, a captain and a chest. Everything in metres of that ship. Nobody is hurt: who
## has had enough hops into the water with a swimming ring, and the player only sits down for a moment.

## who swings his sword; at whom ({} = the air)
signal swung(who: Dictionary, at: Dictionary)
signal threw(at: Dictionary)
signal struck(who: Dictionary, last: bool)
## Somebody is about to strike.
signal raised(who: Dictionary)
## Out of the water and on deck once more.
signal climbed(who: Dictionary)
## The captain wants to play now.
signal woke(who: Dictionary)
signal beaten
signal opened(coins: int)
signal done

const PACE := 4.3
const REACH := 2.1
const THROW := 9.0
const SWING := 0.30
const FLY := 0.38
## Blows that somebody takes before the bath.
const MATE := 2.0
const CAPTAIN := 8.0
## So many climb back on board after a bath, after so many seconds.
const AGAIN: Dictionary[String, int] = {"gull": 1, "crab": 2, "walrus": 3, "bear": 3, "fox": 5, "octopus": 7, "cake": 2, "tub": 3, "pumpkin": 4, "turtle": 4, "ghost": 5, "shark": 4}
const SWIM := 2.6
## Sitting after a blow, and how long nobody strikes the player after that.
const DOWN := 0.9
const MERCY := 1.6
const NEAR := 1.45

var ship: SeaShip
var deck: SeaDeck
## {at, yaw, down, rests, swing, goes, mine, kind: me/pal/mate/captain, hits, raise, out, throws}
var hero: Dictionary = {}
var pals: Array[Dictionary] = []
var foes: Array[Dictionary] = []
## fight, loot, done
var stage := "fight"
var chest := Vector2.INF
var open := false
var coins := 0
var level := 0.0
var time := 0.0
## Blows one after the other without a fall.
var row := 0
var random := RandomNumberGenerator.new()
var again := 0
var _wait := 0.0
var _ends := 0.0
var _balls: Array[Dictionary] = []


func _init(rival: SeaShip, friends: int, level_: float, seed_ := 0) -> void:
	ship = rival
	level = level_
	random.seed = seed_
	var written := SeaKit.written("rivals", "rival_" + rival.kind)
	deck = SeaDeck.new(written.get("walk", {}))
	var spots: Array = written.get("spots", {}).get("crew", [])
	var helm: Array = written.get("spots", {}).get("helm", [0.0, 2.0, -4.0, 0.0])
	var least := INF
	var first := 0
	for i in spots.size():  # the one at the wheel is the captain
		var far := Vector2(spots[i][0], spots[i][2]).distance_to(Vector2(helm[0], helm[2]))
		if far < least:
			least = far
			first = i
	for i in spots.size():
		var one := _somebody("captain" if i == first else "mate", Vector2(spots[i][0], spots[i][2]))
		one.index = i
		one.hits = CAPTAIN + roundf(2.0 * level) if i == first else MATE
		one.raise = 0.0
		one.rests = random.randf_range(1.2, 3.0)
		foes.append(one)
	var land := deck.nearest(Vector2(0.9, minf(float(rival.numbers.long) * 0.22, 3.6) if rival.kind != "crab" else 0.6))
	hero = _somebody("me", land)
	hero.yaw = PI
	for i in friends:
		var one := _somebody("pal", deck.nearest(land + Vector2(-1.9 if i == 0 else -0.6, 0.9 - 1.9 * i)))
		one.rests = 1.0 + i
		one.yaw = PI
		pals.append(one)
	again = AGAIN.get(rival.kind, 0)
	coins = int(roundf(float(rival.numbers.gold) * 0.1)) * 5


func _somebody(kind: String, at: Vector2) -> Dictionary:
	return {"kind": kind, "at": deck.nearest(at), "yaw": 0.0, "down": 0.0, "rests": 0.0, "swing": 0.0, "goes": 0.0, "hits": 1.0, "out": false, "mine": kind in ["me", "pal"], "safe": 0.0, "push": Vector2.ZERO}


func captain() -> Dictionary:
	for one in foes:
		if one.kind == "captain":
			return one
	return {}


func left() -> int:
	return again + foes.filter(func(one: Dictionary) -> bool: return not one.out).size()


## The captain only looks on until hardly anybody is left or the player comes near.
func _awake() -> bool:
	return captain().has("awake")


# --- a moment ---

func step(delta: float, stick: Vector2) -> void:
	time += delta
	_wait = maxf(0.0, _wait - delta)
	for one: Dictionary in [hero] + pals + foes:
		one.down = maxf(0.0, one.down - delta)
		one.safe = maxf(0.0, one.safe - delta)
		one.swing = maxf(0.0, one.swing - delta)
		one.goes = lerpf(one.goes, 0.0, 1.0 - exp(-10.0 * delta))
		if one.push != Vector2.ZERO and not one.out:
			one.at = deck.walk(one.at, one.push * delta)
			one.push = (one.push as Vector2).move_toward(Vector2.ZERO, delta * 22.0)
	if hero.down <= 0.0 and stick.length() > 0.1:
		_walk(hero, stick.limit_length(1.0) * PACE, delta)
	for ball in _balls.duplicate():
		ball.time -= delta
		if ball.time <= 0.0:
			_balls.erase(ball)
			if not ball.to.out:
				_strike(ball.to, hero, 0.5)
	if stage == "fight":
		var chief := captain()
		if not chief.has("awake") and (left() <= 2 or (hero.at as Vector2).distance_to(chief.at) < 2.6):
			chief.awake = true
			chief.rests = 1.0
			woke.emit(chief)
		for foe in foes:
			if foe.out and foe.kind == "mate" and again > 0:
				foe.wet = foe.get("wet", SWIM) - delta
				if foe.wet <= 0.0:
					again -= 1
					foe.erase("wet")
					foe.out = false
					foe.hits = MATE
					foe.down = 0.5
					foe.rests = 1.2
					foe.at = deck.nearest((foe.at as Vector2) + Vector2(signf(foe.way.x) * 1.5, 0.0))
					climbed.emit(foe)
		var busy := 0
		for foe in foes:
			if not foe.out:
				_foe(foe, delta, busy)
				busy += 1
		for pal in pals:
			_pal(pal, delta)
	elif stage == "loot":
		for pal in pals:
			_go(pal, chest + Vector2(1.3, 0.8) if pal == pals[0] else chest + Vector2(-1.3, 0.8), 2.6, delta, 0.5)
		if (hero.at as Vector2).distance_to(chest) < 1.5 and not open:
			open = true
			_ends = 2.6
			opened.emit(coins)
		if open:
			_ends -= delta
			if _ends <= 0.0:
				stage = "done"
				done.emit()


func _walk(one: Dictionary, by: Vector2, delta: float) -> void:
	var next := deck.stroll(one.at, by * delta)
	one.walks = one.get("walks", 0.0) + (one.at as Vector2).distance_to(next)
	one.at = next
	if one.swing <= 0.0:
		one.yaw = atan2(by.x, by.y)
	one.goes = 1.0


func _go(one: Dictionary, goal: Vector2, pace: float, delta: float, near: float) -> bool:
	var to := goal - (one.at as Vector2)
	if to.length() < near:
		return true
	_walk(one, to.normalized() * minf(pace, to.length() / maxf(delta, 0.001)), delta)
	return false


func _nearest(of: Array[Dictionary], at: Vector2, awake := false) -> Dictionary:
	var best := {}
	var least := INF
	for one in of:
		if not one.out and not (awake and one.kind == "captain" and not one.has("awake")):
			var far := at.distance_to(one.at)
			if far < least:
				least = far
				best = one
	return best


func _foe(foe: Dictionary, delta: float, number: int) -> void:
	if foe.down > 0.0 or foe.kind == "captain" and not foe.has("awake"):
		foe.raise = 0.0
		return
	foe.rests -= delta
	# two come to the player, the others look for a friend of the player or wait at some distance
	var goal: Dictionary = hero
	if number % 2 == 1 and not pals.is_empty() and foe.kind != "captain":
		goal = pals[(number >> 1) % pals.size()]
	var off: Vector2 = (goal.at as Vector2) - (foe.at as Vector2)
	foe.yaw = lerp_angle(foe.yaw, atan2(off.x, off.y), 1.0 - exp(-8.0 * delta))
	if foe.raise > 0.0:
		foe.raise -= delta
		if foe.raise <= 0.0:
			foe.swing = SWING
			foe.rests = random.randf_range(1.5, 2.7) - 0.6 * level
			var hit: bool = off.length() < NEAR + 0.35 and goal.down <= 0.0 and goal.safe <= 0.0
			swung.emit(foe, goal if hit else {})
			if hit:
				goal.down = DOWN * (1.0 if goal.kind == "me" else 1.5)
				goal.safe = goal.down + MERCY
				goal.push = off.normalized() * 6.0
				if goal.kind == "me":
					row = 0
				struck.emit(goal, false)
		return
	var ring := 0.95 if foe.rests < 0.8 else 2.7
	var pace := 2.1 + 0.9 * level if foe.kind == "mate" else 1.7 + 0.5 * level
	if off.length() > ring + 0.1:
		_go(foe, goal.at, pace, delta, ring)
	elif off.length() < ring - 0.8:
		_walk(foe, -off.normalized() * pace * 0.6, delta)
		foe.yaw = atan2(off.x, off.y)
	for other in foes:  # nobody stands in another one
		if other != foe and not other.out:
			var apart: Vector2 = (foe.at as Vector2) - (other.at as Vector2)
			if apart.length() < 0.9:
				foe.at = deck.walk(foe.at, (apart.normalized() if apart != Vector2.ZERO else Vector2.RIGHT) * delta * 1.6)
	if foe.rests <= 0.0 and off.length() < NEAR and goal.safe <= 0.0:
		foe.raise = lerpf(0.75, 0.5, level)
		raised.emit(foe)


func _pal(pal: Dictionary, delta: float) -> void:
	if pal.down > 0.0:
		return
	pal.rests -= delta
	var foe := _nearest(foes, pal.at, true)
	if foe.is_empty():
		foe = captain()
	if foe.out:
		return
	if _go(pal, foe.at, 2.8, delta, 1.25):
		var off: Vector2 = (foe.at as Vector2) - (pal.at as Vector2)
		pal.yaw = atan2(off.x, off.y)
		if pal.rests <= 0.0:
			pal.rests = random.randf_range(1.6, 2.6)
			pal.swing = SWING
			swung.emit(pal, foe)
			_strike(foe, pal, 0.5)


# --- blows ---

## The player's button: the sword for somebody near, a snowball for somebody farther away.
func strike() -> bool:
	if _wait > 0.0 or hero.down > 0.0 or stage == "done":
		return false
	_wait = SWING
	hero.swing = SWING
	var foe := _nearest(foes, hero.at)
	if stage == "fight" and not foe.is_empty():
		var off: Vector2 = (foe.at as Vector2) - (hero.at as Vector2)
		if off.length() < REACH:
			hero.yaw = atan2(off.x, off.y)
			if off.length() > 1.1:  # a small jump closer
				hero.push = off.normalized() * 4.0
			swung.emit(hero, foe)
			_strike(foe, hero, 1.0)
			return true
		if off.length() < THROW:
			hero.yaw = atan2(off.x, off.y)
			_wait = SWING * 1.5
			_balls.append({"to": foe, "time": FLY})
			threw.emit(foe)
			return true
	swung.emit(hero, {})
	return true


func _strike(foe: Dictionary, by: Dictionary, much: float) -> void:
	if foe.out:
		return
	if by.kind == "pal" and foe.hits <= much:  # the last blow is the player's
		much = 0.0
	if foe.kind == "captain" and not foe.has("awake"):
		foe.awake = true
		woke.emit(foe)
	foe.hits -= much
	foe.raise = 0.0
	foe.down = maxf(foe.down, 0.45 if foe.kind == "mate" else 0.28)
	foe.rests = maxf(foe.rests, 0.7)
	var way := ((foe.at as Vector2) - (by.at as Vector2)).normalized()
	foe.push = way * (5.5 if foe.kind == "mate" else 3.5)
	if by.kind == "me":
		row += 1
	var last: bool = foe.hits <= 0.01
	if last:
		foe.out = true
		foe.way = Vector2((1.0 if way.x + random.randf_range(-0.3, 0.3) > 0.0 else -1.0), way.y * 0.5)
	struck.emit(foe, last)
	if last and foe.kind == "captain":
		stage = "loot"
		chest = deck.nearest(foe.at)
		beaten.emit()


## The computer plays (tests and pictures).
func clever(delta: float) -> Vector2:
	if stage == "loot":
		return _toward(chest)
	var foe := _nearest(foes, hero.at)
	if foe.is_empty() or hero.down > 0.0:
		return Vector2.ZERO
	if (hero.at as Vector2).distance_to(foe.at) < REACH - 0.2:
		if random.randf() < delta * 4.0:
			strike()
		return Vector2.ZERO
	return _toward(foe.at)


func _toward(goal: Vector2) -> Vector2:
	var path := deck.way(hero.at, goal)
	var to := (path[1] if path.size() > 2 else goal) - (hero.at as Vector2)
	return to.normalized()
