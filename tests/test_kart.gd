extends "res://tests/test_base.gd"
## Kart racing: the tracks, the rules, whole races, the save and the thumbs on the screen.

const STEP := 1.0 / 30.0


func run() -> void:
	_catalog()
	_tracks()
	_driving()
	_presents()
	_fairness()
	_shortcuts()
	_movers()
	_last_lap()
	_races()
	_saved()
	await _on_screen()


func _race(where := "town", level := 0.0, seed_ := 5) -> KartRound:
	return KartRound.new(KartTrack.new(where), ["kaniek", "chick", "king", "ninja", "bee", "olek", "ola", "gentoo"] as Array[String], ["red", "fish", "egg", "bath", "dino", "donut", "fire", "royal"] as Array[String], level, seed_)


## The player alone on the road, the others far away and slow.
func _alone(where := "town") -> KartRound:
	var race := _race(where)
	race.start()
	for who in race.racers:
		if who != race.me:
			who.s = -200.0 - who.index * 9.0
	race.me.s = 20.0
	race.me.u = 0.0
	race.movers.clear()
	race._rank(true)
	return race


func _drive(race: KartRound, seconds: float, steer := 0.0, gas := true, slip := false) -> void:
	for i in int(seconds / STEP):
		race.me.slip = slip
		race.me.steer = steer
		race.me.gas = gas
		race.step(STEP)


func _catalog() -> void:
	check(Catalog.game_open("kart"), "the kart race is in the list of games")
	var all := true
	for id: String in Catalog.KART_TRACKS:
		all = all and FileAccess.file_exists("res://assets/models/kart/world_%s.json" % id) and ResourceLoader.exists("res://assets/ui/kart_track_%s.jpg" % id) and KartTrack.new(id).id == id
	check(all, "every track has a shape, a world and a picture")
	all = true
	for id: String in Catalog.KARTS:
		all = all and ResourceLoader.exists("res://assets/models/kart/car_%s.glb" % id) and ResourceLoader.exists("res://assets/ui/kart_car_%s.png" % id) and tr("KART_" + id.to_upper()) != "KART_" + id.to_upper()
	check(all, "every kart has a model, a picture and a name")
	all = true
	for id: String in Catalog.KART_HORNS:
		all = all and Catalog.KARTS.has(id) and ResourceLoader.exists("res://assets/sounds/%s.ogg" % Catalog.KART_HORNS[id])
	check(all, "every horn has its sound")
	check(Catalog.KARTS.values().count(0) >= 2 and Catalog.KART_TRACKS.values().count(0) >= 2, "two karts and two tracks are free")
	check(KartRound.POWERS.all(func(one: String) -> bool: return ResourceLoader.exists("res://assets/ui/kart_%s.png" % one) and KartRound.LUCK.has(one)), "every power has a picture and its luck")


func _tracks() -> void:
	for id: String in Catalog.KART_TRACKS:
		var track := KartTrack.new(id)
		var wide := INF
		var tight := 0.0
		var steep := 0.0
		var gap := 0.0
		for i in int(track.long):
			wide = minf(wide, track.half_at(i))
			tight = maxf(tight, absf(track.bend_at(i)))
			steep = maxf(steep, absf(track.slope_at(i)))
			gap = maxf(gap, track.at(i, 0.0).distance_to(track.at(i + 1.0, 0.0)))
		check(wide >= 6.9, "%s is wide everywhere (%.1f m)" % [id, wide * 2.0])
		check(tight < 1.0 / 12.0 and steep < 0.24 and gap < 1.4, "%s: bends one can take (radius %.0f m), hills (%.2f), no holes" % [id, 1.0 / tight, steep])
		check(track.long > 550.0 and track.cubes.size() >= 15 and track.ramps.size() >= 1 and not track.movers().is_empty() and track.has_cut and track.late.size() >= 4, "%s is long, has presents, ramps, a shortcut, movers and more for the last lap" % id)
		var inside := true
		for one: Dictionary in track.cubes + track.coins + track.strips:
			inside = inside and absf(float(one.u)) < track.half_at(one.s, one.get("cut", false)) - 1.0
		check(inside, "%s: everything to take lies on the road" % id)
	var track := KartTrack.new("town")
	check(track.at(track.long + 5.0, 2.0).distance_to(track.at(5.0, 2.0)) < 0.01, "after a lap the road begins again")
	check(is_equal_approx(track.ahead(5.0, track.long - 5.0), -10.0), "the short way round is known")
	check(track.ramp_at(track.ramps[0]) > 1.4 and track.ramp_at(track.ramps[0] + 0.5) == 0.0, "a ramp ends with a drop")


