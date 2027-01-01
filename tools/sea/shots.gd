extends SceneTree
## Pictures of the open sea: tools/sea/shots.gd -- <folder> [ship] [what: all or some of "choose sail deck nest rod fight shake map ice sunset night island"] [seed].

var _out := ""


func _initialize() -> void:
	_go.call_deferred()


func _go() -> void:
	var args := OS.get_cmdline_user_args()
	_out = args[0]
	var ship := args[1] if args.size() > 1 else "galleon"
	var what := args[2] if args.size() > 2 and args[2] != "all" else "choose sail deck nest rod fight shake map ice sunset night island"
	DirAccess.make_dir_recursive_absolute(_out)
	var save := root.get_node("Save")
	save.path = "user://screenshot_sea_%s.json" % ship
	save.penguins.assign(["pirate", "kaniek", "chef", "blue", "viking", "propeller", "rainbow", "robot", "king"])
	save.sea.ships = ["sloop", "galleon", "royal", ship]
	save.sea.ship = ship
	save.sea.crew = ["pirate", "kaniek", "chef", "blue", "viking", "propeller"]
	seed(int(args[3]) if args.size() > 3 else 4)
	change_scene_to_file("res://scenes/sea.tscn")
	await process_frame
	await process_frame
	var game: Node = current_scene
	if game.voyage == null:
		quit(1)
		return
	game.voyage.random.seed = 5
	var me: RefCounted = game.voyage.me
	if "choose" in what:
		await _shot("00_choose", 30)
	game.start()
	if "sail" in what:
		await _shot("01_start", 20)
		await _shot("02_sail", 150)
	if "island" in what:
		_put(game, Vector2(-190, 20), 0.4, 60)
		await _shot("03_island", 60)
		_put(game, Vector2(-120, 262), -2.6, 60)
		await _shot("03_harbor", 60)
	if "storm" in what:  # from afar, then every half second in the middle of it, the lightning, the rainbow
		_put(game, Vector2(-520, 330), 1.5, 60)
		var storm: RefCounted = game.voyage.storm
		storm.begin(me)
		await _shot("60_far", 90)
		await _shot("60_far2", 110)
		storm.waits = 0.0
		storm.state = "in"
		storm.at = me.at
		storm.waits = 60.0
		await _shot("61_in", 240)
		for i in 10:
			await _shot("62_ride_%d" % i, 14)
			print("speed %.1f high %.1f air %.2f flights %d" % [me.rush(), me.high, me.air, storm.flights])
		game.world.gale._waits = 0.01
		await _shot("63_bolt", 4)
		game.state = "deck"
		await _shot("64_deck", 40)
		game.state = "sail"
		storm.waits = 0.01
		await _shot("65_end", 130)
		await _shot("66_rainbow", 90)
	if "places" in what:
		for id: String in game.world.get_children().map(func(n: Node) -> String: return str(n.name)):
			var node: Node3D = game.world.get_node_or_null(id)
			if node and not id.begins_with("@") and args.size() > 4 and id in args[4]:
				var off := Vector2(sin(node.rotation.y + 0.5), cos(node.rotation.y + 0.5)) * 82.0
				var at := Vector2(node.position.x, node.position.z) + off
				_put(game, at, atan2(-off.x, -off.y) + 0.25, 60)
				await _shot("30_" + id, 25)
	if "deck" in what:
		game.press("steps")
		await _shot("04_deck", 40)
		game.mine.captain().at = game.mine.deck.nearest(Vector2(0.6, 0.0))
		await _shot("05_deck", 40)
		game._look.x = 2.6
		await _shot("06_deck", 40)
	if "below" in what:  # the rooms under the deck; "do" = everything there is to do too
		game.state = "deck"
		game.course = Vector2.INF
		var hatch: Vector3 = load("res://scripts/world/sea/sea_rooms.gd").HATCH[ship]
		game.mine.captain().at = game.mine.deck.nearest(Vector2(hatch.x, hatch.y - 2.6))
		await _shot("50_hatch", 40)
		game.mine.captain().at = game._hatch_foot()
		await _shot("50_hatch_near", 30)
		game._go_below()
		var below: Node3D = game._below
		var rooms: RefCounted = below.rooms
		await _shot("51_down", 40)
		for i: int in rooms.rooms.size():
			rooms.at = rooms.deck.nearest(Vector2(rooms.middle(i) - 0.4, 1.4))
			await _shot("52_%s" % rooms.rooms[i], 50)
		if "do" in what:
			for stop: String in rooms.stops:
				if stop in ["up", "map"]:
					continue
				rooms.at = rooms.stops[stop].at
				for i in 8:
					await process_frame
				if stop.begins_with("barrel"):
					rooms.hides = int(stop.right(1)) if stop == "barrel2" else 1
				if stop == "soup":
					rooms.soup = 3
				game.press(below.buttons()[0])
				await _shot("53_%s" % stop, 28 if stop in ["soup", "game", "barrel2", "barrel1", "barrel3"] else 75)
				await _shot("53_%s_2" % stop, 40)
				for i in 260:
					if below._play.is_empty() and below._busy <= 0.0:
						break
					await process_frame
				game.go_back() if game.hud.window_open() else null
		game._come_up()
		await _shot("54_up", 30)
	if "nest" in what:
		game.state = "deck"
		game.press("ladder")
		await _shot("07_nest", 40)
		game.press("ladder")
	if "rod" in what:
		game.state = "deck"
		game.press("rod")
		await _shot("08_rod", 40)
		game.press("rod")
	game.state = "sail"
	if "map" in what:
		game.open_map()
		await _shot("09_map", 20)
		game.go_back()
	for sea: Array in [["ice", Vector2(430, -170), 0.6], ["sunset", Vector2(-560, 290), 2.9], ["night", Vector2(430, 300), 1.0]]:
		if sea[0] in what:
			_put(game, sea[1], sea[2], 60)
			await _shot("10_" + sea[0], 70)
	if "land" in what:  # ashore on the islands named in the fifth argument; "plays" = everything there is to play with too
		for id: String in args[4].split(" "):
			await _land(game, id, what)
	if "finds" in what:  # the whale, somebody in the water, a treasure
		_put(game, game.voyage.whale + Vector2(-16, -16), PI / 4.0, 30)
		await _shot("11_whale", 45)
		await _shot("11_whale_2", 25)
		for quest: Dictionary in game.voyage.quests.duplicate():
			_put(game, game.voyage.quest_at(quest) + Vector2(-20, -20), PI / 4.0, 30)
			await _shot("12_" + quest.kind, 12)
			await _shot("12_" + quest.kind + "_2", 45)
		_put(game, game.voyage.treasure_at(game.voyage.crosses[0]) + Vector2(-20, -20), PI / 4.0, 30)
		await _shot("13_chest", 12)
		await _shot("13_chest_2", 50)
	if "ammo" in what:  # every kind of shot at a ship, a battle each
		for kind: String in ["triple", "giant", "rocket", "bubble", "ball"]:
			var foe := _meet(game, "bear" if kind != "bubble" else "walrus", 34.0)
			me.ammo = kind
			me.loaded = 1.0
			game.voyage.fire()
			await _shot("70_%s_1" % kind, 7)
			await _shot("70_%s_2" % kind, 22)
			await _shot("70_%s_3" % kind, {"ball": 10, "triple": 12, "giant": 24, "rocket": 20, "bubble": 48}[kind])
			await _shot("70_%s_4" % kind, 8 if kind != "bubble" else 30)
			foe.bubble = 0.0
			game.voyage.peace(foe)
	if "gun" in what:
		var foe := _meet(game, "fox", 36.0)
		game.state = "deck"
		game._take_gun()
		await _shot("71_gun", 40)
		game._fire_gun()
		await _shot("71_gun_fires", 12)
		game._turn_gun(0.5, -8.0)
		await _shot("71_gun_turned", 10)
		game.voyage.peace(foe)
		game.press("fly")
		await _shot("72_fly", 25)
		await _shot("72_swim", 50)
		await _shot("72_home", 28)
		for i in 60:
			await process_frame
	if "boom" in what:
		_meet(game, "crab", 40.0)
		for i in 3:
			game.voyage.things.append({"kind": "boom", "at": me.at + me.left() * (22.0 + 8.0 * i) + me.ahead() * (14.0 - 5.0 * i), "coins": 5, "id": 90000 + i})
		await _shot("73_barrels", 30)
		game._look.x = 0.5
		game.voyage._burst(me.at + me.left() * 22.0 + me.ahead() * 14.0)
		game.voyage.things.pop_back()
		await _shot("73_boom_1", 5)
		await _shot("73_boom_2", 14)
		await _shot("73_boom_3", 16)
	if "beaten" in what:
		var foe := _meet(game, "bear", 30.0)
		foe.snow = foe.holds - 0.5
		game.voyage._snowed(foe, me)
		await _shot("74_beaten_1", 20)
		await _shot("74_beaten_2", 22)
		await _shot("74_shake", 30)
		game._farewell()
		await _shot("74_friend", 200)
		game._look.x = 2.6
		game.hud.pad.idle = 0.0
		print("friend: ", foe.state, " ", foe.at - me.at, " ", me.left(), " seen ", game.actors[foe].visible)
		await _shot("74_friend_2", 10)
		game.mine.show_trophies(["gull", "crab", "walrus", "bear", "fox", "octopus"])
		game._look.x = 0.0
		await _shot("74_trophies", 70)
		game.press("steps")
		game._look.x = 3.0
		await _shot("74_trophies_2", 40)
	for word: String in what.split(" "):  # board:<who>[:far] = on that ship, the computer plays
		if word.begins_with("board"):
			var bits := word.split(":")
			var who := bits[1] if bits.size() > 1 else "fox"
			_meet(game, who, 52.0 if bits.size() > 2 else 24.0)
			await _shot("75_%s_0" % who, 20)
			game.press("board")
			for i in 5:
				await _shot("75_%s_%d" % [who, i + 1], 9)
			game._board.robot = true
			for i in 14:
				await _shot("76_%s_%02d" % [who, i], 34 if i > 0 else 20)
				if game.state != "board":
					break
			game._farewell() if game.state == "shake" else null
			game.robot = false
	for word in what.split(" "):  # one of the others from near by, in the battle and with its captain on our deck
		if word.begins_with("show:"):
			var who := word.get_slice(":", 1)
			_meet(game, who, 22.0)
			game._look = Vector2(0.7, 0.1)
			await _shot("25_%s" % who, 40)
			game._look = Vector2(-0.9, -0.2)
			await _shot("25_%s_b" % who, 40)
			var rival: RefCounted = game.voyage.foe
			if rival:
				rival.hidden = 0.0
				rival.snow = rival.holds - 1.0
				game.voyage._snowed(rival, me)
				await _shot("26_%s_shake" % who, 75)
				game._farewell()
				await process_frame
	if "fight" in what:
		var i := 0
		for rival: RefCounted in game.voyage.rivals:
			if rival.small() or i > (1 if "two" in what else 0) and not "everybody" in what:
				continue
			i += 1
			_put(game, rival.at + Vector2(-26, 10), 0.0, 30)
			me.yaw = rival.yaw
			game.course = Vector2.INF
			me.loaded = 1.0
			for k in 260:
				root.disable_3d = true
				game.voyage.fire()
				await process_frame
				if rival.state == "fight" and k > 60 and me.loaded < 0.45 and me.loaded > 0.3:
					break
			await _shot("20_fight_" + rival.kind, 1)
			if "shake" in what:
				rival.snow = rival.holds - 1.0
				game.voyage._snowed(rival, me)
				await _shot("21_won_" + rival.kind, 18)
				await _shot("22_shake_" + rival.kind, 50)
				game._farewell()
	quit()


