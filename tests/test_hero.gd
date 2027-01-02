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
	_bugs()
	_wave()
	_deeds()
	_rascals()
	_bolt()
	_puff()
	_robo()
	_night()
	_magic()
	_throws()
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
	check(HeroBook.open("captain", 0, 0) and not HeroBook.open("rope", 0, 0) and HeroBook.next(0, 0) == "rope" and HeroBook.next(99, 0) == "bugs" and HeroBook.next(14, 99) == "bolt" and HeroBook.next(99, 99) == "", "heroes open one after another")


## Presses the button (or only holds it) and goes on for so many seconds.
func _run(game: HeroGame, seconds: float, stick := Vector2.ZERO, hold := true, each := Callable()) -> void:
	game.body.wish = stick
	game.body.hold = hold
	for k in int(seconds * 30.0):
		game.step(1.0 / 30.0)
		if each.is_valid():
			each.call()


func _bolt() -> void:
	var game := _new("bolt", Vector3(56, 0.1, 20))
	var body := game.body
	_run(game, 0.3, Vector2.ZERO, false)
	body.look_along(0.0, HeroBody.LEVEL)
	body.tap()
	_run(game, 1.5)
	check(body.fast() > 50.0 and body.state == "ground" and body.at.z > 80.0, "the runner races: %.0f %s %s" % [body.fast(), body.state, body.at])
	# over the bay and on it
	body.at = Vector3(-60, 1.0, 245)
	var wet := [0.0]
	_run(game, 4.0, Vector2(0, 1), true, func() -> void:
		if body.at.z > HeroCity.SHORE + 8.0 and body.state == "ground":
			wet[0] += 1.0 / 30.0)
	check(wet[0] > 1.0, "and runs on the water: %.1f s, %s %s" % [wet[0], body.at, body.state])
	# up a house and over its roof
	game = _new("bolt", Vector3(-28, 0.2, -50))
	body = game.body
	var top := [0.0]
	_run(game, 5.0, Vector2(0, -1), true, func() -> void: top[0] = maxf(top[0], body.at.y))
	check(top[0] > 30.0, "up the star tower it runs: %.0f m" % top[0])
	body = _new("bolt", Vector3(-60, HeroCity.SEA, 330)).body
	body.state = "swim"
	for k in 30:
		body.wish = Vector2(1, 0)
		body.step(1.0 / 30.0)
	check(body.state != "swim", "out of the water by itself: %s" % body.state)


func _puff() -> void:
	var game := _new("puff", Vector3(56, 0.1, 20))
	var body := game.body
	_run(game, 0.3, Vector2.ZERO, false)
	var heard := []
	body.happened.connect(func(what: String, _data: Variant) -> void: heard.append(what))
	body.tap()
	var top := [0.0]
	_run(game, 7.0, Vector2(0, 0.3), true, func() -> void: top[0] = maxf(top[0], body.at.y))
	check(top[0] > 28.0 and heard.count("spring") >= 3, "the ball of fur bounces higher and higher: %.0f m, %d times" % [top[0], heard.count("spring")])
	_run(game, 7.0, Vector2.ZERO, false)
	check(body.state == "ground", "and stands still if one lets go: %s" % body.state)
	body.tap()
	_run(game, 0.6, Vector2.ZERO, false)
	body.tap()
	_run(game, 1.0, Vector2.ZERO, false)
	check("flop" in heard and "pound" in heard and body.at.y > 5.0, "a flop on the belly shakes the street and throws it up again")
	game = _new("puff", Vector3(-28, 0.2, -60))
	top[0] = 0.0
	game.body.tap()
	_run(game, 9.0, Vector2(0, -1), true, func() -> void: top[0] = maxf(top[0], game.body.at.y))
	check(top[0] > 40.0, "no house is too tall for it: %.0f m" % top[0])


