class_name FloeBot
extends RefCounted
## Thinks for one penguin: where to land, what to look for, whom to throw at, when to run from the breaking ice and when to help the friend.

var round_: WeakRef
var who: FloeFighter
var _next := 0.0
var _way := PackedVector2Array()
var _goal := Vector2.INF
var _enemy: FloeFighter
var _seen := 0.0
var _side := 1.0
var _angry: FloeFighter
var _wish := Vector2.INF
var _out_at := 0.0
var _stuck := 0.0
var _was := Vector2.ZERO
var _error := Vector3.ZERO
var _burst := 0.0
## Things given up, and since when it goes to the present goal.
var _bored: Array[Vector2] = []
var _since := 0.0
## Until then it hides behind something and does not come out to throw.
var _hides := 0.0


func _init(of: FloeRound, whom: FloeFighter) -> void:
	round_ = weakref(of)
	who = whom


func notice(by: FloeFighter) -> void:
	_angry = by


func think(delta: float) -> void:
	var game: FloeRound = round_.get_ref()
	match who.state:
		"fly":
			_fly(game)
		"fall":
			_fall(game)
		"play":
			_next -= delta
			_burst -= delta
			if _next <= 0.0:
				_next = game.random.randf_range(0.22, 0.38)
				_decide(game)
			_act(game, delta)


## Pairs land together; the friend of the player jumps right after the player.
func _fly(game: FloeRound) -> void:
	var friend := game.friend(who)
	if friend.human or who.index % game.pals > 0:
		if friend.state != "fly":
			who.jump = true
			_wish = Vector2.INF
		return
	if _wish == Vector2.INF:
		_wish = FloeLayout.CHESTS[game.random.randi() % FloeLayout.CHESTS.size()]
		_out_at = clampf((_wish - game.whale_from).dot(game.whale_way) - game.random.randf_range(8, 22), 20.0, game.whale_long - 8.0)
	if game.whale > _out_at:
		who.jump = true


func _fall(game: FloeRound) -> void:
	var friend := game.friend(who)
	var to := _wish if _wish != Vector2.INF else game.heart
	var side := 1.0 if who.index % game.pals < 2 else -1.0  # a third one on the other side
	if friend.human or who.index % game.pals > 0:
		to = friend.ground_at() + Vector2(2.5, 1.5) * side if friend.state != "fly" else game.heart
		if friend.human and friend.state == "play":  # a chest next to the player
			to = _near_chest(game, friend.ground_at(), 14.0)
			to = to if to != Vector2.INF else friend.ground_at() + Vector2(2.4, 1.2) * side
		if to.distance_to(friend.ground_at()) < 2.0:
			to = friend.ground_at() + (who.ground_at() - friend.ground_at()).normalized() * 2.4
	who.want = ((to - who.ground_at()) / 4.0).limit_length()


func _near_chest(game: FloeRound, at: Vector2, reach: float) -> Vector2:
	var best := Vector2.INF
	for chest in game.chests:
		var p := Vector2(chest.at.x, chest.at.z)
		if not chest.open and chest.easy and not _tired(p) and p.distance_to(at) < reach and game.safe(p):
			reach = p.distance_to(at)
			best = p
	return best


func _near_loot(game: FloeRound, at: Vector2, reach: float) -> Vector2:
	var best := Vector2.INF
	for one: Dictionary in game.loot.values():
		var p := Vector2(one.at.x, one.at.z)
		if p.distance_to(at) < reach and not _tired(p) and game.useful(who, one) and game.safe(p):
			reach = p.distance_to(at)
			best = p
	return best


## Tried long enough to get there without success.
func _tired(to: Vector2) -> bool:
	return _bored.any(func(old: Vector2) -> bool: return old.distance_to(to) < 0.6)


func _go(game: FloeRound, to: Vector2) -> void:
	if to.distance_to(_goal) > 0.3:
		_since = game.time
	elif who.sledge < 0 and game.time - _since > 9.0 and to.distance_to(who.ground_at()) < 12.0:
		_bored.append(to)
		_since = game.time
	if to.distance_to(_goal) < 1.5 and not _way.is_empty():
		return
	_goal = to
	_way = game.path(who.ground_at(), to)
	if to.distance_to(who.ground_at()) < 40.0:
		_way.append(to)