func _land(game: Node, id: String, what: String) -> void:
	var pier: Vector3 = load("res://scripts/world/sea/sea_chart.gd").pier(id)
	_put(game, Vector2(pier.x, pier.y), pier.z, 10)
	await _shot("40_%s_pier" % id, 10)
	game.voyage.buried.assign([{"island": id, "spot": 1}])
	game.voyage.help = {"island": id, "kind": ["chicks", "fish", "shell", "gem", "teddy"][id.length() % 5]}
	game.press("pier")
	var shore: Node3D = game._shore
	var land: RefCounted = shore.land
	await _shot("41_%s_ashore" % id, 25)
	var way: PackedVector2Array = land.deck.way(land.at, land.spots[0].at)
	land.go_to(way[int(way.size() * 0.55)])
	await _shot("42_%s_walk" % id, 45)
	if "treasure" in what:
		land.go_to(land.spots[0].at)
		await _wait_way(land)
		await _shot("43_%s_cross" % id, 30)
		for k in 3:
			game.press("shovel")
			if k == 1:
				await _shot("44_%s_dig" % id, 5)
			for i in 16:
				await process_frame
		await _shot("45_%s_chest" % id, 14)
	if "help" in what:
		land.go_to(land.help.at)
		await _wait_way(land)
		await _shot("46_%s_help" % id, 20)
		for item: Dictionary in land.help.items:
			land.go_to(item.at)
			await _wait_way(land)
		await _shot("47_%s_items" % id, 5)
		land.go_to(land.help.at)
		await _wait_way(land)
		await _shot("48_%s_thanks" % id, 12)
	if "plays" in what:
		for stop: String in land.stops:
			if land.stops[stop].kind == "ships":
				continue
			land.go_to(land.stops[stop].at)
			await _wait_way(land)
			for i in 20:
				await process_frame
			game.press("star")
			await _shot("50_%s_%s" % [id, stop], 62)
			await _shot("50_%s_%s_2" % [id, stop], 28)
			root.disable_3d = true
			while not shore._play.is_empty():
				await process_frame
	shore._leave()
	await _shot("60_%s_away" % id, 25)


