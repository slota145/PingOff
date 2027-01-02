extends "res://tests/test_base.gd"
## The great mech: its rules, the film in which the five join, and the short films of the others.

const DT := 1.0 / 30.0


func _mech(at := Vector3(0, 0.2, 140), turn := PI) -> HeroGame:
	var game := HeroGame.new([], 7)
	game.gems.assign(HeroBook.CRYSTALS.keys())
	game.body.at = at
	game.body.turn = turn
	game.call_robot("mech")
	check(game.calling == "mech", "it may be called")
	game.calling = ""
	game.body.board("mech")
	game.body.at = at
	game.body.speed = Vector3.ZERO
	game.body.machine = false
	game.body._go("ground")
	_steer(game, Vector3.ZERO, game.body.front())
	return game


func _steer(game: HeroGame, stick: Vector3, gaze: Vector3) -> void:
	game.body.wish = Vector2(stick.x, stick.z)
	game.body.view = atan2(gaze.x, gaze.z)
	game.body.rise = asin(gaze.y)
	game.gaze = gaze


func run() -> void:
	_test_call()
	_test_walk()
	_test_fly()
	_test_weapons()
	_test_anywhere()
	await _test_film()


func _test_call() -> void:
	var game := HeroGame.new([], 7)
	game.call_robot("mech")
	check(game.calling == "", "not without the crystals")
	check(not "mech" in HeroBook.robots(25), "it comes by its own film")


func _test_walk() -> void:
	var game := _mech()
	var from := game.body.at
	for k in 90:
		_steer(game, Vector3(0, 0, -1), Vector3(0, 0, -1))
		game.step(DT)
	check(from.distance_to(game.body.at) > 35.0, "it walks: %.0f m" % from.distance_to(game.body.at))
	check(game.body.at.y < 1.0 and game.body.state == "ground", "with its feet in the street")
	game.body.leave()
	check(game.body.robot == "" and game.body.at.y > 8.0, "the hero leaps out of the chest: %.1f" % game.body.at.y)
	# into the sea: it wades
	game = _mech(Vector3(0, 0.3, 280), 0.0)
	for k in 150:
		_steer(game, Vector3(0, 0, 1), Vector3(0, 0, 1))
		game.step(DT)
	check(game.body.at.z > 300.0 and game.body.at.y > -9.0 and game.body.at.y < 0.5, "it wades: %s" % game.body.at)


func _test_fly() -> void:
	var game := _mech()
	var way := Vector3(0, 0.55, -1).normalized()
	game.body.tap()
	game.body.hold = true
	for k in 75:
		_steer(game, Vector3.ZERO, way)
		game.step(DT)
	check(game.body.at.y > 25.0, "up with the jets: %.0f m" % game.body.at.y)
	game.body.hold = false
	for k in 240:
		_steer(game, Vector3.ZERO, way)
		game.step(DT)
	check(game.body.state == "ground" and game.body.jets <= 0.0, "and down again: %s" % game.body.state)


func _test_weapons() -> void:
	var game := _mech()
	var seen: Dictionary[String, int] = {}
	game.struck.connect(func(what: String, _at: Vector3, _way: Vector3) -> void: seen[what] = seen.get(what, 0) + 1)
	var home := [0]
	game.fist_home.connect(func() -> void: home[0] += 1)
	for turn in 6:
		game.power(Vector3(0, 0, -1))
		for k in 75:
			_steer(game, Vector3.ZERO, Vector3(0, 0, -1))
			game.step(DT)
	for k in 150:
		game.step(DT)
	check(seen.has("cut") and seen.has("chop") and seen.has("fist"), "sword and fist: %s" % seen)
	check(home[0] == seen.get("fist", 0) and not game.fist_out(), "every fist comes home: %d" % home[0])
	game.body.shift()
	check(game.body.beam > 0.0, "the beam")
	for k in 20:
		game.step(DT)
	check(game.body.beam > 0.0 and game.beam_to.distance_to(game.beam_from) > 5.0, "it shines")
	for k in 30:
		game.step(DT)
	game.body.shift()
	check(game.body.beam <= 0.0, "and has to rest")
	# a snowman far down the street
	game = _mech()
	game.snowmen[0].away = 0.0
	game.snowmen[0].at = Vector3(0, 0.2, 108)
	var hit := [false]
	game.body.shift()
	for k in 60:
		_steer(game, Vector3.ZERO, (Vector3(0, 1.0, 108) - Vector3(0, 15.6, 137)).normalized())
		game.step(DT)
		hit[0] = hit[0] or game.snowmen[0].away > 0.0
	check(hit[0], "the beam melts a snowman")


