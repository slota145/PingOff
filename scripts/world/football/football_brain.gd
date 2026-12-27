class_name FootballBrain
extends RefCounted
## The computer plays one penguin of FootballRound: our mates, the opponents and, in tests, the player's penguin.

var game: FootballRound
var who: FootballPlayer
var _wait := 0.0
var _swing := 0.0
var _patience := 1.0
var _had := false


func _init(round_: FootballRound, player: FootballPlayer) -> void:
	game = round_
	who = player


func think(delta: float) -> void:
	_wait -= delta
	_swing += delta
	who.want = Vector2.ZERO
	if not who.able():
		return
	var good := game.level if who.team == 1 else 0.6
	if game.owner == who and not _had:
		_patience = _calm(good)
	_had = game.owner == who
	if game.owner == who:
		_attack(delta, good)
	elif game.owner and game.owner.team == who.team or game.keeper_holds == who.team:
		_go(_free_place(), 0.6)
	else:
		_defend(good)
	_gift()


func _attack(delta: float, good: float) -> void:
	var goal := game.goal_of(1 - who.team)
	var to := goal - who.at
	_patience -= delta * (1.5 if to.length() < 6.0 else 1.0)
	var way := to.normalized()
	way.y += 0.45 * sin(_swing * 1.3 + who.index)
	var crowd := 0.0
	for foe in game.foes(who):
		var off := who.at - foe.at
		if off.length() < 2.6 and off.x * who.forward() < 0.6:
			way += off.normalized() * (2.6 - off.length()) * 0.7
			crowd += 1.0
	for one: Array in FootballRound.THINGS[game.stadium].bumpers:
		var off := who.at - Vector2(one[0], one[1])
		if off.length() < 2.0:
			way += off.orthogonal().normalized() * signf(off.orthogonal().dot(way) + 0.01) * 0.9
	who.want = way.normalized()
	if _wait > 0.0:
		return
	_wait = 0.25
	if game.charge[who.team] >= 1.0 and to.length() < 13.0 and game.random.randf() < 0.25 + 0.4 * good:
		who.star = true
	elif to.length() < 7.5 + 1.5 * good and (_patience < 0.0 or to.length() < 4.2 and _patience < 1.6):
		who.kick = true
		_patience = _calm(good)
	elif crowd > 0.0 and game.random.randf() < 0.12 + 0.2 * good:
		who.give = true


## Seconds with the ball before it shoots from far away.
func _calm(good: float) -> float:
	return game.random.randf_range(0.6, 1.8) if who.team == 0 else game.random.randf_range(1.6, 4.0) - 1.2 * good


func _defend(good: float) -> void:
	var near: Array[FootballPlayer] = game.players.filter(func(one: FootballPlayer) -> bool: return one.team == who.team and one.able())
	var ball := game.ball + game.roll * 0.3
	near.sort_custom(func(a: FootballPlayer, b: FootballPlayer) -> bool: return a.at.distance_squared_to(ball) < b.at.distance_squared_to(ball))
	var number := near.find(who)
	if game.aimed == who and not game.owner:
		_go(ball, 1.0)
	elif number == 0 and not near[0].human or number == 1 and near[0].human and near[0].at.distance_to(ball) > 5.0:
		_go(ball, 1.0 if who.team == 0 else 0.85 + 0.15 * good)
		var far := who.at.distance_to(game.ball)
		if game.owner and far < 2.2 and far > 0.8 and _wait <= 0.0 and game.owner.safe <= 0.0:
			_wait = 1.6 - 0.8 * good
			if game.random.randf() < 0.25 + 0.4 * good:
				who.dive = true
	elif number == near.size() - 1 or who.role == 0:  # between the ball and our goal
		_go(game.goal_of(who.team).lerp(game.ball, 0.45), 0.5)
	else:
		_go(game.goal_of(who.team).lerp(game.ball, 0.7) + Vector2(0, 2.2 if who.role == 2 else -2.2), 0.5)


## A place in front where the ball can be passed to.
func _free_place() -> Vector2:
	var side := 1.0 if who.role == 2 else -1.0
	var other := game.owner if game.owner else who
	if other.role == who.role or (other.at.y * side > 1.5):
		side = -side
	var x := game.ball.x + who.forward() * (3.2 if who.role > 0 else -3.0)
	x = clampf(x, -7.0, 7.0)
	return Vector2(x, side * (2.6 + 0.8 * sin(_swing * 0.8 + who.index)))


func _go(to: Vector2, near: float) -> void:
	var way := to - who.at
	who.want = way.normalized() * clampf(way.length() / 1.2, 0.0, 1.0) * maxf(0.6, near)


## A gift close by is worth a few steps.
func _gift() -> void:
	if who.human or game.owner == who:
		return
	for one in game.gifts:
		if who.at.distance_to(one.at) < 2.0 and game.ball.distance_to(who.at) > 2.0:
			_go(one.at, 1.0)
