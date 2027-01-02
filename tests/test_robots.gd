extends "res://tests/test_base.gd"
## The robots of the heroes: crystals, coming and going, walls, flying, rockets.

const STEP := 1.0 / 30.0


func _game(gems := 5) -> HeroGame:
	return HeroGame.new([], 3, 0, HeroBook.CRYSTALS.keys().slice(0, gems))


func _ride(game: HeroGame, machine := false, id := "spider") -> void:
	game.body.board(id)
	if game.body.machine != machine:
		game.body.shift()


func run() -> void:
	_test_crystals()
	_test_call()
	_test_walls()
	_test_flying()
	_test_rockets()
	_test_gorilla()
	_test_rhino()
	_test_tank()
	_test_shark()
	_test_hovercraft()
	_test_tiger()
	_test_bike()
	_test_truck()
	_test_anywhere()
	await _test_scene()


func _test_crystals() -> void:
	var game := _game(0)
	for name in game.crystals:
		check(not game.city.inside(game.crystals[name], 1.0), "crystal %s is free: %s" % [name, game.crystals[name]])
	check(HeroBook.robots(4).is_empty() and HeroBook.robots(9) == ["spider"] and HeroBook.robots(14) == ["spider", "gorilla"] and HeroBook.robots(15) == ["spider", "gorilla", "rhino"] and HeroBook.robots(19).size() == 3 and HeroBook.robots(24).back() == "shark" and HeroBook.robots(25).back() == "tiger", "every five crystals wake another robot")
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


## A leap, both fists, and everybody round it hops; up a wall; into the water it is a truck.
func _test_gorilla() -> void:
	var game := _game(10)
	var body := game.body
	body.at = Vector3(0, 0, 60)
	_ride(game, false, "gorilla")
	var seen := []
	body.happened.connect(func(what: String, _data: Variant) -> void: seen.append(what))
	for k in 30:
		game.step(STEP)
	check(body.state == "ground" and body.way() == "stomp", "it stands: %s" % body.state)
	body.tap()
	var high := 0.0
	for k in 20:
		game.step(STEP)
		high = maxf(high, body.at.y)
	body.tap()
	check(high > 11.0 and body.pound, "a leap of %.1f m, then down" % high)
	game.snowmen[0].at = body.at * Vector3(1, 0, 1) + Vector3(8, 0, 0)
	game.snowmen[0].away = 0.0
	for k in 20:
		game.step(STEP)
	check("pound" in seen and not body.pound and body.state == "ground" and game.snowmen[0].away > 0.0, "the ground shakes: %s" % [seen])
	# onto one far away
	for man in game.snowmen:
		man.away = 99.0
	body.at = Vector3(0, 0, 60)
	body.rest = 0.0
	game.snowmen[1].away = 0.0
	game.snowmen[1].at = Vector3(4, 0, 15)
	game.look_for(Vector3(0, 0, -1))
	check(game.aims_at == "snowman" and game.power(Vector3(0, 0, -1)), "it aims: %s" % game.aims_at)
	for k in 60:
		game.step(STEP)
	check(game.snowmen[1].away > 0.0 and body.at.distance_to(Vector3(4, 0, 15)) < 14.0, "and lands on it: %s" % body.at)
	# cars hop when it lands beside them
	var car := game.traffic.cars[0]
	var tossed := [0]
	game.car_tossed.connect(func(_car: HeroTraffic.Car) -> void: tossed[0] += 1)
	body.at = car.at + Vector3(5, 20, 0)
	body._go("air")
	body._plunge()
	for k in 20:
		game.step(STEP)
	check(tossed[0] > 0 and car.hop > 0.0, "the car hops: %d" % tossed[0])
	for k in 40:
		game.step(STEP)
	check(car.hop == 0.0, "and stands again")
	# a wall
	body.at = Vector3(84, 0, 0)
	body.speed = Vector3.ZERO
	body.wish = Vector2(0, 1)
	high = 0.0
	for k in 120:
		game.step(STEP)
		high = maxf(high, body.at.y)
	check(high > 15.0, "it climbs: %.1f" % high)
	# the sea
	body.wish = Vector2.ZERO
	body.at = Vector3(0, 6, 400)
	body.speed = Vector3.ZERO
	body._go("air")
	for k in 60:
		game.step(STEP)
	check(body.machine and body.state == "swim", "in the water it is a truck that swims: %s" % body.state)
	body.wish = Vector2(0, -1)
	for k in 400:
		game.step(STEP)
		if body.state == "ground":
			break
	check(body.machine and body.state == "ground", "and drives out on the shore: %s %s" % [body.state, body.at])


