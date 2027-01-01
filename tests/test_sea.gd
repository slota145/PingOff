extends "res://tests/test_base.gd"
## The open sea: the chart, sailing, battles, treasures, jobs, the save and the thumbs on the screen.

const STEP := 1.0 / 30.0


func run() -> void:
	_things_there()
	_chart()
	_sailing()
	_storm()
	_ways()
	_battle()
	_losing()
	_finding()
	_jobs()
	_crew()
	_ashore()
	_below()
	_saved()
	await _on_screen()


func _trip(ship := "boat", state := {}, seed_ := 3) -> SeaVoyage:
	var trip := SeaVoyage.new(ship, ["kaniek", "chef", "pirate"], state, seed_)
	trip.kraken.state = "away"  # not at home
	trip.kraken.waits = 99999.0
	return trip


func _go(trip: SeaVoyage, seconds: float) -> void:
	for i in int(seconds / STEP):
		trip.step(STEP)


## Nobody else is there.
func _alone(trip: SeaVoyage) -> void:
	trip.rivals.clear()


func _things_there() -> void:
	check(Catalog.game_open("sea"), "the sea is in the list of games")
	var all := true
	for id: String in Catalog.SHIPS:
		all = all and SeaKit.has("ship_" + id) and SeaShip.OWN.has(id) and ResourceLoader.exists("res://assets/ui/sea_ship_%s.png" % id) and tr("SHIP_" + id.to_upper()) != "SHIP_" + id.to_upper()
	check(all, "every ship has a model, numbers, a picture and a name")
	all = true
	for id: String in SeaShip.RIVALS:
		var small: bool = SeaShip.RIVALS[id].has("small")
		all = all and SeaKit.has(id if small else "rival_" + id) and not SeaKit.written("creatures" if small else "rivals", id if small else "rival_" + id).is_empty()
	check(all, "every rival has a model")
	all = true
	for id: String in Catalog.RARITY:
		all = all and SeaCrew.JOBS.has(id)
	check(all and SeaCrew.JOBS.size() == Catalog.RARITY.size(), "every penguin has a job on board")
	all = true
	for job: String in SeaCrew.ICONS:
		all = all and ResourceLoader.exists("res://assets/ui/sea_%s.png" % SeaCrew.ICONS[job])
	check(all, "every job has a picture")
	all = true
	for id: String in Catalog.SHIPS:
		var deck := SeaDeck.new(SeaKit.written("ships", id).walk)
		var spots: Dictionary = SeaKit.written("ships", id).spots
		var helm := Vector2(spots.helm[0], spots.helm[2])
		all = all and spots.stand.size() >= int(SeaShip.OWN[id].crew) + 2
		for list: String in ["stand", "guns_l", "guns_r"]:
			for spot: Array in spots[list]:
				all = all and not deck.way(helm, Vector2(spot[0], spot[2])).is_empty()
		var from := helm
		for i in 400:  # nobody walks off the deck
			from = deck.walk(from, Vector2.from_angle(i * 0.31) * 0.2)
			all = all and deck.height(from) > SeaDeck.NO
	check(all, "one can walk from the wheel to every place on every ship, and never into the water")


func _chart() -> void:
	var text := FileAccess.get_file_as_string("res://assets/shaders/sea_waves.gdshaderinc")
	var numbers := RegEx.create_from_string("-?\\d+\\.\\d+").search_all(text.get_slice("// height", 0)).map(func(one: RegExMatch) -> float: return float(one.get_string()))
	var same := numbers.size() == 22
	for i in 7:
		same = same and is_equal_approx(numbers[15 + i], SeaWaves.SWELL[i] if i < 3 else SeaWaves.CROSS[i - 3])
	for i in 3:
		var w := SeaWaves.WAVES[i]
		same = same and is_equal_approx(numbers[i * 4], w.x) and is_equal_approx(numbers[i * 4 + 2], w.y) and is_equal_approx(numbers[i * 4 + 3], w.z) and is_equal_approx(numbers[12 + i], w.w)
	check(same, "ships float on the same waves that are drawn")
	var trip := _trip()
	var all := true
	for i in SeaVoyage.TREASURES.size():
		all = all and trip.shore.off(trip.treasure_at(i)).far >= 7.0 and SeaChart.EDGE.has_point(trip.treasure_at(i))
	check(all, "every treasure floats in open water")
	all = true
	for id in SeaChart.islands():
		var pier := SeaChart.pier(id)
		all = all and trip.shore.off(Vector2(pier.x, pier.y)).far >= 3.0
	check(all, "ships fit beside every pier")
	all = true
	for rival in trip.rivals:
		all = all and trip.shore.off(rival.at).far >= 10.0
	check(all, "nobody begins on land")
	check(trip.shore.off(trip.me.at).far > 8.0, "the player begins in the water")
	var here := Vector2(123, -45)
	check(SeaChart.from_map(SeaChart.on_map(here)).distance_to(here) < 0.1, "the map and the sea agree")
	check(SeaChart.sea_at(Vector2(460, -250)) == "ice" and SeaChart.sea_at(Vector2(520, 260)) == "night" and SeaChart.sea_at(Vector2(-590, 240)) == "sunset" and SeaChart.sea_at(Vector2.ZERO) == "sunny", "every corner has its weather")
	check(ResourceLoader.exists("res://assets/models/sea/shore.png"), "the foam knows the shores")


