extends "res://tests/test_base.gd"
## The small arenas of "the last one on the floe": their ground, ways on several floors, teams, everyone alone, and all of it on the screen.


func run() -> void:
	for map in FloeArena.MAPS:
		_arena(map)
	_floors()
	_teams()
	_alone()
	_whole()
	await _on_screen()


func _match(mode := "team", map := "castle", level := 0.5) -> FloeMatch:
	var species: Array[String] = []
	species.assign(Catalog.RARITY.keys())
	return FloeMatch.new(species.slice(0, 8), level, 3, mode, map)


func _put(game: FloeMatch, who: FloeFighter, at: Vector3) -> void:
	who.at = Vector3(at.x, game.land.ground(Vector2(at.x, at.z), at.y), at.z)
	who.move = Vector3.ZERO
	who.state = "play"
	who.floor = true
	who.swims = false
	who.safe = 0.0


## Walks straight on for some seconds, alone.
func _walk(game: FloeMatch, who: FloeFighter, way: Vector2, seconds: float) -> float:
	var highest := who.at.y
	for i in int(seconds * 30.0):
		who.want = way
		game._move(who, 1.0 / 30.0)
		highest = maxf(highest, who.at.y)
	return highest


func _arena(map: String) -> void:
	var game := _match("team", map)
	var land := game.land
	# the file belongs to what stands there now
	var fresh := FloeData.new()
	FloeNav.bake(land, fresh)
	check(fresh.spots.size() == land.data.spots.size() and fresh.links == land.data.links, "%s: the ways are up to date (tools/floe/bake.gd)" % map)
	var uneven := 0
	for x in range(-40, 41, 2):
		for y in range(-24, 25, 2):
			var p := Vector2(x, y)
			if absf(land.ground(p, 2.0) - land.ground(-p, 2.0)) > 0.35 and FloeArena.inside(p) > 1.5:
				uneven += 1
	check(uneven < 25, "%s: both halves are the same (%d differ)" % [map, uneven])
	var blue := FloeArena.homes(0)
	var orange := FloeArena.homes(1)
	var there := game.nav.path(Vector3(blue[0].x, 2.4, blue[0].y), Vector3(orange[0].x, 2.4, orange[0].y))
	check(there.size() > 10 and there[-1].distance_to(orange[0]) < 2.5, "%s: a way from base to base" % map)
	var lost: Array[Vector3] = []
	for at in FloeArena.treats(map):
		var high := land.ground(Vector2(at.x, at.z), at.y + 0.3)
		var near := game.nav.spots[game.nav.nearest(Vector3(at.x, high, at.z))]
		var way := game.nav.path(Vector3(blue[0].x, 2.4, blue[0].y), Vector3(at.x, high, at.z))
		if absf(high - at.y) > 0.3 or way.is_empty() or way[-1].distance_to(Vector2(at.x, at.z)) > 2.5 or absf(near.y - high) > 0.4:
			lost.append(at)
	check(lost.is_empty(), "%s: everything to find can be reached %s" % [map, lost])
	for team in 2:
		for home in FloeArena.homes(team):
			if not game.walkable(home):
				lost.append(Vector3(home.x, 0, home.y))
	for home in FloeArena.ALONE:
		if not game.walkable(home):
			lost.append(Vector3(home.x, 0, home.y))
	check(lost.is_empty(), "%s: one comes back on free ground %s" % [map, lost])
	game.close()


