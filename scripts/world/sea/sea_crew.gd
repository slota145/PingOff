class_name SeaCrew
extends RefCounted
## What every kind of penguin does best on board. Two of the same help twice.

## gun = loads faster, wind = the ship sails faster, fix = shovels the snow away, cook = strong from soup: more snow does not matter,
## fish = catches fish for coins, look = sees coins from afar.
const ICONS: Dictionary[String, String] = {"gun": "cannon", "wind": "sail", "look": "spyglass", "fish": "rod", "fix": "hammer", "cook": "soup"}
const JOBS: Dictionary[String, String] = {
	"kaniek": "look", "emperor": "look", "rockhopper": "gun", "chick": "fish", "blue": "fish", "gentoo": "fix", "chubby": "cook",
	"adelie": "fish", "chef": "cook", "sleepy": "cook", "goofy": "fix", "propeller": "wind", "beanie": "fix", "hawaii": "wind",
	"firefighter": "gun", "diver": "fish", "dino": "fish", "watermelon": "cook", "bottle": "cook", "pirate": "gun", "astronaut": "wind",
	"ninja": "look", "wizard": "look", "hero": "wind", "alchemist": "fix", "husky": "fix", "rich": "look", "ice": "fish", "rainbow": "wind",
	"gold": "look", "lava": "gun", "robot": "fix", "olek": "look", "king": "look", "dragon": "gun", "ola": "fix", "daniel": "cook", "krzychu": "gun",
	"unicorn": "wind", "angel": "wind", "devil": "gun", "knight": "gun", "vampire": "wind", "viking": "gun", "bee": "cook",
	"fijap": "fix", "banana": "wind", "catfish": "fish", "domka": "look", "gocha": "wind", "kacha": "cook", "waldek": "gun", "tofina": "fish", "pug": "look",
}


static func job(species: String) -> String:
	return JOBS.get(species, "look")


static func count(crew: Array, what: String) -> int:
	return crew.filter(func(one: String) -> bool: return job(one) == what).size()


## The ship with this crew on board.
static func man(ship: SeaShip, crew: Array) -> void:
	ship.load_time = 1.9 * (1.0 - float(ship.parts.get("guns", 0.0))) * pow(0.88, count(crew, "gun"))
	ship.top = (float(ship.numbers.top) + float(ship.parts.get("sail", 0.0))) * (1.0 + 0.05 * count(crew, "wind"))
	ship.holds = roundf(float(ship.numbers.holds) * (1.0 + float(ship.parts.get("hull", 0.0)))) + 2.0 * count(crew, "cook")