func _sailing() -> void:
	var trip := _trip()
	_alone(trip)
	trip.me.at = Vector2(100, 230)
	trip.me.yaw = 0.0
	trip.me.steer = 0.0
	_go(trip, 5.0)
	check(trip.me.speed > 9.0 and trip.me.at.y > 260.0, "with full sails it goes ahead")
	trip.me.steer = 1.0
	var before := trip.me.yaw
	_go(trip, 1.0)
	check(wrapf(trip.me.yaw - before, -PI, PI) < -0.3, "to the right is right")
	trip.me.steer = 0.0
	trip.me.sail = 0.0
	_go(trip, 6.0)
	check(trip.me.speed < 0.1, "the anchor stops it")
	# straight into the islands, for a long time
	var dry := true
	for id in SeaChart.islands():
		trip.me.sail = 1.0
		for angle: float in [0.0, 1.7, 3.6]:
			trip.me.at = SeaChart.at(id) + Vector2.from_angle(angle) * (SeaChart.radius(id) + 22.0)
			var to := SeaChart.at(id) - trip.me.at
			trip.me.yaw = atan2(to.x, to.y)
			trip.me.steer = 0.2
			for i in 240:
				trip.step(STEP)
				dry = dry and trip.shore.off(trip.me.at).far > 0.0
	check(dry, "no ship goes over land")
	trip.me.at = Vector2(680, 0)
	trip.me.yaw = PI / 2.0
	trip.me.steer = 0.0
	_go(trip, 12.0)
	check(SeaChart.EDGE.has_point(trip.me.at) and trip.me.at.x < 684.0, "at the end of the map the ship turns round")


func _storm() -> void:
	var trip := _trip("galleon", {"at": [300, 60, 1.5]})
	_alone(trip)
	trip.me.at = Vector2(-20, 250)
	trip.me.yaw = 1.57
	var storm := trip.storm
	var heard: Dictionary[String, int] = {"seen": 0, "came": 0, "slammed": 0, "surfed": 0, "coins": -1, "gold": 0}
	storm.seen.connect(func() -> void: heard.seen += 1)
	storm.came.connect(func() -> void: heard.came += 1)
	storm.slammed.connect(func(_strong: float) -> void: heard.slammed += 1)
	storm.surfed.connect(func() -> void: heard.surfed += 1)
	storm.gone.connect(func(coins: int) -> void: heard.coins = coins)
	trip.picked.connect(func(thing: Dictionary) -> void: heard.gold += int(thing.kind in ["gold", "gift"]))
	check(SeaWaves.height(Vector2(10, 10), 3.0) < 1.0 and storm.state == "away", "no storm at the beginning")
	var high := -99.0
	var low := 99.0
	var fast := 0.0
	var slow := 99.0
	var safe := true
	for i in int(200.0 / STEP):
		storm.clock = i * STEP
		# round and round on the open water
		trip.me.head_for(Vector2(80, 250) if fmod(i * STEP, 50.0) < 25.0 else Vector2(-40, 300))
		trip.step(STEP)
		if storm.state == "in" and trip.me.rough > 0.9:
			high = maxf(high, trip.me.high)
			low = minf(low, trip.me.high)
			fast = maxf(fast, trip.me.rush())
			slow = minf(slow, trip.me.rush())
		safe = safe and trip.me.at.is_finite() and not is_nan(trip.me.surf)
		if heard.coins >= 0 and storm.state == "away":
			break
	check(heard.seen == 1 and heard.came == 1 and heard.coins == SeaStorm.COINS, "a storm comes, and there is gold after it (%s)" % heard)
	check(high > 3.5 and low < -3.5, "mountains of water (%.1f .. %.1f m)" % [low, high])
	check(fast > trip.me.top * 1.4 and slow > trip.me.top * 0.75, "down a wave it is fast, up hardly slower (%.1f, %.1f, %.1f)" % [trip.me.top, fast, slow])
	check(heard.slammed >= 2 and heard.surfed >= 3 and heard.gold >= 3, "flights, rides and coins on the waves (%s)" % heard)
	check(safe and SeaWaves.storm.w == 0.0 and is_nan(trip.me.high) and storm.waits > 100.0, "then the sea is calm for a while")
	storm.begin(trip.me)
	var far := true
	for i in int(100.0 / STEP):
		trip.me.at = Vector2(-20, 250)
		storm.at = Vector2(250, 250)
		trip.step(STEP)
		far = far and storm.state != "in"
	check(far and heard.coins == SeaStorm.COINS and heard.came == 1, "who stays away is left alone")
	SeaWaves.storm = Vector4(SeaChart.at("harbor").x, SeaChart.at("harbor").y, 155, 1)
	var pier := SeaChart.pier("harbor")
	check(SeaWaves.rough(Vector2(pier.x, pier.y)) < 0.05 and SeaWaves.rough(Vector2(-60, 262)) > 0.3, "beside an island the water stays calm (%.2f, %.2f)" % [SeaWaves.rough(Vector2(pier.x, pier.y)), SeaWaves.rough(Vector2(-60, 262))])
	trip.land("harbor")
	check(SeaWaves.storm.w == 0.0, "no storm follows anybody ashore")
	SeaWaves.storm.w = 0.0


