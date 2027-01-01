extends "res://tests/test_base.gd"
## The city of the heroes without pictures: nothing is stuck in walls, every golden fish and ring can be reached, every hero gets about the way it should.


func run() -> void:
	_city()
	_traffic()
	_walk()
	_fly()
	_swing()
	_ice()
	_games()
	await _scene()


func _city() -> void:
	var game := HeroGame.new()
	var city := game.city
	check(city.houses.size() > 250, "a whole city: %d houses" % city.houses.size())
	for name in game.fish:
		check(not city.inside(game.fish[name], 0.3), "the fish %s is in the open" % name)
	for k in game.rings.size():
		for i in game.rings[k].size():
			var at: Vector3 = game.rings[k][i][0]
			check(not city.inside(at, 3.6), "ring %d of %s is free" % [i, HeroBook.COURSES[k].id])
			if i > 0:
				var free := city.ray(game.rings[k][i - 1][0], at).is_empty()
				check(free, "from ring %d to %d of %s nothing is in the way" % [i - 1, i, HeroBook.COURSES[k].id])
	for at in city.places:
		check(not city.inside(at + Vector3(0, 1.0, 0)), "a snowman stands in the open: %s" % at)
		check(city.ground(at.x, at.z, at.y + 0.6) > HeroCity.SEA and absf(city.ground(at.x, at.z, at.y + 0.6) - at.y) < 0.3, "and on something: %s" % at)
	for at in game.coins:
		check(not city.inside(at, 0.4), "a coin in the open: %s" % at)
	check(not city.ray(Vector3(-28, 20, 0), Vector3(-28, 20, -120)).is_empty(), "the star tower stops a look")
	check(HeroBook.open("captain", 0) and not HeroBook.open("rope", 0) and HeroBook.next(0) == "rope" and HeroBook.next(99) == "", "heroes open one after another")


func _traffic() -> void:
	var traffic := HeroTraffic.new()
	check(traffic.cars.size() > 25, "cars in the streets: %d" % traffic.cars.size())
	var met := 0
	var jumped := 0
	for i in 900:
		traffic.step(1.0 / 15.0, Vector3.INF)
		for a in traffic.cars.size():
			if traffic.cars[a].moved.length() > 1.2:
				jumped += 1
			if i % 10 == 0:
				for b in a:
					if traffic.cars[a].at.distance_to(traffic.cars[b].at) < 2.2:
						met += 1
	check(met == 0, "no two cars in one place: %d" % met)
	check(jumped == 0, "nobody jumps: %d" % jumped)
	var car := traffic.cars[0]
	for i in 60:
		traffic.step(1.0 / 30.0, car.at + Vector3(sin(car.turn), 0, cos(car.turn)) * 5.0)
	check(car.fast < 0.1, "a car waits for the hero")


func _new(hero: String, at: Vector3) -> HeroGame:
	var game := HeroGame.new()
	game.body.hero = hero
	game.body.at = at
	return game


func _walk() -> void:
	var game := _new("captain", Vector3(0, 0.18, 32))
	game.body.wish = Vector2(0, 1)
	for i in 60:
		game.step(1.0 / 30.0)
	check(game.body.at.z > 50.0 and game.body.at.y < 0.3, "walks south: %s" % game.body.at)
	var pad := game.city.trampolines[0]
	game.body.at = pad + Vector3(0, 6, 0)
	game.body.wish = Vector2.ZERO
	game.body.speed = Vector3.ZERO
	game.body._go("air")
	var top := 0.0
	for i in 90:
		game.step(1.0 / 30.0)
		top = maxf(top, game.body.at.y)
	check(top > pad.y + 12.0, "a trampoline throws high: %.1f" % (top - pad.y))
	# into the water and out again
	game.body.at = Vector3(-110, 2, 325)
	game.body.speed = Vector3.ZERO
	game.body._go("air")
	for i in 40:
		game.step(1.0 / 30.0)
	check(game.body.state == "swim", "swims in the bay: %s" % game.body.state)
	game.body.wish = Vector2(0, -1)
	for i in 110:
		game.step(1.0 / 30.0)
	check(game.body.state == "ground" and game.body.at.z < 292.0, "and climbs out: %s %s" % [game.body.state, game.body.at])
	# on the roof of a bus
	var bus: HeroTraffic.Car
	for car in game.traffic.cars:
		if car.kind == "bus":
			bus = car
	game.body.at = bus.at + Vector3(0, 7, 0)
	game.body.wish = Vector2.ZERO
	game.body.speed = Vector3.ZERO
	game.body._go("air")
	for i in 300:
		game.step(1.0 / 30.0)
	check(game.body.rides == bus and absf(game.body.at.y - 5.45) < 0.1 and Vector2(game.body.at.x - bus.at.x, game.body.at.z - bus.at.z).length() < 4.5, "rides on the bus")


