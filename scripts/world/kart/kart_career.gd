class_name KartCareer
extends RefCounted
## The career of the kart race (docs/references/kart_career_map.jpg), only numbers: sixteen stops in four lands, three tracks and a champion in each, and the
## golden arena at the end. Nothing can be lost: every race brings golden screws, and the screws make all karts better.

const LANDS: Array[String] = ["snow", "room", "dino", "space"]
## What is raced at every stop; the fourth of each land is against its champion.
const TRACKS: Array[String] = ["town", "village", "mountain", "town", "room", "carpet", "desk", "carpet", "falls", "dino", "bones", "falls", "moon", "station", "space", "station", "space"]
const FINAL := 16
## The kart of each champion: who beats him gets it.
const CARS: Dictionary[String, String] = {"snow": "plow", "room": "blocks", "dino": "log", "space": "hover"}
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
## What the golden cup of each season brings for the workshop, never to be bought (Catalog.KART_LOOKS: -1). With the first one also the sticker with the number of golden cups.
const PRIZES: Array[String] = ["paint_aurora", "smoke_notes", "tail_goldwings", "wheel_pinkneon", "paint_lava", "smoke_paws", "tail_icedino", "paint_galaxy", "smoke_flowers", "wheel_ice", "paint_candy", "smoke_coins"]
const NUMBER := "sticker_season"
## Afterwards coins.
const SEASON_COINS := 400
## When all parts are done: so many screws for so many coins.
const TRADE := Vector2i(10, 60)
static var _plans: Dictionary[int, Array] = {}


## The stops of a season: {track (or arena), back, sky: one of EVENING, balloons, duel}. The same for everybody and every time.
static func plan(season: int) -> Array:
	if _plans.has(season):
		return _plans[season]
	var out: Array = []
	var luck := RandomNumberGenerator.new()
	luck.seed = season * 7919
	if season > 1:
		# the surprises are dealt like cards; the first two stops show at once that something is new
		var cards: Array = [[true, ""], [true, ""], [true, ""], [true, ""], [false, "night"], [false, "night"], [false, "dusk"], [true, "dusk"], [true, "night"], [false, ""], [false, ""], [false, ""]]
		for i in range(cards.size() - 1, 0, -1):
			var k := luck.randi() % (i + 1)
			var one: Array = cards[i]
			cards[i] = cards[k]
			cards[k] = one
		cards = [[true, ""], [false, "night"]] + cards
		for l in LANDS.size():
			var tracks: Array[String] = []
			for i in 4:
				if not TRACKS[l * 4 + i] in tracks:
					tracks.append(TRACKS[l * 4 + i])
			for i in range(tracks.size() - 1, 0, -1):
				var k := luck.randi() % (i + 1)
				var one := tracks[i]
				tracks[i] = tracks[k]
				tracks[k] = one
			var pops := (season + l) % 2 == 0
			for i in 4:
				if pops and i == 2:
					out.append({"track": LANDS[l], "back": false, "sky": "", "balloons": true, "duel": false})
				else:
					var card: Array = cards.pop_front()
					out.append({"track": tracks[i % 3], "back": card[0], "sky": card[1], "balloons": false, "duel": i == 3 and not pops})
		out.append({"track": ARENAS[(season - 2) % ARENAS.size()], "back": season % 3 == 0, "sky": EVENING[season % 3], "balloons": false, "duel": false})
	else:
		for id in TRACKS:
			out.append({"track": id, "back": false, "sky": "", "balloons": false, "duel": false})
	_plans[season] = out
	return out


static func at(stop: int, season: int) -> Dictionary:
	return plan(season)[stop]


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
	return stop < FINAL and stop % 4 == 3


static func land_of(stop: int) -> String:
	return "gold" if stop >= FINAL else LANDS[stop / 4]


## The champions who race at this stop.
static func rivals(stop: int) -> Array[String]:
	var out: Array[String] = []
	if stop == FINAL:
		out.assign(LANDS)
	elif is_champion(stop):
		out.append(land_of(stop))
	return out


## How good the others are, 0..1. Every lost race at the same stop makes them gentler, every new round of the map quicker.
static func level(stop: int, fails: int, season: int) -> float:
	return clampf(0.05 + 0.80 * stop / FINAL + 0.12 * mini(season - 1, 4) - 0.12 * fails, 0.0, 1.0)


## So many m/s they are quicker (the karts of the player get better, too).
static func extra(stop: int, fails: int, season: int) -> float:
	return clampf(-0.4 + 4.4 * stop / FINAL + 0.8 * mini(season - 1, 4) - 0.9 * fails, -3.0, 5.5)


## Good enough to go on? A normal race: one of the first three. A champion: in front of him, whatever the place is. The arena: in front of all four.
static func passed(stop: int, place: int, champions: Array[int]) -> bool:
	if champions.is_empty():
		return place <= 3
	return champions.all(func(other: int) -> bool: return place < other)


static func stars(place: int) -> int:
	return 3 if place == 1 else 2 if place == 2 else 1
