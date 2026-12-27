extends "res://tests/test_base.gd"
## The open sea: the chart, sailing, battles, treasures, jobs, the save and the thumbs on the screen.

const STEP := 1.0 / 30.0


func run() -> void:
	_things_there()
	_chart()
	_sailing()
	_ways()
	_battle()
	_losing()
	_finding()
	_jobs()
	_crew()
	_saved()
	await _on_screen()


func _trip(ship := "boat", state := {}, seed_ := 3) -> SeaVoyage:
	var trip := SeaVoyage.new(ship, ["kaniek", "chef", "pirate"], state, seed_)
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
	var same := numbers.size() == 15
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
	var back: Dictionary = save._known_sea(JSON.parse_string(JSON.stringify(save.sea)))
	var again := SeaVoyage.new("sloop", ["kaniek"], back.voyage, 8)
	check(again.me.at.distance_to(trip.me.at) < 0.5 and again.crosses == trip.crosses and again.found == 5 and again.quests.size() == 2 and again.quests[0].kind == trip.quests[0].kind, "the voyage goes on where it was")
	for bad: Variant in [null, 5, "x", [], {"ships": 3, "crew": [1, "nobody"], "voyage": {"at": ["a", 2, 3], "crosses": [99, -4, "q"], "rich": 55, "quests": [{}, 4, {"kind": "rescue", "from": "z", "to": "nowhere"}]}},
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
	scene.robot = true
	for i in 900:
		await process_frame
	check(is_instance_valid(scene) and scene.voyage.me.speed > 0.0, "half a minute without trouble")
	scene.robot = false
	var pier := SeaChart.pier(SeaChart.HOME)
	if scene.state == "shake":
		scene._farewell()
	scene.voyage.me.at = Vector2(pier.x, pier.y)
	scene.press("pier")
	check(scene.state == "choose", "at home one can change the ship")
	scene.choose_ship("boat")
	scene.start()
	await process_frame
	scene.go_back()
	for i in 4:
		await process_frame
	check(current_scene.scene_file_path == game.ENCLOSURE and save.sea.voyage.has("at"), "home, and the log-book is written")
