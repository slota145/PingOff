class_name Catalog
extends RefCounted
## All penguins of the game with their rarity, and the luck of the eggs.

enum { COMMON, RARE, EPIC, LEGENDARY, COSMIC }

const RARITY: Dictionary[String, int] = {
	"kaniek": COMMON, "emperor": COMMON, "rockhopper": COMMON, "chick": COMMON,
	"blue": COMMON, "gentoo": COMMON, "chubby": COMMON,
	"adelie": COMMON, "chef": COMMON, "sleepy": COMMON, "goofy": COMMON, "propeller": COMMON,
	"beanie": RARE, "hawaii": RARE,
	"firefighter": RARE, "diver": RARE, "dino": RARE, "watermelon": RARE, "bottle": RARE,
	"pirate": EPIC, "astronaut": EPIC,
	"ninja": EPIC, "wizard": EPIC, "hero": EPIC, "alchemist": EPIC, "husky": EPIC, "rich": EPIC,
	"ice": LEGENDARY, "rainbow": LEGENDARY,
	"gold": LEGENDARY, "lava": LEGENDARY, "robot": LEGENDARY, "olek": LEGENDARY,
	"king": COSMIC, "dragon": COSMIC, "ola": COSMIC,
}
## The player has these from the beginning; the others hatch.
const STARTERS: Array[String] = ["kaniek", "emperor", "rockhopper", "chick"]
## Voice height.
const PITCH: Dictionary[String, float] = {
	"kaniek": 1.0, "emperor": 0.8, "rockhopper": 1.15, "chick": 1.45, "blue": 1.35, "gentoo": 1.05, "chubby": 0.7,
	"beanie": 1.1, "hawaii": 0.95, "pirate": 0.75, "astronaut": 1.0, "ice": 1.25, "rainbow": 1.2, "king": 0.65,
	"adelie": 1.2, "chef": 0.85, "sleepy": 0.75, "goofy": 1.3, "propeller": 1.35, "firefighter": 0.9, "diver": 0.95, "dino": 1.4,
	"watermelon": 0.8, "bottle": 1.1, "ninja": 1.25, "wizard": 0.7, "hero": 0.85, "alchemist": 1.05, "husky": 0.8, "rich": 0.7,
	"gold": 1.15, "lava": 0.65, "robot": 1.0, "olek": 1.5, "dragon": 0.6, "ola": 1.3,
}
const EGGS: Array[String] = ["common", "rare", "epic", "legendary", "cosmic"]
const COLORS: Array[Color] = [Color("#ffb066"), Color("#49a8ff"), Color("#b56bff"), Color("#ffc52e"), Color("#ff7bd8")]

const PRICE := 50
## Chances in percent.
const ODDS: Array[int] = [46, 28, 15, 8, 3]
## Bad luck ends: at the latest this egg in a row brings at least a rare, an epic, a legendary one.
const PATIENCE: Array[int] = [4, 10, 30]
## Chance of a better egg when all penguins of its rarity are already collected.
const CLIMB := 0.2
## Coins found in the egg with a penguin the player already has.
const TREASURE: Array[int] = [25, 40, 80, 200, 500]


