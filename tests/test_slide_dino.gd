extends "res://tests/test_base.gd"
## The valley of the dinosaurs on the belly slide (scripts/world/slide/dino.gd): it comes in its turn, the volcano bursts twice and throws coins,
## babies hop out of the eggs, and nothing there breaks the game.


func run() -> void:
	seed(3)
	save.powers.clear()
	var order: Array[String] = SlideTheme.ORDER
	check("dino" in order, "the valley is on the way")
	var theme := SlideTheme.make("dino")
	for thing: String in ["Snowman", "Arch", "Post", "Rope", "Ramp", "Boost", "Rib", "Hatchling", "Long", "LongNeck", "LongBlue", "LongNeckBlue", "Trike", "Stego", "Flyer", "WingL", "WingR", "Volcano", "Smoke"]:
		check(theme.models().has(thing), "model: " + thing)
	load("res://scripts/world/slide.gd").first_climate = order.find("dino")
	change_scene_to_file(game.SLIDE)
	await wait_frames(5)
	var ride := current_scene
	ride.start()
	var bursts := 0
	var last := Vector2(-1, -1)
	var eggs := 0
	var fell := 0
	while ride.s < SlideTrack.gate(1) + 60.0 and ride.state == "run":
		ride._safe = 1.0
		var before: int = ride.track.items.size()
		await process_frame
		if ride._surprised != last:
			last = ride._surprised
			bursts += 1
			var coins: Array = ride.track.items.filter(func(item: Dictionary) -> bool: return item.kind == "coin" and is_instance_valid(item.node) and item.node.position.y > ride.track.place(item.s, item.u).y + 5.0)
			fell += coins.size()
			for coin: Dictionary in coins:
				for item: Dictionary in ride.track.items:
					if item.kind == "snowman" and not item.has("skate"):
						if absf(float(item.s) - float(coin.s)) < 1.0 and absf(float(item.u) - float(coin.u)) < 0.7:
							eggs += 1
	check(bursts == 2, "the volcano bursts twice (%d)" % bursts)
	check(fell > 12, "coins fall from the sky (%d)" % fell)
	check(eggs == 0, "no coin falls on an egg")
	check(ride.track.theme_at(ride.s).id == order[(order.find("dino") + 1) % order.size()], "the next climate comes")
	await _baby()


## A bump: the egg breaks and the baby hops away.
func _baby() -> void:
	load("res://scripts/world/slide.gd").first_climate = SlideTheme.ORDER.find("dino")
	change_scene_to_file(game.SLIDE)
	await wait_frames(5)
	var ride := current_scene
	ride.start()
	while ride.s < 30.0:
		await process_frame
	var egg := Node3D.new()
	ride.add_child(egg)
	egg.position = ride.track.place(ride.s + 1.0, 0.0)
	var mesh: Mesh = ride.track.theme_at(ride.s).mesh("Hatchling")
	var babies := func() -> int: return ride.get_children().filter(func(node: Node) -> bool: return node is MeshInstance3D and (node as MeshInstance3D).mesh == mesh).size()
	ride._crash({"kind": "snowman", "node": egg, "s": ride.s + 1.0, "u": 0.0})
	await wait_frames(3)
	check(babies.call() == 1, "a baby hops out of the egg")
	await wait_frames(70)
	check(babies.call() == 0, "and goes home")