func _ways() -> void:
	var missed: Array[String] = []
	var trip := _trip("galleon")
	_alone(trip)
	trip.mate = true
	var goals: Array[Vector2] = []
	for i in range(0, SeaVoyage.TREASURES.size(), 2):
		goals.append(trip.treasure_at(i))
	goals.append(Vector2(SeaChart.pier("night_b").x, SeaChart.pier("night_b").y))
	for goal in goals:
		trip.course = goal
		var i := 0
		while trip.course != Vector2.INF and i < 30 * 240:
			trip.step(STEP)
			i += 1
		if trip.course != Vector2.INF:
			missed.append(str(goal, trip.me.at))
	check(missed.is_empty(), "the mate finds the way to everything %s" % [missed])


func _duel(kind: String, ship: String, level: float, seed_: int, skill := 1.0) -> Dictionary:
	var trip := _trip(ship, {"level": level}, seed_)
	var foe: SeaShip
	for one in trip.rivals:
		if one.kind == kind:
			foe = one
	trip.rivals = [foe] as Array[SeaShip]
	trip.me.at = Vector2(60, 200)
	foe.at = Vector2(95, 200)
	foe.home = foe.at
	var end := []
	trip.won.connect(func(_one: SeaShip) -> void: end.append("won"))
	trip.lost.connect(func(_one: SeaShip) -> void: end.append("lost"))
	trip.mate = true
	var i := 0
	while end.is_empty() and i < 30 * 200:
		i += 1
		var off := (trip.me.at - foe.at).normalized()
		trip.course = foe.at + off.rotated(0.6) * 24.0
		if trip.me.loaded >= 1.0 and trip.random.randf() < 0.12 * skill and foe.at.distance_to(trip.me.at) < 55.0:
			trip.fire()
		trip.step(STEP)
	return {"end": end[0] if not end.is_empty() else "none", "time": i * STEP, "snow": trip.me.covered(), "trip": trip, "foe": foe}


func _battle() -> void:
	var one := _duel("gull", "boat", 0.0, 4)
	check(one.end == "won" and one.foe.state == "beaten", "the gulls can be beaten with the first boat (%s after %.0f s)" % [one.end, one.time])
	var trip: SeaVoyage = one.trip
	check(trip.level > 0.0, "the next ones will try harder")
	trip.paused = true
	var here := trip.me.at
	trip.me.speed = 0.0
	_go(trip, 1.0)
	check(trip.me.at.distance_to(here) < 0.5, "while shaking hands nobody goes away")
	trip.peace(one.foe)
	check(trip.me.snow == 0.0 and one.foe.state == "away" and trip.target() == null, "after the battle everybody is friends")
	_go(trip, SeaVoyage.REST + 60.0)
	trip.me.at = Vector2(-600, -300)
	_go(trip, 3.0)
	check(one.foe.state == "sail" and one.foe.snow == 0.0, "later one can meet them again")
	trip = _trip()
	var hits := 0
	for rival in trip.rivals:
		if rival.small() and rival.kind == "crab_barrel" and hits == 0:
			trip.me.at = rival.at + Vector2(20, 0)
			trip.me.sail = 0.0
			var gone := []
			trip.small_won.connect(func(who: SeaShip) -> void: gone.append(who))
			for i in 30 * 40:
				if gone.is_empty():
					trip.fire()
				trip.step(STEP)
			hits = gone.size()
	check(hits == 1, "a small one goes home after one good shot")
	trip = _trip()
	_go(trip, 20.0)
	check(trip.foe == null and trip.me.snow == 0.0, "nobody attacks first")


