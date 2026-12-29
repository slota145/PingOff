class_name BattleBot
extends RefCounted
## The computer's thoughts for one penguin: runs for fish, throws at whoever is near, hides when it is weak. skill 0..1: a beginner thinks
## slowly, misses and stands still for a while; a good one leads the target and jumps aside.

var round_: BattleRound
var who: BattleFighter
var skill: float
## Everybody is a little different.
var brave: float
var _think := 0.0
var _goal: Vector2
var _way := PackedVector2Array()
var _step := 0
var _throw_in := 1.0
var _star_in := 1.0
var _gadget_in := 1.0
var _aside := 0.0
var _aside_way := Vector2.ZERO
var _idle := 0.0
var _stuck := 0.0
var _last := Vector2.ZERO
## Runs away from a red place on the snow (1), or has not seen it (-1).
var _fright := 0.0
var _refuge := Vector2.ZERO


func _init(battle: BattleRound, fighter: BattleFighter, skill_: float) -> void:
	round_ = battle
	who = fighter
	skill = clampf(skill_, 0.0, 1.0)
	brave = battle.random.randf_range(0.3, 1.0)
	_goal = who.at
	_think = battle.random.randf() * 0.4
	_throw_in = battle.random.randf_range(0.6, 1.6)


func step(delta: float) -> void:
	if not who.playing():
		who.want = Vector2.ZERO
		_way.clear()
		return
	if round_.boss and _flee(delta):
		return
	_think -= delta
	if _think <= 0.0:
		_think = lerpf(0.55, 0.25, skill) * round_.random.randf_range(0.8, 1.2)
		_decide()
	_idle -= delta
	_aside -= delta
	if _aside > 0.0:
		who.want = _aside_way
	elif _idle > 0.0:
		who.want = Vector2.ZERO
	else:
		_walk(delta)
	_throw_in -= delta
	if _throw_in <= 0.0:
		_attack()
	if who.star >= 1.0:
		_star_in -= delta
		if _star_in <= 0.0:
			_star()
	_gadget_in -= delta
	if _gadget_in <= 0.0 and who.gadget.charge >= 1.0:
		_gadget()


## Off the red places on the snow, though not always in time.
func _flee(delta: float) -> bool:
	if not round_.boss.risky(who.at, lerpf(0.75, 1.3, brave)):
		_fright = 0.0
		return false
	if _fright == 0.0:  # a new one: sees it, or dreams
		_fright = 1.0 if round_.random.randf() < 0.75 else -1.0
		_refuge = round_.boss.refuge(who.at)
	if _fright < 0.0:
		return false
	if who.at.distance_squared_to(_refuge) < 0.2:
		_refuge = round_.boss.refuge(who.at)
	who.want = who.at.direction_to(_refuge)
	_think = minf(_think, 0.1)
	_throw_in -= delta
	return true


## Together against the big yeti: near enough to throw, nearer when he is dizzy; a snowman of the team needs nobody, it comes back by itself.
func _tease() -> void:
	var boss := round_.boss
	if boss.cup.alive and who.health < who.most * 0.5 and boss.cup.at.distance_to(who.at) < 9.0:
		_go(boss.cup.at)
		return
	var fish := _best_fish()
	if fish and fish.at.distance_to(who.at) < (7.0 if who.health < who.most * 0.7 else 2.0):
		_go(fish.at)
		return
	var far := clampf(who.reach * 0.75 + BattleBoss.WIDE * 0.6, 2.0, 5.5)
	var out := (who.at - boss.at).normalized().rotated(round_.random.randf_range(-0.6, 0.6))
	for i in 5:
		var spot := round_.arena.keep(boss.at + out * far, 0.5)
		if not boss.risky(spot, 9.0) and round_.arena.clear(spot, boss.at + out * BattleBoss.WIDE):
			_go(spot)
			return
		out = out.rotated(1.1)