func _floors() -> void:
	# castle: up the ramp, along the wall, through the gate under it, down the slide
	var game := _match("team", "castle")
	var me := game.me
	_put(game, me, Vector3(-25.6, 2.9, -6.7))
	var way := Vector2(-11.6, -15.4) - Vector2(-22.2, -8.8)
	check(_walk(game, me, way.normalized(), 3.2) > 4.0 and me.at.y > 4.0, "up the ramp onto the wall (%.1f)" % me.at.y)
	_put(game, me, Vector3(0, 1.3, -13))
	_walk(game, me, Vector2(0, -1), 1.3)
	check(me.at.z < -18.3 and me.at.y < 1.6, "through the gate, under the wall %s" % me.at)
	_put(game, me, Vector3(-10.9, 4.4, -14.4))
	check(me.at.y > 3.7, "at the top of the slide (%.1f)" % me.at.y)
	_walk(game, me, Vector2(0.53, 0.85), 0.3)
	var slides := me.belly
	_walk(game, me, Vector2.ZERO, 1.2)
	check(slides and me.at.y < 1.6 and me.at.z > -9.5, "on the belly down the slide %s" % me.at)
	_put(game, me, Vector3(-11, 1.3, 0))
	check(_walk(game, me, Vector2(1, 0), 4.0) > 2.3 and me.at.x > 9.0 and not me.swims, "over the bridge %s" % me.at)
	game.close()
	game = _match("team", "port")
	me = game.me
	_put(game, me, Vector3(-12.0, 1.4, 4.85))
	check(_walk(game, me, Vector2(0.93, -0.37), 2.2) > 2.7 and absf(me.at.y - 2.8) < 0.1, "over the plank onto the ship %s" % me.at)
	_put(game, me, Vector3(0, 0, -11))
	me.at.y = -0.4
	me.swims = true
	me.floor = false
	_walk(game, me, Vector2(1, 0), 2.0)
	check(not me.swims and me.at.y > 1.0, "out of the water again %s" % me.at)
	game.close()
	game = _match("team", "candy")
	me = game.me
	_put(game, me, Vector3(-4, 3.2, -16.4))
	_walk(game, me, Vector2.ZERO, 1.5)
	check(me.at.x > 0.3 and me.at.y > 2.8, "the belt carries along %s" % me.at)
	_put(game, me, Vector3(-14, 4.0, -5))
	me.at.y = 4.0
	me.floor = false
	check(_walk(game, me, Vector2.ZERO, 1.2) > 5.0 and me.bounced > 0, "jelly throws one up")
	game.close()


func _teams() -> void:
	var game := _match()
	check(game.fighters.filter(func(one: FloeFighter) -> bool: return one.team == 0).size() == 4 and game.points == [0, 0], "four against four")
	check(game.fighters.all(func(one: FloeFighter) -> bool: return one.bag.size() == 1 and one.state == "fall" and one.glides and signf(one.at.x) == (-1.0 if one.team == 0 else 1.0)), "everybody at home, with a launcher")
	for i in 100:
		for one in game.fighters:
			game._fall(one, 1.0 / 30.0) if one.state == "fall" else null
	check(game.fighters.all(func(one: FloeFighter) -> bool: return one.state == "play" and not one.glides), "down in three seconds")
	var me := game.me
	var foe := game.fighters[5]
	foe.safe = 0.0
	foe.safe = 1.0
	game._lose(foe, me, 500.0)
	check(foe.state == "play", "nothing hurts right after coming back")
	foe.safe = 0.0
	var before := game.points[0]
	game._lose(foe, me, 500.0)
	check(foe.state == "down" and game.points[0] == before + 1 and me.knocked >= 1, "a snowman is a point")
	var gun: String = foe.bag[0].kind
	for i in 95:
		game._frozen(foe, 1.0 / 30.0) if foe.state == "down" else null
	check(foe.state == "fall" and foe.glides and foe.life == 100.0 and foe.safe > 2.0 and foe.at.x > 18.0 and foe.bag[0].kind == gun, "gliding back at home after three seconds, with everything")
	game.points.assign([19, 12])
	foe.state = "play"
	foe.safe = 0.0
	var ended := [false]
	game.finished.connect(func() -> void: ended[0] = true)
	game._lose(foe, me, 500.0)
	game._count()
	check(ended[0] and me.place == 1 and foe.place == 2, "twenty snowmen win")
	game.close()
	game = _match()
	game.points.assign([5, 5])
	game.time = 181.0
	game._count()
	check(not game.over, "equal when the time is over: the next one decides")
	game.points[1] = 6
	game._count()
	check(game.over and game.me.place == 2, "then it is decided")
	game.close()


func _alone() -> void:
	var game := _match("solo", "candy")
	check(game.points.size() == 8 and game.enemies(game.me, game.fighters[1]), "everyone alone")
	game.points.assign([4, 7, 4, 1, 9, 0, 2, 3])
	game.time = 181.0
	game._count()
	check(game.over and game.me.place == 3 and game.fighters[4].place == 1, "places by snowmen (%d)" % game.me.place)
	game.close()


## Whole matches of the computer.
func _whole() -> void:
	for map in FloeArena.MAPS:
		var game := _match("team" if map != "port" else "solo", map, 0.8)
		var steps := 0
		var fell := 0
		while not game.over and steps < 9000:
			if game.me.state == "play":
				game.me.brain.think(1.0 / 30.0)
			game.step(1.0 / 30.0)
			steps += 1
			for who in game.fighters:
				if who.at.y < -3.0 or absf(who.at.x) > 60.0:
					fell += 1
		check(game.over and fell == 0 and steps > 1200, "%s: a whole match, %d s, %s" % [map, game.time, game.points])
		game.close()


