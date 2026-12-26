extends "res://tests/test_base.gd"
## Things from eggs: every one comes once, what is worn is remembered, and every kind finds its place after the show.


func run() -> void:
	var catalog: GDScript = load("res://scripts/core/catalog.gd")
	_luck(catalog)
	_saving(catalog)
	_files(catalog)
	seed(7)
	save.things.clear()
	save.dress.clear()
	save.coins = 0
	change_scene_to_file(game.ENCLOSURE)
	await wait_frames(10)
	var bay := current_scene
	for id: String in ["tophat", "scarf", "jetpack", "crab", "whale", "snowman", "arch"]:
		await _show(bay, id, catalog)
	await _wardrobe(bay)
	await _everything(catalog)


func _luck(catalog: GDScript) -> void:
	var random := RandomNumberGenerator.new()
	var counts: Array[int] = []
	var double := false
	var worst := 0
	var good := 0
	for game_ in 200:
		random.seed = game_
		var have: Array[String] = []
		var plain := 0
		var eggs := 0
		while have.size() < catalog.THINGS.size() and eggs < 900:
			var id: String = catalog.roll_thing(have, plain, eggs, random)
			eggs += 1
			if id == "":
				plain += 1
				worst = maxi(worst, plain)
				continue
			double = double or id in have
			plain = 0
			have.append(id)
			if have.size() == 5:
				good += int(have.any(func(what: String) -> bool: return catalog.THINGS[what].rarity > 0))
		counts.append(eggs)
	counts.sort()
	check(not double and worst < 6, "every thing once, one at the latest in the sixth egg (%d without)" % worst)
	var all: int = catalog.THINGS.size()
	check(counts[100] > all * 2.4 and counts[199] < all * 5.5, "all of them after about %d eggs" % counts[100])
	check(good > 180, "something nicer among the first five (%d of 200)" % good)
	check(catalog.roll_thing(catalog.things("wear"), 9, 0, random) == "", "the first egg has a penguin")


func _saving(catalog: GDScript) -> void:
	save.coins = 100000
	for i in 60:
		save.buy_egg()
	check(save.things.size() > 9 and save.eggs == 60, "%d things in 60 eggs" % save.things.size())
	save.things.assign(["glasses", "tophat", "partyhat", "crab"])
	save.toggle_wear("kaniek", "partyhat")
	save.toggle_wear("kaniek", "glasses")
	save.toggle_wear("kaniek", "tophat")
	save.dress["king"] = ["scarf", "crab", 5]
	save.save_game()
	save.dress.clear()
	save.things.clear()
	save.load_game()
	check(save.worn("kaniek") == ["glasses", "tophat"], "one hat at a time, remembered: %s" % [save.worn("kaniek")])
	check(save.things.size() == 4 and save.worn("king").is_empty(), "nobody wears what the player does not have, nor a crab")
	check(save.owned("pet") == ["crab"], "sorted by kinds")


func _files(catalog: GDScript) -> void:
	var missing: Array[String] = []
	for id: String in catalog.THINGS:
		var folder: String = {"wear": "wear", "pet": "pets", "decor": "decor"}[catalog.THINGS[id].kind]
		for file: String in ["res://assets/models/%s/%s.glb" % [folder, id], "res://assets/ui/thing_%s.png" % id]:
			if not ResourceLoader.exists(file):
				missing.append(file)
		if tr("THING_" + id.to_upper()) == "THING_" + id.to_upper():
			missing.append("name of " + id)
	check(missing.is_empty(), "models, pictures and names of all things %s" % [missing])


func _show(bay: Node, id: String, catalog: GDScript) -> void:
	save.things.append(id)
	bay.hud.set_show(true)
	bay.egg.start({"thing": id, "rarity": catalog.THINGS[id].rarity})
	for frame in 1200:
		await process_frame
		if bay.egg.ready_to_tap:
			bay.egg.tap()
		if bay.egg.done:
			break
	check(bay.egg.done and bay.egg._thing != null, "%s came out of the egg" % id)
	await wait_frames(20)
	bay.egg._thing_jumps()
	bay.go_back()
	await wait_frames(25)
	match catalog.THINGS[id].kind:
		"wear":
			var who: Node3D = bay.care.who
			check(who != null and who.clothes.has(id) and bay.hud._wardrobe.visible, "%s puts it on at once" % (who.species if who else "nobody"))
			bay.go_back()
		"pet":
			check(bay.pets.any(func(pet: Node3D) -> bool: return pet.id == id), "it lives in the bay")
		"decor":
			while bay.building:
				await process_frame
			check(bay.decor.place_of(id) != Vector3.ZERO, "it stands in the bay")
	await wait_frames(60)
	check(not bay.egg.active and not bay.building and bay.care.who == null, "and life goes on")


func _wardrobe(bay: Node) -> void:
	var kaniek: Node3D = bay.residents[0]
	bay.start_care(kaniek, "hand")
	check(bay.hud._wear.visible and not bay.hud._wardrobe.visible, "the wardrobe waits behind its button")
	bay.hud.open_wardrobe(true)
	var cards: Array = bay.hud._wardrobe.get_child(0).get_children()
	check(cards.size() == 3 and not bay.hud._row.visible, "%d clothes to choose" % cards.size())
	var before: bool = kaniek.clothes.has("tophat")
	bay._on_wear("tophat")
	await wait_frames(3)
	check(kaniek.clothes.has("tophat") != before, "a tap changes the clothes")
	bay._on_wear("tophat")
	bay.go_back()
	await wait_frames(5)
	check(not bay.hud._wear.visible and bay.hud._row.visible, "the tools are back")


## All things, dressed penguins, tiny ones too: a minute of life, the album, and the slide.
func _everything(catalog: GDScript) -> void:
	save.things.assign(catalog.THINGS.keys())
	save.penguins.assign(catalog.RARITY.keys())
	save.bay = 2
	save.out.assign(save.penguins.slice(0, 14))
	save.again["kaniek"] = 6
	for i in save.penguins.size():
		save.dress[save.penguins[i]] = [["glasses", "starglasses", "goggles", "mask"][i % 4], ["tophat", "bow", "partyhat", "headphones", "flowercrown"][i % 5],
			["scarf", "lei", "bowtie"][i % 3], ["wings", "jetpack", "backpack"][i % 3]]
	change_scene_to_file(game.ENCLOSURE)
	await wait_frames(10)
	var bay := current_scene
	check(bay.pets.size() == mini(14, catalog.things("pet").size()) and not bay.minis[0].clothes.is_empty(), "as many animals as fit, and the tiny one dressed like the big one")
	for i in 60:
		await wait_frames(30)
		if i % 10 == 5:
			bay.pets[i / 10].poke()
	bay.hud._open_album()
	bay.hud._window.page = "things"
	bay.hud._window._fill()
	await wait_frames(3)
	check(bay.hud._window._grid.get_child_count() == catalog.THINGS.size(), "the album shows all things")
	bay.hud.close_window()
	change_scene_to_file(game.SLIDE)
	await wait_frames(30)
	check(not current_scene.runner.clothes.is_empty(), "dressed on the slide")
