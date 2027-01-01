extends "res://tests/test_base.gd"
## The Kraken (sea_kraken.gd): it wakes, plays its pranks, gets dizzy, lifts the ship, gives high fives and comes when it is called.

const STEP := 1.0 / 30.0


func run() -> void:
	_wakes()
	_pranks()
	_lift()
	_battle()
	_call()
	await _on_screen()


func _trip(ship := "galleon", far := 40.0, seed_ := 3) -> SeaVoyage:
	var trip := SeaVoyage.new(ship, ["kaniek", "chef", "pirate"], {"at": [60.0, 200.0, 0.0]}, seed_)
	trip.storm.waits = 9999.0
	trip.rivals.clear()
	trip.things.clear()
	trip.me.at = trip.kraken.at + Vector2(0, -far)
	trip.me.sail = 0.0
	return trip


func _run(trip: SeaVoyage, long: float) -> void:
	for i in int(long / STEP):
		trip.step(STEP)


func _wakes() -> void:
	for den: Vector2 in SeaKraken.DENS:
		check(float(_trip().shore.off(den, 40.0).far) > 20.0, "its home is in open water")
	var trip := _trip("galleon", 90.0)
	_run(trip, 2.0)
	check(trip.kraken.state == "den" and not trip.busy(), "it sleeps while nobody comes near")
	check(trip.marks().any(func(one: Dictionary) -> bool: return one.kind == "kraken"), "it is on the map")
	trip.me.at = trip.kraken.at + Vector2(0, -40)
	_run(trip, 4.0)
	check(trip.kraken.state == "fight" and trip.busy() and trip.storm.power > 0.2, "near it the storm begins")
	trip.me.at += Vector2(0, -200)
	_run(trip, 0.2)
	check(trip.kraken.state == "away" and not trip.busy(), "whoever sails away has peace")
	trip.step(STEP)
	check(trip.storm.state != "kraken", "and the storm ends")


func _pranks() -> void:
	for what: String in ["slap", "slaps", "ink", "wave", "barrel"]:
		var trip := _trip()
		_run(trip, 4.0)
		var beast := trip.kraken
		beast._next = 99.0
		beast.pranks.clear()
		trip.me.snow = 0.0
		var heard: Array[String] = []
		beast.happened.connect(func(name_: String, _at: Vector2, _arm: int) -> void: heard.append(name_))
		beast.prank(trip, what)
		_run(trip, 7.0)
		print("%s: %s, snow %.1f of %.1f" % [what, heard, trip.me.snow, trip.me.holds])
		check(beast.pranks.is_empty(), "%s comes to an end" % what)
		check(not heard.is_empty() and trip.me.snow < trip.me.holds * 0.6, "%s does something, but never too much" % what)
	# an arm in the air gives way
	var trip := _trip()
	_run(trip, 4.0)
	var beast := trip.kraken
	beast._next = 99.0
	beast.pranks.clear()
	beast.prank(trip, "slap")
	_run(trip, 0.8)
	var k: int = beast.pranks[0].arm
	var saved := [false]
	beast.happened.connect(func(name_: String, _at: Vector2, _arm: int) -> void: saved[0] = saved[0] or name_ == "saved")
	beast._on_arm(trip, k, 99.0)
	check(saved[0] and beast.arms[k].state == "out" and beast.pranks.is_empty(), "whoever hits the arm in time is safe")


func _lift() -> void:
	var trip := _trip()
	_run(trip, 4.0)
	trip.me.snow = trip.me.holds
	trip.kraken._after(trip, true, 1.0)
	check(trip.kraken.state == "lift", "a white ship is lifted")
	_run(trip, 2.0)
	check(trip.me.lift > 5.0, "high over the water")
	_run(trip, 4.0)
	check(trip.kraken.state in ["fight", "dizzy"] and trip.me.lift == 0.0 and trip.me.snow < trip.me.holds * 0.5, "and put down again, clean")


func _battle() -> void:
	for ship: String in ["boat", "galleon", "royal"]:
		for skill: float in [0.05, 0.3]:
			var trip := _trip(ship, 40.0, 5)
			var heard := {}
			trip.kraken.happened.connect(func(name_: String, _at: Vector2, _arm: int) -> void: heard[name_] = int(heard.get(name_, 0)) + 1)
			trip.mate = true
			var time := 0.0
			while not heard.has("bye") and time < 400.0:
				time += STEP
				trip.course = trip.kraken.at + (trip.me.at - trip.kraken.at).normalized().rotated(0.6) * 30.0
				if trip.me.loaded >= 1.0 and trip.random.randf() < skill:
					trip.fire()
				trip.step(STEP)
			print("%s skill %.2f: %.0f s %s" % [ship, skill, time, heard])
			check(heard.get("friend", 0) == 1 and heard.get("five", 0) == SeaKraken.FIVES, "the %s ends as its friend with eight high fives" % ship)
			check(time > 40.0 and time < 210.0, "not too short and not too long")
			check(not trip.paused and trip.kraken.state == "away" and trip.kraken.wins == 1, "then everybody sails on")


