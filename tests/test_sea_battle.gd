extends "res://tests/test_base.gd"
## Battles of the galleon: kinds of shots, barrels of fireworks, ramming, friends and the other deck (sea_voyage.gd, sea_ammo.gd, sea_boarding.gd).

const STEP := 1.0 / 30.0


func run() -> void:
	_shots()
	_fireworks()
	_ram()
	_friends()
	_boarding()
	await _on_screen()


func _trip(ship := "galleon", seed_ := 3) -> SeaVoyage:
	var trip := SeaVoyage.new(ship, ["kaniek", "chef", "pirate"], {"at": [60.0, 200.0, 0.0]}, seed_)
	trip.storm.waits = 9999.0
	trip.kraken.state = "away"  # not at home
	trip.kraken.waits = 99999.0
	return trip


func _only(trip: SeaVoyage, kind: String, at: Vector2) -> SeaShip:
	var one: SeaShip
	for rival in trip.rivals:
		if rival.kind == kind:
			one = rival
	trip.rivals = [one] as Array[SeaShip]
	trip.things.clear()
	trip.me.at = Vector2(60, 200)
	trip.me.sail = 0.0
	one.at = at
	one.home = at
	one.goal = at
	return one


func _shots() -> void:
	var known: Dictionary = {}
	var kind := "ball"
	for i in 5:
		known[kind] = true
		kind = SeaAmmo.after(kind)
	check(known.size() == 5 and kind == "ball", "five kinds of shots, round and round")
	for ammo in SeaAmmo.ORDER:
		for ship: String in ["boat", "royal"]:
			var trip := _trip(ship)
			var foe := _only(trip, "fox", Vector2(90, 200))
			foe.holds = 400.0
			trip.me.ammo = ammo
			var shown := [0]
			trip.fell.connect(func(shot: Dictionary, _what: String, _who: SeaShip) -> void: shown[0] += int(shot.who == trip.me))
			var bubbles := 0
			var high := false
			for i in int(40.0 / STEP):
				trip.me.at = Vector2(60, 200)
				trip.me.yaw = 0.0
				trip.me.snow = 0.0
				if trip.me.loaded >= 1.0:
					trip.fire()
				trip.step(STEP)
				high = high or foe.bubble > 0.0
				bubbles += int(foe.bubble > 0.0 and trip.shots.any(func(shot: Dictionary) -> bool: return shot.who == foe and shot.time < -0.2))
			var rate := foe.snow / 40.0
			print("%s %s: %.2f snow a second, %d balls" % [ship, ammo, rate, shown[0]])
			check(foe.snow >= 5.0, "%s from the %s reaches the ship (%.1f)" % [ammo, ship, foe.snow])
			check(high == (ammo == "bubble") and bubbles == 0, "only the bubble lifts a ship, and it cannot shoot then")
	var trip := _trip()
	_only(trip, "gull", Vector2(-500, -300))
	trip.fire()
	check(trip.shots.size() == trip.me.guns * 2, "nobody there: a salute on both sides")
	trip.shots.clear()
	trip.me.loaded = 1.0
	trip.fire(Vector2(100, 205))
	check(trip.shots.size() == trip.me.guns and trip.shots.all(func(shot: Dictionary) -> bool: return (shot.to as Vector2).distance_to(Vector2(100, 205)) < 5.0), "by hand: where the player looks")
	# everything that floats can be shot
	trip.shots.clear()
	trip.things.append({"kind": "barrel", "at": Vector2(100, 200), "coins": 3, "id": 9001})
	var got := []
	trip.picked.connect(func(thing: Dictionary) -> void: got.append(thing.kind))
	trip.me.loaded = 1.0
	trip.fire(Vector2(100, 200))
	for i in 120:
		trip.step(STEP)
	check("barrel" in got, "a barrel can be shot")
	var land := SeaChart.at("harbor")
	trip._throw(trip.me, land, 0, true)
	for i in 300:
		trip.step(STEP)
	check("nut" in got, "something falls down on an island")


func _fireworks() -> void:
	var trip := _trip()
	var foe := _only(trip, "bear", Vector2(100, 200))
	var booms := []
	trip.boomed.connect(func(at: Vector2, _hop: bool) -> void: booms.append(at))
	for i in 3:
		trip.things.append({"kind": "boom", "at": Vector2(110 + i * 14, 206), "coins": 5, "id": 9100 + i})
	trip._burst(Vector2(99, 214))
	check(booms.size() == 1 and foe.snow >= SeaVoyage.BOOM_SNOW and foe.state == "fight", "fireworks beside a ship: snow on it")
	for i in 60:
		trip.step(STEP)
	check(booms.size() == 4 and not trip.things.any(func(one: Dictionary) -> bool: return one.kind in ["boom", "lit"] and one.id >= 9100 and one.id < 9103), "one barrel lights the next (%d)" % booms.size())


