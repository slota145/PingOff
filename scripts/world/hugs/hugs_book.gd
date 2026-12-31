class_name HugsBook
extends RefCounted
## Numbers of the hug game: who runs for a hug, what the penguin can do about it and what grows with it. Rules: hugs_round.gd.

## life, pace (m/s), r (half its width), worth (the flake it leaves), from (second of the round from which it comes), often, way = how it moves.
const FOES: Dictionary[String, Dictionary] = {
	"plain": {"life": 3.0, "pace": 1.55, "r": 0.42, "worth": 1, "from": 0.0, "often": 10.0},
	"baby": {"life": 1.5, "pace": 2.3, "r": 0.30, "worth": 1, "from": 12.0, "often": 7.0},
	"hat": {"life": 8.0, "pace": 1.45, "r": 0.42, "worth": 3, "from": 30.0, "often": 5.0},
	"spring": {"life": 5.0, "pace": 2.0, "r": 0.40, "worth": 2, "from": 40.0, "often": 4.0, "way": "hop"},
	"flowers": {"life": 6.0, "pace": 1.7, "r": 0.44, "worth": 2, "from": 50.0, "often": 2.0},
	"ski": {"life": 4.0, "pace": 4.4, "r": 0.44, "worth": 2, "from": 60.0, "often": 2.5, "way": "ski"},
	"sleepy": {"life": 13.0, "pace": 0.95, "r": 0.46, "worth": 3, "from": 65.0, "often": 3.0},
	"box": {"life": 6.0, "pace": 2.7, "r": 0.46, "worth": 3, "from": 75.0, "often": 2.5, "way": "box"},
	"wings": {"life": 5.0, "pace": 2.05, "r": 0.42, "worth": 3, "from": 90.0, "often": 4.0, "way": "fly"},
	"fat": {"life": 30.0, "pace": 1.05, "r": 0.72, "worth": 10, "from": 85.0, "often": 2.0},
	"pot": {"life": 14.0, "pace": 1.5, "r": 0.46, "worth": 5, "from": 110.0, "often": 3.5},
	"ice": {"life": 20.0, "pace": 1.35, "r": 0.50, "worth": 5, "from": 125.0, "often": 2.0},
}

const MOST := 5
## How many powers and boosts there is room for.
const ROOM := 5

## every = seconds between two goes, hurt, r = size, and with = the boost that makes it a super power.
const POWERS: Dictionary[String, Dictionary] = {
	"own": {"every": 0.62, "hurt": 3.2, "r": 0.35, "with": "strong"},
	"orbit": {"every": 0.0, "hurt": 2.6, "r": 0.42, "with": "speed"},
	"boomerang": {"every": 1.9, "hurt": 3.4, "r": 0.55, "with": "quick"},
	"fish": {"every": 2.3, "hurt": 6.0, "r": 1.35, "with": "magnet"},
	"cloud": {"every": 1.5, "hurt": 7.0, "r": 0.8, "with": "big"},
	"fire": {"every": 0.5, "hurt": 1.3, "r": 1.7, "with": "heart"},
	"hedgehog": {"every": 2.3, "hurt": 3.0, "r": 0.28, "with": "strong"},
	"bubble": {"every": 3.0, "hurt": 8.0, "r": 0.6, "with": "big"},
	"ball": {"every": 3.6, "hurt": 8.0, "r": 0.85, "with": "strong"},
	"drone": {"every": 0.9, "hurt": 3.0, "r": 0.3, "with": "quick"},
	"accordion": {"every": 3.8, "hurt": 3.4, "r": 3.4, "with": "speed"},
	"cocoa": {"every": 3.2, "hurt": 1.7, "r": 1.35, "with": "heart"},
	"rocket": {"every": 3.8, "hurt": 6.0, "r": 1.15, "with": "coins"},
}
const BOOSTS: Array[String] = ["speed", "heart", "magnet", "strong", "quick", "big", "coins"]

## How the own attack flies, for every way of throwing of the snowball battle (Catalog.THROWS).
const THROWN: Dictionary[String, String] = {
	"ball": "line", "triple": "fan", "roller": "pierce", "lob": "lob", "frost": "frost", "bouncer": "chain", "boomerang": "back", "slider": "pierce", "cannon": "lob",
	"potion": "lob", "rocket": "line", "rainbow": "pierce", "fish": "chain", "melon": "lob", "gold": "fan", "winged": "back", "pepper": "fan", "bash": "pierce", "bat": "chain",
	"disc": "back", "honey": "frost", "drone": "fan", "mop": "pierce", "antlers": "back", "bow": "pierce", "stardust": "fan",
}

const LANDS: Array[String] = ["meadow", "fair", "candy", "beach", "room", "moon"]
const GIANTS: Dictionary[String, String] = {"meadow": "granny", "fair": "dj", "candy": "cake", "beach": "octopus", "room": "bear", "moon": "cook"}
## radius of each
const WIDE: Dictionary[String, float] = {"granny": 1.45, "dj": 1.45, "cake": 1.7, "octopus": 1.8, "bear": 1.35, "cook": 1.45}

## Flakes: worth -> model.
const FLAKES: Dictionary[int, String] = {1: "flake_blue", 3: "flake_green", 10: "flake_purple", 25: "flake_gold"}

## When the giant comes, and after how many seconds the next one in the round without an end.
const GIANT_AT := 150.0
const NEXT_GIANT := 75.0


static func flake(worth: int) -> String:
	return "flake_gold" if worth >= 25 else "flake_purple" if worth >= 10 else "flake_green" if worth >= 3 else "flake_blue"


## Flakes for the next level.
static func need(level: int) -> int:
	return 3 + int(level * 2.7 + level * level * 0.16)


## How many of a thing come out of a power at a level (6 = super).
static func count(id: String, level: int) -> int:
	match id:
		"orbit": return [2, 3, 3, 4, 5, 8][level - 1]
		"boomerang": return [1, 1, 2, 2, 3, 5][level - 1]
		"fish": return [1, 1, 2, 2, 3, 5][level - 1]
		"cloud": return [1, 2, 2, 3, 4, 7][level - 1]
		"hedgehog": return [6, 7, 8, 9, 10, 16][level - 1]
		"bubble": return [2, 3, 4, 5, 6, 10][level - 1]
		"ball": return [1, 1, 1, 2, 2, 4][level - 1]
		"cocoa": return [1, 1, 2, 2, 3, 4][level - 1]
		"rocket": return [3, 4, 5, 6, 7, 12][level - 1]
		"drone": return [1, 1, 1, 2, 2, 3][level - 1]
		"own": return [0, 0, 1, 1, 2, 3][level - 1]  # more than usual
	return 1