## It charges through cars and up a house, and stamps.
func _test_rhino() -> void:
	var game := _game(15)
	var body := game.body
	body.at = Vector3(0, 0, 200)
	_ride(game, false, "rhino")
	var seen := []
	body.happened.connect(func(what: String, _data: Variant) -> void: seen.append(what))
	for k in 30:
		game.step(STEP)
	check(body.state == "ground" and body.way() == "charge", "it stands: %s" % body.state)
	var from := body.at
	body.turn = PI
	body.tap()
	for k in 30:
		game.step(STEP)
	check(from.distance_to(body.at) > 45.0 and "charge" in seen, "it charges %.0f m" % from.distance_to(body.at))
	for k in 60:
		game.step(STEP)
	check(body.fast() < 2.0 and not body.charging(), "and stops: %.1f" % body.fast())
	# a car flies over it
	var car := game.traffic.cars[3]
	var out := Vector3(sin(car.turn), 0, cos(car.turn))
	body.at = Vector3(car.at.x, 0, car.at.z) - out * 12.0
	body.turn = car.turn
	body._go("ground")
	body.tap()
	for k in 10:
		game.step(STEP)
	check(car.hop > 0.0, "the car hops over")
	# head first against a house: up it goes
	body.at = Vector3(84, 0, 0)
	body.speed = Vector3.ZERO
	body.turn = 0.0
	body.wish = Vector2(0, 1)
	body._go("ground")
	body.tap()
	body.hold = true
	var high := 0.0
	for k in 60:
		game.step(STEP)
		high = maxf(high, body.at.y)
	check("ram" in seen and high > 15.0, "it runs up the house: %.1f" % high)
	body.hold = false
	body.wish = Vector2.ZERO
	# the wave goes to whom it aims at, also on a roof
	for man in game.snowmen:
		man.away = 99.0
	body.at = Vector3(0, 0, 90)
	body.speed = Vector3.ZERO
	body.turn = PI
	body._charge = 0.0
	body._go("ground")
	for place: Vector3 in [Vector3(3, 0, 50), Vector3(4, 9, 55)]:
		body.rest = 0.0
		game.snowmen[1].away = 0.0
		game.snowmen[1].at = place
		game.look_for(Vector3(0, 0, -1))
		check(game.aims_at == "snowman" and game.power(Vector3(0, 0, -1)), "it aims: %s" % game.aims_at)
		for k in 40:
			game.step(STEP)
		check(game.snowmen[1].away > 0.0, "the wave reaches %s" % place)
	check(game.quakes.is_empty(), "the waves are over")


## Into the street, under the houses, out again; the sea stops it; one great shell.
func _test_tank() -> void:
	var game := _game(15)
	var body := game.body
	body.at = Vector3(56, 0, 200)
	_ride(game, true, "rhino")
	var seen := []
	body.happened.connect(func(what: String, _data: Variant) -> void: seen.append(what))
	for k in 30:
		game.step(STEP)
	check(body.machine and body.state == "ground" and body.rolls(), "it stands on its tracks: %s" % body.state)
	body.turn = PI
	body.tap()
	check(body.state == "dig", "down it goes: %s" % body.state)
	for k in 15:
		game.step(STEP)
	check(body.state == "dig" and body.fast() > 50.0, "it digs: %.0f m/s" % body.fast())
	body.tap()
	check(body.state == "air" and body.speed.y > 15.0 and "erupt" in seen, "out like a cork")
	for k in 60:
		game.step(STEP)
	check(body.state == "ground", "on its tracks again: %s" % body.state)
	# under every house from every side: never out inside one
	var bad := 0
	for n in 60:
		body.at = Vector3(-224 + 56 * (n % 9), 0, -196 + 56 * (n / 9))
		body.turn = n * 0.7
		body.speed = Vector3.ZERO
		body._go("ground")
		if not body._soft(body.at):
			continue
		body._dive_in()
		for k in 20 + n % 7 * 4:
			game.step(STEP)
		if body.state == "dig":
			if n % 3 == 0:
				body.shift()
			elif n % 3 == 1:
				body.leave()
			else:
				body.tap()
		if game.city.inside(body.at + Vector3(0, 1.2, 0), 0.0) or body.state == "dig":
			bad += 1
		if body.robot == "":
			body.board("rhino")
		if not body.machine:
			body.shift()
	check(bad == 0, "never out inside a house: %d" % bad)
	# the sea
	body.at = Vector3(0, 0, 230)
	body.turn = 0.0
	body.speed = Vector3.ZERO
	body._go("ground")
	body._dive_in()
	body.view = 0.0
	body.hold = true
	for k in 120:
		game.step(STEP)
		if body.state == "swim":
			break
	check(body.state == "swim", "out on the shore and into the water: %s %s" % [body.state, body.at])
	body.hold = false
	# the shell
	for man in game.snowmen:
		man.away = 99.0
	body.at = Vector3(0, 0, 90)
	body.turn = PI
	body.speed = Vector3.ZERO
	body._go("ground")
	body.rest = 0.0
	game.snowmen[1].away = 0.0
	game.snowmen[1].at = Vector3(3, 0, 40)
	var booms := [0]
	game.boomed.connect(func(_at: Vector3) -> void: booms[0] += 1)
	game.look_for(Vector3(0, 0, -1))
	game.power(Vector3(0, 0, -1))
	for k in 60:
		game.step(STEP)
	check(booms[0] == 1 and game.snowmen[1].away > 0.0, "one great shell: %d" % booms[0])


