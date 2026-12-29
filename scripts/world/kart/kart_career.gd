class_name KartCareer
extends RefCounted
## The career of the kart race, only numbers. Two maps (docs/references/kart_career_map.jpg, kart_career_map_2.jpg): in every land three tracks and a champion, at
## the end a golden arena. Both are open from the beginning and share the screws, the parts and the golden cups; the seasons are their own. The stops of
## the second map are counted on from those of the first. Nothing can be lost: every race brings golden screws, and the screws make all karts better.

const LANDS: Array[String] = ["snow", "room", "dino", "space", "candy", "sea", "castle"]
## What is raced at every stop; the fourth of each land is against its champion.
const TRACKS: Array[String] = ["town", "village", "mountain", "town", "room", "carpet", "desk", "carpet", "falls", "dino", "bones", "falls", "moon", "station", "space", "station", "space",
	"milk", "choco", "cake", "milk", "reef", "wreck", "atlantis", "reef", "pumpkins", "hall", "towers", "pumpkins", "towers"]
## Of each map: its first stop, its golden arena, its first land and how many lands it has.
const FIRST: Array[int] = [0, 17]
const FINALS: Array[int] = [16, 29]
const LAND_FROM: Array[int] = [0, 4]
const LAND_COUNT: Array[int] = [4, 3]
## The kart of each champion: who beats him gets it.
const CARS: Dictionary[String, String] = {"snow": "plow", "room": "blocks", "dino": "log", "space": "hover", "candy": "cake", "sea": "shell", "castle": "pumpkin"}
## Golden screws for each place, for a cup and for the golden cup; the ones on the road come on top.
const SCREWS: Array[int] = [6, 5, 4, 3, 3, 2, 2, 2]
const CUP_SCREWS := 10
const FINAL_SCREWS := 25
## Screws on the road of every race.
const ON_ROAD := 6
## Parts of the kart (they help every kart, in every race) and what each step costs.
const PARTS: Array[String] = ["engine", "start", "tyres", "turbo"]
const PRICES: Array[int] = [5, 9, 15, 23, 34]


## From the second season on every stop is another one: other tracks, some the other way round, some at night; in every land one balloon battle or one duel.
const EVENING: Array[String] = ["", "night", "dusk"]
const ARENAS: Array[String] = ["space", "mountain", "bones", "carpet", "station", "village", "falls", "desk"]
const ARENAS_2: Array[String] = ["cake", "atlantis", "hall", "choco", "wreck", "pumpkins", "milk", "reef", "towers"]
## What the golden cup of each season brings for the workshop, never to be bought (Catalog.KART_LOOKS: -1). With the first one also the sticker with the number of golden cups.
const PRIZES: Array[String] = ["paint_aurora", "smoke_notes", "tail_goldwings", "wheel_pinkneon", "paint_lava", "smoke_paws", "tail_icedino", "paint_galaxy", "smoke_flowers", "wheel_ice", "paint_candy", "smoke_coins"]
const NUMBER := "sticker_season"
## Afterwards coins.
const SEASON_COINS := 400
## When all parts are done: so many screws for so many coins.
const TRADE := Vector2i(10, 60)
static var _plans: Dictionary[Vector2i, Array] = {}


## Which map a stop is on.
static func map_of(stop: int) -> int:
	return int(stop >= FIRST[1])


static func is_final(stop: int) -> bool:
	return stop in FINALS