func _decide(game: FloeRound) -> void:
	var here := who.ground_at()
	var friend := game.friend(who)
	var fallen := game.fallen(who)
	_look_for(game)
	if who.sledge >= 0 and who.seat > 0:
		return  # somebody else drives; it only throws
	if _drive(game, here):
		return
	if here.distance_to(_was) < 0.35 and who.want.length() > 0.5:
		_stuck += 1.0
		if _stuck > 3.0:
			who.jump = true
			_side = -_side
			_way.clear()
			_goal = Vector2.INF
			_stuck = 0.0
	else:
		_stuck = 0.0
	_was = here
	if not game.safe(here):
		_go(game, _firm(game))
		return
	if fallen and fallen.ground_at().distance_to(here) < (60.0 if fallen.human else 30.0) and (_enemy == null or fallen.human or _enemy.at.distance_to(who.at) > 9.0):
		_go(game, fallen.ground_at())
		return
	if _hides > game.time:
		return
	if _enemy and game.level > 0.4 and who.life < 45.0 and who.since_hit < 2.0 and not friend.human:
		var cover := _cover(game)
		if cover != Vector2.INF:
			_hides = game.time + lerpf(2.5, 5.0, game.level)
			_go(game, cover)
			return
	if who.bag.is_empty():
		var to := _near_loot(game, here, 22.0)
		if to == Vector2.INF:
			to = _near_chest(game, here, 45.0)
		if to != Vector2.INF:
			_go(game, to)
			return
	if friend.human and friend.active() and friend.ground_at().distance_to(here) > 9.0:
		_go(game, friend.ground_at())
		return
	if _enemy:
		return
	var find := _near_loot(game, here, 13.0)
	if find == Vector2.INF and who.landed < 60.0:
		find = _near_chest(game, here, 20.0)
	if find != Vector2.INF and (not friend.human or find.distance_to(friend.ground_at()) < 14.0):
		_go(game, find)
	elif who.index % game.pals > 0 and friend.active() and friend.ground_at().distance_to(here) > 6.0:
		_go(game, friend.ground_at())
	elif _way.is_empty() and not friend.human:
		_go(game, _firm(game))
	elif friend.human and _way.is_empty() and friend.want.length() < 0.1 and game.random.randf() < 0.08:
		_go(game, friend.ground_at() + Vector2.from_angle(game.random.randf() * TAU) * 3.5)


## Long ways on a sledge that stands near; off again when it is there or somebody throws. true = nothing else to think about.
func _drive(game: FloeRound, here: Vector2) -> bool:
	if who.sledge >= 0:
		if _goal == Vector2.INF or _way.is_empty() or _goal.distance_to(here) < 6.0 or _enemy or game.fallen(who):
			game.leave_sledge(who)
			return false
		return game.safe(_goal)
	if _enemy or game.sledges.is_empty() or _goal == Vector2.INF or _way.is_empty() or _goal.distance_to(here) < 32.0 or game.friend(who).human:
		return false
	return game.ride(who, game.near_sledge(who))


func _firm(game: FloeRound) -> Vector2:
	for i in 24:
		var at := game.heart + Vector2.from_angle(game.random.randf() * TAU) * maxf(game.ring - 5.0, 2.0) * sqrt(game.random.randf())
		if game.walkable(at) and game.safe(at):
			return at
	return game.heart


## A place near by where the one who throws does not see it.
func _cover(game: FloeRound) -> Vector2:
	var best := Vector2.INF
	var near := 16.0
	for i in 14:
		var at := who.ground_at() + Vector2.from_angle(game.random.randf() * TAU) * game.random.randf_range(3.0, 13.0)
		var far := at.distance_to(who.ground_at())
		if far > near or not game.walkable(at) or not game.safe(at):
			continue
		if not game.land.sees(Vector3(at.x, game.land.snow(at) + 0.9, at.y), _enemy.middle() + Vector3(0, 0.3, 0)):
			best = at
			near = far
	return best


