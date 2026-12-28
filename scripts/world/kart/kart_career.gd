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
	return clampf(0.05 + 0.80 * stop / FINAL + 0.12 * (season - 1) - 0.12 * fails, 0.0, 1.0)


## So many m/s they are quicker (the karts of the player get better, too).
static func extra(stop: int, fails: int, season: int) -> float:
	return clampf(-0.4 + 4.4 * stop / FINAL + 0.8 * (season - 1) - 0.9 * fails, -3.0, 5.5)


## Good enough to go on? A normal race: one of the first three. A champion: in front of him, whatever the place is. The arena: in front of all four.
static func passed(stop: int, place: int, champions: Array[int]) -> bool:
	if champions.is_empty():
		return place <= 3
	return champions.all(func(other: int) -> bool: return place < other)


static func stars(place: int) -> int:
	return 3 if place == 1 else 2 if place == 2 else 1
