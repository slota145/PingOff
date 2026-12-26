class_name Catalog
extends RefCounted
## All penguins of the game with their rarity, and the luck of the eggs.

enum { COMMON, RARE, EPIC, LEGENDARY, COSMIC }

const RARITY: Dictionary[String, int] = {
	"kaniek": COMMON, "emperor": COMMON, "rockhopper": COMMON, "chick": COMMON,
	"blue": COMMON, "gentoo": COMMON, "chubby": COMMON,
	"beanie": RARE, "hawaii": RARE,
	"pirate": EPIC, "astronaut": EPIC,
	"ice": LEGENDARY, "rainbow": LEGENDARY,
	"king": COSMIC,
}
## The player has these from the beginning; the others hatch.
const STARTERS: Array[String] = ["kaniek", "emperor", "rockhopper", "chick"]
## Voice height.
const PITCH: Dictionary[String, float] = {
	"kaniek": 1.0, "emperor": 0.8, "rockhopper": 1.15, "chick": 1.45, "blue": 1.35, "gentoo": 1.05, "chubby": 0.7,
	"beanie": 1.1, "hawaii": 0.95, "pirate": 0.75, "astronaut": 1.0, "ice": 1.25, "rainbow": 1.2, "king": 0.65,
}
const EGGS: Array[String] = ["common", "rare", "epic", "legendary", "cosmic"]
const COLORS: Array[Color] = [Color("#ffb066"), Color("#49a8ff"), Color("#b56bff"), Color("#ffc52e"), Color("#ff7bd8")]

const PRICE := 50
## Chances in percent.
const ODDS: Array[int] = [52, 28, 13, 5, 2]
## Bad luck ends: at the latest this egg in a row brings at least a rare, an epic, a legendary one.
const PATIENCE: Array[int] = [4, 10, 30]
## Coins found in the egg with a penguin the player already has.
const TREASURE: Array[int] = [25, 40, 80, 200, 500]


## The next penguin. dry = eggs opened since the last rare, epic and legendary (or better) one; eggs = opened so far.
static func roll(owned: Array[String], dry: Array[int], eggs: int, random := RandomNumberGenerator.new()) -> String:
	var rarity := COMMON
	var left := random.randi_range(1, 100)
	for i in ODDS.size():
		rarity = i
		left -= ODDS[i]
		if left <= 0:
			break
	if eggs == 0:
		rarity = maxi(rarity, RARE)  # the first egg is a present: let it be a nice one
	for i in PATIENCE.size():
		if dry[i] + 1 >= PATIENCE[i]:
			rarity = maxi(rarity, i + 1)
	# all legendary ones collected: the way to the grand prize is open
	if rarity == LEGENDARY and _of(rarity, owned).is_empty() and not _of(COSMIC, owned).is_empty():
		rarity = COSMIC
	var choice := _of(rarity, owned)
	if choice.is_empty():  # the player has them all: one of them is hiding in the egg
		choice = _of(rarity, [])
	return choice[random.randi_range(0, choice.size() - 1)]


## Penguins of this rarity that hatch from eggs, without those already owned.
static func _of(rarity: int, owned: Array[String]) -> Array[String]:
	var out: Array[String] = []
	for species in RARITY:
		if RARITY[species] == rarity and not species in STARTERS and not species in owned:
			out.append(species)
	return out
