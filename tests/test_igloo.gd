extends "res://tests/test_base.gd"
## Penguins sent to the igloo and called back at any moment: in toys, in the places of the big island, in the water.


func run() -> void:
	seed(9)
	var catalog: GDScript = load("res://scripts/core/catalog.gd")
	save.eggs = 0
	save.penguins.assign(catalog.RARITY.keys())
	save.toys.assign(catalog.TOYS.keys())
	save.bay = 20
	save.again.assign({"kaniek": 6, "blue": 6, "beanie": 6})
	save.out.assign(save.penguins.slice(0, 14))
	change_scene_to_file(game.ENCLOSURE)
	await wait_frames(10)
	var bay := current_scene
	var kaniek: Node3D = bay.resident("kaniek")
	var played := 0
	var left := 0
	for round_ in 90:
		for place: Node3D in bay.island.places.values():
			if randi() % 3 == 0:
				place.play()
		for toy: String in save.toys:
			if randi() % 3 == 0:
				bay.toys.play(toy)
		await wait_frames(randi_range(4, 45))
		# those who are playing go first
		var busy: Array = bay.residents.filter(func(who: Node3D) -> bool: return who.toy != "" or who.away)
		busy.shuffle()
		var sent: Array = busy.slice(0, 5).map(func(who: Node3D) -> String: return who.species)
		for who: Node3D in busy.slice(0, 5):
			played += 1
			save.out.erase(who.species)
		for species: String in save.penguins.filter(func(one: String) -> bool: return not one in save.out and not one in sent).slice(0, 14 - save.out.size()):
			save.out.append(species)
		bay.refresh_herd()
		left += int(bay.resident("kaniek") == null)
	check(played > 200, "%d penguins called away from their play, Kaniek slept %d times" % [played, left])
	save.out.assign(save.penguins.slice(0, 14))
	bay.refresh_herd()
	await wait_frames(5)
	check(bay.residents.size() == 14 and bay.resident("kaniek") == kaniek and kaniek.visible and kaniek.position.y > -3.0, "Kaniek is back, the same one")
	check(kaniek.mini != null and bay.minis.size() == 3, "with its tiny one (%d)" % bay.minis.size())
	await wait_frames(200)
	check(bay.residents.all(func(who: Node3D) -> bool: return who.position.y > -5.0), "everybody lives on")
