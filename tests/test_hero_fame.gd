extends "res://tests/test_base.gd"
## Fame of the heroes: stars, badges without an end, what they bring, and the city that is proud.


func run() -> void:
	var save := root.get_node("Save")
	_presents()
	_saving(save)
	await _city(save)


func _tall(rank: int) -> float:
	return (load("res://scripts/world/hero/hero_glory.gd") as GDScript).call("column", rank)


func _presents() -> void:
	var seen := {}
	for rank in range(2, 200):
		var gives := Catalog.hero_rank_gives(rank)
		check(gives.size() == 1 and (not gives.has("coins") or int(gives.coins) >= 40), "badge %d brings something: %s" % [rank, gives])
		seen[gives.get("foam", gives.get("glory", "coins"))] = true
	check(seen.size() == Catalog.HERO_TRAILS.size() + Catalog.HERO_GLORY.size() + 1, "no present is hidden behind another one")
	for id in Catalog.HERO_TRAILS:
		check(FloeSparks.SMOKES.has("smoke_" + id) and ResourceLoader.exists("res://assets/ui/smoke_%s.png" % id), id + " has shapes and a picture")
	for id in Catalog.HERO_GLORY:
		check(ResourceLoader.exists("res://assets/ui/glory_%s.png" % id), id + " has a picture")
	for id in HeroBook.ORDER:
		check(ResourceLoader.exists("res://assets/ui/hero_poster_%s.png" % id), id + " has a poster")
	for rank in range(6, 300):
		check(_tall(rank) > _tall(rank - 1) and _tall(rank) < 60.0, "the statue always grows, but not into the clouds") if rank % 20 == 0 else null


func _saving(save: Node) -> void:
	var known: Dictionary = save.call("_known_hero", {"fame": 30, "medal": 99, "trail": "rainbow"})
	check(known.medal == save.call("_sea_rank", 30).rank and known.trail == "", "nothing that was not earned: %s" % known)
	known = save.call("_known_hero", {"helps": 4})
	check(known.fame == 0 and known.medal == 1 and known.trail == "", "an old save starts with the first badge")
	save.set("hero", known)
	var got: Array[int] = []
	for k in 30:
		save.call("add_hero_fame", "help")
		while true:
			var gives: Dictionary = save.call("next_hero_medal")
			if gives.is_empty():
				break
			got.append(gives.rank)
	check(got == range(2, int(save.call("hero_rank").rank) + 1), "every badge once: %s" % str(got))
	check(save.get("hero").trail == "stars" or save.get("hero").trail == "hearts" or save.get("hero").trail == "bubbles", "the newest pictures are put on")
	save.call("wear_hero_trail", "rainbow")
	check(save.get("hero").trail != "rainbow", "pale ones cannot be worn")
	save.call("wear_hero_trail", "")
	check(save.get("hero").trail == "", "and none is fine too")


func _city(save: Node) -> void:
	var need := 0
	for k in range(1, 11):
		need += Catalog.sea_rank_need(k)
	save.set("hero", {"found": HeroBook.FISH.keys().slice(0, 4), "hero": "captain", "stars": {}, "helps": 0, "gems": [], "calls": {"mech": 1}, "fame": need - 1, "medal": 10, "trail": "stars"})
	save.set("penguins", ["kaniek", "king"])
	var scene: Node = (load("res://scenes/hero.tscn") as PackedScene).instantiate()
	root.add_child(scene)
	current_scene = scene
	await process_frame
	var game: HeroGame = scene.get("game")
	var glory: Node3D = scene.get("view").get("glory")
	check(glory.get("_statue") != null and glory.get("_balloon") == null, "a statue, no balloon yet")
	check(game.city.ground(0.0, -28.0, 100.0) > 8.0, "one can stand on the statue")
	scene.get("hud").call("open_fame")
	await process_frame
	var window: Node = scene.get("hud").get("_window")
	check(is_instance_valid(window) and window.find_child("Trails", true, false).get_child_count() == Catalog.HERO_TRAILS.size() + 1, "the window shows all pictures")
	(window.find_child("hearts", true, false) as Button).pressed.emit()
	await process_frame
	check(save.get("hero").trail == "hearts", "a tap puts one on")
	check((window.find_child("gold", true, false) as Button).disabled, "pale ones wait")
	scene.get("hud").call("close_window")
	await process_frame
	scene.call("start")
	var coins: int = save.get("coins")
	scene.call("_fame", "foe")
	check(save.get("hero").fame == need + 7, "stars for a great foe")
	scene.set("_medals", 0.1)
	for k in 30:
		await process_frame
	check(save.get("hero").medal == 11 and glory.get("_balloon") != null, "badge 11 brings the balloon")
	check(game.city.ground(27.0, -24.0, 100.0) > 50.0, "and one can land on it")
	game.body.at = Vector3(27, 44, -24) + Vector3(0, 18, 0)
	game.body.speed = Vector3.DOWN * 5.0
	game.body._go("air")
	var high := 0.0
	for k in 90:
		await process_frame
		high = maxf(high, game.body.at.y)
	check(high > 66.0, "it throws one up like a trampoline: %.1f" % high)
	check((glory.get("_rockets") as Array).size() == 0 and save.get("coins") >= coins, "the fireworks are over")
	var took := Time.get_ticks_usec()
	scene.call("change_hero", "rope")
	print("another suit takes ", (Time.get_ticks_usec() - took) / 1000, " ms")
	await process_frame
	check(glory.get("_hero") == "rope", "the city shows the new hero")
	for k in 120:
		await process_frame
	var hung: int = (glory.get("_posters") as MultiMeshInstance3D).multimesh.visible_instance_count
	check(hung > 30, "%d posters hang" % hung)
	root.remove_child(scene)
	scene.queue_free()
	await process_frame