func _ram() -> void:
	var trip := _trip()
	var foe := _only(trip, "walrus", Vector2(60, 240))
	trip.me.yaw = 0.0
	trip.me.sail = 1.0
	trip.me.speed = 12.0
	var times := [0]
	trip.rammed.connect(func(_who: SeaShip) -> void: times[0] += 1)
	for i in 120:
		trip.step(STEP)
	check(times[0] == 1 and foe.snow >= SeaVoyage.RAM and foe.state == "fight", "the bow hits: a bump, snow, a battle (%d, %.1f)" % [times[0], foe.snow])


func _friends() -> void:
	var trip := _trip()
	var all: Array[SeaShip] = []
	for rival in trip.rivals:
		if not rival.small():
			all.append(rival)
	for i in 3:
		all[i].state = "beaten"
		trip.peace(all[i], true)
	check(trip.friends().size() == SeaVoyage.FRIENDS and all[0].state == "away", "two friends at once, the first one goes home")
	var friend := all[1]
	friend.at = Vector2(60, 180)
	trip.me.sail = 1.0
	trip.mate = true
	trip.course = Vector2(-60, 262)
	for i in int(20.0 / STEP):
		trip.step(STEP)
	check(friend.at.distance_to(trip.me.at) < 75.0, "a friend keeps up (%.0f m)" % friend.at.distance_to(trip.me.at))
	trip.fire()
	check(trip.target() != friend, "nobody shoots at a friend")
	var foe := all[3]
	foe.at = trip.me.at + Vector2(30, 0)
	foe.state = "fight"
	foe.holds = 99.0
	trip.foe = foe
	trip.shots.clear()
	for i in int(14.0 / STEP):
		trip.me.loaded = 0.0
		foe.at = trip.me.at + Vector2(30, 0)
		trip.step(STEP)
	check(foe.snow > 0.9, "friends shoot, too (%.1f)" % foe.snow)


func _boarding() -> void:
	for kind: String in ["gull", "crab", "walrus", "bear", "fox", "octopus"]:
		for level: float in [0.0, 1.0]:
			var ship := SeaShip.new(kind)
			var play := SeaBoarding.new(ship, 2, level, 5)
			var falls := [0, 0]
			play.struck.connect(func(who: Dictionary, last: bool) -> void:
				falls[0] += int(who.kind == "me")
				falls[1] += int(last))
			var gold := [0]
			play.opened.connect(func(coins: int) -> void: gold[0] = coins)
			var there := true
			var i := 0
			while play.stage != "done" and i < int(150.0 / STEP):
				i += 1
				play.step(STEP, play.clever(STEP))
				for one: Dictionary in [play.hero] + play.pals:
					there = there and play.deck.height(one.at) > SeaDeck.NO
			print("%s level %.0f: %.0f s, %d falls, %d overboard, %d coins" % [kind, level, i * STEP, falls[0], falls[1], gold[0]])
			check(play.stage == "done" and there, "the %s ship can be won on its deck" % kind)
			check(falls[1] >= 1 and gold[0] >= 15 and i * STEP > 8.0 and i * STEP < 75.0, "long enough for fun, and gold for it")
	var trip := _trip()
	var foe := _only(trip, "fox", Vector2(95, 200))
	check(not trip.can_board(), "nobody boards a peaceful ship")
	trip._snowed(foe, trip.me)
	check(trip.can_board(), "but in a battle")
	var one := trip.board()
	check(trip.paused and one.pals.size() == 2, "two friends come along")
	trip.unboard(foe, false)
	check(not trip.paused and foe.state == "fight" and trip.foe == foe, "one may go back at any time")
	var won := []
	trip.won.connect(func(who: SeaShip) -> void: won.append(who))
	trip.board()
	trip.unboard(foe, true)
	check(won == [foe] and trip.foe == null, "and win there")


