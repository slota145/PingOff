class_name FloeBossBot
extends FloeMatchBot
## Thinks for one of the helpers of the player against the snowman king: throws at him and at his small snowmen, runs out of the rings on the snow, jumps
## over the wave, fetches things and comes to help at a cannon.

var _saw: Dictionary[int, bool] = {}
var _load_at := -1


## Not everything is noticed.
func _sees(id: int) -> bool:
	if not _saw.has(id):
		_saw[id] = (round_.get_ref() as FloeRound).random.randf() < 0.84
	return _saw[id]


func _decide(game: FloeRound) -> void:
	var boss := game as FloeBoss
	var here := who.ground_at()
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
	_enemy = null
	if boss.phase == 2:  # round the small king
		if boss.king.ground_at().distance_to(here) > 3.4:
			_go_to(boss, boss.king.at)
		else:
			_way.clear()
		return
	_choose_cannon(boss)
	if _load_at >= 0:
		var at: Vector3 = boss.cannons[_load_at].at
		if at.distance_to(who.at) > 1.9:
			_go_to(boss, at + Vector3(0, 0, 1.3 if who.index % 2 else -1.3))
			return
		_way.clear()
	else:
		var close := _find(game, 7.0 if who.life > 55.0 else 18.0)
		if not close.is_empty() and (who.life < 60.0 or who.bag.size() < 2 or close.what == "gun"):
			_go_to(boss, close.at)
			return
	_look(boss)
	if not _enemy:
		_go_to(boss, Vector3(boss.king.at.x, FloeArena.COURT, boss.king.at.z))


## A cannon with somebody at it who waits for a second one; the player first. Now and then two of them begin by themselves.
func _choose_cannon(boss: FloeBoss) -> void:
	_load_at = -1
	for i in boss.cannons.size():
		var cannon := boss.cannons[i]
		if cannon.wait > 0.0:
			continue
		var at: Vector3 = cannon.at
		var player := boss.me.state == "play" and boss.me.at.distance_to(at) < 5.0
		var near := boss.fighters.filter(func(one: FloeFighter) -> bool: return one != who and not one.human and one.state == "play" and one.at.distance_to(at) < who.at.distance_to(at)).size()
		if player and near == 0 or not player and near < 2 and who.index in [2 + i, 4 + i] and fmod(boss.time, 60.0) > 34.0:
			_load_at = i


## Between the king and the low walls round the lake.
func _keeps(gun: Dictionary) -> float:
	return clampf(gun.near, 5.6, 10.4) if _enemy and _enemy.broad > 0.0 else super(gun)


func _look(boss: FloeBoss) -> void:
	var reach := float(FloeGuns.KINDS[who.launcher()].range)
	var near := 9.0
	for imp in boss.imps:
		var far := imp.at.distance_to(who.at)
		if imp.state == "play" and far < near and far < reach:
			near = far
			_enemy = imp
	if not _enemy and boss.king.state == "play" and boss.king.at.distance_to(who.at) - boss.king.broad < reach * 0.95:
		_enemy = boss.king
	if _enemy:
		_error = Vector3(boss.random.randf_range(-1, 1), boss.random.randf_range(-0.6, 0.6), boss.random.randf_range(-1, 1)) * 0.07


func _act(game: FloeRound, delta: float) -> void:
	var boss := game as FloeBoss
	var stays := _load_at >= 0 and _way.is_empty()
	if _enemy:
		_seen = 9.0
	super(game, delta)
	if stays:
		who.want = Vector2.ZERO
	var run := boss.flee(who, _sees)
	if run != Vector2.ZERO:
		who.want = run
	if who.floor and boss.wave_near(who) and _sees(boss._danger_id * 1000 + who.index):
		who.jump = true