func _driving() -> void:
	var race := _alone()
	race.me.speed = 0.0
	_drive(race, 3.0)
	check(race.me.speed > 22.0, "the gas makes it fast (%.1f m/s)" % race.me.speed)
	_drive(race, 7.0, 0.0, false)
	check(race.me.speed < 1.0, "without gas it stops")
	race = _alone()
	race.me.speed = 15.0
	_drive(race, 0.4, 1.0)
	check(race.me.u > 0.3 and race.me.drift == 0, "to the right is to the right")
	race = _alone()
	race.me.speed = 15.0
	_drive(race, 0.4, -1.0)
	check(race.me.u < -0.3, "and to the left is to the left")
	var boosts: Array[String] = []
	race = _alone()
	race.me.speed = 22.0
	race.boosted.connect(func(who: KartRacer, how: String) -> void:
		if who == race.me:
			boosts.append(how))
	_drive(race, 0.8, 1.0)
	check(race.me.drift == 0, "steering hard is no drift")
	_drive(race, 0.4, 1.0, true, true)
	check(race.me.drift == 1 and race.me.way < race.me.turn, "with the button it is, and the kart slides outside")
	_drive(race, 0.4, 0.3, true, true)
	_drive(race, 0.1, 0.0)
	check("blue" in boosts and race.me.boost > 0.0 and race.me.drift == 0, "letting go of the button gives a push")
	race = _alone()
	race.me.speed = 22.0
	race.me.drift = 1
	race.me.sparks = KartRound.PINK - 0.05
	var glows: Array[int] = []
	race.glowed.connect(func(_who: KartRacer, glow: int) -> void: glows.append(glow))
	_drive(race, 0.1, 0.0, true, true)
	_drive(race, 0.05, 0.0)
	check(glows == [3] and race.me.boost > 1.9, "a long drift: pink sparks and the longest push")
	# with the thumb in the middle a drift goes round our bends, turned away from the bend it goes straight on
	check(KartRound.TOP / KartRound.DRIFT_TURN > 30.0 and KartRound.DRIFT_TURN <= KartRound.DRIFT_MORE, "a drift is as gentle as the bends, there is time for sparks")
	# nothing turns by itself, unless the option helps
	race = _alone()
	race.me.speed = 24.0
	var bend := 30.0
	while absf(race.track.bend_at(bend)) < 0.03:
		bend += 2.0
	race.me.s = bend
	_drive(race, 1.0)
	var without := absf(race.me.u)
	race = _alone()
	race.help = KartRound.HELP
	race.me.speed = 24.0
	race.me.s = bend
	_drive(race, 1.0)
	check(without > 3.0 and absf(race.me.u) < without * 0.75, "who does not steer leaves the bend (%.1f m), the option helps (%.1f m)" % [without, absf(race.me.u)])
	race = _alone()
	race.me.speed = 24.0
	_drive(race, 6.0, 1.0)
	check(race.me.u <= race.track.half_at(race.me.s) and race.me.speed > 9.0, "the barrier only slows it (%.1f m/s)" % race.me.speed)
	var jumped := [0, 0]
	race = _alone()
	race.jumped.connect(func(who: KartRacer) -> void: jumped[0] += int(who == race.me))
	race.landed.connect(func(who: KartRacer) -> void: jumped[1] += int(who == race.me))
	race.me.s = race.track.ramps[0] - 30.0
	race.me.speed = 18.0
	_drive(race, 4.0)
	check(jumped == [1, 1] and race.me.high == 0.0, "over the ramp it flies and lands (%s, %.2f)" % [jumped, race.me.high])
	boosts.clear()
	race = _alone()
	race.boosted.connect(func(who: KartRacer, how: String) -> void:
		if who == race.me:
			boosts.append(how))
	race.me.s = race.track.ramps[0] - 6.0
	race.me.speed = 24.0
	race.hop(race.me)  # a moment too early is fine
	_drive(race, 1.8)
	check("trick" in boosts and race.me.tricks == 1 and race.me.trick == 0, "the button in the air: a trick and a push after it")
	race = _alone()
	boosts.clear()
	race.boosted.connect(func(who: KartRacer, how: String) -> void:
		if who == race.me:
			boosts.append(how))
	race.me.speed = 24.0
	for i in 45:
		race.racers[1].s = race.me.s + 8.0
		race.racers[1].u = race.me.u
		_drive(race, STEP * 1.5)
	check(boosts == ["draft"], "behind somebody the wind helps, once in a while (%s)" % [boosts])
	var early := _race()
	early.me.gas = true
	early.step(STEP)
	early.start()
	check(early.me.boost > 0.0, "gas just before the green light: a flying start")
	var late := _race()
	late.start()
	check(late.me.boost == 0.0, "no gas: an ordinary start")