func _fly() -> void:
	var game := _new("captain", Vector3(0, 0.18, 32))
	var body := game.body
	body.tap()
	body.hold = true
	for i in 45:
		game.step(1.0 / 30.0)
	check(body.state == "fly" and body.at.y > 20.0, "flies up: %s" % body.at)
	body.hold = false
	body.wish = Vector2(0, -1)
	for i in 150:
		game.step(1.0 / 30.0)
	check(body.at.z < -60.0 and not game.city.inside(body.at + Vector3(0, 1, 0)), "over the houses, not through them: %s" % body.at)
	body.wish = Vector2.ZERO
	body.down = true
	for i in 240:
		game.step(1.0 / 30.0)
		if body.state == "ground":
			break
	check(body.state == "ground", "lands: %s" % body.state)
	body.down = false
	# straight into the star tower: up along the wall and over it, never stuck
	body.at = Vector3(-28, 12, -30)
	body._go("fly")
	body.wish = Vector2(0, -1)
	for i in 360:
		game.step(1.0 / 30.0)
	check(body.at.z < -120.0, "no tower stops the captain: %s" % body.at)
	# anywhere, with anything pressed: inside the world, never in a wall
	var luck := RandomNumberGenerator.new()
	luck.seed = 5
	for hero in HeroBook.ORDER:
		body.hero = hero
		body._go("air")
		var bad := 0
		for i in 3600:
			if i % 20 == 0:
				body.wish = Vector2.from_angle(luck.randf() * TAU) * (1.0 if luck.randf() < 0.85 else 0.0)
				body.hold = luck.randf() < 0.5
				body.down = not body.hold and luck.randf() < 0.3
				if luck.randf() < 0.3:
					body.tap()
				if luck.randf() < 0.2:
					game.look_for(body.front())
					game.power(body.front())
			game.step(1.0 / 30.0)
			if game.city.inside(body.at + Vector3(0, 1.0, 0), -0.05) or not body.at.is_finite():
				bad += 1
		check(bad < 12, "%s is never inside a wall: %d of 3600 steps" % [hero, bad])
		check(body.at.length() < 800.0, "%s stays in the world" % hero)