func _on_screen() -> void:
	var save := root.get_node("Save")
	save.path = "user://test_sea_battle.json"
	save.penguins.assign(["kaniek", "chef", "pirate", "blue"])
	save.coins = 0
	save.sea.ships = ["galleon"]
	save.sea.ship = "galleon"
	save.sea.flags = []
	save.sea.ammo = "ball"
	save.sea.voyage = {"at": [40.0, 150.0, 0.6], "level": 0.0}
	change_scene_to_file("res://scenes/sea.tscn")
	await process_frame
	await process_frame
	var game := current_scene
	check(game.voyage != null, "the sea opens")
	for rival: SeaShip in game.voyage.rivals:  # nobody comes across by chance
		if rival.at.distance_to(game.voyage.me.at) < 160.0:
			rival.home += Vector2(330, 0)
			rival.at = rival.home
	game.start()
	game.voyage.storm.waits = 9999.0
	game.voyage.kraken.state = "away"
	game.voyage.kraken.waits = 99999.0
	for i in 5:
		game.press("ammo_ball")
		check(save.sea.ammo == game.voyage.me.ammo, "the kind of shot is kept")
		game.voyage.me.loaded = 1.0
		game.press("cannon")
		await _frames(25)
	await _frames(40)
	# a gun by hand
	game.press("steps")
	var spot: Array = game.mine.spots("guns_l")[0]
	game.mine.captain().at = game.mine.deck.nearest(Vector2(spot[0], spot[2]))
	await _frames(3)
	check(game.hud.pad.buttons[0] == "cannon", "a gun is near")
	game.press("cannon")
	check(game.state == "gun", "the gun is in hand")
	var before: Vector2 = game.gun_goal()
	game.hud.pad.turned.emit(Vector2(0.1, 0.05))
	await _frames(3)
	check(before.distance_to(game.gun_goal()) > 2.0, "a finger moves the ring")
	game.voyage.shots.clear()
	game.voyage.me.loaded = 1.0
	game.press("cannon")
	check(game.voyage.shots.size() == game.voyage.me.guns, "and it fires")
	game.press("fly")
	check(game.state == "fly", "the captain flies")
	await _frames(170)
	check(game.state == "sail" and save.coins > 0, "and comes back")
	game.state = "deck"
	game.press("ladder")
	game.press("fly")
	check(game.state == "fly", "a dive from the crow's nest")
	await _frames(170)
	check(game.state == "sail", "and he comes back, too")
	# a battle with everything
	for kind: String in ["octopus", "fox"]:
		var foe: SeaShip
		for rival: SeaShip in game.voyage.rivals:
			if rival.kind == kind:
				foe = rival
			elif rival.at.distance_to(game.voyage.me.at) < 120.0:
				rival.at += Vector2(300, 0)
		foe.state = "sail"
		foe.at = game.voyage.me.at + game.voyage.me.left() * (28.0 if kind == "fox" else 50.0)
		game.voyage.me.sail = 0.0  # it does not leave the other one behind
		game.voyage.me.speed = 0.0
		game.voyage.me.ammo = "bubble"
		game.voyage._snowed(foe, game.voyage.me)
		game.voyage.me.loaded = 1.0
		game.press("cannon")
		await _frames(115)
		foe.bubble = minf(foe.bubble, 0.05)
		game.voyage.things.append({"kind": "boom", "at": foe.at + Vector2(3, 0), "coins": 5, "id": 70000})
		game.voyage.things.append({"kind": "boom", "at": foe.at + Vector2(9, 0), "coins": 5, "id": 70001})
		await _frames(3)
		game.voyage._burst(foe.at)
		game.voyage.rammed.emit(foe)
		await _frames(30)
		foe.at = game.voyage.me.at + game.voyage.me.left() * (28.0 if kind == "fox" else 50.0)
		await _frames(2)
		if game.state != "shake":
			check("board" in game.hud.pad.buttons, "the button for boarding is there (%s, %s, bubble %.1f, %.0f m, foe %s, %s)" % [game.state, foe.state, foe.bubble, foe.at.distance_to(game.voyage.me.at), game.voyage.foe == foe, game.voyage.paused])
			game.press("board")
			check(game.state == "board" and game.voyage.paused, "over to the %s" % kind)
			await _frames(80)
			if kind == "octopus":  # away again
				game.press("wheel")
				await _frames(45)
				check(game.state == "sail" and not game.voyage.paused and not kind in save.sea.flags, "and back")
				game.voyage.peace(foe)
				continue
			game._board.robot = true
			for i in 2400:
				await process_frame
				if game.state != "board":
					break
			check(game.state == "shake" and kind in save.sea.flags, "the flag is won (%s)" % game.state)
		await _frames(60)
		game._farewell()
		check(foe.state == "friend" and game.mine.model.find_child("Trophy_" + kind, true, false) != null, "the %s comes along, its flag is on board (%s, %s)" % [kind, foe.state, game.mine.model.get_children().map(func(one: Node) -> String: return str(one.name)).filter(func(one: String) -> bool: return "Troph" in one)])
		await _frames(60)
	check(game.find_children("*", "SeaBoardingView", true, false).is_empty(), "nothing is left of the boarding")
	save.save_game()
	save.sea.flags = []
	save.load_game()
	check("fox" in save.sea.flags, "the flags are saved")


func _frames(many: int) -> void:
	for i in many:
		await process_frame