func _test_truck() -> void:
	var game := _game(10)
	var body := game.body
	body.at = Vector3(56, 0, 200)
	_ride(game, true, "gorilla")
	for k in 30:
		game.step(STEP)
	check(body.machine and body.state == "ground", "it stands on its wheels: %s" % body.state)
	body.turn = PI
	body.wish = Vector2(0, -1)
	var from := body.at
	for k in 90:
		game.step(STEP)
	check(from.distance_to(body.at) > 75.0 and body.fast() > 38.0, "it drives: %.0f m, %.0f m/s" % [from.distance_to(body.at), body.fast()])
	body.tap()
	body.hold = true
	for k in 30:
		game.step(STEP)
	check(body.fast() > 62.0, "turbo: %.0f m/s" % body.fast())
	body.hold = false
	body.wish = Vector2(1, 0)
	for k in 45:
		game.step(STEP)
	check(absf(wrapf(body.turn - PI / 2.0, -PI, PI)) < 0.2, "it turns: %.2f" % body.turn)
	# through a car: it hops over, the truck drives on
	body.wish = Vector2.ZERO
	var car := game.traffic.cars[3]
	body.speed = Vector3.ZERO
	body.at = Vector3(car.at.x, 0, car.at.z) - Vector3(sin(car.turn), 0, cos(car.turn)) * 9.0
	body.turn = car.turn
	body._go("ground")
	body.speed = body.front() * 45.0
	for k in 6:
		body.wish = Vector2(sin(car.turn), cos(car.turn))
		game.step(STEP)
	check(car.hop > 0.0, "the car hops over")
	# three snowballs
	body.at = Vector3(0, 0, 90)
	body.turn = PI
	body.speed = Vector3.ZERO
	body.wish = Vector2.ZERO
	body.rest = 0.0
	for man in game.snowmen:
		man.away = 99.0
	game.snowmen[1].away = 0.0
	game.snowmen[1].at = Vector3(3, 0, 50)
	var splats := [0]
	game.splat.connect(func(_at: Vector3) -> void: splats[0] += 1)
	game.look_for(Vector3(0, 0, -1))
	game.power(Vector3(0, 0, -1))
	for k in 90:
		game.step(STEP)
	check(splats[0] == 3 and game.snowmen[1].away > 0.0, "three snowballs: %d" % splats[0])
	body.shift()
	for k in 40:
		game.step(STEP)
	check(not body.machine and body.state == "ground", "a gorilla again")
	body.shift()
	for k in 20:
		body.at.y = 30.0
		body.tap()
	check(Vector2(body.speed.x, body.speed.z).length() < 75.0, "no endless turbo in the air: %.0f" % body.fast())


