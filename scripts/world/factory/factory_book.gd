class_name FactoryBook
extends RefCounted
## Everything written about the factory of inventions: goods, machines, recipes, inventions, prices, what is unlocked by how many stars, the halls.

## 0 = right, 1 = towards the player, 2 = left, 3 = away.
const WAYS: Array[Vector2i] = [Vector2i(1, 0), Vector2i(0, 1), Vector2i(-1, 0), Vector2i(0, -1)]

## What can be built, in the order it is unlocked. role: belt, fork, bridge, tunnel (its two ends are two things), arm, chest, maker (sources have a recipe without anything in it), lab. size in tiles. stars = from when on.
const KINDS: Dictionary[String, Dictionary] = {
	"belt": {"role": "belt", "size": 1, "price": 0, "stars": 0},
	"arm": {"role": "arm", "size": 1, "price": 2, "stars": 0, "reach": 1},
	"fish": {"role": "maker", "size": 2, "price": 15, "stars": 0, "gives": "fish", "time": 2.0},
	"can": {"role": "maker", "size": 2, "price": 20, "stars": 0, "gives": "can", "time": 1.8},
	"snow": {"role": "maker", "size": 2, "price": 15, "stars": 1, "gives": "snow", "time": 1.8},
	"ball": {"role": "maker", "size": 2, "price": 20, "stars": 1, "gives": "snowball", "time": 1.6},
	"ore": {"role": "maker", "size": 2, "price": 15, "stars": 2, "gives": "ore", "time": 1.8},
	"press": {"role": "maker", "size": 2, "price": 20, "stars": 2, "gives": "pipe", "time": 2.2},
	"spring": {"role": "maker", "size": 2, "price": 20, "stars": 3, "gives": "spring", "time": 2.2},
	"fork": {"role": "fork", "size": 1, "price": 3, "stars": 3},
	"lab": {"role": "lab", "size": 2, "price": 40, "stars": 4, "time": 4.0},
	"tunnel": {"role": "tunnel", "size": 1, "price": 4, "stars": 4},
	"wood": {"role": "maker", "size": 2, "price": 20, "stars": 6, "gives": "board", "time": 2.0},
	"chest": {"role": "chest", "size": 1, "price": 5, "stars": 7},
	"arm_long": {"role": "arm", "size": 1, "price": 5, "stars": 9, "reach": 2},
	"cream": {"role": "maker", "size": 2, "price": 25, "stars": 11, "gives": "cream", "time": 2.2},
	"bubbles": {"role": "maker", "size": 2, "price": 25, "stars": 15, "gives": "bubbles", "time": 2.2},
	"feathers": {"role": "maker", "size": 2, "price": 25, "stars": 23, "gives": "feathers", "time": 2.2},
	"bridge": {"role": "bridge", "size": 1, "price": 0, "stars": 999},  # it comes by itself where belts cross
	"tunnel_out": {"role": "tunnel_out", "size": 1, "price": 0, "stars": 999},  # the other end
	"plate": {"role": "plate", "size": 2, "price": 0, "stars": 999},
}
## What goes into one piece.
const RECIPES: Dictionary[String, Dictionary] = {
	"fish": {}, "snow": {}, "ore": {}, "board": {}, "cream": {}, "bubbles": {}, "feathers": {},
	"can": {"fish": 1}, "snowball": {"snow": 1}, "pipe": {"ore": 1}, "spring": {"ore": 1},
	"blower": {"snowball": 1, "pipe": 1, "spring": 1},
	"fisher": {"fish": 1, "board": 1, "spring": 1},
	"catapult": {"cream": 1, "board": 1, "spring": 1},
	"bubbler": {"bubbles": 1, "pipe": 1},
	"glove": {"spring": 2, "board": 1},
	"tickler": {"feathers": 1, "spring": 1},
	"trumpet": {"feathers": 1, "pipe": 1, "bubbles": 1},
	"rainbow": {"pipe": 1, "spring": 1, "cream": 1, "feathers": 1},
}
## The inventions: from how many stars on.
const INVENTIONS: Dictionary[String, int] = {"blower": 4, "fisher": 6, "catapult": 11, "bubbler": 15, "glove": 19, "tickler": 23, "trumpet": 28, "rainbow": 34}
## What customers pay for one, on top of a little for the order.
const WORTH: Dictionary[String, int] = {"can": 2, "snowball": 2, "pipe": 2, "spring": 2, "board": 2, "blower": 7, "fisher": 7, "catapult": 8, "bubbler": 7, "glove": 8,
	"tickler": 8, "trumpet": 10, "rainbow": 14}
const TIP := 4
## The factory works by itself, so one order never pays more than this: other games have to stay worth playing.
const MOST := 16
## Each of the first orders: enough for the next machines.
const GIFT := 45
## The first orders are always the same, so that everything comes one after another.
const FIRST: Array[Array] = [["can", 3], ["snowball", 3], ["pipe", 3], ["spring", 3], ["blower", 1]]
## Halls: size in tiles, price, stars they need.
const HALLS: Array[Dictionary] = [
	{"size": Vector2i(12, 8), "price": 0, "stars": 0},
	{"size": Vector2i(16, 10), "price": 80, "stars": 3},
	{"size": Vector2i(20, 12), "price": 200, "stars": 10},
	{"size": Vector2i(24, 14), "price": 400, "stars": 20},
]
## Seconds from one new customer to the next, and before anybody comes to a free place.
const CALM := 28.0
const PLACES := 3
## How much of one thing waits in the store by the plate.
const STORE := 20


static func size_of(kind: String) -> int:
	return KINDS[kind].size


static func open(kind: String, stars: int) -> bool:
	return stars >= int(KINDS[kind].stars)


## Everything customers may want by now.
static func wanted(stars: int) -> Array[String]:
	var out: Array[String] = []
	for what in WORTH:
		if INVENTIONS.has(what):
			if stars >= INVENTIONS[what]:
				out.append(what)
		elif stars >= int(KINDS[maker_of(what)].stars):
			out.append(what)
	return out


## The machine which gives this ("lab" for inventions).
static func maker_of(what: String) -> String:
	if INVENTIONS.has(what):
		return "lab"
	for kind in KINDS:
		if KINDS[kind].get("gives", "") == what:
			return kind
	return ""


static func is_source(kind: String) -> bool:
	return KINDS[kind].has("gives") and RECIPES[KINDS[kind].gives].is_empty()


## What this number of stars has just unlocked: machines and inventions.
static func news(stars: int) -> Array[String]:
	var out: Array[String] = []
	for kind in KINDS:
		if int(KINDS[kind].stars) == stars and stars > 0:
			out.append(kind)
	for what in INVENTIONS:
		if INVENTIONS[what] == stars:
			out.append(what)
	return out


## How many stars until something new comes; 0 = everything is there.
static func next_news(stars: int) -> int:
	var best := 0
	for need: int in KINDS.values().map(func(k: Dictionary) -> int: return k.stars) + INVENTIONS.values():
		if need > stars and need < 900 and (best == 0 or need < best):
			best = need
	return best
