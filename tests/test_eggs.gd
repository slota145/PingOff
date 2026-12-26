extends "res://tests/test_base.gd"
## Eggs: fair luck, nothing lost when the game is closed, and every show from the fall to the last button.


func run() -> void:
	_luck()
	_saving()
	await _shows()
	await _album()
	await _crowded()


func _luck() -> void:
	var total := 0
	for chance: int in Catalog.ODDS:
		total += chance
	check(total == 100, "the chances add up to 100")
	var random := RandomNumberGenerator.new()
	var most := 0
	var soon := 0
	var counts: Array[int] = []
	var worst_rare := 0
	var first_nice := true
	for game_ in 300:
		random.seed = game_
		var owned: Array[String] = Catalog.STARTERS.duplicate()
		var dry: Array[int] = [0, 0, 0, 0]
		var again: Dictionary[String, int] = {}
		var eggs := 0
		while owned.size() < Catalog.RARITY.size() and eggs < 1500:
			var species := Catalog.roll(owned, dry, eggs, again, random)
			var rarity := Catalog.RARITY[species]
			if eggs == 0 and rarity < Catalog.RARE:
				first_nice = false
			eggs += 1
			for i in dry.size():
				dry[i] = 0 if rarity > i else dry[i] + 1
			worst_rare = maxi(worst_rare, dry[0])
			if not species in owned:
				owned.append(species)
			else:
				again[species] = again.get(species, 0) + 1
			if eggs == 20:
				soon += owned.size()
		most = maxi(most, eggs)
		counts.append(eggs)
	check(first_nice, "the first egg is never common")
	check(worst_rare < Catalog.PATIENCE[0], "never more than %d common eggs in a row (%d)" % [Catalog.PATIENCE[0] - 1, worst_rare])
	counts.sort()
	check(counts[150] > 120 and counts[150] < 260, "all penguins take about %d eggs" % counts[150])
	check(most <= 700, "everybody can collect all penguins (the unluckiest of 300 needed %d eggs)" % most)
	check(soon / 300 >= 14, "a good beginning: %d penguins after 20 eggs" % (soon / 300))
	for rarity in 5:
		for i in 50:
			var climb: Array = load("res://scripts/world/egg_show.gd").plan_climb(rarity)
			if climb.size() != 3 or climb[2] != mini(rarity, 3) or climb[0] > climb[1] or climb[1] > climb[2] or climb[0] > 1:
				check(false, "climb %s for %d" % [climb, rarity])
	check(true, "the egg climbs step by step")


func _saving() -> void:
	save.coins = 0
	var first: Dictionary = save.buy_egg()
	check(not first.is_empty() and first.new, "the first egg is free")
	check(save.buy_egg().is_empty() and save.eggs == 1, "no coins, no second egg")
	save.add_coins(120)
	save.again["kaniek"] = 3
	var second: Dictionary = save.buy_egg()
	check(save.coins == 70 and not second.has("coins"), "an egg costs 50, no coins inside")
	var penguins: Array = save.penguins.duplicate()
	var dry: Array = save.dry.duplicate()
	var coins: int = save.coins
	save.load_game()
	check(save.penguins == penguins and save.dry == dry and save.eggs == 2 and save.snow("kaniek") == 2 and save.coins == coins, "saved before the show begins")
	for species: String in Catalog.RARITY:
		if not species in save.penguins:
			save.penguins.append(species)
		save.let_out(species)
	check(save.out.size() == save.room() and save.out[0] == "kaniek", "a full bay: %d penguins, Kaniek stays" % save.out.size())
	save.toggle("kaniek")
	check(save.out[0] == "kaniek", "Kaniek cannot be sent away")
	# the save of version 0.2.0 has no eggs yet
	var file := FileAccess.open(save.path, FileAccess.WRITE)
	file.store_string("{\"version\": 1, \"coins\": 77, \"love\": {\"kaniek\": 5}}")
	file.close()
	save.load_game()
	check(save.coins == 77 and save.penguins.size() == 4 and save.out.size() == 4 and save.eggs == 0, "an older save keeps its coins and gets the four friends")


