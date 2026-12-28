class_name FloeGuns
extends RefCounted
## The silly snow launchers (docs/references/floe_launchers.jpg), numbers only. way: ball, cone, wind (goes on while held), hook.

const KINDS: Dictionary[String, Dictionary] = {
	"hand": {"way": "ball", "hurt": 13.0, "wait": 0.55, "load": 0, "fill": 0.0, "speed": 21.0, "drop": 7.0, "range": 17.0, "spread": 0.0, "near": 7.0},
	"sling": {"way": "ball", "hurt": 24.0, "wait": 0.70, "load": 0, "fill": 0.0, "speed": 29.0, "drop": 6.0, "range": 27.0, "spread": 0.0, "near": 11.0},
	"crank": {"way": "ball", "hurt": 6.5, "wait": 0.13, "load": 24, "fill": 1.5, "speed": 31.0, "drop": 3.0, "range": 23.0, "spread": 0.045, "near": 9.0},
	"trumpet": {"way": "cone", "hurt": 8.0, "wait": 0.95, "load": 5, "fill": 1.6, "speed": 23.0, "drop": 2.0, "range": 9.5, "spread": 0.20, "near": 4.5, "count": 7},
	"straw": {"way": "ball", "hurt": 46.0, "wait": 1.5, "load": 4, "fill": 2.0, "speed": 62.0, "drop": 0.0, "range": 55.0, "spread": 0.0, "near": 24.0},
	"fish": {"way": "ball", "hurt": 42.0, "wait": 1.7, "load": 2, "fill": 2.2, "speed": 18.0, "drop": 0.0, "range": 34.0, "spread": 0.0, "near": 13.0, "blast": 3.2},
	"melon": {"way": "ball", "hurt": 34.0, "wait": 1.3, "load": 3, "fill": 2.0, "speed": 17.0, "drop": 13.0, "range": 21.0, "spread": 0.0, "near": 12.0, "blast": 3.4, "bounce": 1},
	"dryer": {"way": "wind", "hurt": 24.0, "wait": 0.0, "load": 4, "fill": 1.6, "speed": 0.0, "drop": 0.0, "range": 8.0, "spread": 0.35, "near": 4.5},
	"catfish": {"way": "ball", "hurt": 21.0, "wait": 0.85, "load": 5, "fill": 1.8, "speed": 17.0, "drop": 0.0, "range": 27.0, "spread": 0.0, "near": 12.0, "seeks": 2.6},
	"rod": {"way": "hook", "hurt": 20.0, "wait": 1.5, "load": 0, "fill": 0.0, "speed": 32.0, "drop": 0.0, "range": 20.0, "spread": 0.0, "near": 10.0},
}
## How often each lies on the island.
const CHANCE: Dictionary[String, int] = {"sling": 22, "crank": 22, "trumpet": 18, "straw": 11, "fish": 9, "melon": 10, "dryer": 10, "rod": 8, "catfish": 14}
## Rarities have the colours of the eggs (Catalog.COLORS).
const MORE: Array[float] = [1.0, 1.15, 1.3, 1.5]
const RARE: Array[int] = [52, 28, 14, 6]


static func roll(random: RandomNumberGenerator, luck := 0) -> Dictionary:
	var sum := 0
	for kind in CHANCE:
		sum += CHANCE[kind]
	var pick := random.randi_range(1, sum)
	var chosen := "sling"
	for kind in CHANCE:
		pick -= CHANCE[kind]
		if pick <= 0:
			chosen = kind
			break
	pick = random.randi_range(1, 100)
	var rarity := 0
	while rarity < 3 and pick > RARE[rarity]:
		pick -= RARE[rarity]
		rarity += 1
	return {"what": "gun", "kind": chosen, "rarity": mini(3, rarity + luck)}