func _robo() -> void:
	var game := _new("robo", Vector3(56, 0.1, 20))
	var body := game.body
	_run(game, 0.3, Vector2.ZERO, false)
	body.look_along(0.0, -0.3)
	body.tap()
	_run(game, 0.8)
	var low := body.at.y
	_run(game, 1.6)
	check(body.state == "fly" and body.fast() > 55.0 and body.at.y > low + 15.0, "jets in the boots: %.0f m/s, %.0f m" % [body.fast(), body.at.y])
	_run(game, 2.5, Vector2.ZERO, false)
	var place := body.at
	_run(game, 1.0, Vector2.ZERO, false)
	check(body.at.distance_to(place) < 1.5, "let go, it hangs in the air: %.1f m" % body.at.distance_to(place))


func _night() -> void:
	var game := _new("night", Vector3(56, 0.1, -150))
	var body := game.body
	_run(game, 0.3, Vector2.ZERO, false)
	body.look_along(0.0, HeroBody.LEVEL)
	body.tap()
	_run(game, 1.4, Vector2(0, 1))
	check(body.state == "soar" and body.at.y > 8.0, "off it goes on its feathers: %s %.0f m" % [body.state, body.at.y])
	_run(game, 3.0, Vector2(0, 1))
	check(body.at.y > 18.0, "its wings beat as long as the button is down: %.0f m" % body.at.y)
	body.at = Vector3(56, 90, -200)
	body.speed = Vector3(0, 0, 25)
	body.look_along(0.0, 0.9)
	_run(game, 1.6, Vector2(0, 1), false)
	var fast := body.fast()
	var deep := body.at.y
	check(fast > 42.0, "who dives gets fast: %.0f" % fast)
	body.look_along(0.0, -0.5)
	_run(game, 1.2, Vector2(0, 1), false)
	check(body.at.y > deep + 4.0 and body.fast() < fast, "and up again with it: %.0f -> %.0f m" % [deep, body.at.y])
	body.look_along(0.0, HeroBody.LEVEL)
	body.at.y = 22.0
	_run(game, 30.0, Vector2(0, 1), false, func() -> void:
		if body.at.z > 200.0:
			body.at.z = -200.0)
	check(body.state in ["ground", "swim"], "in the end it lands softly: %s %s" % [body.state, body.at])


func _magic() -> void:
	var game := _new("magic", Vector3(56, 0.1, -150))
	var body := game.body
	_run(game, 0.3, Vector2.ZERO, false)
	body.look_along(0.0, HeroBody.LEVEL)
	var goal := body.portal_goal()
	check(goal.distance_to(body.at) > 30.0, "a portal leads far: %s" % goal)
	body.tap()
	_run(game, 0.3, Vector2.ZERO, false)
	check(body.at.distance_to(goal) < 4.0, "right to its mark: %s %s" % [body.at, goal])
	# a house in the way: onto its roof
	body.at = Vector3(-28, 1.0, -50)
	body.state = "air"
	body.look_along(PI, HeroBody.LEVEL)
	goal = body.portal_goal()
	body.tap()
	_run(game, 0.3, Vector2.ZERO, false)
	check(goal.y > 20.0 and body.at.y > 18.0, "through the wall it goes onto the roof: %.0f m" % body.at.y)
	# at random all over the city: never inside a house
	var dice := RandomNumberGenerator.new()
	dice.seed = 5
	var stuck := 0
	for k in 160:
		body.look_along(dice.randf() * TAU, dice.randf_range(-0.6, 0.7))
		body.tap()
		_run(game, 0.5, Vector2.ZERO, k % 3 == 0)
		if game.city.inside(body.at + Vector3(0, 1.0, 0), -0.2):
			stuck += 1
	check(stuck == 0, "no portal opens inside a house: %d" % stuck)


