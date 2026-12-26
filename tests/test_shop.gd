extends "res://tests/test_base.gd"
## The shop: paying, the bay growing, and penguins playing with every toy without getting lost or stuck.


func run() -> void:
	seed(3)
	_paying()
	_maps()
	save.penguins.assign(["kaniek", "emperor", "rockhopper", "chick", "blue", "gentoo", "chubby", "beanie", "hawaii", "pirate", "astronaut", "ice"])
	save.out.assign(save.penguins.slice(0, 8))
	save.coins = 5000
	save.bay = 0
	save.toys.clear()
	change_scene_to_file(game.ENCLOSURE)
	await wait_frames(3)
	var bay := current_scene
	bay.hud._open_shop()
	await wait_frames(2)
	bay.hud._window._grid.get_node("carousel").pressed.emit()
	check(save.toys.is_empty() and is_instance_valid(bay.hud._window), "the carousel waits for a bigger bay")
	check(bay.hud.close_window(), "the back button closes the shop")
	await _buy(bay, "trampoline")
	check(save.toys == ["trampoline"] and save.coins == 4900, "a trampoline for 100")
	for size in [1, 2]:
		await _buy(bay, "bay")
		check(save.bay == size and bay.map.bay == size and bay.residents.size() == mini(12, save.room()), "the bay grows: size %d, %d penguins" % [size, bay.residents.size()])
	for toy: String in ["radio", "bubbles", "carousel", "cannon"]:
		await _buy(bay, toy)
	check(save.toys.size() == 5 and bay.toys.ready_toys.size() == 6, "all toys and the hot spring are out")
	await _playing(bay)
	await _living(bay)
	await _looking(bay)
	await _coming_back()


func _buy(bay: Node, what: String) -> void:
	bay.hud._open_shop()
	await wait_frames(2)
	bay.hud._window._grid.get_node(what).pressed.emit()
	check(bay.building, "%s: the show begins" % what)
	bay.open_egg()
	bay.open_slide()
	var time := 0
	while bay.building and time < 400:
		await process_frame
		time += 1
	check(time < 400 and current_scene == bay and not bay.egg.active, "%s: the show ends (%.1f s)" % [what, time / 30.0])


func _paying() -> void:
	save.coins = 99
	check(not save.buy_toy("trampoline") and save.coins == 99, "99 coins are not enough")
	save.coins = 1000
	check(save.buy_toy("trampoline") and not save.buy_toy("trampoline") and save.coins == 900, "a toy is paid once")
	check(not save.buy_toy("cannon"), "the cannon needs the biggest bay")
	check(save.buy_bay() and save.coins == 650 and save.room() == 11, "the first bigger bay: 250 coins, 11 penguins")
	save.bay = 0
	save.toys.clear()
	save.load_game()
	check(save.bay == 1 and save.toys == ["trampoline"], "the shop is in the saved game")
	save.coins = 5000
	check(save.buy_bay() and save.bay == 2 and save.bay_price() == 800, "then come the places of the big island")


func _maps() -> void:
	for size in 3:
		var map: RefCounted = load("res://scripts/world/bay_map.gd").new(size)
		var toys: Dictionary = load("res://scripts/core/catalog.gd").TOYS
		for toy: String in toys:
			if toys[toy].bay <= size:
				map.block(toys[toy].at, toys[toy].radius)
		check(map._land[0].size() > 60 and not map._land[1].has(map._land[0][0]), "size %d: two separate lands (%d and %d cells)" % [size, map._land[0].size(), map._land[1].size()])
		check(map.way(map.banks[1][0], map.climb[0]).size() > 1, "size %d: a way to the slide" % size)
		for toy: String in toys:
			if toys[toy].bay <= size:
				var at: Vector3 = toys[toy].at
				check(map.free_near(at).distance_to(at) < toys[toy].radius + 0.9, "size %d: penguins can reach: %s" % [size, toy])
	var big: RefCounted = load("res://scripts/world/bay_map.gd").new(2)
	check(big.free_near(Vector3(14, 0, 0)).x > 12.5 and big.free_near(Vector3(-14.4, 0, 0)).x < -13.0, "the meadow and the hot spring can be reached on foot")