func _swing() -> void:
	# down a long street with the button held: fast, never on the ground, never far too high
	var game := _new("rope", Vector3(-112, 0.0, 200))
	var body := game.body
	body.turn = PI
	body.wish = Vector2(0, -1)
	body.tap()
	body.hold = true
	var ropes := [0]
	body.happened.connect(func(what: String, _d: Variant) -> void: ropes[0] += 1 if what == "rope" else 0)
	var low := 99.0
	var high := 0.0
	var on_ground := 0
	for i in 450:
		game.step(1.0 / 30.0)
		if i > 40:
			low = minf(low, body.at.y)
			high = maxf(high, body.at.y)
			on_ground += 1 if body.state == "ground" else 0
		if body.at.z < -270.0:
			break
	check(body.at.z < -200.0, "swings through the city: %s" % body.at)
	check(ropes[0] >= 5, "rope after rope: %d" % ropes[0])
	print("swing: ", body.at, " ropes ", ropes[0], " low ", low, " high ", high)
	check(low > 1.0 and high < 75.0 and on_ground == 0, "between the ground and the sky: %.1f to %.1f" % [low, high])
	# up a wall
	game = _new("rope", Vector3(-28, 0.18, -50))
	body = game.body
	body.wish = Vector2(0, -1)
	var climbed := false
	for i in 400:
		game.step(1.0 / 30.0)
		climbed = climbed or body.state == "wall"
	check(climbed and body.at.y > 9.0 or body.at.z < -110.0, "runs up the star tower: %s %s" % [body.at, body.state])
	# the rope pulls it to a wall it looks at
	game = _new("rope", Vector3(-28, 0.18, -40))
	body = game.body
	var look := Vector3(0, 0.35, -1).normalized()
	game.look_for(look)
	check(game.aims_at == "wall", "a mark on the tower")
	var mark := game.aim
	game.power(look)
	var near := 99.0
	for i in 60:
		game.step(1.0 / 30.0)
		near = minf(near, body.at.distance_to(mark))
	check(near < 6.0, "the rope takes it to the mark: %.1f" % near)


func _ice() -> void:
	var game := _new("ice", Vector3(0, 0.18, 32))
	var body := game.body
	body.tap()
	body.hold = true
	body.wish = Vector2(0, 1)
	for i in 90:
		game.step(1.0 / 30.0)
	check(body.state == "slide" and body.at.y > 15.0 and body.at.z > 70.0, "a road of ice goes up: %s" % body.at)
	body.hold = false
	body.down = true
	for i in 200:
		game.step(1.0 / 30.0)
		if body.state == "ground":
			break
	check(body.state == "ground", "and comes down: %s %s" % [body.state, body.at])
	body.down = false
	body.at = Vector3(0, 0.2, 288)
	body.wish = Vector2(0, 1)
	for i in 90:
		game.step(1.0 / 30.0)
	check(body.at.z > 305.0 and body.state == "ground", "walks over the water: %s %s" % [body.at, body.state])
	# frost
	body.at = game.snowmen[0].at + Vector3(0, 0, 8)
	body.turn = PI
	var hits := [0]
	game.smashed.connect(func(_at: Vector3, how: String) -> void: hits[0] += 1 if how == "frost" else 0)
	game.look_for(Vector3.FORWARD)
	game.power(Vector3.FORWARD)
	check(hits[0] >= 1, "the frost takes the snowman")


func _games() -> void:
	# a robot flies every course
	for k in HeroBook.COURSES.size():
		var game := _new("captain", Vector3.ZERO)
		var body := game.body
		body.at = (game.rings[k][0][0] as Vector3) - (game.rings[k][0][1] as Vector3) * 4.0 - Vector3(0, 1, 0)
		body._go("fly")
		var got := [-1, 0.0]
		game.course_over.connect(func(_c: int, stars: int, seconds: float) -> void:
			got[0] = stars
			got[1] = seconds)
		for i in 3000:
			var goal: Vector3 = game.rings[k][mini(game.ring, game.rings[k].size() - 1)][0]
			var to := goal - body.at - Vector3(0, 1, 0)
			body.wish = Vector2(to.x, to.z).limit_length(1.0)
			body.hold = to.y > 2.0
			body.down = to.y < -2.0
			game.step(1.0 / 30.0)
			if got[0] >= 0:
				break
		check(got[0] >= 2, "course %s: %d stars in %.1f s" % [HeroBook.COURSES[k].id, got[0], got[1]])
	var game := _new("captain", Vector3.ZERO)
	var found := [0, 0]
	game.fish_found.connect(func(_n: String) -> void: found[0] += 1)
	game.coin.connect(func(_n: int) -> void: found[1] += 1)
	game.body._go("fly")
	for name in game.fish:
		game.body.at = game.fish[name] - Vector3(0, 1, 0)
		game.body.speed = Vector3.ZERO
		game.step(1.0 / 30.0)
	check(found[0] == game.fish.size() and game.nearest_fish() == Vector3.INF, "all golden fish: %d" % found[0])
	game.body.at = game.coins[0] - Vector3(0, 1, 0)
	for i in 4:
		game.step(1.0 / 60.0)
	check(found[1] >= 1, "coins are taken")