## Random fingers for a long time: never in a wall, never under the ground, never stuck in a shape.
## It swims along the street and up the houses, leaps, bites also what is high up, and is quick in the sea.
func _test_shark() -> void:
	var game := _game(20)
	var body := game.body
	body.at = Vector3(0, 0, 200)
	_ride(game, false, "shark")
	var seen := []
	body.happened.connect(func(what: String, _data: Variant) -> void: seen.append(what))
	for k in 30:
		game.step(STEP)
	check(body.state == "ground" and body.way() == "glide", "it is there: %s" % body.state)
	body.turn = PI
	var from := body.at
	var high := 0.0
	body.tap()
	for k in 20:
		game.step(STEP)
		high = maxf(high, body.at.y)
	body.tap()
	body.tap()
	for k in 120:
		game.step(STEP)
		high = maxf(high, body.at.y)
	check(high > 15.0 and seen.count("breach") == 2 and from.distance_to(body.at) > 50.0 and body.at.y < 1.0, "two leaps, not three: %.0f m high, %d, %.0f m far" % [high, seen.count("breach"), from.distance_to(body.at)])
	body.at = Vector3(84, 0, 0)
	body.speed = Vector3.ZERO
	body.turn = 0.0
	body._go("ground")
	high = 0.0
	for k in 200:
		body.wish = Vector2(0, 1)
		game.step(STEP)
		high = maxf(high, body.at.y)
	check(high > 15.0, "up the house: %.1f" % high)
	body.wish = Vector2.ZERO
	for man in game.snowmen:
		man.away = 99.0
	for place: Vector3 in [Vector3(3, 0, 50), Vector3(4, 16, 55), Vector3(0, 0, 84)]:
		body.at = Vector3(0, 0, 90)
		body.speed = Vector3.ZERO
		body.turn = PI
		body._go("ground")
		body.rest = 0.0
		game.snowmen[1].away = 0.0
		game.snowmen[1].at = place
		game.look_for(Vector3(0, 0, -1))
		check(game.power(Vector3(0, 0, -1)) and body.biting(), "it shoots off")
		for k in 60:
			game.step(STEP)
		check(game.snowmen[1].away > 0.0 and not body.biting() and body.at.distance_to(place) < 25.0, "the bite reaches %s: %s" % [place, body.at])
	body.at = Vector3(0, HeroCity.SEA, 360)
	body.speed = Vector3.ZERO
	body._go("swim")
	from = body.at
	for k in 30:
		body.wish = Vector2(1, 0)
		game.step(STEP)
	check(body.state == "swim" and from.distance_to(body.at) > 24.0, "quick in the sea: %.0f" % from.distance_to(body.at))
	body.tap()
	for k in 8:
		game.step(STEP)
	check(body.state == "air" and body.at.y > HeroCity.SEA + 4.0, "out of the sea like a dolphin: %.1f" % body.at.y)


## Over the land, over the shore, over the sea without stopping; the cushion throws it up; its wave finds its goal.
func _test_hovercraft() -> void:
	var game := _game(20)
	var body := game.body
	body.at = Vector3(0, 0, 200)
	_ride(game, true, "shark")
	var seen := []
	body.happened.connect(func(what: String, _data: Variant) -> void: seen.append(what))
	for k in 30:
		game.step(STEP)
	check(body.machine and body.state == "ground" and body.way() == "hover", "it floats: %s" % body.state)
	body.turn = 0.0
	body.hold = true
	for k in 150:
		body.wish = Vector2(0, 1)
		game.step(STEP)
		if body.at.z > 350.0:
			break
	check(body.at.z > 350.0 and not "splash" in seen and body.fast() > 40.0 and body.at.y < HeroCity.SEA + 0.5, "straight out to sea: %s %.0f m/s %s" % [body.at, body.fast(), body.state])
	body.tap()
	var high := 0.0
	for k in 60:
		game.step(STEP)
		high = maxf(high, body.at.y)
	check("cushion" in seen and high > 6.0, "a hop: %.1f" % high)
	body.hold = false
	body.wish = Vector2.ZERO
	for man in game.snowmen:
		man.away = 99.0
	for place: Vector3 in [Vector3(3, 0, 50), Vector3(4, 9, 55)]:
		body.at = Vector3(0, 0, 90)
		body.turn = PI
		body.speed = Vector3.ZERO
		body._go("ground")
		body.rest = 0.0
		game.snowmen[1].away = 0.0
		game.snowmen[1].at = place
		game.look_for(Vector3(0, 0, -1))
		game.power(Vector3(0, 0, -1))
		for k in 40:
			game.step(STEP)
		check(game.snowmen[1].away > 0.0, "the great wave reaches %s" % place)
	check(game.quakes.is_empty(), "the sea is calm again")
	body.at = Vector3(0, HeroCity.SEA + 0.1, 360)
	body._go("ground")
	body.shift()
	for k in 20:
		game.step(STEP)
	check(body.state == "swim" and not body.machine, "as a shark it dips in: %s" % body.state)
	body.shift()
	for k in 60:
		game.step(STEP)
	check(body.state == "ground" and body.machine, "and up on the cushion again: %s" % body.state)


