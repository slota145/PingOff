extends "res://tests/test_base.gd"
## Not everything fits into the bay at once: how many animals and decorations are out, who has to go, the album where the player chooses.

const PETS: Array[String] = ["crab", "bear", "fox", "seal", "turtle", "octopus", "puffin", "whale"]


func run() -> void:
	seed(3)
	root.size = Vector2i(1280, 720)
	var catalog: GDScript = load("res://scripts/core/catalog.gd")
	var decor: Array[String] = catalog.things("decor")
	_rules(catalog, decor)
	_saving(decor)
	await _album(catalog, decor)
	await _pets(catalog)


func _rules(catalog: GDScript, decor: Array[String]) -> void:
	for bay: int in [0, 1, 2, 3, 20]:
		save.bay = bay
		save.away_things.clear()
		save.things.assign(decor + catalog.things("pet") + catalog.things("wear"))
		var size := mini(bay, 2)
		check(save.out_things("decor").size() == [10, 14, 20][size], "bay %d: %d decorations" % [bay, save.out_things("decor").size()])
		check(save.out_things("pet").size() == mini([8, 11, 14][size], catalog.things("pet").size()), "bay %d: %d animals" % [bay, save.out_things("pet").size()])
	save.bay = 0
	save.away_things.clear()
	save.things.assign(decor.slice(0, 10) as Array[String])
	check(save.take_out("tophat") == "" and save.take_out(decor[12]) == "", "clothes and what the player does not have stay where they are")
	save.things.append(decor[10])
	check(save.take_out(decor[10]) == decor[0] and save.out_things("decor").has(decor[10]), "the one that was out longest goes away")
	check(save.toggle_thing(decor[0]) == decor[1], "taken out again: the next one goes")
	check(save.toggle_thing(decor[5]) == "" and save.out_things("decor").size() == 9, "put away")
	check(save.toggle_thing(decor[1]) == "" and save.out_things("decor").size() == 10, "there is room for another one")
	save.bay = 0
	save.coins = 100000
	if save.buy_bay():
		check(save.out_things("decor").size() == 11, "in a bigger bay all come out (%d)" % save.out_things("decor").size())


func _saving(decor: Array[String]) -> void:
	save.bay = 0
	save.things.assign(decor.slice(0, 5) as Array[String])
	save.away_things.assign([decor[2]] as Array[String])
	save.save_game()
	save.away_things.clear()
	save.load_game()
	check(save.away_things == [decor[2]] and save.out_things("decor").size() == 4, "what is away is remembered")
	var file := FileAccess.open(save.path, FileAccess.READ)
	var data: Dictionary = JSON.parse_string(file.get_as_text())
	file.close()
	for odd: Variant in [null, "x", ["nonsense", 4, decor[1], decor[1], decor[8]]]:
		data["away_things"] = odd
		if odd == null:
			data.erase("away_things")
		var out := FileAccess.open(save.path, FileAccess.WRITE)
		out.store_string(JSON.stringify(data))
		out.close()
		save.load_game()
		check(save.away_things.size() == (1 if odd is Array else 0) and save.things.size() == 5, "old and odd saves: %s" % [odd])


func _open(things: Array[String]) -> Node:
	save.bay = 0
	save.things.assign(things)
	save.away_things.clear()
	save.penguins.assign(["kaniek", "king", "lava"])
	save.out.assign(["kaniek", "king", "lava"])
	save.new_day()
	save.daily["treasure"] = true
	change_scene_to_file(game.ENCLOSURE)
	await wait_frames(4)
	return current_scene


func _album(catalog: GDScript, decor: Array[String]) -> void:
	var mine: Array[String] = decor.slice(8, 20)
	mine.append("tophat")
	var bay := await _open(mine)
	bay.hud._open_album()
	var album: Control = bay.hud._window
	album.page = "things"
	album._fill()
	await wait_frames(2)
	var zzz := func(id: String) -> bool:
		return album._grid.get_node(NodePath(id)).get_children().any(func(part: Node) -> bool: return part is Label and part.text == "Zzz")
	check(zzz.call(mine[0]) and zzz.call(mine[1]) and not zzz.call(mine[2]) and not zzz.call("tophat"), "those put away sleep")
	album._grid.get_node(NodePath(mine[4])).pressed.emit()
	await wait_frames(3)
	check(zzz.call(mine[4]) and not bay.decor.pieces.has(mine[4]) and not is_instance_valid(album._note), "a tap puts it away")
	album._grid.get_node(NodePath(mine[0])).pressed.emit()
	await wait_frames(3)
	check(not zzz.call(mine[0]) and bay.decor.pieces.has(mine[0]) and not is_instance_valid(album._note), "a tap takes another one out")
	album._grid.get_node(NodePath(mine[1])).pressed.emit()
	await wait_frames(3)
	check(bay.decor.pieces.has(mine[1]) and zzz.call(mine[2]) and is_instance_valid(album._note), "full: the oldest goes, and a note says it")
	var count: int = save.things.size()
	for i in 40:
		album._grid.get_node(NodePath(mine.pick_random())).pressed.emit()
		await wait_frames(randi_range(0, 3))
	await wait_frames(4)
	var here: Array[String] = save.out_things("decor")
	check(save.things.size() == count and here.size() == bay.decor.pieces.size() and here.all(func(id: String) -> bool: return bay.decor.pieces.has(id)), "the bay shows what the album says")
	album._grid.get_node(NodePath(mine[3])).pressed.emit()
	bay.hud.close_window()
	await wait_frames(10)


func _pets(_catalog: GDScript) -> void:
	var bay := await _open(PETS.duplicate())
	check(bay.pets.size() == 8, "eight animals")
	var ok := true
	for i in 120:
		var id: String = PETS.pick_random()
		for pet: Node3D in bay.pets:
			if pet.id == id:
				pet.poke()
		await wait_frames(randi_range(1, 25))
		save.toggle_thing(id)
		bay.refresh_herd()
		var here: Array[String] = save.out_things("pet")
		ok = ok and bay.pets.size() == here.size() and bay.pets.all(func(pet: Node3D) -> bool: return pet.id in here and pet.visible and pet.can_process())
	check(ok, "animals go to rest and come back in the middle of everything")
	await wait_frames(200)
	check(bay.residents.all(func(who: Node3D) -> bool: return not who.toy in PETS or who.toy in save.out_things("pet")), "nobody plays with an animal that is not there")
