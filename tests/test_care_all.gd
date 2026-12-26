extends "res://tests/test_enclosure.gd"
## Every penguin that hatches can be petted, washed, brushed and fed to the end, whatever it wears.


func run() -> void:
	seed(4)
	for species: String in Catalog.RARITY:
		if not species in save.penguins:
			save.penguins.append(species)
	var hatched: Array = save.penguins.slice(4)
	save.out.assign(["kaniek"] + hatched.slice(0, 7))
	change_scene_to_file(game.ENCLOSURE)
	await wait_frames(3)
	var bay := current_scene
	for species: String in hatched:
		save.let_out(species)
		bay.refresh_herd()
		var who: Node3D = bay.resident(species)
		var failed := ""
		for tool: String in bay.WISHES:
			var before: int = save.coins
			who.make_wish(tool)
			bay.start_care(who, tool)
			await wait_frames(40)
			await _care_for(bay, who, tool)
			if save.coins != before + 10:
				failed += " " + tool
			await wait_frames(80)
			bay.go_back()
			await wait_frames(10)
		check(failed == "", "%s: all four tools work%s" % [species, failed])