func _alone(game: HeroGame, places: Array) -> void:
	for man in game.snowmen:
		man.away = 99.0
	for k in places.size():
		game.snowmen[k].away = 0.0
		game.snowmen[k].at = places[k]


func _test_tiger() -> void:
	var game := _game(25)
	var body := game.body
	body.at = Vector3(0, 0, 200)
	_ride(game, false, "tiger")
	var seen := []
	body.happened.connect(func(what: String, _data: Variant) -> void: seen.append(what))
	for k in 30:
		game.step(STEP)
	check(body.state == "ground" and body.way() == "prowl", "it is there: %s" % body.state)
	_alone(game, [])
	body.hold = true
	for k in 45:
		body.wish = Vector2(0, -1)
		game.step(STEP)
	check(body.fast() > 46.0, "quicker than all others: %.0f m/s" % body.fast())
	body.hold = false
	body.wish = Vector2.ZERO
	var from := body.at
	var high := 0.0
	for k in 160:
		if k % 14 == 0 and k < 60:
			body.tap()
		game.step(STEP)
		high = maxf(high, body.at.y)
	check(seen.count("pounce") == 3 and high > 12.0 and from.distance_to(body.at) > 90.0 and body.state == "ground", "three leaps, not four: %d, %.0f m high, %.0f m far, %s" % [seen.count("pounce"), high, from.distance_to(body.at), body.state])
	# who is in the way of the leap
	body.at = Vector3(0, 0, 90)
	body.speed = Vector3.ZERO
	body.turn = PI
	body._go("ground")
	_alone(game, [Vector3(0, 0, 76)])
	body.tap()
	for k in 30:
		game.step(STEP)
	check(game.snowmen[0].away > 0.0, "the claws")
	# three blades for three, and home again
	body.at = Vector3(0, 0, 90)
	body.speed = Vector3.ZERO
	body.turn = PI
	body._go("ground")
	body.rest = 0.0
	_alone(game, [Vector3(5, 0, 50), Vector3(-5, 0, 45), Vector3(0, 12, 40)])
	game.look_for(Vector3(0, 0, -1))
	check(game.power(Vector3(0, 0, -1)) and game.blades.size() == 3, "three blades")
	for k in 60:
		game.step(STEP)
	check(game.snowmen[0].away > 0.0 and game.snowmen[1].away > 0.0 and game.snowmen[2].away > 0.0, "one for each")
	check(game.blades.is_empty(), "and back they are: %d" % game.blades.size())
	# up a house, on and on with the button
	body.at = Vector3(84, 0, 0)
	body.speed = Vector3.ZERO
	body.turn = 0.0
	body._go("ground")
	high = 0.0
	for k in 120:
		body.wish = Vector2(0, 1)
		game.step(STEP)
		high = maxf(high, body.at.y)
	check(high > 15.0, "up the house: %.1f" % high)