func _losing() -> void:
	var trip := _trip()
	var foe := trip.rivals[0]
	var end := []
	trip.lost.connect(func(who: SeaShip) -> void: end.append(who))
	foe.state = "fight"
	trip.foe = foe
	for i in 40:
		trip._snowed(trip.me, foe)
	check(end.size() == 1 and trip.me.full() and foe.state == "proud", "covered in snow: the other one has won, once")
	trip.peace(foe)
	check(trip.me.snow == 0.0 and trip.foe == null, "nothing is lost")
	trip.me.snow = 5.0
	trip.me.calm = 0.0
	_go(trip, 12.0)
	check(trip.me.snow < 5.0, "the crew shovels the snow away")


func _finding() -> void:
	var trip := _trip()
	_alone(trip)
	var got: Array[Dictionary] = []
	trip.picked.connect(func(thing: Dictionary) -> void: got.append(thing))
	check(trip.crosses.size() == 3 and trip.quests.size() == 2, "three treasures and two jobs are waiting")
	var first := trip.crosses[0]
	trip.me.at = trip.treasure_at(first)
	trip.step(STEP)
	check(got.any(func(one: Dictionary) -> bool: return one.kind == "chest" and one.coins == SeaVoyage.CHEST_COINS) and trip.crosses.size() == 3 and trip.found == 1, "a treasure is taken and another cross appears")
	got.clear()
	trip.things = [{"kind": "bottle", "at": trip.me.at, "coins": 0, "id": 900}] as Array[Dictionary]
	trip.step(STEP)
	check(trip.rich >= 0 and trip.crosses.size() == 4, "a bottle shows a rich treasure")
	trip.me.at = trip.treasure_at(trip.rich)
	trip.step(STEP)
	check(got.any(func(one: Dictionary) -> bool: return one.get("coins", 0) == SeaVoyage.BOTTLE_COINS) and trip.rich == -1, "and it is rich")
	var met := []
	trip.whale_met.connect(func(at: Vector2) -> void: met.append(at))
	trip.me.at = trip.whale
	trip.step(STEP)
	trip.step(STEP)
	check(met.size() == 1, "the whale gives its fountain once")
	trip.me.at = Vector2(-600, 330)
	_go(trip, 120.0)
	check(trip.whale_waits <= 0.0 and trip.whale.distance_to(met[0]) > 10.0, "then it swims somewhere else")
	for i in 200:
		trip.me.at = trip.treasure_at(trip.crosses[0])
		trip.step(STEP)
	check(trip.crosses.size() == 3 and trip.found > 150, "treasures never come to an end")


func _jobs() -> void:
	var trip := _trip()
	_alone(trip)
	var steps: Array[String] = []
	trip.quest_step.connect(func(quest: Dictionary, what: String) -> void: steps.append(quest.kind + "_" + what))
	for k in 6:
		var quest := trip.quests[0]
		trip.me.at = trip.quest_at(quest)
		trip.step(STEP)
		check(quest.have, "%s: on board" % quest.kind)
		trip.me.at = trip.quest_at(quest)
		trip.step(STEP)
	check(steps.size() >= 12 and "rescue_done" in steps and "parcel_done" in steps and trip.jobs >= 6 and trip.quests.size() == 2, "jobs are done and new ones come")


## The captain walks there by the thumb of a player who only follows the dots.
func _follow(land: SeaLand, goal: Vector2, seconds := 90.0) -> bool:
	var time := 0.0
	while time < seconds:
		if land.at.distance_to(goal) < 1.4:
			return true
		var way := land.deck.way(land.at, goal)
		if way.is_empty():
			return false
		var next := way[-1]
		for one in way:
			if one.distance_to(land.at) > 0.9:
				next = one
				break
		for i in 6:
			land.step(STEP, (next - land.at).normalized())
			time += STEP
	return false


