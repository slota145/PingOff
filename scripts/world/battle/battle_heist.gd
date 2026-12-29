class_name BattleHeist
extends RefCounted
## Smash the safe (rules without any picture; battle_round.gd owns one when its goal is SAFES): each team has a safe full of coins at home. Who breaks the
## other one first wins; when the time is up, the safe that is less broken. What one sees of it: battle_heist_view.gd.

signal safe_hit(safe: Safe, by: BattleFighter)
signal safe_broken(safe: Safe, by: BattleFighter)

const SAFES := -1
const TIME := 100.0
## What a safe can take: a throw takes about one, a star show more.
const STRONG := 24.0
const STAR := 4.0
const WIDE := 0.92
## Below this part a safe is in danger.
const DANGER := 0.34

class Safe:
	var team: int
	var at: Vector2
	var health := STRONG
	var shaken := 9.0
	var wall: BattleArena.Wall

	func part() -> float:
		return clampf(health / STRONG, 0.0, 1.0)

	func in_danger() -> bool:
		return part() < DANGER and health > 0.0

var battle: BattleRound
var safes: Array[Safe] = []
## The player's safe takes less on easy levels; one does not notice it.
var kind := 1.0
## Hits on their way: [seconds, safe, how much, by].
var _coming: Array[Array] = []


func _init(battle_: BattleRound) -> void:
	battle = battle_
	var place := _place()
	for team in 2:
		var safe := Safe.new()
		safe.team = team
		safe.at = place if team == 0 else Vector2(-place.x, place.y)
		safe.wall = BattleArena.Wall.new()
		safe.wall.at = safe.at
		safe.wall.radius = WIDE
		safe.wall.high = 1.7
		battle.arena.walls.append(safe.wall)
		battle.arena.stand(safe.at, WIDE)
		safes.append(safe)


func close() -> void:
	battle = null
	_coming.clear()


## Free ground in front of the base, the same on both sides (the arenas are mirrored).
func _place() -> Vector2:
	var arena := battle.arena
	var best := Vector2(-8.5, 1.8)
	var most := -INF
	for x in range(-22, -13):
		for y in range(-2, 9):
			var at := Vector2(x, y) * 0.5
			var other := Vector2(-at.x, at.y)
			if not arena.roomy(at, 1.7) or not arena.roomy(other, 1.7) or arena.slippery(at) or arena.bush_at(at) >= 0:
				continue
			var good := -at.distance_to(Vector2(-8.8, 1.6))
			if good > most:
				most = good
				best = at
	return best


func other(team: int) -> Safe:
	return safes[1 - team]


func step(delta: float) -> void:
	for safe in safes:
		safe.shaken += delta
	for i in range(_coming.size() - 1, -1, -1):
		_coming[i][0] -= delta
		if _coming[i][0] <= 0.0:
			var one := _coming[i]
			_coming.remove_at(i)
			_hurt(one[1], one[2], one[3])
			if battle.over:
				return
	_judge()


## Somebody throws (or shows the star) that way.
func thrown(who: BattleFighter, way: Vector2, far: float, star: bool) -> void:
	var safe := other(who.team)
	var wait := BattleRoyal.meets(battle, who, way, far, star, safe.at, WIDE)
	if wait < 0.0:
		return
	var much := clampf(float(who.numbers.load) / 1.5, 0.75, 1.5)  # slow throwers hit harder: everybody is as useful
	if star:
		much = STAR * who.star_more
	_coming.append([wait, safe, much, who])


func _hurt(safe: Safe, much: float, by: BattleFighter) -> void:
	if safe.health <= 0.0:
		return
	if safe.team == 0 and battle.fighters[0].human:
		much *= kind
	safe.health = maxf(0.0, safe.health - much)
	safe.shaken = 0.0
	by.cracks += 1
	safe_hit.emit(safe, by)
	if safe.health <= 0.0:
		safe_broken.emit(safe, by)
		_end(by.team)


func _end(winner: int) -> void:
	battle.over = true
	battle.winner = winner
	battle.finished.emit(winner)


func _judge() -> void:
	if battle.time < TIME:
		return
	if not is_equal_approx(safes[0].part(), safes[1].part()):
		_end(0 if safes[0].part() > safes[1].part() else 1)
	elif not battle.overtime:
		battle.overtime = true
		battle.overtime_began.emit()
