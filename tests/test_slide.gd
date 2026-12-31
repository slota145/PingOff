extends "res://tests/test_base.gd"
## The belly slide: endless rides steered by the computer, well, badly and not at all, and by a dragged finger.


func run() -> void:
	seed(7)  # the same rides every time
	_tracks()
	save.coins = 100
	save.records.clear()
	var careful := await _ride("careful", 1500.0)
	check(careful.metres >= 1500 and careful.crashes <= 6, "a careful player rides far: %d m in %.0f s, %d crashes before that" % [careful.metres, careful.time, careful.crashes])
	check(careful.stars == 3 and careful.jumps >= 3, "three stars and %d jumps" % careful.jumps)
	check(save.coins == 100 + careful.coins and careful.coins > 100, "the coins are in the money box (%d)" % careful.coins)
	check(careful.nodes < 800, "what is behind disappears (at most %d nodes)" % careful.nodes)
	check(save.records.slide == careful.metres and careful.record, "a record")
	check(current_scene.get_node("%Hud")._bar.amount == -1, "the plate counts all coins again")
	var lazy := await _ride("lazy", 0.0)
	var best: int = maxi(careful.metres, lazy.metres)
	for i in 4:  # one ride in four is lucky (it depends on where the powers lie), but not all of them
		if lazy.metres >= 2200:
			lazy = await _ride("lazy", 0.0)
			best = maxi(best, lazy.metres)
	check(lazy.stars >= 1 and lazy.metres > 60 and lazy.metres < 2200, "without touching the screen: %d m, %d coins, %.0f s" % [lazy.metres, lazy.coins, lazy.time])
	check(save.records.slide == best, "a shorter ride does not spoil the record")
	save.save_game()
	save.records.clear()
	save.load_game()
	check(save.records.get("slide", 0) >= careful.metres, "the record is in the saved game")
	var clumsy := await _ride("crash", 0.0)
	check(clumsy.crashes >= 3 and clumsy.time > 12.0, "one snowman does not end the ride: %d crashes, %.0f s" % [clumsy.crashes, clumsy.time])
	await _banks()
	await _dragging()
	await _leaving()


## Turns like in a bobsled track: the outer side is high, everything agrees where the ice is, and up there it is faster.
func _banks() -> void:
	var track: Node3D = load("res://scripts/world/slide_track.gd").new()
	root.add_child(track)
	track.build(0)
	var turns := {1.0: 0, -1.0: 0}
	var steep := 0.0
	var ok := true
	var before := 0.0
	for s in range(0, 6000):
		var turn: float = track.lean(s)
		ok = ok and absf(turn - before) < 0.3 and absf(turn) <= 1.0
		if absf(turn) > 0.9 and absf(before) <= 0.9:
			turns[signf(turn)] += 1
		before = turn
		var side := 1.0 if turn >= 0.0 else -1.0
		var outer: float = track.place(s, side * 3.3).y
		var inner: float = track.place(s, -side * 3.3).y
		ok = ok and outer >= inner - 0.02
		steep = maxf(steep, outer - inner)
		if s % 7 == 0 and track._low(s) == 0.0:  # the drawn ice is where the penguin slides (a loop has ice of its own)
			for u: float in [-3.3, -1.4, 0.0, 2.1, 3.4]:
				ok = ok and absf(track.snow_level(s, u) - track.place(s, u).y) < 0.06
	check(ok and turns[1.0] > 11 and turns[-1.0] > 11 and turns[1.0] + turns[-1.0] > 32, "smooth turns to both sides (%d and %d)" % [turns[1.0], turns[-1.0]])
	check(steep > 1.4 and steep < 2.6, "the outer side is %.1f m higher" % steep)
	var race: Node3D = load("res://scripts/world/race/race_track.gd").new()
	check(race.bob == false and race.lean(500.0) == 0.0, "the race keeps its flat ice")
	race.free()
	root.remove_child(track)
	track.free()
	change_scene_to_file(game.SLIDE)
	await wait_frames(5)
	var ride := current_scene
	ride.start()
	var most := 0.0
	var fast := false
	var carried := 0.0
	for i in 1500:
		ride.hearts = 3
		ride._safe = 9.0
		var turn: float = ride.track.lean(ride.s)
		if i < 1000:  # long enough for a few real turns
			if absf(turn) > 0.35:  # metres to its high side, in a real turn, wherever the dice put them
				carried = maxf(carried, ride.u * signf(turn))
		elif absf(turn) > 0.2:
			ride.goal = 3.3 * signf(turn)
		most = maxf(most, ride.high)
		fast = fast or ride.high > 0.8 and ride.speed > ride.track.speed_at(ride.s) + 2.0
		await process_frame
	check(carried > 1.5, "a turn carries the penguin up by itself (%.1f m)" % carried)
	check(most > 0.8 and fast, "high on the bank it is faster (%.2f)" % most)


