extends "res://tests/test_base.gd"
## The big island: buying place after place, ways, the map and the camera.

var Catalog: GDScript = load("res://scripts/core/catalog.gd")


func run() -> void:
	seed(5)
	check(Catalog.BAY_PRICE.size() == 20 and Catalog.PLACES.size() == 18, "twenty steps")
	var cheap := true
	for i in range(1, 20):
		cheap = cheap and Catalog.BAY_PRICE[i] > Catalog.BAY_PRICE[i - 1]
	check(cheap, "each one dearer")
	# every place touches the bay or an older one
	var known: Array[String] = []
	var alone := ""
	for id: String in Catalog.PLACES:
		if not Catalog.PLAN.links.any(func(link: Array) -> bool: return id in link and (link[0] == "bay" or link[0] in known or (link[1] in known))):
			alone = id
		known.append(id)
	check(alone == "", "every new place can be reached %s" % alone)
	check(Catalog.PLAN.middle.keys() == Catalog.PLACES.keys(), "the plan knows them in the same order")
	var ready := 0
	for id: String in Catalog.PLACES:
		if not ResourceLoader.exists("res://scripts/world/places/%s.gd" % id):
			break
		ready += 1
	check(ready > 0, "%d places are ready" % ready)
	save.penguins.assign(Catalog.RARITY.keys())
	save.bay = 2
	save.out.assign(save.penguins.slice(0, 14))
	save.coins = 100000
	change_scene_to_file(game.ENCLOSURE)
	await wait_frames(3)
	var bay := current_scene
	for i in ready:
		bay.hud._open_shop()
		await wait_frames(2)
		bay.hud._window._bay_card.pressed.emit()
		var time := 0
		while (bay.building or time < 3) and time < 500:
			await process_frame
			time += 1
		var id: String = Catalog.PLACES.keys()[i]
		check(save.bay == i + 3 and bay.island.places.size() == i + 1 and time < 500 and bay.residents.size() == save.room(), "%s: bought (%d penguins)" % [id, save.room()])
	var ids: Array = bay.island.places.keys()
	for bank: Array in bay.map.banks:
		check(bay.island.reachable(bank[0]).size() == ready or ready < 3, "all places can be reached from this bank (%d)" % bay.island.reachable(bank[0]).size())
	var ok := true
	for id: String in ids:
		var way: PackedVector3Array = bay.island.way(bay.map.banks[1][0], bay.island.places[id].care_spot)
		ok = ok and way.size() > 5 and way[-1].distance_to(bay.island.places[id].care_spot) < 0.4
		for k in way.size() - 1:
			ok = ok and way[k].distance_to(way[k + 1]) < 11.0
	check(ok, "the ways lead there")
	# one walks the whole way
	var who: Node3D = bay.residents[0]
	who.stop()
	who.position = bay.map.banks[1][0]
	var goal: Node3D = bay.island.places[ids[-1]]
	who.steps.append({"way": bay.island.way(who.position, goal.care_spot), "speed": 3.0})
	who.steps.append({"wait": 60.0})
	var frames := 0
	while who.position.distance_to(goal.care_spot) > 0.4 and frames < 1500:
		await process_frame
		frames += 1
	check(frames < 1500, "%s walks to the place %s in %.0f s" % [who.species, goal.id, frames / 30.0])
	bay.hud._open_map()
	await wait_frames(2)
	var board: Node = bay.hud._window.find_child("Board", true, false)
	check(board.get_child_count() == 19, "the map: 18 places and the bay")
	board.get_node(str(ids[-1])).pressed.emit()
	await wait_frames(60)
	check(bay.looking_at().distance_to(goal.position) < 0.5 and not is_instance_valid(bay.hud._window), "a tap on the map flies there")
	var seen: int = bay.residents.filter(func(other: Node) -> bool: return not other.unseen).size()
	check(seen < bay.residents.size(), "those far away rest: %d of %d move" % [seen, bay.residents.size()])
	bay.start_care(who, "hand")
	await wait_frames(40)
	check(who.position.distance_to(goal.care_spot) < 0.6, "care right there")
	bay.go_back()
	await wait_frames(30)
	bay.open_egg()
	for i in 1500:
		await process_frame
		if bay.egg.ready_to_tap:
			bay.egg.tap()
		if bay.egg.done:
			break
	check(bay.egg.done, "an egg with a big island")
	bay.go_back()
	await wait_frames(30)
	var lost := ""
	for i in 30 * 60:
		await process_frame
		for one: Node3D in bay.residents:
			if lost == "" and (not one.position.is_finite() or absf(one.position.x) > 47.0 or absf(one.position.z) > 21.0 or one.position.y > 12.0 or one.position.y < -1.6):
				lost = "%s %s %s" % [one.species, one.position, one.toy]
	check(lost == "", "a minute of life, nobody got lost %s" % lost)
	save.save_game()
	save.bay = 0
	save.load_game()
	check(save.bay == ready + 2, "saved")
	change_scene_to_file(game.ENCLOSURE)
	await wait_frames(5)
	check(current_scene.island.places.size() == ready, "and there again")