func _presents() -> void:
	var race := _alone()
	var cube: Dictionary = race.track.cubes[2]
	race.me.s = float(cube.s) - 6.0
	race.me.u = cube.u
	race.me.speed = 15.0
	_drive(race, 0.6)
	check(race.me.rolling > 0.0 and not race.there(cube), "driving into a present opens it")
	_drive(race, 1.2)
	check(race.me.power in KartRound.POWERS, "and gives a power (%s)" % race.me.power)
	_drive(race, 2.0)
	check(race.there(cube), "the present comes back")
	for what: String in KartRound.SECONDS:
		race = _alone()
		race.me.power = what
		race.press(race.me)
		check(float(race.me.get(what)) > 1.0 and race.me.power == "", "%s works for a while" % what)
	race = _alone()
	race.me.speed = 24.0
	race.me.chili = 2.0
	_drive(race, 1.0)
	check(race.me.speed > 33.0, "chili is really fast")
	race = _alone()
	var other := race.racers[1]
	other.s = race.me.s + 14.0
	other.u = 0.0
	race.me.power = "snowball"
	race.press(race.me)
	var hits: Array[String] = []
	race.hit.connect(func(who: KartRacer, by: String) -> void: hits.append("%d %s" % [who.index, by]))
	_drive(race, 2.0)
	check("1 snowball" in hits, "the grumpy snowball finds the one in front")
	race = _alone()
	other = race.racers[1]
	race.me.power = "fish"
	race.press(race.me)
	check(race.shots.size() == 1 and float(race.shots[0].s) < race.me.s, "the puddle lies behind")
	_drive(race, 1.0)
	check(race.me.spun == 0.0, "nobody slips on their own puddle at once")
	race = _alone()
	race.me.magnet = 5.0
	var line: Dictionary = race.track.coins.filter(func(one: Dictionary) -> bool: return not one.cut)[0]
	race.me.s = float(line.s) - 5.0
	race.me.u = float(line.u) + 3.5
	race.me.speed = 15.0
	_drive(race, 0.8)
	check(race.me.coins >= 3, "the magnet fetches coins from the side (%d)" % race.me.coins)
	var count := {}
	race = _alone()
	for place: int in [1, 8]:
		race.me.place = place
		for i in 300:
			var what := race._draw(race.me)
			count[what + str(place)] = count.get(what + str(place), 0) + 1
	check(count.get("chili8", 0) > count.get("chili1", 0) * 2, "the last one gets the fast things")
	check(count.get("fish8", 0) == 0 and count.get("rainbow1", 0) == 0, "the first one gets the gentle ones")
	race = _alone()
	race.racers[1].s = race.me.s + 8.0
	race.racers[1].u = race.me.u
	race.press(race.me)
	check(race.racers[1].polite > 0.0 and absf(race.racers[1].lane - race.me.u) > 2.9, "a horn makes the one in front move aside")


