extends "res://tests/test_base.gd"
## The penguin crowd: the road, gates, meetings, obstacles, powers, both finals, the save and the finger on the screen.

const STEP := 1.0 / 30.0
const GUESTS := ["king", "chick", "gentoo"]


func run() -> void:
	_species()
	_roads()
	_gates()
	_meetings()
	_obstacles()
	_way_round()
	_powers()
	_whole_run()
	_saved()
	await _screen()


func _empty(leader := "kaniek") -> FlockRun:
	var road := FlockRoad.new(3, 0, GUESTS)
	road.items.clear()
	return FlockRun.new(road, leader)


func _put(play: FlockRun, kind: String, s: float, x := 0.0) -> FlockItem:
	var item := FlockItem.new(kind, s, x)
	play.road.items.append(item)
	return item


func _go(play: FlockRun, seconds: float) -> void:
	for i in int(seconds / STEP):
		play.step(STEP)


func _species() -> void:
	var missing: Array[String] = []
	for who: String in Catalog.RARITY:
		if not ResourceLoader.exists("res://assets/models/flock/penguin_%s.glb" % who):
			missing.append(who)
	check(missing.is_empty(), "every penguin can run in the crowd %s" % [missing])
	check(Catalog.game_open("flock") and FileAccess.file_exists("res://assets/ui/game_flock.jpg.import"), "the crowd is in the list of games")


func _roads() -> void:
	var kinds := {}
	var fine := true
	var seconds := FlockRoad.LAND * 4 / ((FlockRun.SPEED + FlockRun.FAST) / 2.0)
	check(seconds > 70.0 and seconds < 100.0 and is_zero_approx(fmod(FlockRoad.LAND, FlockRoad.PIECE)), "one run lasts about a minute and a half (%d s)" % seconds)
	for i in 12:
		var road := FlockRoad.new(i, i, GUESTS)
		var before := -1.0
		for item in road.items:
			kinds[item.kind] = true
			fine = fine and item.s >= before and item.s < road.length - 5.0 and absf(item.x) <= 5.0
			before = item.s
			for shape in item.shapes(1.0):
				fine = fine and shape.z > 0.0
		fine = fine and road.lands.size() == 4 and road.lands[0] == FlockRoad.LANDS[i % 4]
	check(fine, "things lie on the road, one after another, and each run begins in another land")
	var all := FlockRoad.OBSTACLES + (["gates", "loner", "nest", "coin", "magnet", "shield"] as Array[String])
	check(all.all(func(kind: String) -> bool: return kinds.has(kind)), "everything appears sooner or later")


func _gates() -> void:
	for try: Array in [["plus", 5, 1, 6], ["more", 8, 1, 9], ["twice", 2, 7, 14], ["minus", 3, 7, 4], ["minus", 50, 7, 1], ["gold", 9, 7, 7], ["rainbow", 0, 7, 10]]:
		var play := _empty()
		play.add(int(try[2]) - 1)
		var row := _put(play, "gates", 20.0)
		row.gates.assign([{"kind": "plus", "n": 100, "who": ""}, {"kind": try[0], "n": try[1], "who": "king"}])
		play.goal = 3.0
		_go(play, 3.0)
		check(play.count() == int(try[3]), "gate %s %d: %d become %d (%d)" % [try[0], try[1], try[2], try[3], play.count()])
		check(play.birds[0].who == "kaniek", "the leader stays")
		if try[0] == "gold":
			check(play.coins == 9, "and the coins are counted")
		if try[0] == "rainbow":
			check(play.birds.slice(1).all(func(bird: FlockRun.Bird) -> bool: return bird.who == "king"), "all became king penguins")
	var full := _empty()
	full.add(500)
	check(full.count() == FlockRun.MOST and full.coins == 500 - FlockRun.MOST + 1, "too many penguins turn into coins")


func _meetings() -> void:
	var play := _empty()
	_put(play, "loner", 12.0).who = "gentoo"
	_put(play, "loner", 14.0, 4.5).who = "gentoo"
	_put(play, "nest", 24.0).who = "chick"
	_put(play, "coin", 30.0)
	_put(play, "coin", 31.0, 4.8)
	_go(play, 5.0)
	check(play.count() == 2 + FlockRun.EGG, "a lonely penguin and an egg on the way join, the one aside stays (%d)" % play.count())
	check(play.coins == 1, "a coin on the way is taken")


func _obstacles() -> void:
	for kind in FlockRoad.OBSTACLES:
		var alone := _empty()
		_put(alone, kind, 24.0)
		_go(alone, 7.0)
		var many := _empty()
		many.add(59)
		var hit := {"n": 0}
		many.fell.connect(func(_who: String, _at: Vector2, _item: FlockItem) -> void: hit.n += 1)
		var item := _put(many, kind, 30.0)
		item.phase = 0.4
		_go(many, 9.0)
		check(alone.count() == 1 and many.count() == 60 - int(hit.n) and int(hit.n) <= FlockRun.WORST, "%s: nobody loses the leader, at most a few fall (%d of 60)" % [kind, hit.n])
	var windy := _empty()
	var fan := _put(windy, "fan", 20.0, 4.7)
	fan.side = 1
	_go(windy, 3.0)
	check(windy.x < -1.0, "the fan blows the crowd aside (%.1f)" % windy.x)


