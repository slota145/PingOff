extends "res://tests/test_base.gd"
## The robots of the heroes: crystals, coming and going, walls, flying, rockets.

const STEP := 1.0 / 30.0


func _game(gems := 5) -> HeroGame:
	return HeroGame.new([], 3, 0, HeroBook.CRYSTALS.keys().slice(0, gems))


func _ride(game: HeroGame, machine := false) -> void:
	game.body.board("spider")
	if game.body.machine != machine:
		game.body.shift()


func run() -> void:
	_test_crystals()
	_test_call()
	_test_walls()
	_test_flying()
	_test_rockets()
	_test_anywhere()
	await _test_scene()


func _test_crystals() -> void:
	var game := _game(0)
	for name in game.crystals:
		check(not game.city.inside(game.crystals[name], 1.0), "crystal %s is free: %s" % [name, game.crystals[name]])
	check(HeroBook.robots(4).is_empty() and HeroBook.robots(5) == ["spider"], "five crystals wake the spider")
	game.call_robot("spider")
	check(game.calling == "", "nobody comes without crystals")
	var seen := [0]
	game.crystal_found.connect(func(_name: String) -> void: seen[0] += 1)
	for name in game.crystals:
		game.body.at = game.crystals[name]
		game.body._go("fly")
		game.step(STEP)
	check(seen[0] == game.crystals.size() and game.nearest_crystal() == Vector3.INF, "all are found once: %d" % seen[0])


func _test_call() -> void:
	var game := _game()
	var body := game.body
	body.at = Vector3(0, 0, 56)
	game.snowmen[0].at = Vector3(4, 0, 56)
	game.snowmen[0].away = 0.0
	game.call_robot("spider")
	for k in 30:
		game.step(STEP)
	check(body.robot == "spider" and not body.machine and body.state == "ground", "it comes: %s %s" % [body.robot, body.state])
	check(game.snowmen[0].away > 0.0, "it lands with a boom")
	body.leave()
	check(body.robot == "" and body.way() == "fly", "and out again")
	for k in 60:
		game.step(STEP)
	check(body.state == "ground", "the hero lands: %s" % body.state)
	body.at = Vector3(56, 70, 0)
	body._go("air")
	game.call_robot("spider")
	for k in 22:
		game.step(STEP)
	check(body.machine and body.state == "fly", "high up it comes as a plane")
	body.at = Vector3(0, HeroCity.SEA + 1.0, 400)
	body.shift()
	for k in 60:
		game.step(STEP)
	check(body.machine and body.state == "fly", "no spider swims: %s" % body.state)


## Up a wall, onto the roof, over the edge and down on the other side.
func _test_walls() -> void:
	var game := _game()
	var body := game.body
	body.at = Vector3(84, 0, 0)
	_ride(game)
	body.wish = Vector2(0, 1)
	var seen: Array[String] = []
	var high := 0.0
	for k in 600:
		game.step(STEP)
		if seen.is_empty() or seen[-1] != body.state:
			seen.append(body.state)
		high = maxf(high, body.at.y)
		if seen.count("wall") >= 2 and body.state == "ground" and body.at.y < 1.0:
			break
	check(high > 17.0 and seen.count("wall") >= 2 and body.at.y < 1.0, "up, over and down: %s high %.1f at %s" % [seen, high, body.at])
	body.at = Vector3(84, 6, 5)
	body.wish = Vector2.ZERO


func _test_flying() -> void:
	var game := _game()
	var body := game.body
	body.at = Vector3(0, 100, 250)
	_ride(game, true)
	body.look_along(PI, HeroBody.LEVEL)
	body.hold = true
	var from := body.at
	for k in 60:
		game.step(STEP)
	check(from.distance_to(body.at) > 110.0 and body.fast() > 80.0, "a fast plane: %.0f m, %.0f m/s" % [from.distance_to(body.at), body.fast()])
	body.look_along(PI, -0.7)
	var low := body.at.y
	for k in 30:
		game.step(STEP)
	check(body.at.y > low + 20.0, "up where the eye looks: %.0f" % (body.at.y - low))
	body.at = Vector3(56, 20, 0)
	body.speed = Vector3.ZERO
	body.hold = false
	body.down = true
	var shifts := []
	body.happened.connect(func(what: String, data: Variant) -> void:
		if what == "shift":
			shifts.append(data))
	for k in 90:
		game.step(STEP)
	check(not body.machine and body.state == "ground" and shifts == [false], "landing makes it a spider: %s %s" % [body.state, shifts])