func _call() -> void:
	check(SeaAmmo.after("bubble", false) == "ball", "a stranger does not come")
	check(SeaAmmo.after("bubble", true) == "kraken" and SeaAmmo.after("kraken", true) == "ball", "a friend does")
	var trip := SeaVoyage.new("galleon", ["kaniek", "chef", "pirate"], {"at": [60.0, 200.0, 0.0]}, 3)
	trip.storm.waits = 9999.0
	var foe := trip.rivals[0]
	trip.rivals = [foe] as Array[SeaShip]
	trip.me.at = Vector2(60, 200)
	trip.me.sail = 0.0
	foe.at = Vector2(88, 200)
	foe.home = foe.at
	foe.goal = foe.at
	trip.me.ammo = "kraken"
	trip.me.loaded = 1.0
	trip.kraken.state = "away"  # not at home
	trip.kraken.waits = 99.0
	trip.fire()
	check(trip.shots.size() == 1, "one arm for one call")
	_run(trip, 2.0)
	print("called: snow %.1f, shots %s, foe %s" % [foe.snow, trip.shots, foe.at])
	check(foe.snow > 2.0, "its arm slaps the other ship")


func _on_screen() -> void:
	var save := root.get_node("Save")
	save.path = "user://test_sea_kraken.json"
	save.penguins.assign(["kaniek", "chef", "pirate", "blue"])
	save.coins = 0
	save.sea.ships = ["galleon"]
	save.sea.ship = "galleon"
	save.sea.kraken = 0
	save.sea.ammo = "kraken"
	save.sea.looks = []
	save.sea.voyage = {"at": [40.0, 180.0, 0.0], "level": 0.0}
	change_scene_to_file("res://scenes/sea.tscn")
	await process_frame
	await process_frame
	var game := current_scene
	check(game.voyage != null, "the sea opens")
	game.start()
	game.voyage.storm.waits = 9999.0
	for rival: SeaShip in game.voyage.rivals:
		rival.at += Vector2(0, -400)
		rival.home = rival.at
	var me: SeaShip = game.voyage.me
	var beast: SeaKraken = game.voyage.kraken
	me.ammo = "ball"
	me.at = beast.at + Vector2(-10, -38)
	for what: String in ["rod", "nest", "below", "gun", "fly", "deck"]:  # wherever one is when it comes and when it has had enough
		beast.state = "den"
		beast.at = beast.DENS[beast.den]
		me.at = beast.at + Vector2(-10, -38)
		if what == "rod":
			game.state = "deck"
			game._start_fishing() if game.has_method("_start_fishing") else null
			game.state = "sail"
		elif what == "below":
			game.press("steps")
			game._go_below()
			await _frames(20)
			check(beast.state == "den" and game.state == "below", "it does not disturb us below the deck")
			game._come_up()
		await _frames(20)
		check(beast.state == "rise" and game.state != "below", "it wakes up beside us")
		beast.time = 99.0
		await _frames(8)
		for prank: String in ["slap", "ink", "wave"]:
			beast.prank(game.voyage, prank)
		await _frames(60)
		match what:
			"nest":
				game.press("steps") if game.state == "sail" else null
				game.press("ladder")
			"gun":
				game.press("steps") if game.state == "sail" else null
				game._take_gun()
			"fly":
				if game.state == "sail":
					game.press("steps")
				game._take_gun()
				game.press("fly")
		me.loaded = 1.0
		me.snow = 0.0
		game.voyage.fire()
		await _frames(30)
		beast.round_ = 2
		if beast.state == "lift":
			beast.state = "fight"
			me.lift = 0.0
		beast._on_head(game.voyage, 999.0)
		check(game.state == "five" and game.voyage.paused, "from %s to the high fives" % what)
		await _frames(95)
		for i in 9:
			beast.five()
			await _frames(3)
		await _frames(115)
		check(game.state == "sail" and not game.voyage.paused and beast.state == "away", "and back to the wheel")
		me.ammo = "ball"
	check(save.sea.kraken == 6 and save.sea.ammo == "kraken" and save.has_sea_look("figure", "kraken"), "friends for ever: it is saved")
	check(save.coins >= SeaKraken.FIRST_COINS + 5 * SeaKraken.COINS, "and there is a lot of gold")
	# calling it
	game.state = "deck"
	for i in 6:
		game.press("ammo_ball")
		me.loaded = 1.0
		game.press("cannon")
		await _frames(20)
	await _frames(100)
	# leaving in the middle of the high fives costs nothing
	beast.state = "den"
	me.at = beast.at + Vector2(-10, -38)
	await _frames(10)
	beast.round_ = 2
	beast.state = "fight"
	beast._on_head(game.voyage, 999.0)
	await _frames(20)
	game.go_back()
	await _frames(20)
	check(save.sea.kraken == 7, "going home in between is fine")


func _frames(count: int) -> void:
	for i in count:
		await process_frame