## The green button, when it is good for something.
func _gadget() -> void:
	_gadget_in = 0.35
	if round_.boss:
		var far := round_.boss.at.distance_to(who.at)
		if (far < 6.0 and round_.boss.open() or who.health < who.most * 0.6) and round_.use_gadget(who):
			_gadget_in = 6.0
		return
	var enemy := nearest(9.0)
	if not who.gadget.good(enemy):
		return
	var to := Vector2.ZERO
	if enemy and who.gadget.own("AIM", "run") == "enemy":
		to = (round_.lead(who, enemy, skill) - who.at).rotated(round_.random.randfn(0.0, lerpf(0.25, 0.05, skill)))
	elif enemy and who.gadget.own("WHEN", "fight") == "chase":
		to = enemy.at - who.at
	if round_.use_gadget(who, to):
		_gadget_in = lerpf(9.0, 1.0, skill) * round_.random.randf_range(0.6, 1.4)


func _decide() -> void:
	if round_.boss:
		_tease()
		return
	var enemy := nearest(12.0)
	if round_.royal and not round_.royal.inside(who.at, lerpf(0.3, 1.6, skill)):  # out of the storm, quickly
		_idle = 0.0
		_go(round_.royal.calm(who.at, 3.0))
		return
	var scared := who.health < who.most * 0.4 and brave < 0.85
	if scared and enemy and enemy.at.distance_to(who.at) < 7.0:
		_go(_hiding(enemy))
		return
	if round_.together > 0:
		_hunt(enemy)
		return
	if round_.heist:
		_smash(enemy)
		return
	var fish := _best_fish()
	if fish:
		_go(fish.at)
		return
	if skill < 0.6 and round_.random.randf() < 0.10 * (1.0 - skill):  # looks around, flaps, forgets the world
		_idle = round_.random.randf_range(0.4, 1.1)
		return
	if who.fish >= 4 and round_.team_fish(who.team) >= 7:  # the treasure stays at home
		_go(round_.arena.spawns[who.team][who.index % 3] + Vector2(round_.random.randf_range(-0.8, 0.8), round_.random.randf_range(-1, 1)))
		return
	if enemy:
		_near(enemy)
	else:  # somebody will come to the ice hole
		_go(round_.arena.keep(round_.arena.hole + Vector2.from_angle(round_.random.randf() * TAU) * 3.4, 0.5))


## One stays near the own safe, the others go for the other one; when the own is in danger, two come home.
func _smash(enemy: BattleFighter) -> void:
	var mine := round_.heist.safes[who.team]
	var theirs := round_.heist.other(who.team)
	var place := who.index % 3
	var home := place == 2 or place == 1 and mine.in_danger() and mine.part() < theirs.part()
	var fish := _best_fish()
	if fish and fish.at.distance_to(who.at) < (7.0 if who.health < who.most * 0.7 else 2.5):
		_go(fish.at)
		return
	if skill < 0.6 and round_.random.randf() < 0.12 * (1.0 - skill):
		_idle = round_.random.randf_range(0.4, 1.2)
		return
	if home:
		for other in round_.fighters:  # whoever comes near the safe is chased away
			if other.team != who.team and other.playing() and other.visible and other.at.distance_to(mine.at) < 7.5:
				_near(other)
				return
		_go(round_.arena.keep(mine.at + Vector2(signf(-mine.at.x) * 2.6, round_.random.randf_range(-1.8, 1.8)), 0.5))
		return
	if enemy and enemy.at.distance_to(who.at) < 4.5 and brave * 0.8 > round_.random.randf():
		_near(enemy)
		return
	var side := signf(-theirs.at.x)
	_go(round_.arena.keep(theirs.at + Vector2(side, round_.random.randf_range(-0.7, 0.7)).normalized() * clampf(who.reach * 0.6, 1.7, 5.0), 0.5))


## On a big map: to a fish when it needs one, otherwise to where the others are.
func _hunt(enemy: BattleFighter) -> void:
	if round_.royal and _treasure(enemy):
		return
	var fish := _best_fish()
	if fish and fish.at.distance_to(who.at) < (9.0 if who.health < who.most * 0.7 else 3.5):
		_go(fish.at)
		return
	if skill < 0.6 and round_.random.randf() < 0.12 * (1.0 - skill):
		_idle = round_.random.randf_range(0.4, 1.2)
		return
	if enemy:
		_near(enemy)
		return
	var least := INF
	var to := round_.arena._middle
	for other in round_.fighters:
		if other.team == who.team or not other.playing():
			continue
		var far := other.at.distance_to(who.at) * _taste(other)
		if far < least:
			least = far
			to = other.at
	_go(round_.arena.keep(to + Vector2.from_angle(round_.random.randf() * TAU) * 2.0, 0.5))


