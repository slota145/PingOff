extends Node
## The player's progress (autoload "Save"): coins and friendship with penguins.
## Written to a temporary file first, and the last good save is kept as a copy, so a phone switched off
## in the middle of writing never loses the penguins.

signal coins_changed(coins: int)

## Bump when the meaning of the data changes, and convert older saves in load_game().
const VERSION := 1

var path := "user://save.json"
var coins := 0
## How many times the player took care of each penguin (by species).
var love: Dictionary[String, int] = {}


func _ready() -> void:
	load_game()


func add_coins(count: int) -> void:
	coins += count
	coins_changed.emit(coins)


func add_love(species: String) -> void:
	love[species] = love.get(species, 0) + 1


func save_game() -> void:
	var file := FileAccess.open(path + ".new", FileAccess.WRITE)
	if file == null:
		push_warning("Cannot write the save")
		return
	file.store_string(JSON.stringify({"version": VERSION, "coins": coins, "love": love}))
	file.close()
	if FileAccess.file_exists(path) and not _read(path).is_empty():
		DirAccess.copy_absolute(path, path + ".copy")
	DirAccess.rename_absolute(path + ".new", path)


func load_game() -> void:
	var data := _read(path)
	if data.is_empty():
		data = _read(path + ".copy")
	coins = maxi(0, int(data.get("coins", 0)))
	love.clear()
	var saved: Variant = data.get("love", {})
	if saved is Dictionary:
		for species: String in saved:
			love[species] = int(saved[species])
	coins_changed.emit(coins)


## The contents of a save file, or an empty dictionary when it is missing or broken.
static func _read(file: String) -> Dictionary:
	if not FileAccess.file_exists(file):
		return {}
	var parser := JSON.new()
	if parser.parse(FileAccess.get_file_as_string(file)) != OK or not parser.data is Dictionary:
		return {}
	return parser.data if (parser.data as Dictionary).has("version") else {}
