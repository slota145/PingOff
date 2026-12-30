extends "res://tests/test_base.gd"
## The season road of the snowball battle: steps for every round, stops, the chest, the next land, old saves, the map with its windows, funny snowballs in the round.

var catalog: GDScript


func run() -> void:
	catalog = load("res://scripts/core/catalog.gd")
	_things()
	_walking()
	_old_saves()
	await _map()
	await _flying()


func _things() -> void:
	var looks: Array = []
	var frames: Array = []
	var meshes: GDScript = load("res://scripts/world/battle/battle_meshes.gd")
	var ok := true
	for season in range(1, 13):
		for stop: int in catalog.BATTLE_STOPS.size():
			var gives: Dictionary = catalog.battle_stop(season, stop)
			ok = ok and gives.size() == 1
			if gives.has("look"):
				looks.append(gives.look)
			if gives.has("frame"):
				frames.append(gives.frame)
	check(ok, "something waits at every stop")
	check(looks.size() == catalog.BATTLE_LOOKS.size() and catalog.BATTLE_LOOKS.keys().all(func(look: String) -> bool: return looks.count(look) == 1), "every snowball once")
	check(frames.size() == 8 and catalog.BATTLE_FRAMES.all(func(frame: String) -> bool: return frames.count(frame) == 1), "every frame once")
	for look: String in catalog.BATTLE_LOOKS:
		ok = ok and meshes.LOOKS.has(look) and meshes.of(look) != null and ResourceLoader.exists("res://assets/ui/%s.png" % catalog.BATTLE_LOOKS[look])
	for frame: String in catalog.BATTLE_FRAMES:
		ok = ok and ResourceLoader.exists("res://assets/ui/battle_frame_%s.png" % frame)
	for land: String in catalog.BATTLE_LANDS:
		ok = ok and ResourceLoader.exists("res://assets/ui/battle_season_%s.jpg" % land) and ResourceLoader.exists("res://assets/ui/battle_medal_%s.png" % land)
	check(ok, "all pictures and models are there")
	check(catalog.battle_land(1) == "winter" and catalog.battle_land(4) == "castle" and catalog.battle_land(5) == "winter", "four lands, then again")


func _walking() -> void:
	save.battle = save._known_battle(null)
	save.battle.day = {"day": save.date(), "who": "blue", "left": 0}
	var all: int = catalog.battle_far(catalog.BATTLE_STOPS.size() - 1)
	check(save.battle_over("kaniek", true, 0).steps == 2 and save.battle.steps == 2, "two steps for a won round")
	check(save.battle_over("kaniek", false, 0).steps == 1 and save.battle.steps == 3, "one for a lost one, too")
	save.hunt_over("kaniek", "solo", 0, 1, 0)
	save.yeti_over("kaniek", false, 0, 0, 0)
	check(save.battle.steps == 6, "all ways to play walk on the same road")
	check(save.season_next() == 0 and save.season_ready(0) and save.season_ready(1) and not save.season_ready(2), "two stops wait")
	save.coins = 0
	check(save.season_take(1).look == "melon" and save.battle.looks == ["melon"] and save.battle.look == "", "a snowball is won, not put on by itself")
	check(save.season_take(1).is_empty() and save.season_take(5).is_empty() and save.coins == 0, "neither twice nor too early")
	check(save.season_take(0).coins == 20 and save.coins == 20 and save.season_next() == 2, "coins")
	save.season_wear("look", "gold")
	check(save.battle.look == "", "only what has been won can be worn")
	save.season_wear("look", "melon")
	check(save.battle.look == "melon", "put on")
	save.battle.steps = all - 1
	save.eggs = 3
	check(save.season_take(3).egg == 1 and save.egg_price() == 0, "a free egg")
	check(save.season_take(4).arena == 2 and save.battle_arenas() == [1, 2], "an arena")
	check(save.season_over().is_empty(), "the chest is still far")
	save.battle.steps = all + 1
	save.save_game()
	save.load_game()
	check(save.battle.taken == [1, 0, 3, 4] and save.battle.look == "melon" and save.battle.steps == all + 1, "everything is there after a restart")
	var gifts: int = save.battle.gifts
	var coins: int = save.coins
	var got: Dictionary = save.season_over()
	check(got.land == "winter" and save.battle.season == 2 and save.battle.steps == 1 and save.battle.taken == [], "a new season, the step that was left goes along")
	check(save.battle.looks == ["melon", "fun_hat", "fun_flake"] and save.battle.frames == ["ice"] and got.things.size() == 3 and save.battle_arenas() == [1, 2, 3], "nothing on the road was forgotten")
	check(save.coins - coins == got.coins and got.coins > 200 and save.battle.gifts - gifts == got.egg and got.egg == 2, "coins and eggs of the chest")
	check(save.season_medals("winter") == 1 and save.season_medals("pirates") == 0, "a medal")
	for i in 11:
		save.battle.steps = all
		save.season_over()
	check(save.battle.season == 13 and save.season_medals("winter") == 3 and save.season_medals("castle") == 3 and save.battle.looks.size() == catalog.BATTLE_LOOKS.size() and save.battle.frames.size() == 8, "twelve seasons: everything won, medals counted")
	save.battle.season = 1
	check(save.season_stop(1).get("coins", 0) == catalog.BATTLE_INSTEAD, "a thing one has becomes coins")