## Stars first, then crates, unless somebody is too near.
func _treasure(enemy: BattleFighter) -> bool:
	var far := enemy.at.distance_to(who.at) if enemy else 99.0
	for friend in round_.fighters:  # dig it out
		if friend != who and friend.team == who.team and friend.snowman > 1.0 and not friend.out and far > 3.0:
			_go(friend.at)
			return true
	var star := round_.royal.star_near(who.at, minf(8.0, far + 1.5))
	if star:
		_go(star.at)
		return true
	var crate := round_.royal.crate_near(who.at, 11.0) if far > 6.0 and round_.random.randf() < lerpf(0.55, 0.95, skill) else null
	if crate and round_.royal.inside(crate.at, 1.5):
		var away := (who.at - crate.at).normalized()
		_go(round_.arena.keep(crate.at + away * maxf(1.1, who.reach * 0.55), 0.5))
		return true
	return false


## Not all run after the same one: everybody likes some better.
func _taste(other: BattleFighter) -> float:
	return 1.0 + 0.6 * fmod(who.index * 0.37 + other.index * 0.61, 1.0) + (1.2 * (1.0 - skill) if other.human else 0.0)


func _near(enemy: BattleFighter) -> void:
	var reach := who.reach
	var keep := reach * (0.62 if reach > 5.0 else 0.45)
	var away := (who.at - enemy.at).normalized().rotated(round_.random.randf_range(-0.7, 0.7))
	_go(round_.arena.keep(enemy.at + away * keep, 0.5))


## The nearest fish that no friend is much closer to.
func _best_fish() -> BattleRound.Fish:
	var best: BattleRound.Fish = null
	var least := 13.0 if skill > 0.3 else 9.0
	for one in round_.fishes:
		if not one.alive or one.age < one.fly * lerpf(1.6, 0.4, skill):
			continue
		var far := one.at.distance_to(who.at)
		for friend in round_.fighters:
			if friend != who and friend.team == who.team and friend.playing() and friend.at.distance_to(one.at) < far:
				far += 5.0
		if far < least:
			least = far
			best = one
	return best


func _hiding(enemy: BattleFighter) -> Vector2:
	var home := round_.arena.spawns[who.team][who.index % 3] if round_.together == 0 else round_._home(who)
	var best := home
	var most := -INF
	for bush in round_.arena.bushes:
		var at := Vector2(bush.x, bush.y)
		var good := at.distance_to(enemy.at) - at.distance_to(who.at) * 1.2
		if good > most:
			most = good
			best = at
	return best if most > 0.0 else home


func _go(to: Vector2) -> void:
	if round_.royal:
		to = round_.royal.calm(to)
	if to.distance_squared_to(_goal) < 0.2 and _step < _way.size():
		return
	_goal = to
	_way = round_.arena.way(who.at, to)
	_step = 1 if _way.size() > 1 else 0


func _walk(delta: float) -> void:
	while _step < _way.size() and who.at.distance_squared_to(_way[_step]) < 0.16:
		_step += 1
	var to := _goal if _step >= _way.size() else _way[_step]
	var way := to - who.at
	who.want = way.normalized() if way.length_squared() > 0.06 else Vector2.ZERO
	_stuck = _stuck + delta if who.want != Vector2.ZERO and who.at.distance_squared_to(_last) < 0.0004 else 0.0
	_last = who.at
	if _stuck > 0.5:
		_stuck = 0.0
		_way.clear()
		_aside = 0.35
		_aside_way = Vector2.from_angle(round_.random.randf() * TAU)


## The nearest enemy that can be seen.
func nearest(reach: float) -> BattleFighter:
	return round_.target(who, reach)