## Chooses what to play in the window with the four pictures.
func _play(hud: Node, mode: String) -> void:
	(hud.find_child("Mode", true, false) as Button).pressed.emit()
	await wait_frames(2)
	(hud._window.find_child("Mode" + mode, true, false) as Button).pressed.emit()
	await wait_frames(2)
	check(not is_instance_valid(hud._window), "the window with the four pictures closes")


func _on_screen() -> void:
	save.coins = 0
	for one: String in ["kaniek", "chick"]:
		if not one in save.penguins:
			save.penguins.append(one)
	save.floe = save._known_floe({"mode": "nonsense"})
	check(save.floe.mode == "last", "an unknown mode is the island")
	change_scene_to_file("res://scenes/floe.tscn")
	await wait_frames(3)
	var scene := current_scene
	await _play(scene.hud, "Solo")
	check(save.floe.mode == "solo" and not scene.hud._picks[1].visible, "alone there is no friend to choose")
	await _play(scene.hud, "Team")
	# the shop with gliders
	save.coins = 90
	(scene.hud.find_child("Glider", true, false) as Button).pressed.emit()
	await wait_frames(2)
	var shop: Node = scene.hud._window
	check(shop.find_child("Grid", true, false).get_child_count() == Catalog.GLIDERS.size(), "all gliders in the shop")
	(shop.find_child("glider_dragon", true, false) as Button).pressed.emit()
	check(not save.has_glider("glider_dragon") and save.coins == 90, "too dear")
	(shop.find_child("glider_pizza", true, false) as Button).pressed.emit()
	check(save.has_glider("glider_pizza") and save.floe.glider == "glider_pizza" and save.coins == 90 - Catalog.GLIDERS.glider_pizza, "pizza bought")
	await wait_frames(20)
	check(scene.actors[0]._glider.id == "glider_pizza" and scene.actors[0]._glider.visible and scene.actors[0].position.y > 0.3, "and shown at once")
	check(save._known_floe({"glider": "glider_dragon", "gliders": ["x", 3]}).glider == "umbrella" and save._known_floe(save.floe).glider == "glider_pizza", "a saved glider only if it is one's own")
	for id: String in Catalog.GLIDERS:
		check(ResourceLoader.exists("res://assets/ui/%s.png" % id) and ResourceLoader.exists("res://assets/models/floe/%s.glb" % (FloeDye.DYES[id].of if FloeDye.DYES.has(id) else id)) and FloeGlider.KINDS.has(id) and tr("GLIDER_" + id.trim_prefix("glider_").to_upper()) != "GLIDER_" + id.trim_prefix("glider_").to_upper(), "%s has everything" % id)
	scene.hud.go_pressed.emit()
	await wait_frames(2)
	var window: Node = scene.hud._window
	check(window != null and scene.state == "choose", "first: where to play")
	check(scene.hud.close_window() and scene.state == "choose", "back closes the maps")
	await wait_frames(2)
	scene.hud.open_maps()
	await wait_frames(2)
	(scene.hud._window.find_child("MapCandy", true, false) as Button).pressed.emit()
	await wait_frames(3)
	check(scene.state == "run" and scene.game is FloeMatch and scene.actors.size() == 8, "the match runs")
	check(scene.actors.all(func(one: Node) -> bool: return one.find_child("Band", true, false) != null), "everybody has a headband")
	scene.robot = true
	await wait_frames(300)
	scene.game._lose(scene.me, scene.game.fighters[6], 500.0)
	await wait_frames(20)
	check(scene.me.state in ["down", "play", "fall"], "a snowman oneself")
	await wait_frames(110)
	scene.game.points.assign([19, 3])
	scene.game.fighters[6].safe = 0.0
	if scene.game.fighters[6].state == "play":
		scene.game._lose(scene.game.fighters[6], scene.me, 500.0)
	for i in 900:
		if scene.state == "card":
			break
		await process_frame
	await wait_frames(5)
	check(scene.state == "card" and scene.result.coins >= 40 and save.coins >= scene.result.coins, "the card and the coins (%s)" % scene.result)
	check(scene.hud.find_child("Points0", true, false) != null, "with the points of both teams")