## Nothing that made the player of the belly race angry.
func _fairness() -> void:
	var race := _alone()
	var other := race.racers[1]
	other.s = race.me.s + 0.4
	other.u = 0.9
	other.speed = 10.0
	race.me.speed = 15.0
	var before := race.me.u
	for i in 12:
		race._apart(STEP)
	check(race.me.u == before and race.me.speed == 15.0 and other.u > 1.2, "nobody pushes the player, the other one makes room")
	race = _alone()
	race.me.speed = 18.0
	race._strike(race.me, "snowball")
	check(race.me.spun > 0.0 and race.me.spun < 0.8 and race.me.safe > 3.0, "a hit is short and then the player is safe")
	race._strike(race.me, "fish")
	_drive(race, 1.2)
	check(race.me.spun == 0.0 and race.me.speed > 12.0, "a second later it drives again (%.1f m/s)" % race.me.speed)
	race = _alone()
	race.me.bubble = 5.0
	race._strike(race.me, "snowball")
	check(race.me.spun == 0.0 and race.me.bubble == 0.0, "the bubble bursts instead")


## Off to the shortcut and back: always on, never a jerk, quicker than the long way.
func _shortcuts() -> void:
	for id: String in Catalog.KART_TRACKS:
		var times: Array[float] = []
		var jerk := 0.0
		var cut := 0
		for sly: bool in [true, false]:
			var race := _alone(id)
			var me := race.me
			var track := race.track
			me.s = maxf(track.cut_from - 25.0, 3.0)
			me.speed = 24.0
			var old := track.at(me.s, me.u)
			var time := 0.0
			while me.s < track.cut_to + 20.0 and time < 25.0:
				me.planned = int(floorf(me.s / track.long))
				me.sly = sly
				me.power = ""
				KartBrain.think(race, me, STEP)
				race.step(STEP)
				time += STEP
				cut += int(me.cut and sly)
				var now := track.at(me.s, me.u, me.cut)
				jerk = maxf(jerk, old.distance_to(now) - me.speed * STEP)
				old = now
			times.append(time)
		check(cut > 40 and jerk < 0.9 and times[0] < times[1] - 0.2, "%s: the shortcut is smooth (%.1f m) and quicker (%.1f s instead of %.1f s)" % [id, jerk, times[0], times[1]])
	# at the wall between the two roads everybody comes to one side of it
	var race := _alone()
	for u: float in [-14.0, -9.5, -6.0, 0.0]:
		race.me.cut = false
		race.me.s = race.track.split - 14.0
		race.me.u = u
		race.me.turn = 0.0
		race.me.way = 0.0
		race.me.speed = 24.0
		race.help = 1.0
		_drive(race, 1.0)
		check(absf(race.me.u) <= race.track.half_at(race.me.s, race.me.cut) and race.me.cut == (u < -7.0) and race.me.speed > 12.0, "from u %.1f: %s" % [u, "shortcut" if race.me.cut else "road"])
	# over the canyon also the slowest one
	race = _alone("bones")
	race.me.s = race.track.jump.x - 12.0
	race.me.speed = 3.0
	_drive(race, 9.0)
	check(race.me.s > race.track.jump.y and race.me.high == 0.0, "nobody falls into the canyon")


func _movers() -> void:
	var all := true
	for kind: String in KartMover.KINDS:
		all = all and ResourceLoader.exists("res://assets/models/kart/mover_%s.glb" % kind)
	check(all, "every mover has a model")
	var race := _race("dino")
	race.start()
	for who in race.racers:
		who.s = -300.0 - who.index * 9.0
	var mover := race.movers[0]
	var seen: Array[bool] = []
	race.bumped.connect(func(who: KartRacer, _what: KartMover, strong: bool) -> void:
		if who == race.me:
			seen.append(strong))
	for strong: bool in [false, true]:
		race.me.speed = 24.0
		race.me.bumped = 0.0
		race.me.spun = 0.0
		race.me.rainbow = 5.0 if strong else 0.0
		for i in 10:
			race.me.s = mover.s - 0.5
			race.me.u = mover.u
			race.step(STEP)
		if not strong:
			check(race.me.speed < 16.0 and race.me.spun < 0.6, "running into the triceratops only slows it for a moment")
	check(seen == [false, true] and not mover.there(race.time), "somebody strong sends it away (%s)" % [seen])
	race = _race("moon")
	race.start()
	for one in race.movers:
		if one.helps():
			race.me.s = one.s - 0.5
			race.me.u = one.u
			race.me.boost = 0.0
			race.step(STEP)
	check(race.me.boost > 1.0 and race.me.spun == 0.0, "the light of the saucer helps")


