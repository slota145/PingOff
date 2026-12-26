extends "res://tests/test_base.gd"
## The belly slide: whole rides steered by the computer, well, badly and not at all.


func run() -> void:
	_tracks()
	save.coins = 100
	var careful := await _ride(true, false)
	check(careful.share >= 0.75 and careful.stars == 3, "a careful player gets most of the coins (%d of %d) and three stars" % [careful.coins, careful.treasure])
	check(careful.jumps >= 2, "the ramps throw into the air (%d times)" % careful.jumps)
	check(save.coins == 100 + careful.coins, "the coins are in the money box")
	var card := current_scene
	check(card.get_node("%Hud")._bar.amount == -1, "the plate counts all coins again")
	var lazy := await _ride(false, false)
	check(lazy.stars >= 1 and lazy.coins > 0, "without touching the screen there is a star too (%d coins)" % lazy.coins)
	save.coins = 0
	var clumsy := await _ride(false, true)
	check(clumsy.crashes >= 2 and clumsy.coins >= 0 and clumsy.time < 75.0, "snowmen stop nobody: %d crashes, %.0f s" % [clumsy.crashes, clumsy.time])
	await _leaving()


func _tracks() -> void:
	var ok := true
	var fewest := 999
	var most := 0
	for i in 12:
		var track: Node3D = load("res://scripts/world/slide_track.gd").new()
		root.add_child(track)
		track.build(i)
		fewest = mini(fewest, track.treasure)
		most = maxi(most, track.treasure)
		var before := -1.0
		for item: Dictionary in track.items:
			ok = ok and item.s >= before and item.s < track.finish and absf(item.u) <= 2.3
			before = item.s
		# there is always a way round the snowmen
		for item: Dictionary in track.items:
			if item.kind == "snowman":
				var near: Array = track.items.filter(func(other: Dictionary) -> bool: return other.kind == "snowman" and absf(other.s - item.s) < 4.0)
				ok = ok and near.size() <= 2
		track.free()
	check(ok, "twelve tracks: everything lies on the ice, in order")
	check(fewest >= 60 and most <= 100, "a ride is worth %d-%d coins" % [fewest, most])


## Rides to the card at the end.
func _ride(collect: bool, crash: bool) -> Dictionary:
	change_scene_to_file(game.SLIDE)
	await wait_frames(5)
	var ride := current_scene
	ride.start()
	var jumps := 0
	var crashes := 0
	var flying := true
	var time := 0.0
	var speed := 0.0
	while ride.state != "card" and time < 100.0:
		if collect or crash:
			for item: Dictionary in ride.track.items:
				if item.s > ride.s + 0.3 and not item.has("met") and item.kind == ("snowman" if crash else "coin"):
					ride.goal = item.u
					break
		await process_frame
		time += 1.0 / 30.0
		if ride._flying and not flying:
			jumps += 1
		flying = ride._flying
		if ride.speed < speed - 2.0 and ride.state == "run":
			crashes += 1
		speed = ride.speed
	await wait_frames(90)
	check(ride.state == "card" and not is_nan(ride.camera.position.x), "the ride ends with the card")
	return {"coins": ride.coins, "treasure": ride.track.treasure, "share": float(ride.coins) / ride.track.treasure,
		"stars": ride.stars(), "jumps": jumps, "crashes": crashes, "time": time}


func _leaving() -> void:
	change_scene_to_file(game.SLIDE)
	await wait_frames(5)
	var ride := current_scene
	var first: String = ride.runner.species
	ride.change_runner(1)
	await wait_frames(3)
	check(ride.runner.species != first, "another penguin wants to slide")
	ride.start()
	save.coins = 0
	for i in 200:
		for item: Dictionary in ride.track.items:
			if item.s > ride.s + 0.3 and item.kind == "coin":
				ride.goal = item.u
				break
		await process_frame
	var coins: int = ride.coins
	ride.go_back()
	await wait_frames(5)
	check(coins > 0 and save.coins == coins, "leaving in the middle keeps the coins (%d)" % coins)
	check(current_scene.name == "Enclosure", "back to the bay")
	current_scene.open_slide()
	await wait_frames(5)
	check(current_scene.name == "Slide", "the button in the bay opens the slide")
