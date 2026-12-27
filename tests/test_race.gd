extends "res://tests/test_base.gd"
## The belly race: the tracks, the rules, a whole race on the screen with fingers, tracks for coins and the saved game.


func run() -> void:
	_tracks()
	_rules()
	_powers()
	_manners()
	_saved()
	await _on_screen()
	await _leaving()


func _track(i: int) -> RaceTrack:
	var track := RaceTrack.new()
	track.set_theme(SlideTheme.new())
	track.random.seed = i
	track._plan()
	return track


func _tracks() -> void:
	var ok := true
	var free := true
	var gifts := true
	for i in 12:
		var track := _track(i)
		ok = ok and track.islands.size() == 2 and track.things.size() > 100
		var before := 0.0
		var rows := {}
		for thing in track.things:
			ok = ok and thing.s >= before and absf(thing.u) < track.half_at(thing.s) and thing.s < RaceTrack.FINISH
			ok = ok and absf(thing.u) >= track.island(thing.s)
			before = thing.s
			if thing.kind == "gift":
				rows[roundi(thing.s)] = true
			if thing.kind == "snowman" and not thing.has("skate"):
				var men := track.things.filter(func(other: Dictionary) -> bool: return other.kind == "snowman" and not other.has("skate") and absf(other.s - thing.s) < 3.0)
				var way := false
				for k in 19:
					var u := -4.0 + k * 0.44
					way = way or men.all(func(other: Dictionary) -> bool: return absf(other.u - u) > 1.0) and track.island(thing.s) < absf(u) - 0.5
				free = free and way
		gifts = gifts and rows.size() >= 6
		track.free()
	check(ok, "twelve tracks: everything lies in order on the ice, two islands in each")
	check(free, "there is always a way round the snowmen")
	check(gifts, "presents at least six times")


func _rules() -> void:
	var places := []
	var ok := true
	var seconds := 0.0
	for i in 10:
		var track := _track(100 + i)
		var race := RaceRound.new(track, ["kaniek", "blue", "king", "robot"], 0.05, i)
		race.me.skill = 0.3
		while not race.over and race.time < 120.0:
			RaceBrain.think(race, race.me, 1.0 / 30.0)
			race.step(1.0 / 30.0)
			for who in race.racers:
				ok = ok and not is_nan(who.u) and absf(who.u) <= track.half_at(who.s) and (who.high() or track.island(who.s) <= absf(who.u) + 0.01 or who.done())
		ok = ok and race.over
		var all := race.order().map(func(who: Racer) -> int: return who.place)
		ok = ok and all == [1, 2, 3, 4]
		places.append(race.me.place)
		seconds += race.me.time / 10.0
		track.free()
	check(ok, "ten races: everybody stays on the ice and gets a place of its own")
	check(seconds > 40.0 and seconds < 75.0, "a race takes about a minute (%.0f s)" % seconds)
	check(places.count(1) >= 3 and places.max() <= 4, "a beginner can win: %s" % [places])
	# without touching anything
	var track := _track(5)
	var race := RaceRound.new(track, ["kaniek", "blue", "king", "robot"], 0.05, 5)
	while not race.me.done() and race.time < 120.0:
		race.step(1.0 / 30.0)
	check(race.me.done(), "without touching the screen the finish comes too (place %d, %.0f s)" % [race.me.place, race.me.time])
	track.free()


func _powers() -> void:
	var track := _track(3)
	track.things.clear()
	track._all_ramps.clear()
	for what in RaceRound.LUCK:
		var race := RaceRound.new(track, ["kaniek", "blue", "king", "robot"], 0.5, 1)
		var me := race.me
		for who in race.racers:
			who.s = 100.0 + who.index * 9.0
			who.u = 0.0
			who.goal = 0.0
			who.speed = 15.0
			who.lane = 0.0
		if what == "slime":  # for those behind
			me.s = 130.0
		var hits := [0]
		race.hit.connect(func(_who: Racer, _by: String) -> void: hits[0] += 1)
		me.power = what
		check(race.use(me) and me.power == "" and not race.use(me), what + ": used once")
		var far := 0.0
		for i in 90:
			race.step(1.0 / 30.0)
			for who in race.racers:
				who.power = ""
			far = maxf(far, me.speed)
		match what:
			"rocket", "wings":
				check(far > 20.0, "it is fast (%.0f m/s)" % far)
			"snowball", "ball":
				check(hits[0] > 0, "it hits (%d)" % hits[0])
			"bubble":
				check(not race._hurt(me, "snowball") and me.bubble == 0.0 and me.slip == 0.0, "one hit does nothing")
				me.safe = 0.0
				check(race._hurt(me, "snowball") and me.slip > 0.0 and not race._hurt(me, "ball"), "the next one does, and then there is peace for a while")
			"slime":
				check(race.shots.any(func(shot: Dictionary) -> bool: return shot.kind == "slime") or hits[0] > 0, "it lies there or somebody has slipped")
	track.free()