## The stops of a map in a season: {track (or arena), back, sky: one of EVENING, balloons, duel}. The same for everybody and every time.
static func plan(season: int, map := 0) -> Array:
	var key := Vector2i(season, map)
	if _plans.has(key):
		return _plans[key]
	var out: Array = []
	var luck := RandomNumberGenerator.new()
	luck.seed = season * 7919 + map * 104729
	if season > 1:
		# the surprises are dealt like cards; the first two stops show at once that something is new
		var cards: Array = [[true, ""], [true, ""], [true, ""], [true, ""], [false, "night"], [false, "night"], [false, "dusk"], [true, "dusk"], [true, "night"], [false, ""], [false, ""], [false, ""]]
		for i in range(cards.size() - 1, 0, -1):
			var k := luck.randi() % (i + 1)
			var one: Array = cards[i]
			cards[i] = cards[k]
			cards[k] = one
		cards = [[true, ""], [false, "night"]] + cards
		for l in LAND_COUNT[map]:
			var tracks: Array[String] = []
			for i in 4:
				var id := TRACKS[FIRST[map] + l * 4 + i]
				if not id in tracks:
					tracks.append(id)
			for i in range(tracks.size() - 1, 0, -1):
				var k := luck.randi() % (i + 1)
				var one := tracks[i]
				tracks[i] = tracks[k]
				tracks[k] = one
			var pops := map == 0 and (season + l) % 2 == 0  # the lands of the second map have no arena for balloons
			var duel := not pops if map == 0 else (season + l) % 2 == 0
			for i in 4:
				if pops and i == 2:
					out.append({"track": LANDS[l], "back": false, "sky": "", "balloons": true, "duel": false})
				else:
					var card: Array = cards.pop_front()
					out.append({"track": tracks[i % 3], "back": card[0], "sky": card[1], "balloons": false, "duel": i == 3 and duel})
		var arenas := ARENAS if map == 0 else ARENAS_2
		out.append({"track": arenas[(season - 2) % arenas.size()], "back": season % 3 == 0, "sky": EVENING[season % 3], "balloons": false, "duel": false})
	else:
		for id in TRACKS.slice(FIRST[map], FINALS[map] + 1):
			out.append({"track": id, "back": false, "sky": "", "balloons": false, "duel": false})
	_plans[key] = out
	return out


static func at(stop: int, season: int) -> Dictionary:
	return plan(season, map_of(stop))[stop - FIRST[map_of(stop)]]


## What a season brings: "" = only coins.
static func prize(season: int) -> String:
	return PRIZES[season - 1] if season <= PRIZES.size() else ""


## Things of the workshop that so many golden cups have brought.
static func won(cups: int) -> Array[String]:
	var out: Array[String] = []
	if cups > 0:
		out.append(NUMBER)
	out.append_array(PRIZES.slice(0, cups))
	return out


static func is_champion(stop: int) -> bool:
	return not is_final(stop) and (stop - FIRST[map_of(stop)]) % 4 == 3


static func land_of(stop: int) -> String:
	var map := map_of(stop)
	return "gold" if is_final(stop) else LANDS[LAND_FROM[map] + (stop - FIRST[map]) / 4]


## The lands of a map.
static func lands(map: int) -> Array[String]:
	return LANDS.slice(LAND_FROM[map], LAND_FROM[map] + LAND_COUNT[map])


## The champions who race at this stop.
static func rivals(stop: int) -> Array[String]:
	var out: Array[String] = []
	if is_final(stop):
		out = lands(map_of(stop))
	elif is_champion(stop):
		out.append(land_of(stop))
	return out


## How far one is, 0..1. The second map may be somebody's first or come after ten golden cups: there the parts of the kart count, too (all steps together).
static func far(stop: int, parts: int) -> float:
	var map := map_of(stop)
	var way := float(stop - FIRST[map]) / (FINALS[map] - FIRST[map])
	return way if map == 0 else 0.35 * way + 0.65 * parts / (PARTS.size() * PRICES.size())


## How good the others are, 0..1. Every lost race at the same stop makes them gentler, every new round of the map quicker.
static func level(stop: int, fails: int, season: int, parts := 0) -> float:
	return clampf(0.05 + 0.80 * far(stop, parts) + 0.12 * mini(season - 1, 4) - 0.12 * fails, 0.0, 1.0)


## So many m/s they are quicker (the karts of the player get better, too).
static func extra(stop: int, fails: int, season: int, parts := 0) -> float:
	return clampf(-0.4 + 4.4 * far(stop, parts) + 0.8 * mini(season - 1, 4) - 0.9 * fails, -3.0, 5.5)


## Good enough to go on? A normal race: one of the first three. A champion: in front of him, whatever the place is. The arena: in front of all of them.
static func passed(stop: int, place: int, champions: Array[int]) -> bool:
	if champions.is_empty():
		return place <= 3
	return champions.all(func(other: int) -> bool: return place < other)


static func stars(place: int) -> int:
	return 3 if place == 1 else 2 if place == 2 else 1