func _ashore() -> void:
	for id in SeaChart.islands():
		var land := SeaLand.new(id, 2, "chicks", true, 11)
		var log: Array[String] = []
		land.dug.connect(func(_spot: Dictionary, left: int) -> void: log.append("dug%d" % left))
		land.opened.connect(func(spot: Dictionary) -> void: log.append(spot.kind))
		land.helped.connect(func(what: String, _at: Vector2) -> void: log.append(what))
		var got := [0]
		land.picked.connect(func(_at: Vector2) -> void: got[0] += 1)
		var all := true
		for stop: Dictionary in land.stops.values():
			all = all and _follow(land, stop.at) and land.stop_here() != ""
		check(all and land.stops.size() >= 2, "%s: everything to play with can be reached on foot" % id)
		all = land.spots.size() == 1 + SeaLand.MOUNDS
		for spot in land.spots:
			all = all and _follow(land, spot.at) and land.near() == "shovel"
			for i in 3:
				land.dig(Vector2(1, 0))
			all = all and spot.open
		check(all and log.count("chest") == 1 and log.count("find") == 2 and log.count("dug0") == 3, "%s: the treasure and the small things can be dug out" % id)
		all = _follow(land, land.help.at) and land.help.asked and land.help.items.size() == 3
		for item: Dictionary in land.help.items:
			all = all and item.at.distance_to(land.help.at) > 2.0 and _follow(land, item.at) and item.have
		check(all and _follow(land, land.help.at) and land.help.done and log.count("done") == 1, "%s: somebody is helped" % id)
		check(got[0] >= 6, "%s: coins lie on the way (%d)" % [id, got[0]])
		land.go_to(land.pier)
		for i in 900:
			land.step(STEP, Vector2.ZERO)
		check(land.at.distance_to(land.pier) < 0.5 and land.near() == "ship", "%s: the way back to the ship" % id)
		for i in 400:  # a thumb that does not look where it goes
			land.step(STEP, Vector2.from_angle(sin(i * 0.05) * 6.0))
			all = all and land.deck.height(land.at) > SeaDeck.NO
		check(all, "%s: nobody falls into the water" % id)
	var trip := _trip()
	check(trip.buried.size() == SeaVoyage.BURIED and not trip.help.is_empty() and trip.buried[0].island != trip.buried[1].island, "treasures and somebody who needs help wait on islands")
	check(trip.at_pier() == SeaChart.HOME, "the very first pier is right beside the ship")
	trip.me.at = Vector2(40, -60)
	check(trip.at_pier() == "", "nobody can go ashore on the open sea")
	var id: String = trip.buried[0].island
	var pier := SeaChart.pier(id)
	trip.me.at = Vector2(pier.x, pier.y) + Vector2(10, 5)
	check(trip.at_pier() == id, "but at a pier")
	var land := trip.land(id, 5)
	check(land.spots[0].kind == "chest" and trip.paused, "the treasure is on this island and the sea waits")
	trip.unearthed(id)
	check(trip.buried.size() == 2 and not trip.buried.any(func(one: Dictionary) -> bool: return one.island == id), "the next treasure waits somewhere else")
	check(not trip.star(id, SeaLand.TREASURE) and not trip.star(id, SeaLand.HELP) and trip.star(id, SeaLand.PLAY) and not trip.star(id, SeaLand.PLAY), "three stars and the island is explored, once")
	trip.leave_land()
	_go(trip, 6.0)
	check(not trip.paused and trip.me.at.distance_to(Vector2(pier.x, pier.y)) > 12.0, "the ship sails away from the pier")
	check(trip.land(id, 5).coins.is_empty(), "the coins need some time to come back")
	trip.leave_land()
	for i in 40:  # endless
		var one: String = trip.buried[0].island
		trip.star(one, SeaLand.TREASURE)
		trip.unearthed(one)
		trip.star(trip.help.island, SeaLand.HELP)
		trip.thanked()
	check(trip.buried.size() == 2 and not trip.help.is_empty() and SeaChart.islands().all(func(one: String) -> bool: return trip.stars.get(one, 0) & 3 == 3), "there is always something new, and every island gets its turn")


func _below() -> void:
	for ship: String in SeaRooms.ROOMS:
		var deck := SeaDeck.new(SeaKit.written("ships", ship).walk)
		var hatch: Vector3 = SeaRooms.HATCH[ship]
		check(deck.height(Vector2(hatch.x, hatch.y)) > 0.0, ship + ": the hatch lies on the deck")
		deck.block(Vector2(hatch.x, hatch.y), 0.75)
		var foot := deck.nearest(Vector2(hatch.x, hatch.y) + Vector2(sin(hatch.z), cos(hatch.z)) * 0.95)
		var helm: Array = SeaKit.written("ships", ship).spots.helm
		var fine := foot.distance_to(Vector2(hatch.x, hatch.y)) < 1.6
		for what: String in ["nest_foot", "bow", "stand", "guns_l", "guns_r"]:
			var all: Array = SeaKit.written("ships", ship).spots[what]
			for spot: Array in ([all] if not all.is_empty() and not all[0] is Array else all) + [[foot.x, 0, foot.y]]:
				var goal := deck.nearest(Vector2(spot[0], spot[2]))
				var way := deck.way(Vector2(helm[0], helm[2]), goal)
				if way.is_empty() or way[-1].distance_to(goal) > 0.3:
					fine = false
					print(ship, " ", what, " ", spot)
		check(fine, ship + ": from the wheel to the hatch and past it")
		var rooms := SeaRooms.new(ship, {}, 5)
		var there := true
		for stop in rooms.stops:
			rooms.at = rooms.stops.up.at
			rooms.go_to(rooms.stops[stop].at)
			for i in 900:
				if not rooms.step(STEP, Vector2.ZERO):
					break
			there = there and rooms.at.distance_to(rooms.stops[stop].at) < 0.3 and rooms.near() == stop
			if rooms.near() != stop:
				print(ship, " ", stop, " ", rooms.near(), " ", rooms.at)
		check(there and rooms.stops.has("up") and rooms.stops.has("gold"), "%s: %d rooms, every place can be reached" % [ship, rooms.rooms.size()])
	var one := SeaRooms.new("galleon", {}, 7)
	var before := one.at
	for i in 60:
		one.step(STEP, Vector2(-1, 0))
	check(one.at.x < before.x - 3.0, "the thumb leads through the rooms")
	check([one.throw_in(), one.throw_in(), one.throw_in(), one.throw_in()] == [false, false, false, true], "four things make a soup")
	var hidden := one.hides
	check(hidden > 0 and not one.search(hidden % 3 + 1) and one.search(hidden) and one.hides == 0, "somebody hides in one barrel only")
	for i in 400:
		one.step(STEP, Vector2.ZERO)
	check(one.hides > 0, "and hides again after a while")
	var wins := 0
	for game_ in 200:
		one.new_game()
		while one.winner() < 0:
			one.roll(0)
			if one.winner() < 0:
				one.roll(1)
		wins += int(one.winner() == 0)
	check(wins > 110 and wins < 190, "dice: the player wins more often, not always (%d of 200)" % wins)
	check(one.treat("soup") > 0 and one.treat("soup") == 0, "coins for something nice only once on a voyage")
	check(SeaRooms.heap(0) == 0 and SeaRooms.heap(4) == 1 and SeaRooms.heap(500) == 4, "the heap grows with treasures")
	var trip := _trip("galleon")
	_alone(trip)
	var top := trip.me.top
	trip.me.snow = 4.0
	trip.feast()
	check(trip.me.top > top * 1.2 and trip.me.snow == 0.0, "soup makes strong")
	_go(trip, SeaVoyage.STRONG + 1.0)
	check(is_equal_approx(trip.me.top, top), "for some time")
	check(trip.surprise() != Vector2.INF, "the globe finds a place")


