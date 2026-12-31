extends "res://tests/test_base.gd"
## The new powers of the belly slide (scripts/world/slide/slide_powers.gd): helicopter, balloons, whale, snowball, train, golden fish and ufo.


func run() -> void:
	seed(8)
	for what: String in ["heli", "balloons", "whale", "roller", "ufo"]:
		await _carried(what)
	await _friends()
	await _golden_fish()
	await _all_at_once()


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


## A power that carries the penguin: over snowmen or through them, and safely down again.
func _carried(what: String) -> void:
	var ride: Node = await _begin([what])
	check(await _reach(ride, what), "took: " + what)
	check(ride.kit.carry == what, what + " carries the penguin")
	var hearts: int = ride.hearts
	var before: int = ride.coins
	var top := 0.0
	var next: float = ride.s + 14.0
	ride._safe = 0.0
	while ride.powers[what] > 0.0:
		if ride.s > next - 14.0:  # snowmen all over the way
			ride.track._add("snowman", next, ride.goal)
			next += 9.0
		for item: Dictionary in ride.track.items:  # the clouds are now left, now right
			if item.kind == "coin" and item.h > 1.0 and item.s > ride.s:
				ride.goal = item.u
				break
		await process_frame
		top = maxf(top, ride.height)
	check(ride.hearts == hearts, what + ": snowmen do no harm")
	check(ride.coins > before + 4, "%s brings coins (%d)" % [what, ride.coins - before])
	check(top > 2.3 if what in ["heli", "balloons", "ufo"] else top < 2.0, "%s: up to %.1f m" % [what, top])
	check(ride.kit.carry == "" and ride.runner.visible, what + " has let the penguin go")
	for i in 120:
		await process_frame
		if not ride._flying and i > 5:
			break
	check(ride.height < 0.5 and ride.runner.position.length() < 1.0 and ride.runner.scale.is_equal_approx(Vector3.ONE), what + ": on the belly again")


func _friends() -> void:
	save.penguins.append_array(["blue", "rockhopper", "chick"])
	var ride: Node = await _begin(["friends"])
	check(await _reach(ride, "friends"), "took the train")
	check(ride.kit.train.size() == 2, "two friends go along (%d)" % ride.kit.train.size())
	await wait_frames(30)
	ride.kit._settle()
	var before: int = ride.coins
	for item: Dictionary in ride.track.items:
		item["met"] = true
	for i in 3:
		ride._collect({"worth": 1, "node": Node3D.new()})
	await wait_frames(30)
	check(ride.coins == before + 9, "each friend finds a coin, too (%d)" % (ride.coins - before))
	check(ride.kit.train[0].position.distance_to(ride._rig.position) < 2.6, "right behind the player")
	while ride.powers.friends > 0.0:
		ride._safe = 1.0
		await process_frame
	check(ride.kit.train.is_empty() and ride._friends.all(func(f: Node) -> bool: return is_instance_valid(f)), "then they sit down again")


func _golden_fish() -> void:
	var ride: Node = await _begin(["goldfish"])
	check(await _reach(ride, "goldfish"), "took the golden fish")
	ride.track.clear(ride.s, ride.s + 40.0)
	var at: float = ride.s + 20.0
	ride.track._add("snowman", at, 0.0)
	var man: Dictionary = ride.track.items.filter(func(item: Dictionary) -> bool: return item.kind == "snowman" and item.s == at)[0]
	for i in 90:
		if man.has("met"):
			break
		await process_frame
	var made: int = ride.track.items.filter(func(item: Dictionary) -> bool: return item.kind == "coin" and item.s == at).size()
	check(man.has("met") and man.s > ride.s + 5.0 and made == 3, "a snowman turns into three coins (%d)" % made)
	while ride.powers.goldfish > 0.0:
		ride._safe = 1.0
		await process_frame
	check(ride.kit._fish == null, "the fish has swum away")


## Everything together, also under the ice and at the end of the ride.
func _all_at_once() -> void:
	for ends in 2:
		var ride: Node = await _begin(["magnet", "turbo", "hole", "heli", "balloons", "whale", "roller", "friends", "goldfish", "ufo"])
		for i in 700:
			ride._safe = 1.0
			if i % 90 == 20:
				for what: String in ["friends", "goldfish", "magnet", "turbo", ["heli", "whale", "roller", "balloons", "ufo"][(i / 90) % 5]]:
					if what in ["friends", "goldfish", "magnet", "turbo"] or ride.kit.carry == "" and ride.deep == null and not ride._diving:
						ride._switch_on(what)
						ride.kit.begin(what, ride.powers[what]) if not what in ["magnet", "turbo"] else null
			if i == 330 and ride.deep == null and ride.kit.carry == "" and not ride._diving:
				ride._switch_on("hole")
				ride._go_under()
			ride.goal = 2.5 * sin(i * 0.05)
			await process_frame
		if ends == 0:
			ride.go_back()
			await wait_frames(6)
		else:
			ride._safe = 0.0
			ride.hearts = 1
			while ride.state == "run":
				if ride.track.items.filter(func(item: Dictionary) -> bool: return item.kind == "snowman" and item.s > ride.s and item.s < ride.s + 12.0).is_empty():
					ride.track._add("snowman", ride.s + 9.0, ride.u)
				ride.goal = ride.u
				await process_frame
			await wait_frames(60)
			check(ride.kit.train.is_empty() and ride.kit._fish == null and ride.kit.carry == "", "nothing is left at the end of the ride")
	check(true, "all powers one after another")
