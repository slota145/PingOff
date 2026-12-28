extends "res://tests/test_base.gd"
## The snowman king of "the last one on the floe": his pranks and how one gets out of them, cannons, helpers, the hug, and all of it on the screen.

const TICK := 1.0 / 30.0


func run() -> void:
	_arena()
	_king()
	_pranks()
	_cannon()
	_helpers()
	_ends()
	_whole()
	await _on_screen()


func _fight(level := 0.62, seed_ := 3) -> FloeBoss:
	var species: Array[String] = []
	species.assign(Catalog.RARITY.keys())
	var boss := FloeBoss.new(species.slice(0, 8), level, seed_, "boss", FloeArena.BOSS)
	return boss


## Only the player and the king, standing still.
func _calm(boss: FloeBoss, at: Vector2) -> void:
	for who in boss.fighters:
		who.state = "out" if who != boss.me else "play"
	_put(boss, at)
	boss._start("rest", 99.0)


func _put(boss: FloeBoss, at: Vector2) -> void:
	boss.me.at = Vector3(at.x, boss.land.ground(at, FloeBoss.COURT_FEET), at.y)
	boss.me.move = Vector3.ZERO
	boss.me.state = "play"
	boss.me.floor = true
	boss.me.safe = 0.0
	boss.me.shield = 0.0
	boss.me.life = FloeFighter.LIFE


func _run(boss: FloeBoss, seconds: float) -> void:
	for i in int(seconds / TICK):
		boss.step(TICK)


func _arena() -> void:
	var boss := _fight()
	var fresh := FloeData.new()
	FloeNav.bake(boss.land, fresh)
	check(fresh.spots.size() == boss.land.data.spots.size() and fresh.links == boss.land.data.links, "the ways are up to date (tools/floe/bake.gd)")
	check(boss.fighters.all(func(who: FloeFighter) -> bool: return who.team == 0), "all eight together")
	for at in FloeArena.AROUND:
		check(boss.walkable(at) and at.length() > 6.0, "free ground to land on %s" % at)
	for cannon in boss.cannons:
		var way := boss.nav.path(Vector3(0, 1.2, 9), cannon.at)
		check(not way.is_empty() and way[-1].distance_to(Vector2(cannon.at.x, cannon.at.z)) < FloeBoss.CANNON_NEAR, "a way up to the cannon")
	boss.close()


func _king() -> void:
	var boss := _fight()
	_calm(boss, Vector2(0, 9))
	boss.king.yaw = 0.0
	boss._point()
	var full := boss.king.life
	boss._hit_king(boss.me, 20.0, boss.king.at + Vector3(0, 1.0, -2.0))
	var body := full - boss.king.life
	boss._hit_king(boss.me, 20.0, boss.king.middle())
	var glowing := full - body - boss.king.life
	check(body > 5.0 and glowing > body * 2.0, "the glowing button counts more (%.0f, %.0f)" % [body, glowing])
	for i in 40:
		boss._hit_king(boss.fighters[1], 50.0, boss.king.middle())
	check(full - body - glowing - boss.king.life <= FloeBoss.SAVED[1] * 1.5, "one helper alone cannot do it")
	boss._may[0] = 9999.0
	var was := boss.weak
	for i in 9:
		boss._hit_king(boss.me, 25.0, boss.king.middle())
	check(boss.act == "dizzy" and boss.weak != was, "dizzy after enough of it, then another place glows")
	# nobody walks through him
	_put(boss, Vector2(0, 5))
	for i in 60:
		boss.me.want = Vector2(0, -1)
		boss.step(TICK)
	check(boss.me.ground_at().length() >= boss.king.broad + 0.3, "one cannot walk into him")
	check(boss.find_target(boss.me, Vector3(0, 0, -1), 0.5) == boss.king, "and he can be aimed at")
	boss.close()


func _pranks() -> void:
	var boss := _fight()
	_calm(boss, Vector2(0, 11))
	boss._danger("ball", Vector2(0, 11), 1.0, {"r": FloeBoss.BALL_WIDE})
	_run(boss, 0.8)
	check(boss.me.life == FloeFighter.LIFE, "first only the sign on the snow")
	_run(boss, 0.4)
	check(boss.me.life < FloeFighter.LIFE and boss.me.life > 0.0, "then the ball: a lot, but not everything")
	_put(boss, Vector2(0, 11))
	boss._danger("ball", Vector2(5, 11), 0.5, {"r": FloeBoss.BALL_WIDE})
	_run(boss, 0.8)
	check(boss.me.life == FloeFighter.LIFE, "beside the ring nothing happens")
	# the wave: standing, jumping, behind a wall
	_put(boss, Vector2(0, 8))
	boss._danger("wave", Vector2.ZERO, 99.0, {"r": 2.4, "hit": {}})
	_run(boss, 1.4)
	check(boss.me.life < FloeFighter.LIFE, "the wave hurts who stands")
	boss.dangers.clear()
	_put(boss, Vector2(0, 8))
	boss._danger("wave", Vector2.ZERO, 99.0, {"r": 2.4, "hit": {}})
	for i in 45:
		boss.me.jump = boss.wave_in(boss.me) < 0.25
		boss.step(TICK)
	check(boss.me.life == FloeFighter.LIFE, "one jumps over it")
	boss.dangers.clear()
	_put(boss, Vector2(0, 11))
	boss._danger("carrot", Vector2(0, 3), 0.6, {"way": Vector2(0, 1), "gone": 0.0, "hit": {}})
	_run(boss, 0.5)
	check(boss.me.life == FloeFighter.LIFE, "the carrot is still in the nose")
	_run(boss, 1.6)
	check(boss.me.life < FloeFighter.LIFE and boss.dangers.is_empty(), "the carrot flies and sticks")
	boss.close()