## A child presses anything, anywhere.
func _test_anywhere() -> void:
	for seed_ in 3:
		var dice := RandomNumberGenerator.new()
		dice.seed = seed_ + 50
		var game := _mech(Vector3(84, 0.2, 0), 0.0)
		var deep := 0
		var inside := 0
		var around := 0.0
		for k in 1500:
			if k % 20 == 0:
				around += dice.randf_range(-1.2, 1.2)
				_steer(game, Vector3(sin(around), 0, cos(around)) if dice.randf() < 0.8 else Vector3.ZERO, Vector3(sin(around), dice.randf_range(-0.7, 0.8), cos(around)).normalized())
				match dice.randi() % 6:
					0:
						game.body.tap()
						game.body.hold = true
					1: game.body.hold = false
					2: game.power(game.gaze)
					3: game.body.shift()
			game.step(DT)
			if game.body.at.y < -9.0 or not game.body.at.is_finite():
				deep += 1
			if game.city.inside(game.body.at + Vector3(0, 9.0, 0), -0.05):
				inside += 1
		check(deep == 0 and inside < 25 and game.body.robot == "mech", "seed %d: %d too deep, %d in a house" % [seed_, deep, inside])


func _test_film() -> void:
	var save := root.get_node("Save")
	var old: Dictionary = save.get("hero")
	save.set("hero", {"found": [], "hero": "wave", "stars": {}, "helps": 0, "gems": HeroBook.CRYSTALS.keys()})
	var scene: Node = (load("res://scenes/hero.tscn") as PackedScene).instantiate()
	root.add_child(scene)
	await process_frame
	scene.call("start")
	var game: HeroGame = scene.get("game")
	var hud: Node = scene.get("hud")
	var pad: Node = hud.get("pad")
	check(not "mech" in (pad.get("robots") as Array), "not in the list yet")
	for k in 90:
		await process_frame
	check(scene.get("state") == "card", "its card: %s" % scene.get("state"))
	root.propagate_notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)  # the way back of a phone closes the card and begins the film
	var film: Node = null
	for k in 60:
		await process_frame
		if scene.get("state") == "film":
			film = scene.get("_film")
			break
	check(film != null and film.is_inside_tree(), "the film begins")
	if film == null:
		return
	check((film.get("crew") as Array).size() == 5, "five friends")
	var frames := 0
	while scene.get("state") == "film" and frames < 1200:
		await process_frame
		frames += 1
	check(frames > 600 and frames < 1000, "the film ends by itself: %.0f s" % (frames / 30.0))
	check(scene.get("state") == "play" and game.body.robot == "mech" and pad.get("inside") and "mech" in (pad.get("robots") as Array), "inside the mech")
	check(save.get("hero").calls.get("mech") == 1, "counted")
	pad.emit_signal("move_pressed")
	for k in 45:
		await process_frame
	for turn in 3:
		pad.emit_signal("power_pressed")
		for k in 50:
			await process_frame
	pad.emit_signal("robot_pressed")
	check(game.body.beam > 0.0, "the third button is the beam")
	for k in 60:
		await process_frame
	pad.emit_signal("leave_pressed")
	for k in 150:
		await process_frame
	check(game.body.robot == "", "out of it")
	# the second time without a film
	pad.emit_signal("robot_chosen", "mech")
	check(scene.get("state") == "play" and game.calling == "mech", "the second time it just comes")
	for k in 60:
		await process_frame
	check(game.body.robot == "mech", "and it is there")
	pad.emit_signal("leave_pressed")
	# a short film each time when one wants to
	pad.emit_signal("films_pressed")
	check(save.get("hero").films and pad.get("films"), "films are on")
	game.body.at = Vector3(0, 0.2, 130)
	game.body.speed = Vector3.ZERO
	for k in 90:
		await process_frame
	for id: String in HeroBook.ROBOT_ORDER:
		save.get("hero").calls[id] = 3
		pad.emit_signal("robot_chosen", id)
		check(scene.get("state") == "film", "%s: a film" % id)
		if id == "tiger":
			for k in 9:
				await process_frame
			check(hud.call("close_window"), "the way back skips it")
			await process_frame
		for k in 220:
			if scene.get("state") != "film":
				break
			await process_frame
		check(scene.get("state") == "play" and game.body.robot == id, "%s: inside" % id)
		for k in 10:
			await process_frame
		pad.emit_signal("leave_pressed")
		for k in 60:
			await process_frame
	# skipped in its very first moment
	pad.emit_signal("robot_chosen", "mech")
	hud.call("close_window")
	await process_frame
	check(scene.get("state") == "play" and game.body.robot == "mech", "skipped at once")
	scene.queue_free()
	save.set("hero", old)
	await process_frame