## Every power of the later heroes hits something, and nothing it throws stays in the air.
func _throws() -> void:
	for hero: String in ["bolt", "puff", "robo", "night", "magic"]:
		var game := _new(hero, Vector3(56, 0.1, 20))
		var body := game.body
		for k in 5:
			game.snowmen[k].at = Vector3(56 + (k % 2) * 3.0, 0.1, 42 + 7 * k)
			game.snowmen[k].away = 0.0
		_run(game, 0.3, Vector2.ZERO, false)
		body.look_along(0.0, HeroBody.LEVEL)
		game.look_for(Vector3(0, 0, 1))
		check(game.aim != Vector3.INF, "%s sees a snowman" % hero)
		check(game.power(Vector3(0, 0, 1)), "%s has a power" % hero)
		_run(game, 4.0, Vector2.ZERO, false)
		var gone := 0
		for k in 5:
			gone += 1 if game.snowmen[k].away > 0.0 or game.snowmen[k].at.x < 50.0 else 0
		check(gone >= (1 if hero == "magic" else 3), "%s hits them: %d" % [hero, gone])
		game.aim = Vector3.INF
		game._aim = []
		game.aims_at = ""
		body.rest = 0.0
		game.power(Vector3(0.8, 0.1, 0.5).normalized())
		_run(game, 5.0, Vector2.ZERO, false)
		check(game.boulders.is_empty() and game.hauls.is_empty() and game.rockets.is_empty() and game.blades.is_empty(), "%s: everything comes down again" % hero)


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
	body.look_along(PI, -0.9)
	for i in 45:
		game.step(1.0 / 30.0)
	check(body.state == "fly" and body.at.y > 20.0 and body.at.z < 20.0, "the button alone flies where the eye looks, up: %s" % body.at)
	# exactly along the eye, up, down and level
	for steep: float in [-0.8, -0.3, HeroBody.LEVEL, 0.17, 0.6]:
		body.at = Vector3(112, 150, 200)
		body.speed = Vector3.ZERO
		body.look_along(PI / 2.0 + 0.4, steep)
		body.wish = Vector2(sin(body.view), cos(body.view))
		for i in 40:
			game.step(1.0 / 30.0)
		check(body.speed.normalized().dot(body.ahead()) > 0.99 and body.fast() > 30.0, "flies along the eye (%.2f): %s" % [steep, body.speed])
		check(steep > 0.2 or steep < 0.0 or absf(body.speed.y) < 0.5, "and level when it looks level: %.2f" % body.speed.y)
	# sideways it stays level
	body.at = Vector3(112, 150, 200)
	body.hold = false
	body.look_along(PI, -0.8)
	body.wish = Vector2(1, 0)
	for i in 40:
		game.step(1.0 / 30.0)
	check(absf(body.speed.y) < 1.0 and body.speed.x > 20.0, "sideways is level: %s" % body.speed)
	body.look_along(PI, HeroBody.LEVEL)
	body.at = Vector3(0, 25, 20)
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
				body.look_along(luck.randf() * TAU, luck.randf_range(-1.2, 1.2))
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
	check(ropes[0] >= 4, "rope after rope: %d" % ropes[0])
	print("swing: ", body.at, " ropes ", ropes[0], " low ", low, " high ", high)
	check(low > 1.0 and high < 75.0 and on_ground == 0, "between the ground and the sky: %.1f to %.1f" % [low, high])
	# the arcs are long, and where the eye looks is where it goes
	game = _new("rope", Vector3(-112, 0.0, 250))
	var who := game.body
	who.look_along(PI, HeroBody.LEVEL)
	who.turn = PI
	who.tap()
	who.hold = true
	var arcs: Array[float] = []
	var begun := [Vector3.ZERO]
	var flat := [99.0]
	who.happened.connect(func(what: String, data: Variant) -> void:
		if what == "rope":
			begun[0] = who.at
			var cord: Vector3 = data - who.at
			flat[0] = minf(flat[0], rad_to_deg(asin(cord.y / cord.length())))
			check(cord.y / cord.length() < 0.9 and cord.dot(who.front()) > 8.0, "the rope goes forward, not up: %s" % cord)
		elif what == "unrope":
			arcs.append(Vector2(who.at.x - begun[0].x, who.at.z - begun[0].z).length()))
	for i in 360:
		if who.at.z < 40.0:
			who.look_along(PI / 2.0, HeroBody.LEVEL)
		game.step(1.0 / 30.0)
	check(arcs.size() >= 3 and arcs.min() > 25.0 and arcs.filter(func(far: float) -> bool: return far > 70.0).size() >= 2, "long swings: %s" % [arcs])
	check(who.at.x > -40.0, "it turns with the eye: %s" % who.at)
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
	body.look_along(0.0, -0.6)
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
			body.view = atan2(to.x, to.z)
			body.rise = atan2(to.y, Vector2(to.x, to.z).length())
			body.wish = Vector2(to.x, to.z).normalized()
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