func _cannon() -> void:
	var boss := _fight()
	_calm(boss, Vector2(0, 11))
	var shots := [0]
	boss.cannon_shot.connect(func(_i: int) -> void: shots[0] += 1)
	var cannon := boss.cannons[0]
	cannon.wait = 0.0
	var life := boss.king.life
	boss.me.at = Vector3(cannon.at.x + 1.2, cannon.at.y, cannon.at.z + 0.5)
	_run(boss, FloeBoss.LOADING + 0.4)
	check(shots[0] == 1 and cannon.wait > 10.0, "standing at the cannon is enough")
	_run(boss, 1.0)
	check(life - boss.king.life > 350.0 and boss.act == "dizzy", "a big one, and he is dizzy")
	boss.close()


func _helpers() -> void:
	var boss := _fight()
	_calm(boss, Vector2(0, 11))
	boss._make_imp(Vector2(3, 8), true)
	var imp := boss.imps[0]
	check(boss.targets().has(imp) and not boss.fighters.has(imp), "a helper of the king can be hit")
	imp.safe = 0.0
	imp.yaw = atan2(boss.me.at.x - imp.at.x, boss.me.at.z - imp.at.z)
	var life := imp.life
	boss._lose(imp, boss.me, 20.0)
	var front := life - imp.life
	imp.yaw += PI
	imp.safe = 0.0
	life = imp.life
	boss._lose(imp, boss.me, 20.0)
	check(front > 0.0 and front < (life - imp.life) * 0.7, "the shield helps from the front")
	imp.safe = 0.0
	boss._lose(imp, boss.me, 500.0)
	check(boss.imps.is_empty() and boss.me.knocked == 1, "gone, and that brings coins")
	boss.close()


func _ends() -> void:
	var boss := _fight()
	_calm(boss, Vector2(0, 9))
	var stages: Array[int] = []
	boss.stage_done.connect(func(stage: int) -> void: stages.append(stage))
	boss._hit_king(boss.me, 99999.0, boss.king.at, true, true)
	check(stages == [1] and is_equal_approx(boss.power(), 0.5) and boss.size() < FloeBoss.SIZES[0], "the armour bursts, never more than that at once")
	_run(boss, 3.5)
	boss._hit_king(boss.me, 99999.0, boss.king.at, true, true)
	check(stages == [1, 2] and boss.act == "tiny" and not boss.over, "tiny now")
	_run(boss, 12.0)
	check(boss.over and boss.me.place == 1 and boss.act == "hug", "he runs to the player for a hug")
	boss.close()
	boss = _fight()
	_calm(boss, Vector2(0, 14))
	boss.time = FloeBoss.FIGHT - 0.1
	_run(boss, 0.3)
	check(boss.over and boss.asleep and boss.me.place == 2, "or he falls asleep")
	boss.close()


## Whole fights of the computer.
func _whole() -> void:
	for level: float in [0.08, 1.0]:
		var boss := _fight(level, 7)
		var fell := 0
		while not boss.over:
			if boss.me.state == "play":
				boss.me.brain.think(TICK)
			boss.step(TICK)
			for who in boss.fighters:
				if who.at.y < -3.0 or absf(who.at.x) > 60.0:
					fell += 1
		check(fell == 0 and boss.time > 45.0 and boss.time < 201.0, "a whole fight, %d s, place %d" % [boss.time, boss.me.place])
		boss.close()


## Chooses what to play in the window with the four pictures.
func _play(hud: Node, mode: String) -> void:
	(hud.find_child("Mode", true, false) as Button).pressed.emit()
	await wait_frames(2)
	(hud._window.find_child("Mode" + mode, true, false) as Button).pressed.emit()
	await wait_frames(2)
	check(not is_instance_valid(hud._window), "the window with the four pictures closes")


func _on_screen() -> void:
	save.coins = 0
	for one: String in ["kaniek", "chick"]:
		if not one in save.penguins:
			save.penguins.append(one)
	check(save._known_floe({"mode": "boss"}).mode == "boss", "the king is remembered")
	change_scene_to_file("res://scenes/floe.tscn")
	await wait_frames(3)
	var scene := current_scene
	await _play(scene.hud, "Boss")
	scene.hud.go_pressed.emit()
	await wait_frames(3)
	check(scene.state == "run" and scene.boss != null and scene.hud._window == null, "the fight begins at once, without maps")
	scene.robot = true
	await wait_frames(420)
	scene.boss._make_imp(Vector2(4, 9), false)
	await wait_frames(3)
	check(scene._king._imps.size() == scene.boss.imps.size(), "helpers are seen")
	scene.boss._lose(scene.boss.imps[-1], scene.me, 5.0)
	scene.game._lose(scene.me, scene.boss.king, 500.0)
	await wait_frames(20)
	check(scene.me.state == "down", "a snowman oneself")
	await wait_frames(130)
	check(scene.me.state in ["play", "fall"], "and back again")
	for stage in 2:
		while scene.boss.act in ["wake", "change"]:
			await process_frame
		scene.boss._hit_king(scene.me, 99999.0, scene.boss.king.at, true, true)
		await wait_frames(30)
	check(scene._king.king._tiny.visible and not scene._king.king._body.visible, "tiny on the screen too")
	for i in 1500:
		if scene.state == "card":
			break
		await process_frame
	await wait_frames(5)
	check(scene.state == "card" and scene.result.coins >= 60 and save.coins >= scene.result.coins, "the card and the coins (%s)" % scene.result)
