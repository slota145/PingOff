extends "res://tests/test_base.gd"
## Help for the tests of one climate of the belly slide with its own surprise and its own visitor (test_slide_reef.gd, test_slide_ghosts.gd, test_slide_toys.gd).


## Rides through the whole climate: the surprise comes once (later there is a great moment), brings coins.
func ride_through(id: String, least: int, dry: bool) -> void:
	seed(5)
	save.powers.clear()
	load("res://scripts/world/slide.gd").first_climate = SlideTheme.ORDER.find(id)
	change_scene_to_file(game.SLIDE)
	await wait_frames(5)
	var ride := current_scene
	ride.start()
	var came := 0
	var last := Vector2(-1, -1)
	var before := {}
	var brought := {}
	var holes := 0
	while ride.s < SlideTrack.gate(1) + 40.0 and ride.state == "run":
		ride._safe = 1.0
		var now := {}
		for item: Dictionary in ride.track.items:
			now[item.node.get_instance_id() if is_instance_valid(item.node) else 0] = item
			holes += int(item.kind == "hole" and ride.track.theme_at(item.s) == ride.track.theme_at(1.0))
		if ride._surprised != last:
			last = ride._surprised
			came += 1
		for key: int in now:  # what the track lays itself comes much farther away
			if ride._surprised.y >= 0.0 and not before.has(key) and now[key].kind == "coin" and absf(float(now[key].s) - ride.s) < 60.0:
				brought[key] = now[key]
		before = now
		await process_frame
	check(brought.size() >= 12, "%s: it brings coins (%d)" % [id, brought.size()])
	for coin: Dictionary in brought.values():
		check(is_finite(coin.s) and absf(coin.u) < 3.3, "a coin lies on the way")
	check(came == 1, "%s: the surprise comes (%d)" % [id, came])
	check(ride.coins > least, "%s: coins on the way (%d)" % [id, ride.coins])
	if dry:
		check(holes == 0, "%s: no holes in the ice (%d)" % [id, holes])
	check(ride.state == "run", "still riding in the next climate")


## A bump: the visitor goes home in its own way and is gone afterwards.
func bump(id: String, frames: int) -> void:
	load("res://scripts/world/slide.gd").first_climate = SlideTheme.ORDER.find(id)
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
	var count := func() -> int: return ride.get_children().filter(func(node: Node) -> bool: return node is MeshInstance3D and (node as MeshInstance3D).mesh == mesh).size()
	ride._crash({"kind": "snowman", "node": visitor, "s": ride.s + 1.0, "u": 0.0})
	await wait_frames(3)
	check(count.call() == 1, "%s: the visitor goes home" % id)
	await wait_frames(frames)
	check(count.call() == 0, "and is gone")


func models(id: String, names: Array[String]) -> void:
	var theme := SlideTheme.make(id)
	for thing in ["Snowman", "Hatchling", "Arch", "Post", "Rope", "Ramp", "Boost"] + names:
		check(theme.models().has(thing), "model: " + thing)
