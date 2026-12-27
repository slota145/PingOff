class_name FloeMatchBot
extends FloeBot
## Thinks for one penguin in a short match: fetch something good, look for an opponent, throw, hide when it gets hot.

var _prey: FloeFighter
var _prey_until := 0.0


## Ways lead over several floors here.
func _go_to(game: FloeMatch, to: Vector3) -> void:
	var flat := Vector2(to.x, to.z)
	if flat.distance_to(_goal) > 0.3:
		_since = game.time
	elif game.time - _since > 9.0:
		_bored.append(flat)
		_since = game.time
	if flat.distance_to(_goal) < 1.5 and not _way.is_empty():
		return
	_goal = flat
	_way = game.nav.path(who.at, to)
	if flat.distance_to(_way[-1] if not _way.is_empty() else who.ground_at()) < 2.0:
		_way.append(flat)


func _go(game: FloeRound, to: Vector2) -> void:
	_go_to(game as FloeMatch, Vector3(to.x, game.land.snow(to), to.y))


## Straight down to where one belongs.
func _fall(_game: FloeRound) -> void:
	who.want = Vector2.ZERO


func _find(game: FloeRound, reach: float) -> Dictionary:
	var best := {}
	for one: Dictionary in game.loot.values():
		var far: float = (one.at as Vector3).distance_to(who.at) + absf((one.at as Vector3).y - who.at.y) * 2.0
		if far < reach and game.useful(who, one) and not _tired(Vector2(one.at.x, one.at.z)):
			reach = far
			best = one
	return best


func _decide(game: FloeRound) -> void:
	var here := who.ground_at()
	_look_for(game)
	if here.distance_to(_was) < 0.35 and who.want.length() > 0.5:
		_stuck += 1.0
		if _stuck > 2.0:
			who.jump = true
			_side = -_side
			_way.clear()
			_goal = Vector2.INF
			_stuck = 0.0
	else:
		_stuck = 0.0
	_was = here
	if _hides > game.time:
		return
	if _enemy and game.level > 0.4 and who.life < 40.0 and who.since_hit < 2.0:
		var cover := _cover(game)
		if cover != Vector2.INF:
			_hides = game.time + lerpf(1.5, 3.0, game.level)
			_go(game, cover)
			return
	var close := _find(game, 5.0 if _enemy else 13.0)
	if not close.is_empty() and (not _enemy or who.life < 60.0):
		_go_to(game as FloeMatch, close.at)
		return
	if _enemy:
		return
	if not _prey or _prey.state != "play" or game.time > _prey_until:
		_prey = _choose(game)
		_prey_until = game.time + game.random.randf_range(4.0, 8.0)
	if _prey:
		_go_to(game as FloeMatch, _prey.at)


## Whom to look for: near ones rather; beginners leave the player alone more often.
func _choose(game: FloeRound) -> FloeFighter:
	var best: FloeFighter = null
	var score := INF
	for other in game.fighters:
		if other.state != "play" or not game.enemies(who, other):
			continue
		var value := other.at.distance_to(who.at) * game.random.randf_range(0.6, 1.4) + (14.0 * (1.0 - game.level) if other.human else 0.0)
		if value < score:
			score = value
			best = other
	return best