func _tracks() -> void:
	var ok := true
	var free := true
	for i in 6:
		var track: Node3D = load("res://scripts/world/slide_track.gd").new()
		root.add_child(track)
		track.build(i)
		for s in range(0, 2600, 100):
			track.follow(s)
			var before := -1.0
			for item: Dictionary in track.items:
				ok = ok and item.s >= before and absf(item.u) <= track.half - 0.4
				before = item.s
			# there is always a way round the snowmen that stand still
			var still: Array = track.items.filter(func(item: Dictionary) -> bool: return item.kind == "snowman" and not item.has("skate"))
			for item: Dictionary in still:
				var gap := false
				for u: float in [-3.2, -2.2, -1.5, -0.8, 0.0, 0.8, 1.5, 2.2, 3.2]:
					gap = gap or still.all(func(other: Dictionary) -> bool: return absf(other.s - item.s) > 3.0 or absf(other.u - u) > 0.95)
				free = free and gap
		ok = ok and track.items.size() < 120
		root.remove_child(track)  # waits for its threads
		track.free()
	check(ok, "six long tracks: everything lies on the ice, in order, and nothing piles up")
	check(free, "there is always a way round the snowmen")
	var track := load("res://scripts/world/slide_track.gd")
	check(track.speed_at(0.0) < track.speed_at(500.0) and track.speed_at(500.0) < track.speed_at(1500.0) and track.speed_at(9000.0) <= 24.0, "faster and faster, up to a limit")


## Where a sensible player would go: to the coins, but round the snowmen.
func _way(ride: Node) -> float:
	var wanted: float = ride.goal
	for item: Dictionary in ride.track.items:
		if item.s > ride.s + 0.3 and not item.has("met") and item.kind in ["coin", "heart"]:
			wanted = item.u
			break
	var best := wanted
	var cost := INF
	for i in 34:
		var u := -3.3 + i * 0.2
		var bad := absf(u - wanted) + 0.2 * absf(u - ride.u)
		for item: Dictionary in ride.track.items:
			var ahead: float = item.s - ride.s
			if item.kind == "snowman" and not item.has("met") and ahead > -1.0 and ahead < ride.speed * 0.8:
				bad += 30.0 * maxf(0.0, 1.3 - absf(item.u - u))
		if bad < cost:
			cost = bad
			best = u
	return best


## Rides to the card at the end. After far metres the careful player stops caring.
func _ride(how: String, far: float) -> Dictionary:
	change_scene_to_file(game.SLIDE)
	await wait_frames(5)
	var ride := current_scene
	ride.start()
	var jumps := 0
	var crashes := 0
	var flying := true
	var time := 0.0
	var speed := 0.0
	var nodes := 0
	while ride.state != "card" and time < 400.0:
		var careful: bool = how == "careful" and ride.s < far + 10.0
		if careful:
			ride.goal = _way(ride)
		elif how != "lazy":
			for item: Dictionary in ride.track.items:
				if item.s > ride.s + 0.3 and not item.has("met") and item.kind == "snowman":
					ride.goal = clampf(item.u, -3.2, 3.2)
					break
		await process_frame
		time += 1.0 / 30.0
		if ride._flying and not flying:
			jumps += 1
		flying = ride._flying
		if ride.speed < speed - 2.0 and (careful or how != "careful"):
			crashes += 1
		speed = ride.speed
		if int(time * 30.0) % 60 == 0:
			nodes = maxi(nodes, get_node_count())
	await wait_frames(90)
	check(ride.state == "card" and not is_nan(ride.camera.position.x), "the ride ends with the card")
	return {"coins": ride.coins, "metres": ride.metres(), "stars": ride.stars(), "jumps": jumps, "crashes": crashes, "time": time,
		"nodes": nodes, "record": ride.new_record}


## The penguin moves as far as the finger, and touching somewhere else does not throw it there.
func _dragging() -> void:
	change_scene_to_file(game.SLIDE)
	await wait_frames(5)
	var ride := current_scene
	ride.start()
	await wait_frames(40)
	var press := InputEventMouseButton.new()
	press.button_index = MOUSE_BUTTON_LEFT
	press.pressed = true
	press.position = Vector2(200, 400)
	root.push_input(press)
	await wait_frames(5)
	check(is_zero_approx(ride.goal), "a touch alone does not move the penguin")
	var view := root.get_visible_rect().size.x
	_drag(view * 0.1)
	check(absf(ride.goal - 1.7) < 0.05, "dragging moves it as far as the finger (%.2f m)" % ride.goal)
	_drag(view * 0.6)
	var edge: float = ride.goal
	_drag(-view * 0.1)
	check(absf(edge - ride.goal - 1.7) < 0.05, "it turns back at once, also from the edge")
	await wait_frames(12)
	check(absf(ride.u - ride.goal) < 0.1, "and it follows quickly")


func _drag(by: float) -> void:
	var drag := InputEventMouseMotion.new()
	drag.button_mask = MOUSE_BUTTON_MASK_LEFT
	drag.position = Vector2(400, 400)
	drag.relative = Vector2(by, 0)
	root.push_input(drag, true)


func _leaving() -> void:
	change_scene_to_file(game.SLIDE)
	await wait_frames(5)
	var ride := current_scene
	var first: String = ride.runner.species
	if not "king" in save.penguins:
		save.penguins.append("king")
	await pick_penguin(ride._hud, ride._hud._pick, "king")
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