func _test_rockets() -> void:
	var game := _game()
	var body := game.body
	body.at = Vector3(0, 0, 90)
	_ride(game)
	for man in game.snowmen:
		man.away = 99.0
	game.snowmen[1].away = 0.0
	game.snowmen[1].at = Vector3(3, 0, 50)
	var bursts := [0]
	game.burst.connect(func(_at: Vector3) -> void: bursts[0] += 1)
	var look := Vector3(0, 0, -1)
	game.look_for(look)
	check(game.aims_at == "snowman", "it aims: %s" % game.aims_at)
	check(game.power(look) and not game.power(look), "two rockets, then a rest")
	for k in 90:
		game.step(STEP)
	check(bursts[0] == 2 and game.snowmen[1].away > 0.0 and game.rockets.is_empty(), "they hit: %d" % bursts[0])
	game.deeds._next = 1
	game.deeds._begin(60.0, 220.0)
	for deed in game.deeds.deeds:
		for who in deed.gang:
			who.guard = 1
			who.safe = 0.0
			game.deeds.hit(who, "rocket")
			check(who.state == "dizzy", "no shield stops a rocket")


## Random fingers for a long time: never in a wall, never under the ground, never stuck in a shape.
func _test_anywhere() -> void:
	for seed_ in 4:
		var luck := RandomNumberGenerator.new()
		luck.seed = seed_
		var game := _game()
		var body := game.body
		body.at = Vector3(0, 30, 0)
		_ride(game, seed_ % 2 == 0)
		var bad := 0
		var deep := 0
		var far := 0.0
		var last := body.at
		for k in 2400:
			if k % 20 == 0:
				body.wish = Vector2.from_angle(luck.randf() * TAU) * (1.0 if luck.randf() < 0.85 else 0.0)
				body.hold = luck.randf() < 0.5
				body.down = luck.randf() < 0.15
				body.look_along(luck.randf() * TAU, luck.randf_range(-1.2, 1.2))
				if luck.randf() < 0.3:
					body.tap()
				if luck.randf() < 0.15:
					body.shift()
				if luck.randf() < 0.2:
					game.look_for(body.front())
					game.power(body.front())
			game.step(STEP)
			far += last.distance_to(body.at)
			last = body.at
			if game.city.inside(body.at + Vector3(0, 1.1, 0), -0.05):
				bad += 1
			if body.at.y < HeroCity.SEA - 0.3 or not body.at.is_finite():
				deep += 1
		check(bad < 25 and deep == 0 and far > 800.0, "seed %d: %d in a wall, %d too deep, %.0f m" % [seed_, bad, deep, far])


func _test_scene() -> void:
	var save := root.get_node("Save")
	var old: Dictionary = save.get("hero")
	save.set("hero", {"found": [], "hero": "captain", "stars": {}, "helps": 0, "gems": HeroBook.CRYSTALS.keys().slice(0, 4)})
	var scene: Node = (load("res://scenes/hero.tscn") as PackedScene).instantiate()
	root.add_child(scene)
	await process_frame
	scene.call("start")
	var game: HeroGame = scene.get("game")
	check(scene.get("hud").get("pad").get("robot") == "", "no robot yet")
	game.body.at = game.nearest_crystal()
	game.body._go("fly")
	for k in 60:
		await process_frame
	check(scene.get("state") == "card", "the card of the robot: %s" % scene.get("state"))
	scene.get("hud").call("close_window")
	for k in 50:
		await process_frame
	var pad: Node = scene.get("hud").get("pad")
	var actor: Node = scene.get("view").get("actor")
	check(game.body.robot == "spider" and pad.get("inside") and actor.get("robot") != null, "it came by itself")
	pad.emit_signal("robot_pressed")
	for k in 50:
		await process_frame
	var shape: float = actor.get("robot").get("shape")
	check(shape == (1.0 if game.body.machine else 0.0), "it has changed: %.2f" % shape)
	pad.emit_signal("power_pressed")
	for k in 30:
		await process_frame
	pad.emit_signal("leave_pressed")
	for k in 120:
		await process_frame
	check(game.body.robot == "" and actor.get("robot") == null and actor.get("penguin").get("visible") and (actor.get("_home") as Array).is_empty(), "and it flies home")
	check((save.get("hero").gems as Array).size() == 5, "the crystals are saved")
	pad.emit_signal("robot_pressed")
	for k in 40:
		await process_frame
	check(game.body.robot == "spider", "it comes again")
	scene.queue_free()
	save.set("hero", old)
	await process_frame