func _attack() -> void:
	var reach := who.reach
	if who.numbers.has("draw"):
		reach *= 1.3
	var bait := round_.bait(who, reach)
	if bait != Vector2.INF and who.can_throw():  # that must be somebody!
		round_.throw(who, bait - who.at, who.at.distance_to(bait))
		_throw_in = lerpf(2.6, 0.75, skill)
		return
	if round_.boss:
		_pelt()
		return
	var enemy := nearest(reach * lerpf(1.1, 0.95, skill))
	if round_.heist and who.can_throw() and (enemy == null or enemy.at.distance_to(who.at) > 2.5 and round_.random.randf() < 0.6):
		var safe := round_.heist.other(who.team)
		var long := safe.at.distance_to(who.at)
		if long - BattleHeist.WIDE < who.reach and (who.numbers.aim == "spot" or round_.arena.clear(who.at, safe.at)):
			round_.throw(who, safe.at - who.at, long)
			_throw_in = lerpf(2.6, 0.75, skill) * round_.random.randf_range(0.7, 1.35)
			return
	if enemy == null and round_.royal and who.can_throw():
		var crate := round_.royal.crate_near(who.at, reach * 0.95)
		if crate and round_.arena.clear(who.at, crate.at):
			round_.throw(who, crate.at - who.at, crate.at.distance_to(who.at))
			_throw_in = lerpf(1.8, 0.75, skill)
			return
	if enemy == null or not who.can_throw():
		who.drawing = false
		_throw_in = 0.15
		return
	if not who.numbers.aim == "spot" and skill > 0.35 and not round_.arena.clear(who.at, enemy.at):
		_throw_in = 0.25
		who.drawing = false
		return
	if who.numbers.has("draw") and not who.drawing:  # takes aim for a moment
		who.drawing = true
		_throw_in = maxf(0.15, round_.random.randf_range(0.25, 0.85) * (who.at.distance_to(enemy.at) / reach + 0.25) * float(who.numbers.draw.seconds))
		return
	var aim := round_.lead(who, enemy, skill)
	var way := (aim - who.at).rotated(round_.random.randfn(0.0, lerpf(0.30, 0.05, skill)))
	round_.throw(who, way, who.at.distance_to(aim))
	_throw_in = lerpf(2.6, 0.75, skill) * round_.random.randf_range(0.7, 1.35)


func _pelt() -> void:
	_throw_in = 0.2
	var to := round_.easy_aim(who)
	if not who.can_throw() or not round_.boss.open() or to.length() - BattleBoss.WIDE > who.reach or who.numbers.aim != "spot" and not round_.arena.clear(who.at, who.at + to):
		who.drawing = false
		return
	if who.numbers.has("draw") and not who.drawing:
		who.drawing = true
		_throw_in = 0.6 * float(who.numbers.draw.seconds)
		return
	round_.throw(who, to.rotated(round_.random.randfn(0.0, 0.08)), to.length())
	_throw_in = lerpf(2.4, 0.75, skill) * round_.random.randf_range(0.7, 1.35)


func _star() -> void:
	if round_.boss:
		_star_in = 0.4
		var to := round_.boss.at - who.at
		if round_.boss.open() and to.length() - BattleBoss.WIDE < who.star_reach:
			round_.use_star(who, to, to.length())
		return
	var enemy := nearest(who.star_reach)
	if enemy == null and round_.heist and round_.heist.other(who.team).at.distance_to(who.at) < who.star_reach:
		var safe := round_.heist.other(who.team)
		if round_.use_star(who, safe.at - who.at, safe.at.distance_to(who.at)):
			_star_in = lerpf(3.0, 0.5, skill)
		return
	if enemy == null:
		_star_in = 0.3
		return
	var aim := round_.lead(who, enemy, skill)
	if round_.use_star(who, aim - who.at, who.at.distance_to(aim)):
		_star_in = lerpf(3.0, 0.5, skill)


## Something flies at it: a good one steps aside (called by the round when something is thrown).
func warn(from: BattleFighter) -> void:
	if _aside > 0.0 or round_.random.randf() > skill * 0.55 or from.at.distance_to(who.at) > 9.0:
		return
	var way := who.at - from.at
	if absf(from.facing.angle_to(way)) > 0.3:
		return
	_aside = 0.32
	_aside_way = way.normalized().orthogonal() * (1.0 if round_.random.randf() < 0.5 else -1.0)