func _crew() -> void:
	var plain := SeaShip.new("boat", true)
	var ship := SeaShip.new("boat", true)
	SeaCrew.man(ship, ["pirate", "propeller", "chef"])
	check(ship.load_time < plain.load_time and ship.top > plain.top and ship.holds > plain.holds, "the crew helps")


func _saved() -> void:
	save.coins = 250
	save.sea = save._known_sea(null)
	check(save.has_ship("boat") and not save.has_ship("sloop"), "everybody begins with the boat")
	check(save.buy_ship("sloop") and save.coins == 50 and save.sea.ship == "sloop" and not save.buy_ship("galleon"), "ships cost coins")
	var trip := _trip("sloop")
	trip.me.at = Vector2(77, 210)
	trip.found = 5
	save.sea.voyage = trip.memory()
	save.sea.stars["igloo"] = 5
	var back: Dictionary = save._known_sea(JSON.parse_string(JSON.stringify(save.sea)))
	var again := SeaVoyage.new("sloop", ["kaniek"], back.voyage, 8)
	check(again.me.at.distance_to(trip.me.at) < 0.5 and again.crosses == trip.crosses and again.found == 5 and again.quests.size() == 2 and again.quests[0].kind == trip.quests[0].kind, "the voyage goes on where it was")
	check(int(back.stars.igloo) == 5 and again.buried == trip.buried and again.help == trip.help, "stars, treasures and help on land are remembered")
	for bad: Variant in [null, 5, {"stars": {"nowhere": 3, "igloo": "x", "berg_a": 7}, "voyage": {"buried": [{"island": "berg_a"}, 3, {}], "help": {"island": "igloo", "kind": "bomb"}}}, {"stars": [], "voyage": {"buried": 4, "help": []}}, "x", [], {"ships": 3, "crew": [1, "nobody"], "voyage": {"at": ["a", 2, 3], "crosses": [99, -4, "q"], "rich": 55, "quests": [{}, 4, {"kind": "rescue", "from": "z", "to": "nowhere"}]}},
			{"voyage": {"at": [INF, NAN, 0], "crosses": {}, "quests": 1}}]:
		var known: Dictionary = save._known_sea(bad)
		var one := SeaVoyage.new(known.ship, ["kaniek"], known.voyage, 2)
		one.step(STEP)
		if not is_finite(one.me.at.x) or one.crosses.size() < 3:
			check(false, "a broken save is mended: %s" % [bad])
	check(true, "broken saves are mended")


func _tap(at: Vector2) -> void:
	for down in [true, false]:
		var event := InputEventScreenTouch.new()
		event.position = root.get_final_transform() * at
		event.pressed = down
		Input.parse_input_event(event)
		await process_frame
		await process_frame