func _bugs() -> void:
	var game := _new("bugs", Vector3(0, 0.18, 32))
	var body := game.body
	body.wish = Vector2(0, 1)
	for i in 30:
		game.step(1.0 / 30.0)
	check(body.at.z > 48.0 and body.fast() > 20.0 and body.state == "ground", "the beetle gallops: %s" % body.at)
	# into a house: up the wall and onto the roof
	body.at = Vector3(-10.0 - 28.0, 0.18, 54.0)
	body.wish = Vector2(0, 1)
	var climbed := false
	var high := 0.0
	for i in 240:
		game.step(1.0 / 30.0)
		climbed = climbed or body.state == "wall"
		high = maxf(high, body.at.y)
	check(climbed and high > 8.0, "it runs up walls: %.1f" % high)
	body.at = Vector3(0, 0.18, 32)
	body.speed = Vector3.ZERO
	body._go("ground")
	body.tap()
	body.hold = true
	body.wish = Vector2.ZERO
	body.look_along(PI, -0.7)
	for i in 30:
		game.step(1.0 / 30.0)
	check(body.state == "fly" and body.at.y > 11.0, "and flies: %s" % body.at)
	body.hold = false
	# over the water it opens the wings by itself
	body.at = Vector3(-110, 3, 325)
	body.speed = Vector3.ZERO
	body.wish = Vector2.ZERO
	body._go("air")
	for i in 40:
		game.step(1.0 / 30.0)
	check(body.state == "fly", "never swims: %s" % body.state)
	# bees: snowmen near by fall, one after another, and coins are fetched
	game = _new("bugs", game.snowmen[0].at + Vector3(0, 0.2, 9))
	game.body.at = game.snowmen[0].at + Vector3(0, 0.2, 9)
	var got := [0, 0]
	game.smashed.connect(func(_at: Vector3, how: String) -> void: got[0] += 1 if how == "bees" else 0)
	game.coin.connect(func(_k: int) -> void: got[1] += 1)
	game.look_for(Vector3(0, 0, -1))
	check(game.power(Vector3(0, 0, -1)) and game.bees.size() == HeroGame.BEES, "a swarm flies out")
	for i in 150:
		game.step(1.0 / 30.0)
	check(got[0] >= 1, "the bees find a snowman: %s" % [got])
	check(game.bees.is_empty(), "and go home")


