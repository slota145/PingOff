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
## Penguins the player has, in the order they came.
var penguins: Array[String] = Catalog.STARTERS.duplicate()
## Those walking in the bay; the rest sleeps in the igloo. Kaniek is always first.
var out: Array[String] = Catalog.STARTERS.duplicate()
## Eggs opened, and how many since the last rare, epic and legendary (or better) one.
var eggs := 0
var dry: Array[int] = [0, 0, 0]
## Best results of the minigames ("slide": metres).
var records: Dictionary[String, int] = {}
## From the shop: how many times the bay has grown, and the toys.
var bay := 0
var toys: Array[String] = []


func _ready() -> void:
	load_game()


func add_coins(count: int) -> void:
	coins += count
	coins_changed.emit(coins)


func add_love(species: String) -> void:
	love[species] = love.get(species, 0) + 1


## The first egg is a present.
func egg_price() -> int:
	return 0 if eggs == 0 else Catalog.PRICE


## Pays for an egg, draws the penguin and saves at once: nothing is lost when the game is closed during the show.
## Returns {species, rarity, new, coins} or an empty dictionary when there are too few coins.
func buy_egg() -> Dictionary:
	if coins < egg_price():
		return {}
	coins -= egg_price()
	var species := Catalog.roll(penguins, dry, eggs)
	var rarity := Catalog.RARITY[species]
	eggs += 1
	for i in dry.size():
		dry[i] = 0 if rarity > i else dry[i] + 1
	var fresh := not species in penguins
	var treasure := 0
	if fresh:
		penguins.append(species)
	else:
		treasure = Catalog.TREASURE[rarity]
		coins += treasure
	let_out(species)
	save_game()
	return {"species": species, "rarity": rarity, "new": fresh, "coins": treasure}


## More penguins than this do not fit in the bay.
func room() -> int:
	return Catalog.BAY_ROOM[bay]


## The next piece of land; 0 = the bay cannot grow any more.
func bay_price() -> int:
	return Catalog.BAY_PRICE[bay] if bay < Catalog.BAY_PRICE.size() else 0


## The bay grows, and the penguins from the igloo come out as long as there is room.
func buy_bay() -> bool:
	var price := bay_price()
	if price == 0 or coins < price:
		return false
	bay += 1
	for species in penguins:
		if out.size() < room() and not species in out:
			out.append(species)
	add_coins(-price)
	save_game()
	return true


func buy_toy(toy: String) -> bool:
	var what: Dictionary = Catalog.TOYS[toy]
	if toy in toys or what.bay > bay or coins < what.price:
		return false
	toys.append(toy)
	add_coins(-int(what.price))
	save_game()
	return true


## Brings a penguin to the bay; when it is full, the one that has been there longest goes to sleep.
func let_out(species: String) -> void:
	if species in out:
		return
	while out.size() >= room():
		out.remove_at(1)
	out.append(species)


## Between the bay and the igloo (Kaniek always stays outside).
func toggle(species: String) -> void:
	if species in out:
		if species != Catalog.STARTERS[0]:
			out.erase(species)
	elif species in penguins:
		let_out(species)
	save_game()


func save_game() -> void:
	var file := FileAccess.open(path + ".new", FileAccess.WRITE)
	if file == null:
		push_warning("Cannot write the save")
		return
	file.store_string(JSON.stringify({"version": VERSION, "coins": coins, "love": love,
		"penguins": penguins, "out": out, "eggs": eggs, "dry": dry, "records": records, "bay": bay, "toys": toys}))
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
	records.clear()
	var best: Variant = data.get("records", {})
	if best is Dictionary:
		for what: String in best:
			records[what] = int(best[what])
	bay = clampi(int(data.get("bay", 0)), 0, Catalog.BAY_PRICE.size())
	toys.clear()
	var bought: Variant = data.get("toys", [])
	if bought is Array:
		for toy: Variant in bought:
			if toy is String and Catalog.TOYS.has(toy) and not toy in toys:
				toys.append(toy)
	penguins = _known(data.get("penguins", []), Catalog.STARTERS)
	out = _known(data.get("out", Catalog.STARTERS), [Catalog.STARTERS[0]])
	out = out.filter(func(species: String) -> bool: return species in penguins).slice(0, room())
	eggs = maxi(0, int(data.get("eggs", 0)))
	var counts: Variant = data.get("dry", [])
	for i in dry.size():
		dry[i] = int(counts[i]) if counts is Array and (counts as Array).size() == dry.size() else 0
	coins_changed.emit(coins)


## A list of penguins from the save without doubles and unknown ones; it always begins with the given ones.
static func _known(list: Variant, first: Array[String]) -> Array[String]:
	var found := first.duplicate()
	if list is Array:
		for species: Variant in list:
			if species is String and Catalog.RARITY.has(species) and not species in found:
				found.append(species)
	return found


## The contents of a save file, or an empty dictionary when it is missing or broken.
static func _read(file: String) -> Dictionary:
	if not FileAccess.file_exists(file):
		return {}
	var parser := JSON.new()
	if parser.parse(FileAccess.get_file_as_string(file)) != OK or not parser.data is Dictionary:
		return {}
	return parser.data if (parser.data as Dictionary).has("version") else {}
