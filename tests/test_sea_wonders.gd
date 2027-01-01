extends "res://tests/test_base.gd"
## Surprises of the sea (sea_wonders.gd) and pirate fame: dolphins, the rainbow and the whirlpool come, play with the ship and let it go; medals never end.

const STEP := 1.0 / 30.0


func run() -> void:
	_come()
	_whirl()
	_rainbow()
	_dolphins()
	_fame()
	await _on_screen()


func _trip(ship := "galleon", seed_ := 3) -> SeaVoyage:
	var trip := SeaVoyage.new(ship, ["kaniek", "chef", "pirate"], {"at": [-60.0, 200.0, 1.2]}, seed_)
	trip.storm.waits = 9999.0
	trip.kraken.state = "away"
	trip.kraken.waits = 99999.0
	trip.rivals.clear()
	trip.things.clear()
	trip.wonders.waits = 9999.0
	trip.me.sail = 1.0
	return trip


func _count(trip: SeaVoyage) -> Dictionary:
	var out := {"coins": 0}
	trip.picked.connect(func(thing: Dictionary) -> void: out.coins += int(thing.coins))
	trip.wonders.happened.connect(func(what: String, _at: Vector2, _n: int) -> void: out[what] = int(out.get(what, 0)) + 1)
	return out


## Sails to the surprise and through it; returns seconds of the play.
func _play(trip: SeaVoyage) -> float:
	var wonders := trip.wonders
	var long := 0.0
	for i in 3000:
		if wonders.state == "there":
			trip.me.head_for(wonders.at)
		elif wonders.leading() and not wonders.hoops.is_empty():
			trip.me.head_for(wonders.hoops[0].at)
		if wonders.state == "ride":
			long += STEP
		trip.storm.clock += STEP
		trip.things.clear()
		trip.step(STEP)
		if wonders.state == "end":
			break
	return long


func _come() -> void:
	var kinds := {}
	for k in 3:
		var trip := _trip("sloop", 5 + k)
		trip.wonders.waits = 1.0
		for i in 900:
			trip.step(STEP)
			if trip.wonders.state == "there":
				break
		check(trip.wonders.state == "there", "a surprise comes by itself")
		check(trip.marks().any(func(one: Dictionary) -> bool: return one.kind == trip.wonders.kind), "it is on the map")
		check(float(trip.shore.off(trip.wonders.at, 20.0).far) >= 15.0, "it is in open water")
		kinds[trip.wonders.kind] = true
	check(kinds.has("dolphins"), "the dolphins are the first")
	var trip := _trip()
	var seen: Array[String] = []
	for k in 6:
		trip.me.at = Vector2(-60, 200)
		if trip.wonders.begin(trip, trip.wonders._order[0]):
			seen.append(trip.wonders.kind)
	check(seen.size() == 6 and seen.count("whirl") == 2 and seen.count("rainbow") == 2, "every one comes again and again: %s" % [seen])
	trip.wonders.state = "away"
	trip.wonders.waits = 0.5
	trip.storm.begin(trip.me)
	for i in 90:
		trip.step(STEP)
	check(trip.wonders.state == "away", "nothing comes in a storm")


func _whirl() -> void:
	for ship: String in ["boat", "galleon", "airship"]:
		var trip := _trip(ship)
		check(trip.wonders.begin(trip, "whirl"), "there is room for a whirlpool")
		var out := _count(trip)
		var deep := 0.0
		trip.wonders.happened.connect(func(what: String, _at: Vector2, _n: int) -> void:
			if what == "down":
				deep = SeaWaves.whirl.w)
		var from := trip.wonders.at
		var long := _play(trip)
		check(long > 6.0 and long < 13.0, "%s: the whirlpool takes some seconds: %.1f" % [ship, long])
		check(out.has("down") and out.has("shot") and out.has("splash"), "down, out and back on the water")
		check(out.coins >= SeaWonders.GOLD * SeaWonders.GOLD_COINS, "all coins: %d" % out.coins)
		check(not trip.paused and is_nan(trip.me.high) and is_nan(trip.me.steep) and trip.me.air == 0.0, "the ship sails again")
		check(trip.me.at.distance_to(from) > 40.0 and float(trip.shore.off(trip.me.at, 12.0).far) > 7.0, "far from it in open water")
	check(absf(SeaWaves.whirl.w) < 0.01, "the hole is closed")


func _rainbow() -> void:
	for ship: String in ["boat", "galleon", "airship"]:
		var trip := _trip(ship)
		check(trip.wonders.begin(trip, "rainbow"), "there is room for a rainbow")
		var top := [0.0]
		trip.wonders.happened.connect(func(what: String, _at: Vector2, _n: int) -> void:
			if what == "top":
				top[0] = trip.me.high)
		var out := _count(trip)
		var long := _play(trip)
		check(long > 3.0 and long < 12.0, "%s: over the rainbow: %.1f s" % [ship, long])
		check(top[0] > SeaWonders.HIGH - 2.0, "the ship is on top of it")
		check(out.coins == SeaWonders.GOLD * SeaWonders.GOLD_COINS, "all coins: %d" % out.coins)
		check(not trip.paused and is_nan(trip.me.high) and is_nan(trip.me.steep), "the ship sails again")
	# from the other side
	var trip := _trip()
	trip.wonders.begin(trip, "rainbow")
	var foot: Vector2 = trip.wonders.at + trip.wonders.way * SeaWonders.LONG
	var way := trip.wonders.way
	trip.me.at = foot
	trip.step(STEP)
	check(trip.wonders.riding() and trip.wonders.way.is_equal_approx(-way), "both feet are an entrance")