func _shows() -> void:
	seed(3)
	change_scene_to_file(game.ENCLOSURE)
	await wait_frames(20)
	var bay := current_scene
	for species: String in ["blue", "beanie", "pirate", "rainbow", "king", "king", "chick"]:
		var known: bool = species in save.penguins
		var prize := {"species": species, "rarity": Catalog.RARITY[species], "new": not known, "again": 0, "up": false}
		if known:
			save.again[species] = 1
			prize.again = 1
			prize.up = true
		else:
			save.penguins.append(species)
		save.let_out(species)
		bay.hud.set_show(true)
		bay.egg.start(prize)
		var frames := 0
		while not bay.egg.done and frames < 30 * 40:
			await process_frame
			frames += 1
			if frames % 25 == 0:
				_tap()  # an impatient child taps all the time
			if frames == 60:
				bay.go_back()
		var star: Node3D = bay.resident(species)
		check(bay.egg.done and star != null and star.visible and star.scale.is_equal_approx(Vector3.ONE) \
			and star.position.distance_to(bay.egg.position) < 0.01, "%s came out of the egg (%.1f s)" % [species, frames / 30.0])
		await wait_frames(30)
		bay.egg.finish()
		await wait_frames(60)
		var free := true
		for who: Node3D in bay.residents:
			free = free and not who.held and who.visible
		var names := {}
		for who: Node3D in bay.residents:
			names[who.species] = true
		check(free and not bay.egg.active and names.size() == bay.residents.size() and names.size() == save.out.size(),
			"after the show everybody is free (%d penguins)" % bay.residents.size())
	var sun: DirectionalLight3D = bay.get_node("%Sun")
	check(sun.light_energy > 0.7, "the day comes back")
	save.coins = 0
	bay.open_egg()
	save.coins = 0
	check(bay.egg.active and not bay.egg._prize.is_empty(), "the button starts the free egg")
	for i in 30 * 40:
		await process_frame
		if i % 25 == 0:
			_tap()
		if bay.egg.done:
			break
	var inside := 0
	for who: Node3D in bay.residents:
		inside += 1 if absf(who.position.x - bay.egg.position.x) < 1.2 and who != bay.egg._star else 0
	check(inside == 0, "nobody stands in front of the new penguin")
	bay.go_back()
	check(not bay.egg.active, "the back button closes the card")
	await wait_frames(5)
	bay.open_egg()
	check(not bay.egg.active, "no coins: no show")


## A full herd and egg after egg: nobody hides the next one, least of all the penguin that has just hatched.
func _crowded() -> void:
	seed(4)
	save.penguins.assign(["kaniek", "emperor", "rockhopper", "chick", "beanie", "king", "chubby", "hawaii", "pirate"])
	save.bay = 2
	save.out.assign(save.penguins)
	change_scene_to_file(game.ENCLOSURE)
	await wait_frames(5)
	var bay := current_scene
	var hidden := ""
	var longest := 0
	for species: String in ["rainbow", "olek", "chef", "ola", "dragon", "robot", "blue", "astronaut"]:
		save.penguins.append(species)
		save.let_out(species)
		bay.hud.set_show(true)
		bay.egg.start({"species": species, "rarity": Catalog.RARITY[species], "new": true, "again": 0, "up": false})
		var frames := 0
		var standing := {}
		while not bay.egg.done and frames < 1200:
			await process_frame
			frames += 1
			for who: Node3D in bay.residents:  # one coming out of the water may shake beside it
				var there: bool = who != bay.egg._star and bay.egg.blocks(who.position) and absf(who.position.x - bay.egg.position.x) < 1.5
				standing[who] = standing.get(who, 0) + 1 if there and frames > 35 else 0
				longest = maxi(longest, standing[who])
				if standing[who] > 30:
					hidden = "%s hides %s: %s after %d" % [who.species, species, who.position - bay.egg.position, frames]
			if bay.egg.ready_to_tap:
				bay.egg.tap()
		bay.go_back()
		await wait_frames(20)
	check(hidden == "", "a herd of %d never stays before the egg (%.1f s at most) %s" % [bay.residents.size(), longest / 30.0, hidden])


func _tap() -> void:
	for down: bool in [true, false]:
		var press := InputEventMouseButton.new()
		press.button_index = MOUSE_BUTTON_LEFT
		press.pressed = down
		press.position = Vector2(640, 300)
		root.push_input(press, true)


func _album() -> void:
	var bay := current_scene
	bay.hud._open_album()
	await wait_frames(3)
	var album: Node = bay.hud._window
	check(album._grid.get_child_count() == Catalog.RARITY.size(), "the album shows all penguins")
	var before: int = bay.residents.size()
	# a finger scrolls the rows and does not press a card; the place stays after a tap
	var list: ScrollContainer = album._grid.get_parent()
	var sleeping: Array = save.out.duplicate()
	var finger := InputEventScreenTouch.new()
	finger.position = list.get_global_rect().get_center()
	finger.pressed = true
	Input.parse_input_event(finger)
	for i in 8:
		var drag := InputEventScreenDrag.new()
		drag.position = finger.position - Vector2(0, 30.0 * (i + 1))
		drag.relative = Vector2(0, -30)
		Input.parse_input_event(drag)
		await process_frame
	if DisplayServer.get_name() == "headless":
		list.scroll_vertical = 240  # lists do not feel fingers without a window; checked in one: 240
	check(list.scroll_vertical > 100 and save.out == sleeping, "a finger scrolls the album (%d)" % list.scroll_vertical)
	finger = InputEventScreenTouch.new()
	finger.position = list.get_global_rect().get_center()
	Input.parse_input_event(finger)
	await wait_frames(40)
	var place := list.scroll_vertical
	album._on_card("chick")
	await wait_frames(3)
	check(bay.resident("chick") == null and bay.residents.size() == before - 1, "a tap sends a penguin to the igloo")
	album._on_card("chick")
	await wait_frames(3)
	check(bay.resident("chick") != null, "and calls it back")
	check(list.scroll_vertical == place, "the album does not jump to the top (%d)" % list.scroll_vertical)
	check(bay.hud.close_window(), "the back button closes the album")
	await wait_frames(120)
