extends "res://tests/test_base.gd"
## Space on the belly slide (scripts/world/slide/space.gd): no sea and no holes, long slow jumps, a rocket that pours coins, visitors that fly home.


func run() -> void:
	seed(5)
	save.powers.clear()
	var order: Array[String] = SlideTheme.ORDER
	var theme := SlideTheme.make("space")
	for thing: String in ["Snowman", "Hatchling", "Arch", "Post", "Rope", "Ramp", "Boost", "HoopA", "HoopB", "HoopC", "Planet", "PlanetTeal", "PlanetBlue", "Moon", "FarPlanet", "FarTeal",
			"FarMoon", "Comet", "RocketFly", "Rocket", "Saucer", "Satellite", "StoneA", "StoneB", "StoneC", "GemsA", "GemsB", "Dish", "Rover", "Flag", "Rocks", "Star"]:
		check(theme.models().has(thing), "model: " + thing)
	_no_holes(order)
	load("res://scripts/world/slide.gd").first_climate = order.find("space")
	change_scene_to_file(game.SLIDE)
	await wait_frames(5)
	var ride := current_scene
	ride.start()
	var rockets := 0
	var last := Vector2(-1, -1)
	var rained := 0
	var bad := 0
	var seen := {}
	var wet := 0
	while ride.s < SlideTrack.gate(1) + 40.0 and ride.state == "run":
		ride._safe = 1.0
		for item: Dictionary in ride.track.items:  # to the next ramp
			if item.kind == "ramp" and item.s > ride.s:
				ride.goal = item.u
				break
		await process_frame
		if ride.track.theme_at(ride.s).floats:
			if ride.s > 30.0:
				wet += int(ride._sea.visible)
		if ride._surprised != last:
			last = ride._surprised
			rockets += 1
		for item: Dictionary in ride.track.items:
			if item.kind == "coin" and is_instance_valid(item.node) and not seen.has(item.node.get_instance_id()) and item.node.position.y > ride.track.place(item.s, item.u, item.h).y + 1.6 and ride._surprised.y >= 0.0:
				seen[item.node.get_instance_id()] = true
				rained += 1
				for other: Dictionary in ride.track.items:
					bad += int(other.kind == "snowman" and not other.has("skate") and absf(float(other.s) - float(item.s)) < 1.0 and absf(float(other.u) - float(item.u)) < 0.7)
	check(rockets == 2, "two rockets (%d)" % rockets)
	check(rained > 24, "they pour coins (%d)" % rained)
	check(bad == 0, "no coin falls on a visitor")
	check(wet == 0, "there is no sea in space")
	await wait_frames(100)
	check(ride._sea.visible, "the sea is back in the next climate")
	await _home()
	await _jump()


## The same ramp in space and in the mountains.
func _jump() -> void:
	var long: Array[float] = []
	for id: String in ["space", "mountain"]:
		load("res://scripts/world/slide.gd").first_climate = SlideTheme.ORDER.find(id)
		change_scene_to_file(game.SLIDE)
		await wait_frames(5)
		var ride := current_scene
		ride.start()
		while ride.s < 30.0:
			await process_frame
		ride.track._ramp(ride.s + 14.0, 0.0, true)
		var time := 0.0
		for i in 150:
			ride._safe = 1.0
			ride.goal = 0.0
			await process_frame
			time += 1.0 / 30.0 if ride._flying and ride._ramped else 0.0
		long.append(time)
	check(long[1] > 0.8 and long[0] > long[1] * 1.4, "a jump in space is long: %.1f s, in the mountains %.1f s" % [long[0], long[1]])


func _no_holes(order: Array[String]) -> void:
	var holes := 0
	var others := 0
	for i in 4:
		var track: Node3D = load("res://scripts/world/slide_track.gd").new()
		root.add_child(track)
		for id in order:
			track.themes.append(SlideTheme.make(id))
		track.powers.append("hole")
		track.build(i)
		for s in range(0, 2600, 60):
			track.follow(s)
			for item: Dictionary in track.items:
				if item.kind == "hole":
					holes += int(track.theme_at(item.s).floats)
					others += int(not track.theme_at(item.s).floats)
		root.remove_child(track)
		track.free()
	check(holes == 0 and others > 0, "holes lead into the sea, so there are none in space (%d elsewhere)" % others)


## A bump: the visitor flies home on its saucer.
func _home() -> void:
	load("res://scripts/world/slide.gd").first_climate = SlideTheme.ORDER.find("space")
	change_scene_to_file(game.SLIDE)
	await wait_frames(5)
	var ride := current_scene
	ride.start()
	while ride.s < 30.0:
		await process_frame
	var visitor := Node3D.new()
	ride.add_child(visitor)
	visitor.position = ride.track.place(ride.s + 1.0, 0.0)
	var mesh: Mesh = ride.track.theme_at(ride.s).mesh("Hatchling")
	var saucers := func() -> int: return ride.get_children().filter(func(node: Node) -> bool: return node is MeshInstance3D and (node as MeshInstance3D).mesh == mesh).size()
	ride._crash({"kind": "snowman", "node": visitor, "s": ride.s + 1.0, "u": 0.0})
	await wait_frames(3)
	check(saucers.call() == 1, "the visitor takes its saucer")
	await wait_frames(80)
	check(saucers.call() == 0, "and is gone")