func _dolphins() -> void:
	for ship: String in ["boat", "galleon", "royal"]:
		var trip := _trip(ship)
		check(trip.wonders.begin(trip, "dolphins"), "there is room for dolphins")
		var out := _count(trip)
		var long := _play(trip)
		check(int(out.get("hoop", 0)) >= SeaWonders.HOOPS - 2, "%s: through nearly all rings: %s" % [ship, out.get("hoop", 0)])
		check(out.has("leap") and long < 50.0, "they jump in the end: %.1f s" % long)
	# nobody steers: new rings in front of the bow, and it ends all the same
	var trip := _trip()
	trip.me.at = Vector2(-60, 200)
	trip.wonders.begin(trip, "dolphins")
	trip.me.at = trip.wonders.at
	trip.step(STEP)
	check(trip.wonders.leading(), "they lead")
	trip.me.sail = 0.0
	for i in 6000:
		trip.step(STEP)
		if not trip.wonders.leading():
			break
	check(not trip.wonders.leading(), "they do not wait for ever")


func _fame() -> void:
	var save: Node = root.get_node("Save")
	save.sea = save._known_sea({"fame": 4})
	check(save.sea_rank().rank == 1 and save.next_medal().is_empty(), "nothing yet")
	save.add_sea_fame("quest")
	var gives: Dictionary = save.next_medal()
	check(gives.get("foam") == "bubbles" and gives.rank == 2 and save.sea_foam() == "bubbles", "the first medal brings bubbles")
	check(save.next_medal().is_empty(), "each medal once")
	save.sea.fame = 5000
	var many := 0
	while not save.next_medal().is_empty():
		many += 1
	check(many > 100 and int(save.sea.medal) == int(save.sea_rank().rank), "it never ends: %d" % many)
	for rank in range(2, 60):
		var what: Dictionary = Catalog.sea_rank_gives(rank)
		check(what.size() == 1, "every medal brings something")
	var kept: Dictionary = save._known_sea(JSON.parse_string(JSON.stringify(save.sea)))
	check(kept.fame == 5000 and kept.medal == save.sea.medal and kept.foam == save.sea.foam, "it is kept")
	var bad: Dictionary = save._known_sea({"fame": "x", "medal": 70, "foam": "gold"})
	check(bad.fame == 0 and bad.medal == 1 and bad.foam == "", "nonsense in the file")
	for id: String in Catalog.SEA_FOAMS:
		check(FloeSparks.SMOKES.has("smoke_" + id) and ResourceLoader.exists("res://assets/ui/smoke_%s.png" % id), "picture of " + id)
	save.sea = save._known_sea(null)


func _on_screen() -> void:
	var save: Node = root.get_node("Save")
	save.path = "user://test_wonders.json"
	save.sea.ships = ["sloop"]
	save.sea.ship = "sloop"
	save.sea.voyage = {"at": [-60.0, 200.0, 1.2], "level": 0.0}
	save.sea.fame = 4
	change_scene_to_file("res://scenes/sea.tscn")
	await process_frame
	await process_frame
	var game: Node = current_scene
	game.hud.open_fame()
	await process_frame
	check(game.hud.window_open(), "the window of fame")
	game.hud.close_window()
	await process_frame
	game.start()
	var trip: SeaVoyage = game.voyage
	trip.rivals.clear()
	trip.kraken.state = "away"
	trip.kraken.waits = 99999.0
	trip.storm.waits = 99999.0
	for what: String in ["whirl", "rainbow", "dolphins"]:
		trip.me.at = Vector2(-60, 200)
		trip.wonders.begin(trip, what)
		trip.me.at = trip.wonders.at
		for i in 1500:
			if trip.wonders.leading() and not trip.wonders.hoops.is_empty():
				trip.me.at = trip.me.at.lerp(trip.wonders.hoops[0].at, 0.05)
			await process_frame
			if trip.wonders.state == "end":
				break
		check(trip.wonders.state == "end", what + " on the screen")
		for i in 20:
			await process_frame
	check(save.sea.fame >= 10, "fame for all three: %d" % save.sea.fame)
	for i in 200:
		await process_frame
	check(save.sea.medal >= 2, "a new medal was shown")
	# home in the middle of a ride
	trip.me.at = Vector2(-60, 200)
	trip.wonders.begin(trip, "rainbow")
	trip.me.at = trip.wonders.at
	for i in 30:
		await process_frame
	game._launch()
	for i in 10:
		await process_frame
	check(not game.voyage.paused and is_nan(game.voyage.me.high), "a new voyage starts on the water")