func _wave() -> void:
	var game := _new("wave", Vector3(0, 0.18, 56))
	var body := game.body
	body.turn = PI / 2.0
	body.tap()
	body.wish = Vector2(1, 0)
	for i in 60:
		game.step(1.0 / 30.0)
	check(body.state == "surf" and body.at.x > 35.0 and body.at.y > 2.0 and body.at.y < 8.0, "the wave runs along the street: %s" % body.at)
	body.hold = true
	body.wish = Vector2.ZERO
	for i in 75:
		game.step(1.0 / 30.0)
	check(body.at.y > 19.0, "it grows as high as a house: %.1f" % body.at.y)
	body.hold = false
	for i in 120:
		game.step(1.0 / 30.0)
	check(body.at.y < 6.0 + body.foot, "and sinks again: %.1f" % body.at.y)
	body.down = true
	for i in 90:
		game.step(1.0 / 30.0)
		if body.state == "ground":
			break
	check(body.state == "ground", "down he gets off: %s %s" % [body.state, body.at])
	body.down = false
	# through the whole city: never stuck in a house
	body.at = Vector3(-200, 0.3, 20)
	body.turn = PI / 2.0
	body.tap()
	body.wish = Vector2(1, 0.1)
	var stuck := 0
	for i in 420:
		var old := body.at
		game.step(1.0 / 30.0)
		stuck = stuck + 1 if body.at.distance_to(old) < 0.1 else 0
		check(stuck < 20 and not game.city.inside(body.at + Vector3(0, 1.0, 0)), "the wave is in the open") if stuck >= 20 or i % 60 == 0 else null
	check(body.at.x > 60.0, "over the houses: %s" % body.at)
	# the sea
	body.at = Vector3(-110, 1, 325)
	for i in 30:
		game.step(1.0 / 30.0)
	check(body.state == "surf" and body.at.y > HeroCity.SEA + 1.0, "and over the sea")
	# water
	game.body.at = game.snowmen[3].at + Vector3(0, 0.1, 12)
	game.body.speed = Vector3.ZERO
	game.body.rest = 0.0
	var got := [0]
	game.smashed.connect(func(_at: Vector3, how: String) -> void: got[0] += 1 if how == "water" else 0)
	game.look_for(Vector3(0, 0, -1))
	game.power((game.snowmen[3].at - game.body.at).normalized())
	check(got[0] >= 1, "a stream of water washes a snowman away")


func _find(game: HeroGame, kind: String) -> HeroDeeds.Deed:
	for deed in game.deeds.deeds:
		if deed.kind == kind and deed.state == "wait":
			return deed
	return null


func _deeds() -> void:
	# whatever comes up can be reached
	for seed_ in 12:
		var game := HeroGame.new([], seed_ + 1, seed_)
		check(game.deeds.deeds.size() == HeroDeeds.AT_ONCE, "somebody needs help: %d" % game.deeds.deeds.size()) if seed_ == 0 else null
		for deed in game.deeds.deeds:
			for at: Vector3 in ([deed.at, deed.goal] if deed.kind in ["balloon", "granny"] else [deed.goal] if deed.kind == "kitten" else deed.flames if deed.kind == "fire" else []):
				check(not game.city.inside(at + Vector3(0, 1.0, 0), 0.2), "%s in the open: %s" % [deed.kind, at])
			if deed.kind == "kitten":
				check(deed.at.y > 2.5, "the kitten sits high: %s" % deed.at)
	var game := HeroGame.new([], 5, 0)
	var seen := {}
	var flames := [0]
	game.deeds.flame_out.connect(func(_at: Vector3) -> void: flames[0] += 1)
	for round_ in 12:
		var deed := game.deeds.nearest()
		if deed == null:
			break
		seen[deed.kind] = true
		var helps := game.deeds.helps
		match deed.kind:
			"kitten", "balloon", "granny":
				game.body.at = deed.at
				game.step(0.03)
				check(game.deeds.with_me == deed and deed.state == "with", "%s is taken along" % deed.kind)
				check(game.deeds.nearest() == deed and game.deeds.spot(deed).distance_to(deed.goal) < 4.0, "and the way home is shown")
				game.body.at = deed.goal
				game.step(0.03)
			"fire":
				var count := deed.flames.size()
				game.body.change("wave")
				game.body.at = deed.flames[0] + Vector3(8, 1, 0)
				for k in 12:
					game.body.at = deed.at + Vector3(0, 2, 10)
					game.body.rest = 0.0
					game.look_for(Vector3(0, -0.1, -1))
					game.power((deed.at - game.body.at).normalized())
					game.step(0.03)
					if deed.state == "done":
						break
					for n in count:
						if deed.heat[n] >= 1.0:
							game.deeds.strike(deed.flames[n], 1.0, "water")
							break
				check(deed.burning() == 0 and flames[0] >= count, "the fire is out")
			"gang":
				for who in deed.gang:
					for k in 2:
						who.safe = 0.0
						game.deeds.hit(who, "dash")
				game.step(0.03)
		check(game.deeds.helps == helps + 1 and deed.state == "done", "%s: one more good deed" % deed.kind)
		game.body.at = Vector3(0, 0.2, 32)
		game.body.speed = Vector3.ZERO
		for i in 400:
			game.step(1.0 / 30.0)
			if deed not in game.deeds.deeds and game.deeds.deeds.size() == HeroDeeds.AT_ONCE:
				break
		check(not deed in game.deeds.deeds and game.deeds.deeds.size() == HeroDeeds.AT_ONCE, "somebody else calls")
	check(seen.size() >= 4, "all sorts of deeds: %s" % [seen.keys()])