func _last_lap() -> void:
	var race := _alone()
	var said := [0]
	race.finale.connect(func() -> void: said[0] += 1)
	var strip: Dictionary = race.track.late[0]
	for lap in 2:
		race.me.s = race.track.long * lap + float(strip.s) - 4.0
		race.me.u = strip.u
		race.me.boost = 0.0
		race.me.speed = 20.0
		if lap == 0:
			_drive(race, 0.5)
			check(race.me.boost == 0.0, "the golden strips sleep in the first lap")
			race.me.s = race.track.long - 3.0
			_drive(race, 0.5)
		else:
			_drive(race, 0.5)
	check(said[0] == 1 and race.me.boost > 0.0, "and work in the last one")


func _races() -> void:
	for id: String in Catalog.KART_TRACKS:
		var race := _race(id, 0.5, 11)
		var laps := [0]
		race.lapped.connect(func(who: KartRacer, _lap: int) -> void: laps[0] += int(who == race.me))
		race.start()
		var time := 0.0
		while not race.over and time < 200.0:
			time += STEP
			if not race.me.done():
				KartBrain.think(race, race.me, STEP)
			race.step(STEP)
		var places := race.racers.map(func(who: KartRacer) -> int: return who.place)
		places.sort()
		check(race.over and time > 38.0 and time < 110.0 and places == [1, 2, 3, 4, 5, 6, 7, 8] and laps[0] == 1, "%s: everybody reaches the finish (%.0f s)" % [id, time])
	var race := _race()
	race.start()
	_drive(race, 12.0)
	race.hurry()
	check(race.over and race.racers.all(func(who: KartRacer) -> bool: return who.done()), "nobody waits for the last ones")


func _saved() -> void:
	save.path = "user://test_kart.json"
	save.kart = save._known_kart(null)
	save.coins = 100
	check(save.has_kart("red") and not save.has_kart("royal") and save.kart_open("town") and not save.kart_open("dino"), "a new player has the free ones")
	check(not save.buy_kart("royal") and save.coins == 100, "too few coins: nothing happens")
	check(save.buy_kart("fish") and save.has_kart("fish") and save.coins == 100 - Catalog.KARTS["fish"], "a kart is bought")
	var before: int = save.coins
	var result: Dictionary = save.kart_over("town", 1, 12)
	check(save.coins == before + Catalog.KART_COINS[0] + 12 and result.best and save.kart.wins == 1 and save.kart.level > 0.0, "a won race pays and the others get better")
	save.kart_over("town", 8, 0)
	check(is_equal_approx(save.kart.level, 0.0) and save.kart.best["town"] == 1, "a lost one makes them gentler, the best place stays")
	var again: Dictionary = save._known_kart(JSON.parse_string(JSON.stringify(save.kart)))
	check(again == save.kart, "the save comes back the same")
	var bad: Dictionary = save._known_kart({"level": "x", "tracks": [1, "mars", "dino", "dino"], "cars": "no", "car": "royal", "best": {"town": 9, "mars": 1}, "auto": 3})
	check(bad.tracks == ["dino"] and bad.cars == [] and bad.car == "red" and bad.best == {} and bad.auto == false, "a broken save does no harm")


func _touch(at: Vector2, down: bool, finger: int) -> void:
	var event := InputEventScreenTouch.new()
	event.position = root.get_final_transform() * at
	event.pressed = down
	event.index = finger
	Input.parse_input_event(event)


func _drag(at: Vector2, by: Vector2, finger: int) -> void:
	var event := InputEventScreenDrag.new()
	event.position = root.get_final_transform() * at
	event.relative = by
	event.index = finger
	Input.parse_input_event(event)