func _on_screen() -> void:
	save.penguins.assign(["kaniek", "chef", "pirate", "blue"])
	save.coins = 1000
	save.sea = save._known_sea(null)
	change_scene_to_file("res://scenes/sea.tscn")
	await process_frame
	await process_frame
	var scene: Node = current_scene
	check(scene.crew.size() == 3 and scene.mine.crew.size() == 3, "three sail on the boat")
	scene.choose_sailor(0, "pirate")
	check(scene.crew[0] == "pirate" and scene.crew.size() == 3, "the captain can be chosen")
	scene.choose_sailor(1, "blue")
	check(scene.crew[1] == "blue" and save.sea.crew.size() == 3, "and the crew, and it is remembered")
	scene.choose_ship("galleon")
	scene.start()
	check(save.has_ship("galleon") and save.coins == 500 and scene.state == "choose", "a new ship is bought first")
	scene.start()
	check(scene.state == "sail" and scene.course != Vector2.INF, "set sail; the gull shows the first treasure")
	for i in 30:
		await process_frame
	var pad: SeaPad = scene.hud.pad
	var middle := pad.get_global_transform_with_canvas()
	await _tap(middle * pad.at(0))
	check(scene.voyage.shots.size() > 0, "the big button fires")
	await _tap(middle * pad.at(1))
	check(scene.voyage.me.sail == 0.0, "the small one drops the anchor")
	await process_frame
	await _tap(middle * pad.at(1))
	check(scene.voyage.me.sail == 1.0, "and sets the sails again")
	var finger := InputEventScreenTouch.new()
	finger.index = 1
	finger.position = root.get_final_transform() * (middle * Vector2(150, pad.size.y - 150))
	finger.pressed = true
	Input.parse_input_event(finger)
	await process_frame
	var move := InputEventScreenDrag.new()
	move.index = 1
	move.position = finger.position + Vector2(90, 0)
	Input.parse_input_event(move)
	await process_frame
	await process_frame
	check(scene.voyage.me.steer > 0.5, "the wheel turns the ship")
	finger = finger.duplicate()
	finger.pressed = false
	Input.parse_input_event(finger)
	await process_frame
	await _tap(middle * pad.at(2))
	check(scene.state == "deck", "the player leaves the wheel")
	var before: Vector2 = scene.mine.captain().at
	pad._left = 5
	pad.stick = Vector2(0, -1)
	for i in 40:
		await process_frame
	check(scene.mine.captain().at.distance_to(before) > 0.5, "and walks on the deck")
	pad.let_go()
	scene.press("ladder")
	check(scene.state == "nest", "climbs into the nest")
	for i in 5:
		await process_frame
	scene.press("ladder")
	scene.press("rod")
	check(scene.state == "rod", "catches fish")
	var coins: int = save.coins
	scene._hooked = true
	scene.press("rod")
	check(save.coins == coins + 3, "a fish brings coins")
	scene.press("wheel")
	for i in 300:
		if scene.state != "sail":
			await process_frame
	check(scene.state == "sail", "and walks back to the wheel")
	scene.open_map()
	await process_frame
	check(scene.hud.window_open(), "the map opens")
	var at: Vector2 = scene.voyage.me.at
	for i in 10:
		await process_frame
	check(scene.voyage.me.at == at, "and the ship waits")
	var mark: Button = scene.hud._window.find_child("Mark1", true, false)
	mark.pressed.emit()
	await process_frame
	await process_frame
	check(not scene.hud.window_open() and scene.course != Vector2.INF, "a mark on the map is the new course")
	for kind: String in ["gull", "octopus"]:
		for win: bool in [true, false]:
			for rival: SeaShip in scene.voyage.rivals:
				if rival.kind == kind and scene.state == "sail":
					rival.at = scene.voyage.me.at + Vector2(30, 0)
					rival.state = "sail"
					rival.snow = 0.0
					scene.voyage._snowed(rival, scene.voyage.me)
					coins = save.coins
					if win:
						rival.snow = rival.holds - 1.0
						scene.voyage._snowed(rival, scene.voyage.me)
					else:
						scene.voyage.me.snow = scene.voyage.me.holds - 1.0
						scene.voyage._snowed(scene.voyage.me, rival)
					check(scene.state == "shake", "%s: hands after a %s battle" % [kind, "won" if win else "lost"])
					for i in 200:
						if scene.state == "shake":
							await process_frame
					check(scene.state == "sail" and save.coins - coins == (int(rival.numbers.gold) if win else 0), "gold only for a win, and the voyage goes on (%s %d)" % [scene.state, save.coins - coins])
	for quest: Dictionary in scene.voyage.quests.duplicate():
		scene.voyage.me.at = scene.voyage.quest_at(quest)
		for i in 5:
			await process_frame
		scene.voyage.me.at = scene.voyage.quest_at(quest)
		for i in 5:
			await process_frame
	check(scene.voyage.jobs >= 2, "jobs work on the screen, too")
	scene.voyage.me.at = Vector2(-20, 250)
	scene.voyage.storm.begin(scene.voyage.me)
	coins = save.coins
	var seen: Array[String] = []
	for i in 3000:  # a whole storm, a while of it on the deck and below
		await process_frame
		if not seen.has(scene.voyage.storm.state):
			seen.append(scene.voyage.storm.state)
		if scene.voyage.storm.state == "near":
			scene.voyage.me.at = scene.voyage.storm.at
		elif i == 400 or i == 460:
			scene.press("steps" if i == 400 else "wheel")
		elif scene.voyage.storm.state == "away":
			break
		if scene.voyage.me.at.distance_to(Vector2(-20, 250)) > 90.0:
			scene.voyage.me.at = Vector2(-20, 250)
	for i in 200:
		await process_frame
	check(seen.has("in") and seen.has("over") and save.coins >= coins + SeaStorm.COINS, "a storm on the screen from the first cloud to the rainbow (%s, %d)" % [seen, save.coins - coins])
	scene.robot = true
	var sailed := 0.0
	for i in 900:
		var from: Vector2 = scene.voyage.me.at
		await process_frame
		sailed += from.distance_to(scene.voyage.me.at)
	# not the speed of one moment: now and then the ship stands still for a few seconds
	check(is_instance_valid(scene) and sailed > 40.0, "half a minute without trouble (%d m)" % sailed)
	scene.robot = false
	var pier := SeaChart.pier(SeaChart.HOME)
	if scene.state == "shake":
		scene._farewell()
	scene.voyage.me.at = Vector2(pier.x, pier.y)
	await process_frame
	scene.press("pier")
	check(scene.state == "land" and scene._shore.team.size() == 3, "the captain and two more go ashore")
	await process_frame
	var land: SeaLand = scene._shore.land
	var started: Vector2 = land.at
	var stick := InputEventScreenTouch.new()
	stick.position = root.get_final_transform() * Vector2(190, 560)
	stick.pressed = true
	Input.parse_input_event(stick)
	var pull := InputEventScreenDrag.new()
	pull.position = root.get_final_transform() * Vector2(190, 470)
	Input.parse_input_event(pull)
	for i in 30:
		await process_frame
	check(land.at.distance_to(started) > 1.5 and land.at.y < started.y, "the thumb leads the captain onto the island")
	stick = stick.duplicate()
	stick.pressed = false
	Input.parse_input_event(stick)
	scene._shore.robot = true
	for i in 6000:
		await process_frame
		if scene.state != "land":
			break
	check(scene.state == "sail" and int(save.sea.stars.get("harbor", 0)) & SeaLand.PLAY != 0, "everything on the island is played with, then back on board")
	for id in SeaChart.islands():  # and everywhere else
		scene.voyage.buried.assign([{"island": id, "spot": 0}])
		scene.voyage.help = {"island": id, "kind": SeaLand.LOST[id.length() % 5]}
		pier = SeaChart.pier(id)
		scene.voyage.me.at = Vector2(pier.x, pier.y)
		scene.voyage.foe = null
		scene._go_ashore()
		scene._shore.robot = true
		for i in 7000:
			await process_frame
			if scene.state != "land":
				break
		check(scene.state == "sail" and int(save.sea.stars.get(id, 0)) == 7, "%s: all three stars (%s, %d)" % [id, scene.state, int(save.sea.stars.get(id, 0))])
	scene.state = "deck"  # down through the hatch: everything there is, then up again
	scene.voyage.foe = null
	scene.voyage.shots.clear()
	scene.mine.captain().at = scene._hatch_foot()
	check(scene._near_what() == "below", "the hatch has a button")
	coins = save.coins
	scene.press("below")
	check(scene.state == "below" and scene._below.team.size() == scene.crew.size() and not scene.world.visible, "the whole crew lives below the deck")
	scene._below.robot = true
	for i in 9000:
		await process_frame
		if scene.state != "below":
			break
	check(scene.state == "deck" and scene.world.visible and scene.voyage.treats.size() >= 6 and save.coins > coins, "everything below is played with (%s), then up the ladder" % ", ".join(scene.voyage.treats.keys()))
	check(scene.voyage.strong > 0.0 and scene.camera.environment == null, "strong from the soup, the sky is back")
	scene.state = "sail"
	pier = SeaChart.pier(SeaChart.HOME)
	scene.voyage.me.at = Vector2(pier.x, pier.y)
	scene._go_ashore()
	await process_frame
	scene._shore.age = 1.0
	land = scene._shore.land
	land.at = land.stops.shipyard.at
	check(scene._shore.buttons()[0] == "ship_galleon", "the shipyard has a button")
	scene.press("ship_galleon")
	check(scene.state == "choose", "at home one can change the ship")
	scene.choose_ship("boat")
	scene.start()
	await process_frame
	scene.go_back()
	for i in 4:
		await process_frame
	check(current_scene.scene_file_path == game.ENCLOSURE and save.sea.voyage.has("at"), "home, and the log-book is written")