func _look_for(game: FloeRound) -> void:
	var gun: Dictionary = FloeGuns.KINDS[who.launcher()]
	var reach := 27.0 if float(gun.range) > 30.0 else 20.0
	var best: FloeFighter = null
	var score := reach
	for other in game.fighters:
		if other.state != "play" or other.team == who.team:
			continue
		var far := other.at.distance_to(who.at)
		if other.human or other in game.mates(game.me):
			# nobody hunts the player right after the landing, and never three at once
			if other.human and (other.landed < game.grace() or _hunters(game, other) >= (1 if game.level < 0.35 else 2 if game.level < 0.8 else 3)) and _angry != other:
				continue
			far += 3.0 * (1.0 - game.level)
		if other == _enemy:
			far -= 4.0
		if game.friend(who).brain._enemy == other:  # both at the same one
			far -= 7.0 * game.level
		if far < score and game.land.sees(who.middle() + Vector3(0, 0.3, 0), other.middle() + Vector3(0, 0.2, 0)):
			score = far
			best = other
	if best != _enemy:
		_enemy = best
		_seen = 0.0
	_angry = null
	var bad := lerpf(0.17, 0.03, game.level) if who.team != game.me.team else clampf(lerpf(0.17, 0.03, game.level) + 0.025, 0.05, 0.08)
	_error = Vector3(game.random.randf_range(-1, 1), game.random.randf_range(-0.4, 0.6), game.random.randf_range(-1, 1)) * bad


func _hunters(game: FloeRound, whom: FloeFighter) -> int:
	var count := 0
	for other in game.fighters:
		if other != who and other.state == "play" and other.brain._enemy == whom:
			count += 1
	return count


## How far away it likes to be.
func _keeps(gun: Dictionary) -> float:
	return gun.near


func _act(game: FloeRound, delta: float) -> void:
	var here := who.ground_at()
	var want := Vector2.ZERO
	while not _way.is_empty() and here.distance_to(_way[0]) < (1.1 if who.sledge < 0 else 2.6):
		_way.remove_at(0)
	if not _way.is_empty():
		want = (_way[0] - here).normalized()
	elif who.swims and game.land.map:  # thrown far out: back to the shore
		want = (Vector2(here.x * 0.3, 0.0) - here).normalized()
	who.fire = false
	if _enemy and _enemy.state != "play":
		_enemy = null
	if _enemy:
		_seen += delta
		var gun: Dictionary = FloeGuns.KINDS[who.launcher()]
		var to := _enemy.ground_at() - here
		var far := to.length()
		if _hides < game.time and (_way.is_empty() or game.safe(here) and not who.bag.is_empty() and game.fallen(who) == null):
			var near := _keeps(gun)
			var way := to.normalized()
			want = way.orthogonal() * _side * 0.75 + way * clampf((far - near) * 0.35, -0.8, 1.0)
			if fmod(game.time + who.index * 1.7, 3.1) < delta:
				_side = -_side
			if not game.walkable(here + want.normalized() * 2.2):
				_side = -_side
				want = way * (0.6 if game.walkable(here + way * 2.0) else -0.6)
			_way.clear()
			_goal = Vector2.INF
		who.aim = (game.lead(who, _enemy) + _error).normalized()
		who.target = _enemy
		var slow := lerpf(1.1, 0.22, game.level)
		if _seen > slow and far < float(gun.range):
			# bursts with a rest between them, longer for beginners
			if _burst < -lerpf(1.5, 2.6, game.level):
				_burst = lerpf(1.3, 0.25, game.level) if who.team != game.me.team else 0.6
			who.fire = _burst <= 0.0
	if who.floor and who.since_hit < 0.4 and game.level > 0.4 and game.random.randf() < delta * 3.0 * game.level:
		if who.index % 2 == 0 and want.length() > 0.3 and game.slides_well(who, want.normalized()):
			who.slip = 0.1  # slides out of the way of the next one
		else:
			who.jump = true  # hops
	elif not who.fire and want.length() > 0.8 and _way.size() > 0 and here.distance_to(_goal) > 11.0 and game.random.randf() < delta * 0.7 and game.slides_well(who, want.normalized()):
		who.slip = 0.1  # for the fun of it
	who.want = want.limit_length()
	# hop over fences and small steps
	if who.floor and want.length() > 0.4 and game.random.randf() < delta * 6.0:
		var ahead := here + want.normalized() * 1.0
		for i in game.land.near(ahead):
			var solid := game.land.solids[i]
			if float(solid.top) - who.at.y < 1.45 and float(solid.top) - who.at.y > 0.5 and FloeLand._within(solid, ahead, 0.1):
				who.jump = true