## A careful player with a middle crowd can always get through (nearly) without a loss.
func _way_round() -> void:
	var lost := 0
	var rows := 0
	for i in 6:
		var road := FlockRoad.new(100 + i, i, GUESTS)
		road.items.assign(road.items.filter(func(item: FlockItem) -> bool: return item.is_obstacle()))
		rows += road.items.size()
		var play := FlockRun.new(road, "kaniek")
		play.add(11)
		var brain := FlockBrain.new(1.0)
		while not play.over:
			brain.lead(play, STEP)
			play.step(STEP)
			while play.count() < 12:
				lost += 1
				play.add(1)
	check(lost < rows * 0.7, "obstacles can be passed (%d fell at %d obstacles)" % [lost, rows])


func _powers() -> void:
	var play := _empty()
	play.add(30)
	_put(play, "shield", 10.0)
	_put(play, "walrus", 24.0)
	_go(play, 4.0)
	check(play.count() == 31 and play.powers.shield > 0.0, "under the shield nobody falls")
	var rich := _empty()
	_put(rich, "magnet", 10.0)
	_put(rich, "coin", 24.0, 4.0)
	_go(rich, 4.0)
	check(rich.coins == 1, "the magnet pulls a coin from the side")


func _whole_run() -> void:
	var play := FlockRun.new(FlockRoad.new(8, 1, GUESTS), "king")
	var brain := FlockBrain.new(1.0)
	var lands := {"n": 0}
	play.land_came.connect(func(_which: int) -> void: lands.n += 1)
	while not play.over and play.time < 400.0:
		brain.lead(play, STEP)
		play.step(STEP)
	check(play.over and lands.n == 3 and play.count() > 40, "a good run ends with a big crowd (%d in %d s)" % [play.count(), play.time])
	var steps := [1, 9, 10, 25, 70, 120].map(func(n: int) -> int: return FlockRun.prize_step(n))
	check(steps == [1, 1, 2, 3, 5, 6] and Catalog.FLOCK_COINS.size() == Catalog.FLOCK_STEPS.size(), "more penguins, a higher step")


func _saved() -> void:
	check(save._known_flock(null) == {"best": 0, "runs": 0, "seen": false} and save._known_flock({"best": "x", "runs": -4, "seen": 3}) == {"best": 0, "runs": 0, "seen": false}, "a broken save does no harm")
	save.flock = {"best": 44, "runs": 3, "seen": true}
	save.save_game()
	save.flock = save._known_flock(null)
	save.load_game()
	check(save.flock.best == 44 and save.flock.runs == 3 and save.game_score("flock") == 44, "the biggest crowd is kept")


func _screen() -> void:
	save.penguins.assign(["kaniek", "king", "pirate"])
	for round_ in 2:
		save.flock = {"best": 0, "runs": round_, "seen": false}
		save.coins = 100
		change_scene_to_file("res://scenes/flock.tscn")
		await wait_frames(5)
		var scene := current_scene
		if round_ == 0:
			await pick_penguin(scene.hud, scene.hud._pick, "king")
			check(scene.run.birds[0].who == "king" and scene.view.leader.species == "king", "the chosen penguin leads")
		(scene.hud.find_child("Go", true, false) as Button).pressed.emit()
		await wait_frames(10)
		check(scene.state == "run" and scene.run.s > 1.0, "the penguins run")
		await _drag(Vector2(600, 500), Vector2(860, 500))
		await wait_frames(20)
		check(scene.run.x > 1.0, "a finger moves them to the right (%.1f)" % scene.run.x)
		var brain := FlockBrain.new(1.0)
		var play: FlockRun = scene.run
		while not play.over:  # the rules at once, now and then a picture
			for i in 40:
				brain.lead(play, STEP)
				play.step(STEP)
			await wait_frames(1)
		await wait_frames(3)
		var purse: int = save.coins
		check(scene.state == "finale" and scene.finale.kind == ["tower", "walrus"][round_] and save.flock.runs == round_ + 1 and save.flock.best == play.count(), "the final begins and all is saved: %s" % scene.finale.kind)
		check(purse == 100 + play.coins + Catalog.FLOCK_COINS[FlockRun.prize_step(play.count()) - 1], "coins of the road and the prize")
		for i in 40:
			if round_ == 1:
				scene.finale.tap()
			await wait_frames(12)
			if scene.state == "card":
				break
		await wait_frames(3)
		check(scene.state == "card" and scene.hud.find_child("Result", true, false) != null, "the card comes")
		await wait_frames(30)
		scene.go_back()
		await wait_frames(4)
		check(save.coins == purse and current_scene != scene, "home, and nothing is paid twice")


func _drag(from: Vector2, to: Vector2) -> void:
	var at := root.get_final_transform()
	var press := InputEventMouseButton.new()
	press.button_index = MOUSE_BUTTON_LEFT
	press.button_mask = MOUSE_BUTTON_MASK_LEFT
	press.pressed = true
	press.position = at * from
	Input.parse_input_event(press)
	await wait_frames(1)
	for i in 5:
		var move := InputEventMouseMotion.new()
		move.button_mask = MOUSE_BUTTON_MASK_LEFT
		move.position = at * from.lerp(to, (i + 1) / 5.0)
		move.relative = (to - from) / 5.0
		Input.parse_input_event(move)
		await wait_frames(1)
	var up := InputEventMouseButton.new()
	up.button_index = MOUSE_BUTTON_LEFT
	up.position = at * to
	Input.parse_input_event(up)
	await wait_frames(1)