func _wait_way(land: RefCounted) -> void:
	root.disable_3d = true
	for i in 900:
		await process_frame
		if land.path.is_empty():
			return
	print("ERROR: the way was too long")


## A battle with that one right now, abeam on the left.
func _meet(game: Node, kind: String, far: float) -> RefCounted:
	var trip: RefCounted = game.voyage
	if trip.foe:
		trip.peace(trip.foe)
	game.state = "sail"
	game.course = Vector2.INF
	_put(game, Vector2(40, 150), 0.6, 0)
	for rival: RefCounted in trip.rivals:
		if rival.kind != kind and rival.at.distance_to(trip.me.at) < 130.0:
			rival.at = trip.me.at + Vector2(-260, 90)
	for rival: RefCounted in trip.rivals:
		if rival.kind == kind:
			rival.state = "sail"
			rival.snow = 0.0
			rival.at = trip.me.at + trip.me.left() * far
			rival.yaw = trip.me.yaw
			rival.speed = 6.0
			trip._snowed(rival, trip.me)
			return rival
	return null


func _put(game: Node, at: Vector2, yaw: float, _frames: int) -> void:
	game.voyage.me.at = at
	game.voyage.me.yaw = yaw
	game.voyage.me.speed = 10.0
	game._jump = true


func _shot(name: String, frames: int) -> void:
	root.disable_3d = true
	for i in frames:
		await process_frame
	root.disable_3d = false
	for i in 2:
		await process_frame
	root.get_texture().get_image().save_png("%s/%s.png" % [_out, name])
	if "weigh" in OS.get_cmdline_user_args()[2]:
		print("%s: %d thousand triangles, %d draws" % [name, Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1000, Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)])