func _scene() -> void:
	var save := root.get_node("Save")
	save.set("path", "user://test_hero.json")
	save.set("penguins", ["kaniek", "king", "robot"] as Array[String])
	save.set("hero", save.call("_known_hero", {"found": ["fountain", "kiosk", "pond", "nobody"], "hero": "ice", "stars": {"park": 9, "x": 2}}))
	var mine: Dictionary = save.get("hero")
	check(mine.found.size() == 3 and mine.hero == "captain" and mine.stars == {"park": 3}, "the saved game is read carefully: %s" % mine)
	change_scene_to_file("res://scenes/hero.tscn")
	for i in 6:
		await process_frame
	var scene := current_scene
	var hud: Node = scene.get_node("Hud")
	var pad: Control = hud.get("pad")
	var game: HeroGame = scene.get("game")
	check(scene.get("state") == "choose" and not pad.visible, "first one chooses")
	hud.call("open_list")
	await process_frame
	check(hud.call("close_window"), "the list of penguins opens and closes")
	scene.call("_change", "robot")
	scene.call("_pick_hero", "rope")
	await process_frame
	check(game.body.hero == "captain" and scene.get("view").actor.species == "robot", "a closed suit stays closed, a penguin can be changed")
	scene.call("start")
	await process_frame
	check(pad.visible and scene.get("state") == "play", "into the city")
	# real fingers: the stick up, the big button held
	var touch := InputEventScreenTouch.new()
	touch.index = 0
	touch.pressed = true
	touch.position = Vector2(180, pad.size.y - 160)
	root.push_input(touch, true)
	var push_ := InputEventScreenDrag.new()
	push_.index = 0
	push_.position = touch.position - Vector2(0, 90)
	root.push_input(push_, true)
	var other := InputEventScreenTouch.new()
	other.index = 1
	other.pressed = true
	other.position = pad.get_global_transform_with_canvas() * (pad.call("move_at") as Vector2)
	root.push_input(other, true)
	var from := game.body.at
	for i in 60:
		await process_frame
	check(game.body.state == "fly" and game.body.at.y > 15.0 and game.body.at.z < from.z - 15.0, "two fingers: it flies up and north: %s %s" % [game.body.state, game.body.at])
	pad.call("let_go")
	var coins: int = save.get("coins")
	game.body.at = game.fish["lilac"] - Vector3(0, 1, 0)
	for i in 3:
		await process_frame
	check("lilac" in save.get("hero").found and int(save.get("coins")) >= coins + HeroBook.FISH_COINS, "a golden fish is saved at once")
	for i in 60:
		await process_frame
	check(scene.get("state") == "card", "the fourth one brings a new hero")
	check(hud.call("close_window"), "the card closes")
	await process_frame
	check(scene.get("state") == "play" and game.body.hero == "rope" and save.get("hero").hero == "rope", "and it is worn at once")
	save.get("hero").found.clear()
	game.found.assign(HeroBook.FISH.keys())
	for hero in HeroBook.ORDER:
		scene.call("change_hero", hero)
		for what in 5:
			game.body.tap()
			scene.call("_power")
			for i in 25:
				await process_frame
		check(scene.get("view").actor.hero == hero, "%s is drawn" % hero)
	var start: Array = game.rings[0][0]
	scene.call("change_hero", "captain")
	game.body.at = start[0] - Vector3(0, 1, 0)
	await process_frame
	check(game.course == 0, "a course starts in its first ring")
	for ring: Array in game.rings[0].slice(1):
		game.body.at = ring[0] - Vector3(0, 1, 0)
		await process_frame
		await process_frame
	check(game.course == -1 and save.get("hero").stars.get("park") == 3, "its stars are saved")
	save.call("load_game")
	check(save.get("hero").stars.get("park") == 3, "and read again")