## Every toy tapped by the player.
func _playing(bay: Node) -> void:
	for toy: String in bay.toys.ready_toys:
		for who: Node in bay.residents:
			who.stop()
		await wait_frames(2)
		bay.toys.play(toy)
		await wait_frames(2)
		var users: int = bay.toys.users(toy).size()
		check(users > 0 or toy in ["radio", "bubbles"], "%s: somebody comes (%d)" % [toy, users])
		var high := 0.0
		var time := 0
		while not bay.toys.users(toy).is_empty() and time < 900:
			for who: Node in bay.toys.users(toy):
				high = maxf(high, who.position.y)
			await process_frame
			time += 1
		check(time < 900, "%s: and leaves after %.1f s (up to %.1f m)" % [toy, time / 30.0, high])
		if toy == "radio":
			check(bay.toys._party > 0.0, "a party")
		if toy == "bubbles":
			await wait_frames(60)
			var bubble: Dictionary = bay.toys._bubbles[0]
			var count: int = bay.toys._bubbles.size()
			bay._pan = 0.0
			check(bay.toys.pop_at(bay.camera, bay.camera.unproject_position(bubble.node.global_position)) and bay.toys._bubbles.size() == count - 1, "a bubble goes pop")
	# called away in the middle of the ride and of the flight
	for toy: String in ["carousel", "cannon", "trampoline"]:
		for who: Node in bay.residents:
			who.stop()
		await wait_frames(2)
		bay.toys.play(toy)
		await wait_frames(75)
		var rider: Node = bay.toys.users(toy)[0]
		bay.start_care(rider, "hand")
		await wait_frames(30)
		check(rider.toy == "" and rider.position.distance_to(bay.care.enclosure.CARE_SPOT) < 0.6 and absf(rider.rotation.x) < 0.01, "%s: stops for the player" % toy)
		bay.go_back()
		await wait_frames(30)


## Two minutes on their own.
func _living(bay: Node) -> void:
	var lost := ""
	var played := {}
	for i in 30 * 120:
		await process_frame
		for who: Node in bay.residents:
			if who.toy != "" and who.away:
				played[who.toy] = true
			if (absf(who.position.x) > 17.0 or absf(who.position.z) > 6.0 or who.position.y < -0.8 or who.position.y > 7.5 or not who.position.is_finite()) and lost == "":
				lost = "%s %s %s" % [who.species, who.position, who.toy]
	check(lost == "", "nobody got lost %s" % lost)
	check(played.size() >= 4, "toys used without the player: %s" % ", ".join(played.keys()))


func _looking(bay: Node) -> void:
	bay._pan = 0.0
	bay._pan_goal = 0.0
	await wait_frames(2)
	var press := InputEventMouseButton.new()
	press.button_index = MOUSE_BUTTON_LEFT
	press.pressed = true
	press.position = Vector2(700, 60)
	root.push_input(press, true)
	var drag := InputEventMouseMotion.new()
	for i in 10:
		drag.position = Vector2(700 - i * 30, 60)
		drag.relative = Vector2(-30, 0)
		root.push_input(drag, true)
	check(bay._pan_goal > 2.0, "dragging looks around (%.1f m)" % bay._pan_goal)
	press.pressed = false
	press.position = Vector2(430, 60)
	root.push_input(press, true)
	check(bay.care.who == null, "and touches nobody")
	bay.look(1)
	await wait_frames(60)
	check(bay._pan > 6.5 and not bay.hud._arrows[1].visible and bay.hud._arrows[0].visible, "the arrow goes to the end (%.1f m)" % bay._pan)
	bay.look(-1)
	bay.look(-1)
	await wait_frames(60)
	check(bay._pan < -6.5, "and to the other end")


## The game opened again; and an egg with a full bay.
func _coming_back() -> void:
	save.save_game()
	save.load_game()
	change_scene_to_file(game.ENCLOSURE)
	await wait_frames(5)
	var bay := current_scene
	check(bay.map.bay == 2 and bay.toys.ready_toys.size() == 6 and bay.residents.size() == 12, "everything is there after a restart")
	bay.open_egg()
	for i in 1500:
		await process_frame
		if bay.egg.ready_to_tap:
			bay.egg.tap()
		if bay.egg.done:
			break
	check(bay.egg.done, "an egg in the biggest bay")
	bay.go_back()
	await wait_frames(30)
	check(bay.residents.all(func(who: Node) -> bool: return not who.held), "everybody is free after the egg")