func _on_screen() -> void:
	save.path = "user://test_kart_2.json"
	save.kart = save._known_kart(null)
	save.penguins.assign(["kaniek", "chick"])
	save.coins = 200
	change_scene_to_file("res://scenes/kart.tscn")
	await wait_frames(4)
	game = current_scene
	check(game.state == "choose" and game.actors.size() == KartRound.COUNT and game.me.car == "red", "eight karts stand at the start")
	var signs := get_nodes_in_group("kart_arrows")
	check(not signs.is_empty() and signs.all(func(sign_: Node3D) -> bool:
		var s: float = sign_.get_meta("s")
		return sign_.global_basis.x.dot(game.track.at(s + 25.0, 0.0) - sign_.global_position) > 0.0), "arrows point where the road goes")
	game.choose("chick")
	check(game.me.species == "chick" and game.actors[0].penguin.species == "chick", "another penguin sits down")
	game.hud.open_garage()
	await wait_frames(3)
	(game.hud._window.find_child("fish", true, false) as Button).pressed.emit()
	await wait_frames(2)
	check(save.has_kart("fish") and save.kart.car == "fish" and game.me.car == "fish", "a kart is bought in the garage and stands there at once")
	(game.hud._window.find_child("royal", true, false) as Button).pressed.emit()
	check(not save.has_kart("royal") and game.me.car == "fish", "one that is too dear stays closed")
	game.go_back()
	await wait_frames(2)
	check(current_scene == game and game.state == "choose", "back closes the garage first")
	game.hud.open_tracks()
	await wait_frames(3)
	var cards: Node = game.hud._window.find_child("Grid", true, false)
	check(cards.get_child_count() == Catalog.KART_TRACKS.size(), "all tracks are in one window")
	(cards.get_node("dino") as Button).pressed.emit()
	await wait_frames(2)
	game.start()
	check(game.state == "choose" and save.coins < 150, "a closed track is not driven")
	game.choose_track("room")
	await wait_frames(2)
	check(game.track.id == "room" and game.actors.size() == KartRound.COUNT, "another track is laid")
	game.start()
	for i in 200:
		if game.state == "run":
			break
		await process_frame
	check(game.state == "run", "after three lamps it starts")
	await wait_frames(30)
	check(game.me.speed < 1.0, "it waits for the gas")
	var pad: KartPad = game.hud.pad
	var out := pad.get_global_transform_with_canvas()
	var pedal: Vector2 = out * pad.pedal_at().get_center()
	_touch(pedal, true, 1)
	await wait_frames(60)
	check(pad.gas and game.me.speed > 10.0, "a thumb on the pedal drives (%.1f m/s)" % game.me.speed)
	_touch(Vector2(220, 500), true, 0)
	_drag(Vector2(320, 500), Vector2(100, 0), 0)
	await wait_frames(3)
	check(pad.steer > 0.9 and game.me.steer > 0.9 and pad.gas, "the other thumb steers at the same time")
	_touch(Vector2(320, 500), false, 0)
	await wait_frames(2)
	check(pad.steer == 0.0, "letting go straightens the wheel")
	game.me.rolling = 0.0
	game.me.power = "bubble"
	_drag(out * pad.power_at(), Vector2(-100, 0), 1)
	await wait_frames(2)
	check(game.me.bubble > 0.0 and pad.gas, "the thumb slides to the power without letting the gas go")
	_drag(out * pad.drift_at(), Vector2(-100, 100), 1)
	await wait_frames(3)
	check(pad.drift and game.me.slip and game.me.wish > 0.0 and pad.gas, "and on to the drift button")
	_touch(out * pad.drift_at(), false, 1)
	await wait_frames(20)
	check(not pad.gas, "letting go lets the gas go")
	pad.auto = true
	await wait_frames(2)
	check(pad.gas, "with the switch the gas presses itself")
	game.robot = true
	game.me.coins = 7
	var before: int = save.coins
	for who: KartRacer in game.race.racers:
		who.s += game.race.finish() - 60.0
	for what: String in KartRound.POWERS:  # every picture once
		game.me.power = what
		game.press()
		await wait_frames(4)
	check(game._late.all(func(node: Node3D) -> bool: return node.visible), "in the last lap more strips shine")
	for actor: Node3D in game._movers:
		actor.hit(true)
	for i in 900:
		if game.state == "card":
			break
		await process_frame
	check(game.state == "card" and game.me.done() and save.coins >= before + 7 + Catalog.KART_COINS[-1], "finish, podium and coins")
	await wait_frames(60)
	check(game.find_child("Result", true, false) != null, "the card shows the place")
	var paid: int = save.coins
	game.bank()
	check(save.coins == paid, "paid only once")
	game.go_back()
	await wait_frames(5)
	check(current_scene != game, "back to the bay")
