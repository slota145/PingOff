extends "res://tests/test_base.gd"
## The endless levels of the penguins in the snowball battle: points, gifts, saves, the window, sparks and dances in a round.

var catalog: GDScript


func run() -> void:
	catalog = load("res://scripts/core/catalog.gd")
	_levels()
	_gifts()
	_saving()
	await _window()
	await _round()


func _levels() -> void:
	check(catalog.battle_rank(0) == {"rank": 1, "have": 0, "need": 2} and catalog.battle_rank(2).rank == 2 and catalog.battle_rank(1).rank == 1, "one won round = the second level")
	var ok := true
	var before := 1
	for points in 3000:
		var now: Dictionary = catalog.battle_rank(points)
		ok = ok and int(now.rank) in [before, before + 1] and int(now.have) >= 0 and int(now.have) < int(now.need)
		before = now.rank
	check(ok and before > 450, "levels without an end, one after another (%d)" % before)


func _gifts() -> void:
	var ok := true
	var firsts: Dictionary = {}
	for species: String in catalog.THROWS:
		var found: Dictionary = {}
		for rank in range(2, 200):
			var gives: Dictionary = catalog.battle_rank_gives(species, rank)
			ok = ok and gives.size() == 1
			for kind: String in ["spark", "dance"]:
				if gives.has(kind):
					ok = ok and not found.has(gives[kind]) and ResourceLoader.exists("res://assets/ui/%s.png" % gives[kind])
					found[gives[kind]] = true
		ok = ok and found.size() == catalog.BATTLE_SPARKS.size() + catalog.BATTLE_DANCES.size()
		firsts[catalog.battle_rank_gives(species, 2).get("spark", "")] = true
	check(ok, "every penguin finds all sparks and dances once, then coins for ever")
	check(firsts.size() >= 8 and not firsts.has(""), "sparks first, not the same for everybody (%d)" % firsts.size())


func _saving() -> void:
	save.penguins.assign(["kaniek", "emperor", "blue"])
	save.battle.day = {"day": save.date(), "who": "emperor", "left": 0}
	save.battle.penguins["kaniek"] = [1, 1, 1]
	check(save.battle_rank("kaniek").rank == 2 and save.battle_news("kaniek"), "an old save has its levels and something new to look at")
	var spark: String = catalog.battle_rank_gives("kaniek", 2).spark
	save.battle_looked("kaniek")
	check(not save.battle_news("kaniek"), "looked at")
	save.battle_put_on("kaniek", "spark", spark)
	save.battle_put_on("kaniek", "dance", "dance_robot")
	check(save.battle_worn("kaniek", "spark") == spark and save.battle_worn("kaniek", "dance") == "" and save.battle_worn("blue", "spark") == "", "only what it has won, only itself")
	save.battle.penguins["kaniek"] = [3, 1, 1]
	var coins: int = save.coins
	var got: Dictionary = save.battle_over("kaniek", false, 0)
	check(got.rank == 3 and got.gives == {"coins": 30} and save.coins == coins + int(got.coins), "a lost round brings a level, too, and its coins")
	got = save.battle_over("kaniek", false, 0)
	check(got.rank == 0 and got.gives.is_empty() and got.points == 1, "no level every time")
	save.save_game()
	var worn: Dictionary = save.battle.wear.duplicate(true)
	save.battle.wear = {}
	save.load_game()
	check(save.battle_worn("kaniek", "spark") == spark and int(save.battle.wear["kaniek"].seen) == int(worn["kaniek"].seen), "written down")


func _window() -> void:
	game.go(game.BATTLE)
	await wait_frames(10)
	var scene: Node = current_scene
	scene.choose("kaniek")
	await wait_frames(4)
	save.battle.penguins["kaniek"] = [20, 20, 1]
	scene.hud._open("rank")
	await wait_frames(3)
	var window: Control = scene.hud._window
	check(window.name == "RankWindow" and window._rows.spark.get_child_count() == 16 and window._rows.dance.get_child_count() == 9, "all sparks and dances, and none of them")
	for kind: String in ["spark", "dance"]:
		var id: String = save.battle_things("kaniek", kind)[-1]
		(window._rows[kind].get_node(id) as Button).pressed.emit()
		await wait_frames(20)
		check(save.battle_worn("kaniek", kind) == id, "a tap puts it on: " + kind)
	check(scene.lobby._sparks.smoke == save.battle_worn("kaniek", "spark"), "the lobby shows it")
	check(window._rows.dance.get_children().any(func(card: Button) -> bool: return card.disabled), "the others wait")
	scene.go_back()
	await wait_frames(3)
	check(current_scene == scene and scene.hud._window == null or not is_instance_valid(scene.hud._window), "back closes only the window")


func _round() -> void:
	var scene: Node = current_scene
	save.battle.penguins["kaniek"] = [20, 3, 1]  # just before a level with sparks or a dance
	while int(save.battle_rank("kaniek").rank) % 2 == 0 or int(save.battle_rank("kaniek").have) < int(save.battle_rank("kaniek").need) - 1:
		save.battle.penguins["kaniek"][0] += 1
	var spark: String = save.battle_things("kaniek", "spark")[0]
	save.battle_put_on("kaniek", "spark", spark)
	save.battle_put_on("kaniek", "dance", save.battle_things("kaniek", "dance")[0])
	scene.start(5, 1)
	await wait_frames(20)
	check(scene._sparks.smoke == spark, "the sparks come along")
	var me: RefCounted = scene.battle.fighters[0]
	var most := 0
	for i in 240:
		if me.playing() and me.can_throw():
			scene.battle.throw(me, Vector2(0, -1), 6.0)
		await wait_frames(1)
		most = maxi(most, scene._sparks._bits.size())
		if scene.state != "play" and scene.state != "ready":
			break
	check(most > 5, "sparks behind the snowballs (%d)" % most)
	scene._on_finished(0)
	for i in 600:
		await wait_frames(1)
		if is_instance_valid(scene.hud._window) and scene.hud._window is Control and scene.hud._window.get("gives") != null:
			break
	check(scene.result.rank > 0 and is_instance_valid(scene.hud._window) and scene.hud._window.gives == scene.result.gives, "a new level shows its gift")
	scene.go_back()
	await wait_frames(5)
	check(current_scene == scene, "back closes the gift")
	scene.go_back()
	await wait_frames(10)
	check(current_scene != scene, "and then leaves")