func _old_saves() -> void:
	var old: Dictionary = save._known_battle({"cups": 22, "road": 2, "look": "melon", "rounds": 30})
	check(old.looks == ["melon", "rainbow"] and old.arenas == [2, 3] and old.gifts == 1 and old.steps == 2 and old.season == 1 and old.cups == 22, "an old save keeps its rewards and gets the waiting ones")
	check(not old.has("owed") and old.look == "", "coins already taken do not come again")
	check(save._known_battle({"cups": 1, "road": 0}).owed == 20, "waiting coins")
	check(save._known_battle({"cups": 136, "road": 14}).owed == 120 and not save._known_battle({"cups": 136, "road": 16}).has("owed"), "also those of the endless part")
	check(save._known_battle({"cups": 400, "road": 30}).looks.size() == 5, "a long way: all five old snowballs")
	var again: Dictionary = save._known_battle(old)
	check(again.steps == old.steps and again.looks == old.looks and again.gifts == old.gifts, "only once")
	var file: Variant = JSON.parse_string(JSON.stringify(old))
	check(save._known_battle(file).arenas == [2, 3], "also from a file")


func _map() -> void:
	save.penguins.assign(["kaniek", "blue"])
	save.battle = save._known_battle(null)
	save.coins = 0
	save.battle.steps = 5
	(load("res://scripts/world/battle.gd") as GDScript).set("favourite", "")
	change_scene_to_file(game.BATTLE)
	await wait_frames(3)
	var hud: Node = current_scene.hud
	hud._open("road")
	await wait_frames(3)
	var map: Control = hud._window
	var last: int = catalog.BATTLE_STOPS.size() - 1
	var before := -1.0
	var ok := true
	for stop in last:
		var button: Button = map._sheet.get_node("Stop%d" % stop)
		ok = ok and button.position != Vector2.ZERO and map.spot(stop) > before
		before = map.spot(stop)
		for other in stop:
			ok = ok and button.position.distance_to((map._sheet.get_node("Stop%d" % other) as Control).position) > 84.0
	check(ok, "stops lie one after another and never on each other")
	map.take(4)
	map.open_chest()
	check(save.battle.taken == [] and not map._open_window(), "nothing opens too early")
	map.take(1)
	await wait_frames(3)
	check(map._open_window() and save.battle.looks == ["melon"], "a snowball in the middle of the screen")
	(map._window.find_child("Wear", true, false) as Button).pressed.emit()
	await wait_frames(3)
	check(save.battle.look == "melon" and not map._open_window(), "put on at once")
	map.open_closet()
	await wait_frames(3)
	check((map._window.find_child("fun_planet", true, false) as Button).disabled, "a shadow of what is still to be won")
	(map._window.find_child("own", true, false) as Button).pressed.emit()
	await wait_frames(3)
	check(save.battle.look == "", "back to the penguin's own way")
	map.go_back()
	await wait_frames(2)
	check(is_instance_valid(map) and not map._open_window(), "back closes the closet first")
	save.battle.steps = catalog.battle_far(last)
	map.open_chest()
	await wait_frames(4)
	var chest: Control = map._window
	check(save.battle.season == 2, "the season is over at once")
	map.go_back()
	await wait_frames(2)
	check(is_instance_valid(chest) and not chest.is_queued_for_deletion(), "the show is not cut off")
	await wait_frames(150)
	(chest.find_child("Next", true, false) as Button).pressed.emit()
	await wait_frames(4)
	for i in 6:
		if map._open_window():
			map._window.go_back()
			await wait_frames(4)
	check(not map._open_window() and map._sheet.has_node("Stop0") and save.battle.frames == ["ice"], "the pirates' land")
	hud._window.go_back()
	await wait_frames(3)
	check(not hud.close_window(), "the map is closed")


func _flying() -> void:
	save.battle.looks = ["fun_puffer"]
	save.battle.frames = ["ice"]
	save.battle.look = "fun_puffer"
	save.battle.frame = "ice"
	var scene := current_scene
	scene.choose("kaniek")
	scene.lobby.demo()
	scene.start(3, 1)
	await wait_frames(20)
	var me: RefCounted = scene.battle.fighters[0]
	scene.battle.bots.clear()
	for i in 100:
		if me.playing() and me.can_throw():
			break
		await wait_frames(2)
	scene.battle.throw(me, Vector2(0, -1), 5.0)
	await wait_frames(3)
	var shots: Array = scene.battle.shots.filter(func(shot: RefCounted) -> bool: return shot.alive and shot.owner == me)
	check(not shots.is_empty() and shots.all(func(shot: RefCounted) -> bool: return scene._flying._look_of(shot) == "fun_puffer" and shot.look != "fun_puffer"), "a puffer fish flies, the rules know nothing of it")
	if not shots.is_empty():
		shots[0].from_star = true
		check(scene._flying._look_of(shots[0]) == shots[0].look, "the superpower stays its own")
	await wait_frames(10)
