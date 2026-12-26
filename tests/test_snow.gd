extends "res://tests/test_base.gd"
## Snow stars for friends found again: tracks on the snow, a big number, and a tiny copy that follows its penguin.


func run() -> void:
	var catalog: GDScript = load("res://scripts/core/catalog.gd")
	check([0, 1, 2, 3, 5, 6, 40].map(func(n: int) -> int: return catalog.snow(n)) == [0, 1, 1, 2, 2, 3, 3], "stars after 1, 3 and 6 friends")
	_luck(catalog)
	seed(6)
	save.penguins.assign(catalog.RARITY.keys())
	save.bay = 6
	save.out.assign(["kaniek", "king", "emperor", "olek", "rockhopper", "chick", "blue", "lava"])
	save.again.assign({"kaniek": 6, "king": 7, "olek": 6, "emperor": 1, "rockhopper": 3})
	change_scene_to_file(game.ENCLOSURE)
	await wait_frames(10)
	var bay := current_scene
	check(bay.minis.size() == 3 and bay.resident("blue").snow == 0 and bay.resident("rockhopper").snow == 2, "three tiny ones")
	await _tracks(bay)
	await _follow(bay)
	await _number(bay)
	await _egg(bay)
	save.toggle("king")
	bay.refresh_herd()
	await wait_frames(3)
	check(bay.minis.size() == bay.residents.filter(func(who: Node3D) -> bool: return who.snow == 3).size() and bay.resident("king") == null, "the tiny one goes to the igloo with its penguin")


## With everything collected the eggs still give stars, until everybody has all of them.
func _luck(catalog: GDScript) -> void:
	var random := RandomNumberGenerator.new()
	random.seed = 1
	var owned: Array[String] = []
	owned.assign(catalog.RARITY.keys())
	var again: Dictionary[String, int] = {}
	var dry: Array[int] = [0, 0, 0, 0]
	var wasted := 0
	for egg in 200:
		var species: String = catalog.roll(owned, dry, egg + 1, again, random)
		wasted += int(again.get(species, 0) >= 6 and owned.any(func(other: String) -> bool:
			return catalog.RARITY[other] == catalog.RARITY[species] and again.get(other, 0) < 6))
		again[species] = again.get(species, 0) + 1
	check(wasted == 0 and again.size() > 25 and again.has("kaniek"), "no egg without a use (%d different friends, Kaniek too)" % again.size())


func _tracks(bay: Node) -> void:
	var who: Node3D = bay.resident("emperor")
	var before: int = bay.tracks._next
	who.stop()
	who.position = bay.map.random_place(1)
	bay._walk_to(who, bay.map.random_place(1), "stand", 1.0)
	await wait_frames(150)
	check(bay.tracks._next != before, "a star leaves tracks")


## Everybody lives for a while: the tiny ones stay near and on the land.
func _follow(bay: Node) -> void:
	var lost := 0
	var worst := 0
	var near := 0
	var away := {}
	for frame in 30 * 60:
		await process_frame
		for mini: Node3D in bay.minis:
			var far := mini.position.distance_to(mini.who.position)
			var flying: bool = mini._leap != null and mini._leap.is_running()
			away[mini] = away.get(mini, 0) + 1 if far > 2.2 and mini.who.on_ground() and not flying else 0
			worst = maxi(worst, away[mini])
			near += int(far < 1.8)
			if not flying and mini.position.y < -0.35:
				lost += 1
	check(worst < 60, "never left behind for long (%.1f s)" % (worst / 30.0))
	check(lost == 0, "never in the water (%d)" % lost)
	check(near > 30 * 60, "mostly close by (%d%%)" % (near * 100 / (3 * 30 * 60)))


func _number(bay: Node) -> void:
	var who: Node3D = bay.resident("rockhopper")
	who.stop()
	who.held = true
	who.unseen = false
	who.trick("signature")
	await wait_frames(24)
	check(who._stage.scale.x > 1.2, "a big number: it grows (%.2f)" % who._stage.scale.x)
	await wait_frames(260)
	check(is_equal_approx(who._stage.scale.x, 1.0), "and is as before")
	who.trick("signature")
	await wait_frames(20)
	who.stop()
	await wait_frames(20)
	check(is_equal_approx(who._stage.scale.x, 1.0), "also when something stops it")
	who.held = false


## The third star of a penguin in the middle of its show.
func _egg(bay: Node) -> void:
	save.again["emperor"] = 6
	bay.hud.set_show(true)
	bay.egg.start({"species": "emperor", "rarity": 0, "new": false, "again": 6, "up": true})
	var hides := 0
	var longest := 0
	for frame in 1200:
		await process_frame
		if bay.egg.ready_to_tap:
			bay.egg.tap()
		var blocked: bool = frame > 60 and bay.minis.any(func(mini: Node3D) -> bool: return mini.visible and bay.egg.blocks(mini.position) and absf(mini.position.x - bay.egg.position.x) < 1.2)
		hides = hides + 1 if blocked else 0
		longest = maxi(longest, hides)
		if bay.egg.done:
			break
	check(longest < 40, "tiny ones do not hide the egg (%.1f s)" % (longest / 30.0))
	await wait_frames(40)
	var mini: Node3D = bay.resident("emperor").mini
	check(bay.egg.done and mini != null and mini.visible and mini.position.distance_to(bay.egg.position) < 1.7, "the tiny one jumps out next to it")
	bay.go_back()
	await wait_frames(30)
	check(not bay.egg.active, "the show ends")