## The others never push the player off its way; it may push them.
func _manners() -> void:
	var track := _track(3)
	track.things.clear()
	track._all_ramps.clear()
	track.islands.clear()
	for u: float in [0.0, 3.6, -3.6]:
		var race := RaceRound.new(track, ["kaniek", "blue", "king", "robot"], 0.5, 1)
		var far := 0.0
		var hits := [0]
		race.hit.connect(func(who: Racer, _by: String) -> void: hits[0] += int(who.human))
		race.time = 5.0
		for who in race.racers:
			who.s = 100.0 + who.index * 0.4
			who.u = u + (who.index - 1) * 0.3 if who.index else u
			who.goal = who.u
			who.speed = 16.0
		race.racers[1].rocket = 2.0
		for i in 90:
			race.step(1.0 / 30.0)
			far = maxf(far, absf(race.me.u - u))
		check(far < 0.02 and hits[0] == 0 and race.me.speed > 15.0, "in a crowd at %.1f m the player stays where the finger is (%.2f m)" % [u, far])
	track.free()


func _saved() -> void:
	save.coins = 100
	check(save.race_open("mountain") and not save.race_open("pirate") and not save.buy_race_track("pirate"), "a track that is too dear stays closed")
	save.coins = 160
	check(save.buy_race_track("pirate") and save.coins == 10 and save.race_open("pirate"), "bought")
	var result: Dictionary = save.race_over("cave", 2, 12)
	check(result.coins == 12 + Catalog.RACE_COINS[1] and result.best and save.coins == 10 + result.coins, "coins for the second place")
	save.race_over("cave", 1, 0)
	check(not save.race_over("cave", 4, 0).best and save.race.best.cave == 1 and save.game_score("race") == 1, "the best place stays")
	save.race = save._known_race(null)
	save.load_game()
	check(save.race.best.get("cave") == 1 and save.race_open("pirate") and save.race.races == 3, "it is all in the saved game")
	var odd: Dictionary = save._known_race({"level": "x", "tracks": [3, "moon", "candy"], "best": {"cave": 99, 4: 2}, "races": -4})
	check(odd.tracks == ["candy"] and odd.best.is_empty() and odd.races == 0, "nonsense in the saved game does no harm")


func _touch(finger: int, at: Vector2, down: bool) -> void:
	var touch := InputEventScreenTouch.new()
	touch.index = finger
	touch.position = at
	touch.pressed = down
	root.push_input(touch, true)


func _drag(finger: int, by: float) -> void:
	var drag := InputEventScreenDrag.new()
	drag.index = finger
	drag.relative = Vector2(by, 0)
	root.push_input(drag, true)


func _on_screen() -> void:
	seed(4)
	save.penguins.append_array(["blue", "king"])
	change_scene_to_file(game.RACE)
	await wait_frames(5)
	var race := current_scene
	var first: String = race.species
	await pick_penguin(race.hud, race.hud._pick, "blue" if race.species != "blue" else "king")
	await wait_frames(2)
	check(race.species != first and race.actors[0].penguin.species == race.species, "another penguin wants to race")
	for id: String in Catalog.RACE_TRACKS:
		race.choose_track(id)
		await wait_frames(3)
		check(race.where == id and race.actors.size() == 4, "the track " + id)
	save.coins = 0
	race.start()
	check(race.state == "choose", "a closed track does not start without coins")
	race.choose_track("mountain")
	await wait_frames(2)
	race.start()
	var frames := 0
	while race.state == "ready" and frames < 200:
		frames += 1
		await process_frame
	check(race.state == "run" and frames > 60, "red, yellow, green")
	var view: Vector2 = root.get_visible_rect().size
	var goal: float = race.me.goal
	_touch(0, view * Vector2(0.4, 0.6), true)
	check(is_equal_approx(race.me.goal, goal), "a touch alone does not steer")
	race.me.goal = 0.0
	_drag(0, view.x * 0.1)
	check(absf(race.me.goal - 2.1) < 0.05, "dragging steers (%.2f m)" % race.me.goal)
	race.me.power = "rocket"
	var button: Control = race.hud._button
	_touch(1, button.get_global_rect().get_center(), true)
	check(race.me.rocket > 0.0, "a second finger presses the button")
	_drag(1, view.x * 0.1)
	_drag(0, -view.x * 0.1)
	check(absf(race.me.goal) < 0.05, "and only the first one steers")
	_touch(1, Vector2.ZERO, false)
	_touch(0, Vector2.ZERO, false)
	var most := 0
	while race.state != "card" and frames < 4000:
		frames += 1
		if race.state == "run":
			RaceBrain.think(race.race, race.me, 1.0 / 30.0)
			if frames % 400 == 0:  # every power on the screen
				race.me.power = RaceRound.LUCK.keys()[(frames / 400) % 8]
				race.race.use(race.me)
				race.race.racers[1].power = RaceRound.LUCK.keys()[(frames / 400 + 3) % 8]
				race.race.use(race.race.racers[1])
		most = maxi(most, get_node_count())
		await process_frame
	check(race.state == "card", "the podium (place %d)" % race.me.place)
	check(most < 800, "at most %d nodes" % most)
	await wait_frames(80)
	check(race.hud._area.has_node("Again") and save.coins == race.result.coins and save.coins > 0, "the coins are in the money box (%d)" % save.coins)


func _leaving() -> void:
	change_scene_to_file(game.RACE)
	await wait_frames(5)
	var race := current_scene
	race.start()
	save.coins = 0
	while race.state != "run":
		await process_frame
	for i in 300:
		RaceBrain.think(race.race, race.me, 1.0 / 30.0)
		await process_frame
	var coins: int = race.me.coins
	race.go_back()
	await wait_frames(6)
	check(coins > 0 and save.coins == coins and current_scene.name == "Enclosure", "leaving in the middle keeps the coins (%d)" % coins)
