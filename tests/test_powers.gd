extends "res://tests/test_base.gd"
## Powers of the belly slide: buying them in the shop, the magnet, the rocket and swimming under the ice.


func run() -> void:
	seed(5)
	save.powers.clear()
	save.coins = 0
	await _shop()
	await _magnet()
	await _rocket()
	await _under_the_ice()
	await _together()


func _shop() -> void:
	change_scene_to_file(game.SLIDE)
	await wait_frames(5)
	check(current_scene.track.items.all(func(item: Dictionary) -> bool: return not item.kind in ["magnet", "turbo", "hole"]), "no powers on the way before buying")
	check(not save.buy_power("magnet"), "a power costs coins")
	current_scene._hud.open_shop()
	await wait_frames(2)
	var shop: Node = current_scene._hud._shop
	check(shop._grid.get_child_count() == 3, "three powers in the shop")
	save.add_coins(1000)
	shop._grid.get_node("magnet").pressed.emit()
	shop._grid.get_node("magnet").pressed.emit()
	check(save.powers.magnet == 2 and save.coins == 820 and is_instance_valid(shop), "the magnet twice: 60 and 120 coins, the shop stays open")
	check(save.power_seconds("magnet") > load("res://scripts/core/catalog.gd").POWERS.magnet.seconds[0], "a better magnet works longer")
	save.powers.clear()
	save.load_game()
	check(save.powers == {"magnet": 2}, "powers are in the saved game")
	var ride := current_scene
	check(ride._hud.close_window() and not ride.is_queued_for_deletion(), "the back button closes the shop, not the slide")
	await wait_frames(8)
	check(current_scene != ride and current_scene.name == "Slide", "the way is laid again")
	var found := 0
	for item: Dictionary in current_scene.track.items:
		found += int(item.kind == "magnet")
	check(found > 0, "a magnet waits on the way")
	save.coins = 99999
	for i in 9:
		save.buy_power("magnet")
	check(save.powers.magnet == 5 and save.power_price("magnet") == 0, "five stars and no more")


func _begin(what: Array) -> Node:
	save.powers.clear()
	for power: String in what:
		save.powers[power] = 1
	change_scene_to_file(game.SLIDE)
	await wait_frames(5)
	current_scene.start()
	return current_scene


## Slides towards the nearest thing of this kind until it is taken.
func _reach(ride: Node, kind: String) -> bool:
	for i in 1500:
		ride._safe = 1.0
		for item: Dictionary in ride.track.items:
			if item.kind == kind and item.s > ride.s:
				ride.goal = item.u
				break
		await process_frame
		if ride.powers[kind] > 0.0:
			return true
	return false


func _magnet() -> void:
	var ride: Node = await _begin(["magnet"])
	check(await _reach(ride, "magnet"), "took the magnet")
	ride.goal = -2.2
	var missed := 0
	while ride.powers.magnet > 0.5:
		ride._safe = 1.0
		for item: Dictionary in ride.track.items:
			if item.kind == "coin" and not item.has("met") and item.s < ride.s - 1.0 and item.s > ride.s - 4.0:
				missed += 1
		await process_frame
	check(missed == 0, "with the magnet no coin is left behind (%d)" % missed)
	var before: int = ride.coins
	ride._pulled.append({"item": {"worth": 5, "node": Node3D.new()}, "from": Vector3.ZERO, "t": 0.0})
	ride.add_child(ride._pulled[-1].item.node)
	var all: int = before + 5
	for one: Dictionary in ride._pulled.slice(0, -1):
		all += int(one.item.worth)
	ride.bank()
	check(ride.coins == all, "coins in the air are not lost at the end")


func _rocket() -> void:
	var ride: Node = await _begin(["turbo"])
	check(await _reach(ride, "turbo"), "took the rocket")
	var smashed := 0
	var fast := 0.0
	ride._safe = 0.0
	while ride.powers.turbo > 0.0:
		for item: Dictionary in ride.track.items:
			if item.kind == "snowman" and item.s > ride.s and not item.has("met"):
				ride.goal = item.u
				break
		await process_frame
		fast = maxf(fast, ride.speed)
	for item: Dictionary in ride.track.items:
		smashed += int(item.kind == "snowman" and item.has("met"))
	check(ride.hearts == 3 and fast > ride.track.speed_at(ride.s) + 9.0, "the rocket is fast (%.0f m/s) and takes no hearts (%d snowmen flew)" % [fast, smashed])
	check(ride._safe > 0.5, "a moment of safety when it goes out")


func _under_the_ice() -> void:
	var ride: Node = await _begin(["hole"])
	check(await _reach(ride, "hole"), "jumped into the ice hole")
	await wait_frames(12)
	check(ride.deep != null and not ride.track.visible and ride.runner.stance == "swim", "swims under the ice")
	var from: float = ride.s
	var before: int = ride.coins
	var time := 0
	while ride.deep != null and time < 600:
		if not ride.deep.coins.is_empty():
			ride.goal = ride.deep.coins[0].u
		await process_frame
		time += 1
	check(time > 120 and time < 200 and ride.hearts == 3, "comes up after %.1f s, safe and sound" % (time / 30.0))
	check(ride.coins > before + 8, "%d coins from the bottom of the sea" % (ride.coins - before))
	check(ride.track.visible and ride.state == "run" and ride.s > from + 30.0, "and slides on")
	check(ride.height > -0.5 and ride._flying, "jumping high out of the water")
	var hearts: int = ride.hearts
	while ride._flying:
		await process_frame
	check(ride.hearts == hearts, "and lands on clear ice")
	# leaving under water
	ride._dive()
	await wait_frames(15)
	ride.go_back()
	await wait_frames(5)
	check(current_scene.name == "Enclosure", "back to the bay straight from the sea")


## Everything at once, for a long way: nothing gets stuck.
func _together() -> void:
	var ride: Node = await _begin(["magnet", "turbo", "hole"])
	var seen: Dictionary[String, bool] = {}
	var most := 0
	for i in 2400:
		ride._safe = 1.0
		for item: Dictionary in ride.track.items:
			if item.kind in ["magnet", "turbo", "hole"] and item.s > ride.s:
				ride.goal = item.u
				break
		await process_frame
		for what: String in ride.powers:
			if ride.powers[what] > 0.0:
				seen[what] = true
		if i % 100 == 0:
			most = maxi(most, get_node_count())
	check(seen.size() == 3 and ride.state == "run" and ride.level >= 2, "all three powers on one ride, %d m" % ride.metres())
	check(most < 900, "nothing piles up (at most %d nodes)" % most)