func _test_bike() -> void:
	var game := _game(25)
	var body := game.body
	body.at = Vector3(0, 0, 200)
	_ride(game, true, "tiger")
	var seen := []
	body.happened.connect(func(what: String, _data: Variant) -> void: seen.append(what))
	for k in 30:
		game.step(STEP)
	check(body.machine and body.state == "ground" and body.way() == "ride", "on two wheels: %s" % body.state)
	body.hold = true
	for k in 60:
		body.wish = Vector2(0, -1)
		game.step(STEP)
	check(body.fast() > 70.0, "the quickest: %.0f m/s" % body.fast())
	body.tap()
	var high := 0.0
	for k in 15:
		game.step(STEP)
	body.tap()
	body.tap()
	for k in 60:
		game.step(STEP)
		high = maxf(high, body.at.y)
	check(seen.count("flip") == 2 and high > 12.0, "two somersaults: %d, %.0f m" % [seen.count("flip"), high])
	# up a house and into the air over its roof
	body.at = Vector3(84, 0, 0)
	body.speed = Vector3.ZERO
	body.turn = 0.0
	body._go("ground")
	body.hold = false
	seen.clear()
	high = 0.0
	for k in 120:
		body.wish = Vector2(0, 1)
		game.step(STEP)
		high = maxf(high, body.at.y)
	check("wall" in seen and "flip" in seen and high > 20.0, "up the wall and off the roof: %.1f" % high)
	# over the sea as long as it is fast, then it swims as a tiger
	body.at = Vector3(0, 0, 290)
	body.turn = 0.0
	body.speed = Vector3(0, 0, 40)
	body._go("ground")
	seen.clear()
	for k in 60:
		body.wish = Vector2(0, 1)
		game.step(STEP)
	check(body.machine and body.at.z > 340.0 and not "splash" in seen, "over the water: %s %s" % [body.at, seen])
	body.wish = Vector2.ZERO
	for k in 150:
		game.step(STEP)
	check(not body.machine and body.state == "swim", "too slow: the tiger swims: %s" % body.state)
	body.shift()
	for k in 50:
		body.wish = Vector2(0, -1)
		game.step(STEP)
	check(body.machine and body.fast() > 16.0, "and out again on wheels: %s %.0f" % [body.state, body.fast()])
	# the wide blade goes through everybody
	body.at = Vector3(0, 0, 90)
	body.wish = Vector2.ZERO
	body.speed = Vector3.ZERO
	body.turn = PI
	body._go("ground")
	body.rest = 0.0
	_alone(game, [Vector3(1, 0, 70), Vector3(-1, 0, 50), Vector3(1, 0, 30)])
	game.look_for(Vector3(0, 0, -1))
	game.power(Vector3(0, 0, -1))
	for k in 60:
		game.step(STEP)
	check(game.snowmen[0].away > 0.0 and game.snowmen[1].away > 0.0 and game.snowmen[2].away > 0.0 and game.blades.is_empty(), "one cut, three snowmen")


func _test_anywhere() -> void:
	for seed_ in 16:
		var luck := RandomNumberGenerator.new()
		luck.seed = seed_
		var game := _game()
		var body := game.body
		body.at = Vector3(0, 30, 0)
		_ride(game, seed_ % 2 == 0, ["tiger", "gorilla", "rhino", "shark", "spider", "tiger"][seed_ % 6])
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
			if body.state != "dig" and game.city.inside(body.at + Vector3(0, 1.1, 0), -0.05):
				bad += 1
			if body.at.y < HeroCity.SEA - 0.3 or not body.at.is_finite():
				deep += 1
		check(bad < 25 and deep == 0 and far > 800.0, "seed %d: %d in a wall, %d too deep, %.0f m" % [seed_, bad, deep, far])


func _test_scene() -> void:
	var save := root.get_node("Save")
	var old: Dictionary = save.get("hero")
	save.set("hero", {"found": [], "hero": "captain", "stars": {}, "helps": 0, "gems": HeroBook.CRYSTALS.keys().slice(0, 4), "calls": {"spider": 1, "gorilla": 1}})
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
	# with two robots one chooses a face
	pad.emit_signal("leave_pressed")
	game.gems.assign(HeroBook.CRYSTALS.keys().slice(0, 10))
	pad.set("robots", HeroBook.robots(10))
	for k in 60:
		await process_frame
	pad.emit_signal("robot_pressed")
	check(float(pad.get("robots_open")) > 0.0 and game.calling == "", "the faces unfold")
	pad.emit_signal("robot_chosen", "gorilla")
	for k in 40:
		await process_frame
	check(game.body.robot == "gorilla" and save.get("hero").robot == "gorilla", "the gorilla comes")
	pad.emit_signal("power_pressed")
	for k in 40:
		await process_frame
	pad.emit_signal("robot_pressed")
	for k in 50:
		await process_frame
	check(game.body.machine and float(actor.get("robot").get("shape")) == 1.0, "a truck")
	pad.emit_signal("move_pressed")
	pad.emit_signal("power_pressed")
	for k in 40:
		await process_frame
	pad.emit_signal("leave_pressed")
	for k in 120:
		await process_frame
	check(actor.get("robot") == null and (actor.get("_home") as Array).is_empty(), "and it leaps home")
	scene.queue_free()
	save.set("hero", old)
	await process_frame