## The shop. The bay grows in steps: price of each step and how many penguins fit in a bay of each size.
const BAY_PRICE: Array[int] = [250, 600, 800, 900, 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 2200, 2400, 2600, 2800, 3000]
const BAY_ROOM: Array[int] = [8, 11, 14]
## The places of the big island in the order they are bought (after the two bigger bays), and where they are: column and row,
## 12 m each; the bay is in the middle. Each has a script and a model of the same name (scripts/world/places, assets/models/places).
const PLACES: Dictionary[String, Vector2i] = {
	"lighthouse": Vector2i(-1, -1), "wreck": Vector2i(-2, -1), "waterfall": Vector2i(0, -1),
	"rink": Vector2i(-1, 1), "castle": Vector2i(1, -1), "playground": Vector2i(0, 1),
	"station": Vector2i(-2, 0), "train": Vector2i(1, 1), "ferris": Vector2i(2, -1),
	"stage": Vector2i(2, 1), "restaurant": Vector2i(2, 0), "harbor": Vector2i(-2, 1),
	"cave": Vector2i(-3, 0), "beach": Vector2i(-3, 1), "volcano": Vector2i(-3, -1),
	"dino": Vector2i(3, 1), "rocket": Vector2i(3, 0), "palace": Vector2i(3, -1),
}
const PLACE_SIZE := 12.0
## Where the bridges from the bay begin: the place, its gate, and the edge of the bay.
const BAY_GATES: Dictionary[String, Array] = {
	"lighthouse": ["s", Vector2(-9.9, -3.9)], "waterfall": ["s", Vector2(1.35, -4.9)], "castle": ["s", Vector2(11.6, -5.0)],
	"station": ["e", Vector2(-16.1, 0.4)], "restaurant": ["w", Vector2(16.0, -0.6)],
	"rink": ["n", Vector2(-12.0, 4.5)], "playground": ["n", Vector2(-0.9, 5.2)], "train": ["n", Vector2(12.4, 2.8)],
}
## Powers of the belly slide, bought and then made longer in the shop: price and seconds of every level.
const POWERS: Dictionary[String, Dictionary] = {
	"magnet": {"prices": [60, 120, 250, 450, 800], "seconds": [6.0, 8.0, 10.0, 13.0, 17.0]},
	"turbo": {"prices": [100, 200, 350, 600, 1000], "seconds": [3.5, 4.5, 5.5, 7.0, 9.0]},
	"hole": {"prices": [150, 250, 450, 750, 1200], "seconds": [5.0, 6.5, 8.0, 10.0, 13.0]},
}
## Things found in the daily treasure, in the order of the album (models: Find<Name> in treasure.glb).
const FINDS: Array[String] = ["shell", "star", "boot", "bottle", "fossil", "teddy", "anchor", "globe", "pearl", "compass", "gem", "crown"]
## Tasks of the day: how much to do and the coins for it. metres = in one ride, coins = on the belly slide, all day.
const TASKS: Dictionary[String, Dictionary] = {
	"hand": {"goals": [2, 3], "coins": 15},
	"sponge": {"goals": [1, 2], "coins": 15},
	"brush": {"goals": [1, 2], "coins": 15},
	"fish": {"goals": [2, 3], "coins": 15},
	"metres": {"goals": [150, 200, 300], "coins": 25},
	"coins": {"goals": [30, 40, 60], "coins": 25},
}
## For all three tasks.
const DAY_BONUS := 40
## Toys: price, the size of the bay they need, where they stand, radius and height in metres.
const TOYS: Dictionary[String, Dictionary] = {
	"trampoline": {"price": 100, "bay": 0, "at": Vector3(1.25, 0, 3.65), "radius": 0.9, "tall": 0.5},
	"radio": {"price": 150, "bay": 0, "at": Vector3(-0.1, 0, -3.9), "radius": 0.65, "tall": 1.0},
	"bubbles": {"price": 200, "bay": 0, "at": Vector3(2.75, 0, -3.9), "radius": 0.5, "tall": 1.0},
	"carousel": {"price": 350, "bay": 1, "at": Vector3(11.9, 0, -0.9), "radius": 1.75, "tall": 3.2},
	"cannon": {"price": 500, "bay": 2, "at": Vector3(-9.0, 0, 2.2), "radius": 0.95, "tall": 1.5},
}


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
	# the player has them all: often the egg turns out to be a better one, otherwise an old friend is hiding in it
	if choice.is_empty() and random.randf() < CLIMB:
		for better in range(rarity + 1, COSMIC + 1):
			if choice.is_empty():
				choice = _of(better, owned)
	if choice.is_empty():
		choice = _of(rarity, [])
	return choice[random.randi_range(0, choice.size() - 1)]


## Penguins of this rarity that hatch from eggs, without those already owned.
static func _of(rarity: int, owned: Array[String]) -> Array[String]:
	var out: Array[String] = []
	for species in RARITY:
		if RARITY[species] == rarity and not species in STARTERS and not species in owned:
			out.append(species)
	return out


## The places of the big island in a bay of this size.
static func places(bay: int) -> Array[String]:
	return PLACES.keys().slice(0, maxi(0, bay - 2))


static func place_middle(id: String) -> Vector3:
	return Vector3(PLACES[id].x, 0, PLACES[id].y) * PLACE_SIZE


## What the shop calls the step to a bay of this size: bay_1, bay_2, then the names of the places.
static func step_name(bay: int) -> String:
	return "bay_%d" % bay if bay <= 2 else str(PLACES.keys()[bay - 3])