func _rascals() -> void:
	var game := HeroGame.new([], 2, 1)
	var gang := _find(game, "gang")
	check(gang != null and gang.gang.size() >= 3, "a gang")
	if gang == null:
		return
	var came := [0, 0, 0]
	game.deeds.threw.connect(func(_from: Vector3) -> void: came[0] += 1)
	game.deeds.splat.connect(func(_at: Vector3, _on: bool) -> void: came[1] += 1)
	game.deeds.beaten.connect(func(_who: HeroDeeds.Rascal, _how: String) -> void: came[2] += 1)
	var inside := 0
	game.body.at = gang.at + Vector3(0, 30, 0)
	game.body.hero = "captain"
	game.body._go("fly")
	for i in 600:
		game.step(1.0 / 30.0)
		for who in gang.gang:
			inside += 1 if game.city.inside(who.middle(), -0.2) else 0
	check(inside < 60, "rascals run in the open: %d" % inside)
	# a hero flies at one that runs away
	var first: HeroDeeds.Rascal = gang.busy()[0]
	for tries in 12:
		if first.state != "busy":
			break
		var way := Vector3(sin(first.turn), 0, cos(first.turn))
		game.body.at = first.at - way * 14.0 + Vector3(0, 6, 0)
		game.body._go("fly")
		game.body.rest = 0.0
		game.look_for((first.middle() - game.body.at).normalized())
		game.power((first.middle() - game.body.at).normalized())
		for i in 20:
			game.step(1.0 / 30.0)
	check(first.state != "busy" and came[2] >= 1, "caught: %s %s" % [first.kind, first.state])
	check(came[1] >= came[0] - 2, "every snowball ends somewhere: %s" % [came])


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
	# the thumb on the big button slides up: the view goes up, and the hero with it
	var look := InputEventScreenDrag.new()
	look.index = 1
	look.position = other.position
	look.relative = Vector2(0, -250)
	root.push_input(look, true)
	for i in 60:
		await process_frame
	check(game.body.state == "fly" and game.body.at.y > 15.0 and game.body.at.z < from.z - 15.0, "two fingers: it flies up and north: %s %s" % [game.body.state, game.body.at])
	check(pad.spot != Vector2.INF and Rect2(Vector2.ZERO, pad.size).has_point(pad.spot), "a ring shows where to: %s" % pad.spot)
	pad.call("let_go")
	var purse: int = save.get("coins")
	scene.call("_earn", 5, game.body.at)
	check(int(save.get("coins")) == purse + 5, "the number of coins is true at once")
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
	game.deeds.helps = 50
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
	# one good deed on the screen too
	var helps: int = save.get("hero").helps
	game.deeds.with_me = null
	game.deeds._next = HeroDeeds.KINDS.find("balloon")
	game.deeds._begin(60.0, 260.0)
	for deed: HeroDeeds.Deed in game.deeds.deeds.slice(-1):
		if deed.kind == "balloon" and deed.state == "wait":
			game.body.at = deed.at
			await process_frame
			await process_frame
			check(game.deeds.with_me == deed, "the balloon is taken")
			game.body.at = deed.goal
			await process_frame
			await process_frame
	check(save.get("hero").helps == 51, "a good deed is saved: %s" % save.get("hero").helps)
	save.call("load_game")
	check(save.get("hero").helps > 0, "and read again")
	check(save.get("hero").stars.get("park") == 3, "and read again")
