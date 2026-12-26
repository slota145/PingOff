extends "res://tests/test_base.gd"
## The save: survives a restart, a broken file and a file cut in half.


func run() -> void:
	for file: String in [save.path, save.path + ".copy", save.path + ".new"]:
		DirAccess.remove_absolute(file)
	save.load_game()
	check(save.coins == 0 and save.love.is_empty(), "no save: an empty start")
	save.add_coins(13)
	save.add_love("kaniek")
	save.save_game()
	save.coins = 0
	save.love.clear()
	save.load_game()
	check(save.coins == 13 and save.love.get("kaniek") == 1, "coins and hearts come back")

	save.add_coins(7)
	save.save_game()
	_write("{\"version\": 1, \"coi")
	save.load_game()
	check(save.coins == 13, "a save cut in half: the copy is used (%d)" % save.coins)
	save.add_coins(5)
	save.save_game()
	save.load_game()
	check(save.coins == 18, "saving works again")
	_write("")
	save.load_game()
	check(save.coins == 13, "a broken file never replaced the good copy (%d)" % save.coins)


func _write(text: String) -> void:
	var file := FileAccess.open(save.path, FileAccess.WRITE)
	file.store_string(text)
	file.close()
