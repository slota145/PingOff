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
	"daniel": LEGENDARY, "krzychu": LEGENDARY, "unicorn": LEGENDARY,
	"angel": LEGENDARY, "devil": EPIC, "knight": EPIC,
	"vampire": EPIC, "viking": RARE, "bee": RARE,
	"fijap": RARE, "banana": RARE, "catfish": EPIC,
	"domka": LEGENDARY, "gocha": LEGENDARY, "kacha": EPIC,
	"waldek": EPIC, "tofina": EPIC, "pug": RARE,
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
	"daniel": 0.8, "krzychu": 1.05, "unicorn": 1.3,
	"angel": 1.25, "devil": 1.35, "knight": 0.85,
	"vampire": 0.8, "viking": 0.6, "bee": 1.5,
	"fijap": 0.9, "banana": 1.2, "catfish": 1.3, "domka": 1.25, "gocha": 0.95, "kacha": 1.1, "waldek": 0.65, "tofina": 1.15, "pug": 0.85,
}
const EGGS: Array[String] = ["common", "rare", "epic", "legendary", "cosmic"]
const COLORS: Array[Color] = [Color("#ffb066"), Color("#49a8ff"), Color("#b56bff"), Color("#ffc52e"), Color("#ff7bd8")]

const PRICE := 50
## Chances in percent.
const ODDS: Array[int] = [54, 30, 11, 4, 1]
## Bad luck ends: at the latest this egg in a row brings at least a rare, an epic, a legendary, a cosmic one.
const PATIENCE: Array[int] = [4, 12, 35, 60]
## How often the egg looks for somebody new; otherwise anybody of this rarity may be inside, also a friend from the bay.
const NEWCOMER := 0.5
## Friends found again make a penguin better: so many of them for the first, second and third snow star
## (tracks on the snow, a big number, a tiny copy that follows it).
const SNOW: Array[int] = [1, 3, 6]


## Snow stars of a penguin found again so many times.
static func snow(again: int) -> int:
	return SNOW.filter(func(needed: int) -> bool: return again >= needed).size()


## Things from eggs, next to penguins: clothes for any penguin (wear.gd; one in each slot), animal friends (pet.gd) and decorations of the
## bay (decor.gd). Every thing comes once.
const THINGS: Dictionary[String, Dictionary] = {
	"glasses": {"kind": "wear", "slot": "face", "rarity": COMMON},
	"goggles": {"kind": "wear", "slot": "face", "rarity": COMMON},
	"scarf": {"kind": "wear", "slot": "neck", "rarity": COMMON},
	"bowtie": {"kind": "wear", "slot": "neck", "rarity": COMMON},
	"partyhat": {"kind": "wear", "slot": "head", "rarity": COMMON},
	"backpack": {"kind": "wear", "slot": "back", "rarity": COMMON},
	"starglasses": {"kind": "wear", "slot": "face", "rarity": RARE},
	"bow": {"kind": "wear", "slot": "head", "rarity": RARE},
	"lei": {"kind": "wear", "slot": "neck", "rarity": RARE},
	"flowercrown": {"kind": "wear", "slot": "head", "rarity": RARE},
	"mask": {"kind": "wear", "slot": "face", "rarity": EPIC},
	"headphones": {"kind": "wear", "slot": "head", "rarity": EPIC},
	"tophat": {"kind": "wear", "slot": "head", "rarity": EPIC},
	"wings": {"kind": "wear", "slot": "back", "rarity": LEGENDARY},
	"jetpack": {"kind": "wear", "slot": "back", "rarity": LEGENDARY},
	"cowboy": {"kind": "wear", "slot": "head", "rarity": COMMON},
	"sailor": {"kind": "wear", "slot": "head", "rarity": COMMON},
	"hardhat": {"kind": "wear", "slot": "head", "rarity": COMMON},
	"sunhat": {"kind": "wear", "slot": "head", "rarity": COMMON},
	"viking": {"kind": "wear", "slot": "head", "rarity": RARE},
	"knight": {"kind": "wear", "slot": "head", "rarity": EPIC},
	"clownnose": {"kind": "wear", "slot": "face", "rarity": COMMON},
	"moustache": {"kind": "wear", "slot": "face", "rarity": RARE},
	"heartglasses": {"kind": "wear", "slot": "face", "rarity": RARE},
	"monocle": {"kind": "wear", "slot": "face", "rarity": EPIC},
	"cat": {"kind": "wear", "slot": "head", "rarity": COMMON},
	"bee": {"kind": "wear", "slot": "head", "rarity": COMMON},
	"earmuffs": {"kind": "wear", "slot": "head", "rarity": COMMON},
	"bobble": {"kind": "wear", "slot": "head", "rarity": COMMON},
	"bunny": {"kind": "wear", "slot": "head", "rarity": RARE},
	"antlers": {"kind": "wear", "slot": "head", "rarity": RARE},
	"umbrella": {"kind": "wear", "slot": "head", "rarity": RARE},
	"frog": {"kind": "wear", "slot": "head", "rarity": EPIC},
	"icecream": {"kind": "wear", "slot": "head", "rarity": EPIC},
	"unicorn": {"kind": "wear", "slot": "head", "rarity": LEGENDARY},
	"bell": {"kind": "wear", "slot": "neck", "rarity": COMMON},
	"beads": {"kind": "wear", "slot": "neck", "rarity": COMMON},
	"medal": {"kind": "wear", "slot": "neck", "rarity": RARE},
	"rainbowscarf": {"kind": "wear", "slot": "neck", "rarity": EPIC},
	"basket": {"kind": "wear", "slot": "back", "rarity": COMMON},
	"cape": {"kind": "wear", "slot": "back", "rarity": RARE},
	"shell": {"kind": "wear", "slot": "back", "rarity": RARE},
	"ladybug": {"kind": "wear", "slot": "back", "rarity": EPIC},
	"fin": {"kind": "wear", "slot": "back", "rarity": EPIC},
	"donut": {"kind": "wear", "slot": "belly", "rarity": EPIC},
	"crab": {"kind": "pet", "rarity": COMMON},
	"turtle": {"kind": "pet", "rarity": COMMON},
	"puffin": {"kind": "pet", "rarity": RARE},
	"seal": {"kind": "pet", "rarity": RARE},
	"octopus": {"kind": "pet", "rarity": EPIC},
	"fox": {"kind": "pet", "rarity": EPIC},
	"bear": {"kind": "pet", "rarity": EPIC},
	"whale": {"kind": "pet", "rarity": LEGENDARY},
	"starfish": {"kind": "pet", "rarity": COMMON},
	"hare": {"kind": "pet", "rarity": COMMON},
	"walrus": {"kind": "pet", "rarity": RARE},
	"dolphin": {"kind": "pet", "rarity": RARE},
	"jellyfish": {"kind": "pet", "rarity": RARE},
	"owl": {"kind": "pet", "rarity": EPIC},
	"reindeer": {"kind": "pet", "rarity": EPIC},
	"narwhal": {"kind": "pet", "rarity": LEGENDARY},
	"snowbunny": {"kind": "pet", "rarity": COMMON},
	"cloud": {"kind": "pet", "rarity": RARE},
	"firefly": {"kind": "pet", "rarity": RARE},
	"yeti": {"kind": "pet", "rarity": EPIC},
	"mammoth": {"kind": "pet", "rarity": EPIC},
	"seamonster": {"kind": "pet", "rarity": EPIC},
	"dragonet": {"kind": "pet", "rarity": LEGENDARY},
	"ponycorn": {"kind": "pet", "rarity": LEGENDARY},
	"snowman": {"kind": "decor", "rarity": COMMON},
	"flags": {"kind": "decor", "rarity": COMMON},
	"sign": {"kind": "decor", "rarity": COMMON},
	"mailbox": {"kind": "decor", "rarity": RARE},
	"lights": {"kind": "decor", "rarity": RARE},
	"lantern": {"kind": "decor", "rarity": RARE},
	"campfire": {"kind": "decor", "rarity": EPIC},
	"statue": {"kind": "decor", "rarity": EPIC},
	"snowflake": {"kind": "decor", "rarity": EPIC},
	"arch": {"kind": "decor", "rarity": LEGENDARY},
	"bench": {"kind": "decor", "rarity": COMMON},
	"presents": {"kind": "decor", "rarity": COMMON},
	"sled": {"kind": "decor", "rarity": COMMON},
	"birdhouse": {"kind": "decor", "rarity": COMMON},
	"pinwheel": {"kind": "decor", "rarity": COMMON},
	"lollipop": {"kind": "decor", "rarity": COMMON},
	"mushrooms": {"kind": "decor", "rarity": COMMON},
	"cocoa": {"kind": "decor", "rarity": RARE},
	"fort": {"kind": "decor", "rarity": RARE},
	"telescope": {"kind": "decor", "rarity": RARE},
	"chimes": {"kind": "decor", "rarity": RARE},
	"gnome": {"kind": "decor", "rarity": RARE},
	"gramophone": {"kind": "decor", "rarity": RARE},
	"fountain": {"kind": "decor", "rarity": EPIC},
	"fishchest": {"kind": "decor", "rarity": EPIC},
	"windmill": {"kind": "decor", "rarity": EPIC},
	"totem": {"kind": "decor", "rarity": EPIC},
	"balloonpal": {"kind": "decor", "rarity": EPIC},
	"disco": {"kind": "decor", "rarity": LEGENDARY},
	"balloon": {"kind": "decor", "rarity": LEGENDARY},
}
const KINDS: Array[String] = ["wear", "pet", "decor"]
## How many animals and decorations may be out at once in a bay of each size; the player chooses them in the album.
const THING_ROOM: Dictionary[String, Array] = {"pet": [8, 11, 14], "decor": [10, 14, 20]}
## Chance in percent that there is a thing in the egg and not a penguin, and at the latest how many eggs in a row have none.
const THING_ODDS := 25
const THING_PATIENCE := 6


## A thing for this egg, or "" when a penguin is in it. plain = eggs without a thing in a row.
static func roll_thing(have: Array[String], plain: int, eggs: int, random := RandomNumberGenerator.new()) -> String:
	if eggs == 0 or have.size() >= THINGS.size() or (plain + 1 < THING_PATIENCE and random.randi_range(1, 100) > THING_ODDS):
		return ""
	var rarity := COMMON
	var left := random.randi_range(1, 100)
	for i in ODDS.size():
		rarity = i
		left -= ODDS[i]
		if left <= 0:
			break
	# the nearest rarity that still has something new
	var best: Array[String] = []
	var nearest := 99
	for id in THINGS:
		var far := absi(int(THINGS[id].rarity) - rarity)
		if id in have or far > nearest:
			continue
		if far < nearest:
			best.clear()
			nearest = far
		best.append(id)
	return best[random.randi_range(0, best.size() - 1)]


static func things(kind: String) -> Array[String]:
	var out: Array[String] = []
	out.assign(THINGS.keys().filter(func(id: String) -> bool: return THINGS[id].kind == kind))
	return out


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
## Where the places really lie and how they are joined: the plan that also shapes the models (tools/blender/island_plan.py).
static var PLAN: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/models/places/island.json"))
## Powers of the belly slide, bought and then made longer in the shop: price and seconds of every level.
## Things to slide on (scripts/world/slide/slide_gear.gd): prices.
const SLIDE_GEAR: Dictionary[String, int] = {"belly": 0, "ring": 150, "tray": 250, "tub": 450, "surf": 700, "melon": 1000, "carpet": 1400, "bob": 1900, "cloud": 2500, "sledge": 3500}
## Things made better in the workshop of the belly slide: prices of the levels and what each level gives.
## speed: metres a second more at the end of the scale (SlideTrack.pace); heart: hearts more; start: metres of the great start; coin: how many coins of a hundred are worth five; luck: how often powers lie on the way.
const SLIDE_PARTS: Dictionary[String, Dictionary] = {
	"speed": {"prices": [80, 160, 300, 500, 800], "gives": [4.0, 8.0, 12.5, 17.5, 23.0]},
	"heart": {"prices": [250, 900], "gives": [1.0, 2.0]},
	"start": {"prices": [100, 200, 350, 600, 1000], "gives": [180.0, 360.0, 600.0, 900.0, 1200.0]},
	"coin": {"prices": [150, 300, 500, 850, 1400], "gives": [3.0, 6.0, 9.0, 12.0, 16.0]},
	"luck": {"prices": [200, 450, 900], "gives": [1.0, 2.0, 3.0]},
}
## The power everybody has from the beginning, so that there is something to find on the first ride.
const POWER_GIFT := "heli"
const POWERS: Dictionary[String, Dictionary] = {
	"magnet": {"prices": [60, 120, 250, 450, 800], "seconds": [6.0, 8.0, 10.0, 13.0, 17.0]},
	"turbo": {"prices": [100, 200, 350, 600, 1000], "seconds": [3.5, 4.5, 5.5, 7.0, 9.0]},
	"hole": {"prices": [150, 250, 450, 750, 1200], "seconds": [5.0, 6.5, 8.0, 10.0, 13.0]},
	"heli": {"prices": [80, 150, 280, 500, 850], "seconds": [5.0, 6.5, 8.0, 10.0, 12.5]},  # everybody has the first star of it (GIFT)
	"balloons": {"prices": [120, 220, 380, 650, 1000], "seconds": [6.0, 7.5, 9.0, 11.0, 13.5]},
	"whale": {"prices": [160, 280, 460, 780, 1200], "seconds": [4.5, 5.5, 7.0, 8.5, 10.5]},
	"roller": {"prices": [110, 210, 360, 620, 1000], "seconds": [5.0, 6.5, 8.0, 10.0, 12.5]},
	"friends": {"prices": [180, 300, 500, 850, 1300], "seconds": [6.0, 7.5, 9.0, 11.0, 14.0], "friends": [2, 2, 3, 3, 4]},
	"goldfish": {"prices": [200, 350, 560, 900, 1400], "seconds": [5.0, 6.0, 7.5, 9.5, 12.0]},
	"ufo": {"prices": [220, 380, 600, 950, 1500], "seconds": [4.0, 5.0, 6.0, 7.5, 9.0]},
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


## The next penguin. dry = eggs opened since the last rare, epic, legendary (or better) and cosmic one; eggs = opened so far;
## again = how many times each has been found again.
static func roll(owned: Array[String], dry: Array[int], eggs: int, again: Dictionary[String, int] = {}, random := RandomNumberGenerator.new()) -> String:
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
	var all: Array = RARITY.keys().filter(func(species: String) -> bool: return RARITY[species] == rarity)
	var choice: Array = all.filter(func(species: String) -> bool: return not species in owned)
	if choice.is_empty() or (eggs > 0 and random.randf() >= NEWCOMER):
		choice = all.filter(func(species: String) -> bool: return again.get(species, 0) < SNOW[-1])  # those with all stars have enough
	if choice.is_empty():
		choice = all
	return choice[random.randi_range(0, choice.size() - 1)]


## The places of the big island in a bay of this size.
static func places(bay: int) -> Array[String]:
	return PLACES.keys().slice(0, maxi(0, bay - 2))


static func place_middle(id: String) -> Vector3:
	return Vector3(PLAN.middle[id][0], 0, PLAN.middle[id][1])


## What the shop calls the step to a bay of this size: bay_1, bay_2, then the names of the places.
static func step_name(bay: int) -> String:
	return "bay_%d" % bay if bay <= 2 else str(PLACES.keys()[bay - 3])


# --- the snowball battle (battle.gd) ---

## How each penguin throws (BattleStyles).
const THROWS: Dictionary[String, String] = {
	"olek": "drone", "ola": "mop",
	"daniel": "antlers", "krzychu": "bow", "unicorn": "stardust",
	"kaniek": "ball", "gentoo": "ball", "rockhopper": "triple", "ninja": "triple", "emperor": "roller", "chubby": "roller", "husky": "roller",
	"chef": "lob", "lava": "lob", "sleepy": "lob", "beanie": "frost", "ice": "frost", "dragon": "frost", "firefighter": "frost",
	"blue": "bouncer", "goofy": "bouncer", "robot": "bouncer", "bottle": "bouncer", "hawaii": "boomerang", "propeller": "boomerang",
	"chick": "slider", "dino": "slider", "pirate": "cannon", "alchemist": "potion", "wizard": "potion", "hero": "rocket", "astronaut": "rocket",
	"rainbow": "rainbow", "diver": "fish", "adelie": "fish", "watermelon": "melon", "gold": "gold", "rich": "gold", "king": "gold",
	"angel": "winged", "devil": "pepper", "knight": "bash",
	"vampire": "bat", "viking": "disc", "bee": "honey",
	"fijap": "ball", "banana": "boomerang", "catfish": "ball", "domka": "ball", "gocha": "ball", "kacha": "lob", "waldek": "roller", "tofina": "boomerang", "pug": "ball",
}
## They come first in the choice, and visit the player's team as guests before they are hatched.
const BATTLE_STARS: Array[String] = ["olek", "ola"]
## Coins for a round won and lost, and for every fish the player has caught (up to so many).
const BATTLE_COINS: Array[int] = [60, 30]
const BATTLE_FISH := 10
const BATTLE_FISH_COINS := 4
## Hits on the safe that are paid, one coin each.
const BATTLE_CRACKS := 20
## Coins for the big yeti: he went to bed by himself while he was grumpy, angry, sleepy; the penguins have put him to bed.
const BATTLE_YETI: Array[int] = [25, 32, 40, 80]
## The ways to play: fish and safe = three against three on a small arena; the others on a big map, every team for itself: teams, how many are together,
## snowmen to win, coins for the first, second, third... place.
const BATTLE_MODES: Dictionary[String, Dictionary] = {
	"fish": {},
	"safe": {"goal": -1},
	"yeti": {"goal": -2, "arena": 10},
	"solo": {"teams": 10, "together": 1, "goal": 7, "coins": [70, 60, 50, 45, 40, 35, 30]},
	"duo": {"teams": 5, "together": 2, "goal": 11, "coins": [70, 55, 45, 35, 30]},
	"trio": {"teams": 4, "together": 3, "goal": 15, "coins": [70, 50, 40, 30]},
	"last": {"teams": 10, "together": 1, "goal": 0, "coins": [80, 65, 55, 45, 40, 35, 30]},
	"pair": {"teams": 5, "together": 2, "goal": 0, "coins": [80, 60, 50, 40, 30]},
}
## Opponents get better after a won round and easier after a lost one: levels 0..BATTLE_LEVELS.
const BATTLE_LEVELS := 12.0
const BATTLE_START := 1.5
## The same for the big maps.
const BATTLE_HUNT := 1.0
## How well the friends play.
const BATTLE_FRIENDS := 0.4
## Prices of the battle levels 2..5 of a penguin: snowballs come faster, one more heart, a bigger star, its own colours (BattleFighter).
const BATTLE_UPGRADES: Array[int] = [30, 60, 100, 150]
## Levels of a penguin without an end (not the strength bought with coins): points from one to the next, the last number for ever. A round brings one point, a won one two.
const BATTLE_RANKS: Array[int] = [2, 3, 4, 5, 6]
## At every other level something to show: sparks behind the snowballs or a dance after a won round, every penguin in an order of its own. Coins at the others and after that.
const BATTLE_SPARKS: Array[String] = ["smoke_stars", "smoke_bubbles", "smoke_hearts", "smoke_confetti", "smoke_snow", "smoke_flowers", "smoke_fish", "smoke_notes", "smoke_leaves", "smoke_candy", "smoke_paws",
	"smoke_fire", "smoke_comet", "smoke_gold", "smoke_rainbow"]
const BATTLE_DANCES: Array[String] = ["dance_hips", "dance_wave", "dance_robot", "dance_star", "dance_top", "dance_juggle", "dance_guitar", "dance_head"]
const BATTLE_RANK_COINS := 30
## Coins for the first round ever finished with a penguin.
const BATTLE_FIRST := 20
## So many rounds a day the penguin of the day brings twice as many coins.
const BATTLE_DAY := 3
## The season road: one for all ways to play. A round brings steps, a won one more. BATTLE_STOPS = steps from one stop to the next, the last one is the chest.
const BATTLE_STEPS: Array[int] = [2, 1]
const BATTLE_STOPS: Array[int] = [2, 2, 3, 3, 3, 3, 3, 4, 4, 4, 4, 4, 4, 4, 4, 5]
## Another land every season, and then from the beginning again.
const BATTLE_LANDS: Array[String] = ["winter", "pirates", "sea", "castle"]
## Things of a season: snowballs at three stops, a frame for the portrait. After the last line only coins and eggs.
const BATTLE_THINGS: Array[Dictionary] = [
	{"looks": ["melon", "fun_hat", "fun_flake"], "frame": "ice"}, {"looks": ["fun_coconut", "rainbow", "fun_beach"], "frame": "rope"},
	{"looks": ["fun_puffer", "icefish", "fun_pearl"], "frame": "coral"}, {"looks": ["fun_cheese", "gold", "fun_dragon"], "frame": "stone"},
	{"looks": ["fun_ginger", "star", "fun_bauble"], "frame": "candy"}, {"looks": ["fun_doughnut"], "frame": "flowers"},
	{"looks": ["fun_planet"], "frame": "night"}, {"looks": [], "frame": "gold"},
]
## What waits at the stops when the season has no thing for them; a thing the player has already becomes BATTLE_INSTEAD coins.
const BATTLE_SEASON: Array[Dictionary] = [{"coins": 20}, {"coins": 30}, {"coins": 30}, {"egg": 1}, {"coins": 40}, {"coins": 40}, {"coins": 50}, {"coins": 40}, {"egg": 1}, {"coins": 50},
	{"coins": 50}, {"coins": 80}, {"egg": 1}, {"coins": 60}, {"coins": 80}, {"chest": 200}]
const BATTLE_INSTEAD := 60
## Pictures of the snowballs to be won, and the frames (assets/ui/battle_frame_<id>.png).
const BATTLE_LOOKS: Dictionary[String, String] = {"melon": "throw_melon", "rainbow": "throw_rainbow", "icefish": "throw_fish", "gold": "throw_gold", "star": "battle_star",
	"fun_hat": "battle_ball_hat", "fun_flake": "battle_ball_flake", "fun_ginger": "battle_ball_ginger", "fun_bauble": "battle_ball_bauble", "fun_coconut": "battle_ball_coconut", "fun_puffer": "battle_ball_puffer",
	"fun_pearl": "battle_ball_pearl", "fun_beach": "battle_ball_beach", "fun_dragon": "battle_ball_dragon", "fun_cheese": "battle_ball_cheese", "fun_doughnut": "battle_ball_doughnut", "fun_planet": "battle_ball_planet"}
const BATTLE_FRAMES: Array[String] = ["ice", "rope", "coral", "stone", "candy", "flowers", "night", "gold"]
## The road before the seasons, only for old saves: [cups, what it gave].
const BATTLE_OLD_ROAD: Array[Array] = [[1, "coins", 20], [3, "look", "melon"], [6, "egg", 1], [10, "arena", 2], [15, "look", "rainbow"], [21, "arena", 3], [28, "egg", 1], [36, "look", "icefish"],
	[45, "coins", 100], [55, "egg", 1], [66, "look", "gold"], [78, "coins", 150], [91, "look", "star"], [105, "egg", 1]]


## How well opponents play at a level, 0..1.
static func battle_skill(level: float) -> float:
	return lerpf(0.05, 0.85, clampf(level / BATTLE_LEVELS, 0.0, 1.0))


## The level of a penguin with so many points: {rank, have, need} = points on the way to the next one.
static func battle_rank(points: int) -> Dictionary:
	var rank := 1
	for need in BATTLE_RANKS:
		if points < need:
			return {"rank": rank, "have": points, "need": need}
		points -= need
		rank += 1
	var last := BATTLE_RANKS[-1]
	return {"rank": rank + floori(points / float(last)), "have": points % last, "need": last}


## What a level (from 2) brings a penguin: {spark}, {dance} or {coins}.
static func battle_rank_gives(species: String, rank: int) -> Dictionary:
	var number := floori(rank / 2.0) - 1
	if rank % 2 == 1 or number >= BATTLE_SPARKS.size() + BATTLE_DANCES.size():
		return {"coins": BATTLE_RANK_COINS}
	var who := maxi(0, THROWS.keys().find(species))
	if number % 3 == 1:
		return {"dance": BATTLE_DANCES[(floori(number / 3.0) + who * 3) % BATTLE_DANCES.size()]}
	return {"spark": BATTLE_SPARKS[(number - floori((number + 1) / 3.0) + who * 4) % BATTLE_SPARKS.size()]}


static func battle_land(season: int) -> String:
	return BATTLE_LANDS[(season - 1) % BATTLE_LANDS.size()]


## Steps from the start of the season to a stop.
static func battle_far(stop: int) -> int:
	var out := 0
	for i in stop + 1:
		out += BATTLE_STOPS[i]
	return out


## What waits at a stop of a season (1, 2, ...): {coins}, {egg}, {look}, {arena}, {frame} or {chest}.
static func battle_stop(season: int, stop: int) -> Dictionary:
	if season <= BATTLE_THINGS.size():
		var things: Dictionary = BATTLE_THINGS[season - 1]
		var look := [1, 6, 10].find(stop)
		if look >= 0 and look < things.looks.size():
			return {"look": things.looks[look]}
		if stop == 13:
			return {"frame": things.frame}
	if season == 1 and stop in [4, 8]:
		return {"arena": 2 if stop == 4 else 3}
	return BATTLE_SEASON[stop]


## Coins for the fish the player has caught in a round.
static func battle_fish(count: int) -> int:
	return mini(count, BATTLE_FISH) * BATTLE_FISH_COINS


## Coins for snowmen and fish on a big map.
static func battle_hunted(points: int, fish: int) -> int:
	return mini(points, 20) * 3 + mini(fish, BATTLE_FISH)


## So many places on a big map bring a cup: three of ten, the first one of four or five.
static func battle_podium(mode: String) -> int:
	return 3 if int(BATTLE_MODES[mode].teams) >= 9 else 1


# --- mini games ---

## The list of games, in its order; a new game is one line here and its picture assets/ui/game_<id>.jpg. scene = "" or a missing scene: the game
## is frozen. mark and unit: what stands under the picture (Save.game_score); frozen = the picture itself is already covered with ice.
const GAMES: Dictionary[String, Dictionary] = {
	"slide": {"scene": "res://scenes/slide.tscn", "mark": "task_slide", "unit": " m", "frozen": false},
	"battle": {"scene": "res://scenes/battle.tscn", "mark": "battle_cup", "unit": "", "frozen": false},
	"race": {"scene": "res://scenes/race.tscn", "mark": "battle_crown", "unit": "", "frozen": false},
	"floe": {"scene": "res://scenes/floe.tscn", "mark": "floe_crown", "unit": "", "frozen": false},
	"football": {"scene": "res://scenes/football.tscn", "mark": "football_cup", "unit": "", "frozen": false},
	"kart": {"scene": "res://scenes/kart.tscn", "mark": "kart_cup", "unit": "", "frozen": false},
	"sea": {"scene": "res://scenes/sea.tscn", "mark": "sea_chest", "unit": "", "frozen": false},
	"factory": {"scene": "res://scenes/factory.tscn", "mark": "factory_order", "unit": "", "frozen": false},
	"flock": {"scene": "res://scenes/flock.tscn", "mark": "flock_three", "unit": "", "frozen": false},
	"site": {"scene": "res://scenes/site.tscn", "mark": "site_house", "unit": "", "frozen": false},
	"hugs": {"scene": "res://scenes/hugs.tscn", "mark": "hugs_hug", "unit": "", "frozen": false},
	"hero": {"scene": "res://scenes/hero.tscn", "mark": "hero_fish", "unit": "", "frozen": false},
	"hockey": {"scene": "", "mark": "", "unit": "", "frozen": true},
	"fishing": {"scene": "", "mark": "", "unit": "", "frozen": true},
}


static func game_open(id: String) -> bool:
	return GAMES[id].scene != "" and ResourceLoader.exists(GAMES[id].scene)


# --- the belly race (race.gd) ---

## Its tracks are the climates of the slide: price of each.
const RACE_TRACKS: Dictionary[String, int] = {"mountain": 0, "cave": 0, "aurora": 0, "pirate": 150, "candy": 200}
## Coins for every place, on top of those from the ice.
const RACE_COINS: Array[int] = [45, 35, 25, 20]
## How the opponents (0 = easy, 1 = hard) change after every place.
const RACE_LEVEL: Array[float] = [0.07, 0.02, -0.04, -0.08]
const RACE_START := 0.05

## The last one on the floe: coins for the place of the pair, and for every penguin made an ice cube.
## Three levels to choose from (easy, middling, hard): how good the others are, 0..1, and how many times the coins.
## last: the big island; team, solo: the small arenas, where a match is shorter and snowmen come quicker.
const FLOE_PRIZES: Dictionary[String, Array] = {"last": [90, 70, 58, 50, 44, 38, 34, 30, 27, 25], "team": [60, 40], "solo": [60, 50, 42, 36, 32, 28, 25, 25], "boss": [100, 50]}
const FLOE_CUBE: Dictionary[String, int] = {"last": 5, "team": 3, "solo": 3, "boss": 2}
## What one glides down with: price (0 = everybody has it). Models: assets/models/floe/<id>.glb.
const GLIDERS: Dictionary[String, int] = {"umbrella": 0, "balloons": 0, "paper_wings": 0, "glider_pizza": 80, "glider_lolly": 100, "glider_carpet": 130, "glider_goldfish": 160,
	"glider_plane": 200, "glider_stars": 240, "glider_rainbow": 290, "glider_dragon": 350,
	"glider_owl": -1, "glider_swing": -1, "glider_phoenix": -1, "glider_saucer": -1,
	"glider_nightowl": -1, "glider_sunset": -1, "glider_icebird": -1, "glider_candysaucer": -1, "glider_golddragon": -1}
## The snowy trail (docs/references/trail_*.jpg): lands of 20 stones each, what waits at every stone: coins, or gun_ = looks of the launchers,
## smoke_ = what flies behind one's snowballs, dance_ = on the podium, shout_ = a picture over the head; the last one of a land is a glider nobody sells (-1 above).
const TRAIL_LANDS: Array[String] = ["forest", "park", "volcano", "space"]
const TRAIL: Array[Array] = [
	[15, "smoke_bubbles", 15, "shout_laugh", 20, "gun_candy", 20, "dance_top", 25, "shout_heart", 25, "smoke_hearts", 30, "dance_hips", 30, "gun_croc", 40, "shout_oh", 50, "glider_owl"],
	[30, "smoke_confetti", 30, "dance_juggle", 35, "shout_five", 35, "gun_melon", 40, "dance_star", 40, "shout_snowball", 45, "smoke_fish", 45, "gun_pirate", 50, "shout_fish", 60, "glider_swing"],
	[40, "smoke_fire", 40, "gun_volcano", 45, "dance_robot", 45, "shout_stars", 50, "smoke_rainbow", 50, "dance_guitar", 55, 55, 60, "gun_rainbow", 60, 70, 80, "glider_phoenix"],
	[50, "smoke_stars", 50, "gun_night", 55, "dance_wave", 55, "shout_sleep", 60, "smoke_comet", 60, 65, 65, "dance_head", 70, "gun_gold", 80, "shout_cup", 100, "glider_saucer"],
]
## The trail has no end. On every later lap: coins on the stones, a present on every fourth one, and in the four chests something new as long as there
## is something (a row = a lap); after that coins.
const TRAIL_MORE: Array[Array] = [
	["smoke_snow", "gun_frost", "smoke_notes", "glider_nightowl"],
	["smoke_flowers", "gun_orange", "smoke_candy", "glider_sunset"],
	["gun_glacier", "smoke_paws", "gun_ghost", "glider_icebird"],
	["smoke_leaves", "gun_mint", "shout_gift", "glider_candysaucer"],
	["gun_ruby", "smoke_gold", "gun_aurora", "glider_golddragon"],
]
const TRAIL_AGAIN := 30
const TRAIL_GIFT := 60
const TRAIL_CHEST := 200
## Three little tasks: how often, and whether they can be done on the big island only. Each is worth so many steps.
const FLOE_TASKS: Dictionary[String, Dictionary] = {
	"hit": {"goals": [12, 20], "island": false}, "cube": {"goals": [2, 3], "island": false}, "help": {"goals": [1], "island": false},
	"sledge": {"goals": [1, 2], "island": true}, "glide": {"goals": [20, 30], "island": true}, "chest": {"goals": [3, 5], "island": true},
	"catfish": {"goals": [1], "island": true}, "geyser": {"goals": [1, 2], "island": true},
}
const FLOE_HARD: Array[float] = [0.08, 0.62, 1.0]
const FLOE_MORE: Array[float] = [1.0, 1.5, 2.0]

## Penguin football: price of each stadium; coins for a won and a lost match, for every goal (so many count); wins that make a cup and its coins;
## how the opponents (0 = gentle, 1 = good) change after a win and after a lost match.
const FOOTBALL_FIELDS: Dictionary[String, int] = {"snow": 0, "aurora": 0, "candy": 150, "pirate": 200}
const FOOTBALL_COINS: Array[int] = [70, 35]
const FOOTBALL_GOAL := 5
const FOOTBALL_GOALS := 6
const FOOTBALL_CUP := 3
const FOOTBALL_CUP_COINS := 120
const FOOTBALL_LEVEL: Array[float] = [0.08, -0.08]

## Kart racing: price of every track and every kart, what its horn sounds like, coins for every place and how the opponents change after it.
## All karts drive the same: the youngest should take the one they like. -1 = only from the champion of a land (KartCareer).
## In rows of seven climates: town, room, dinosaurs, space, sweets, the sea, the castle of the ghosts.
const KART_TRACKS: Dictionary[String, int] = {"town": 0, "room": 0, "dino": 150, "space": 200, "milk": 120, "reef": 150, "pumpkins": 150, "village": 60, "carpet": 60, "falls": 100, "moon": 120, "choco": 150, "wreck": 180, "hall": 200,
	"mountain": 90, "desk": 90, "bones": 150, "station": 180, "cake": 180, "atlantis": 200, "towers": 250}
const KARTS: Dictionary[String, int] = {"red": 0, "sledge": 0, "fish": 60, "bath": 80, "egg": 100, "donut": 120, "pirate": 150, "dino": 180, "rocket": 200, "fire": 220,
	"monster": 250, "royal": 300, "plow": -1, "blocks": -1, "log": -1, "hover": -1, "cake": -1, "shell": -1, "pumpkin": -1}
const KART_HORNS: Dictionary[String, String] = {"fish": "bubbles", "bath": "duck", "egg": "boing", "pirate": "ship_horn", "dino": "kart_roar", "fire": "kart_siren", "monster": "horn",
	"royal": "floe_trumpet", "sledge": "bell", "shell": "bubbles"}
## The balloon battle: arenas (price), coins and how the opponents change for each place (everybody alone) and for the team that wins or loses.
const KART_ARENAS: Dictionary[String, int] = {"snow": 0, "room": 80, "dino": 120, "space": 160, "candy": 150, "sea": 180, "castle": 200}
const BALLOON_TEAM_COINS: Array[int] = [55, 34]
const BALLOON_TEAM_LEVEL: Array[float] = [0.10, -0.08]
## The looks of a kart (KartLook), bought once and worn on every kart one likes.
const KART_LOOKS: Dictionary[String, Dictionary] = {
	"wheel": {"cookie": 60, "orange": 70, "donut": 80, "melon": 90, "daisy": 100, "snow": 120, "star": 150, "neon": 180, "pinkneon": -1, "ice": -1},
	"paint": {"red": 20, "orange": 20, "yellow": 20, "green": 20, "mint": 30, "blue": 20, "violet": 30, "pink": 30, "white": 30, "black": 40, "gold": 150, "rainbow": 200, "aurora": -1, "lava": -1, "galaxy": -1, "candy": -1},
	"sticker": {"star": 20, "heart": 20, "fish": 20, "flame": 30, "bolt": 30, "penguin": 30, "flag": 40, "paw": 40, "flake": 40, "rainbow": 50, "bones": 50, "planet": 50, "season": -1},
	"tail": {"wing": 60, "balloons": 80, "fish": 90, "dino": 100, "wings": 120, "key": 130, "rainbow": 150, "jets": 180, "goldwings": -1, "icedino": -1},
	"smoke": {"bubbles": 60, "hearts": 70, "stars": 80, "confetti": 90, "fish": 100, "fire": 130, "rainbow": 160, "notes": -1, "paws": -1, "flowers": -1, "coins": -1},
}
const KART_COINS: Array[int] = [60, 50, 42, 36, 32, 29, 27, 25]
const KART_LEVEL: Array[float] = [0.10, 0.04, 0.0, -0.03, -0.05, -0.07, -0.09, -0.10]

## The open sea (sea.gd): price of every ship; they come one after another.
const SHIPS: Dictionary[String, int] = {"boat": 0, "sloop": 200, "galleon": 500, "viking": 800, "royal": 1200, "steamer": 1600, "icebreaker": 2200, "airship": 3500}
## The shipyard (sea_yard.gd). Parts are for all ships: sail = metres per second more, guns = part of the loading time less, hull = part of the snow more.
const SEA_PARTS: Dictionary[String, Dictionary] = {
	"sail": {"prices": [80, 160, 300, 500, 800], "gives": [0.8, 1.6, 2.5, 3.4, 4.4]},
	"guns": {"prices": [80, 160, 300, 500, 800], "gives": [0.08, 0.16, 0.24, 0.32, 0.40]},
	"hull": {"prices": [80, 160, 300, 500, 800], "gives": [0.15, 0.30, 0.50, 0.75, 1.0]},
}
## What a ship can wear: bought once, every ship may have it; -1 = a present of the Kraken.
const SEA_LOOKS: Dictionary[String, Dictionary] = {
	"sail": {"bones": 50, "checks": 60, "heart": 80, "frost": 100, "rainbow": 120, "stars": 140, "dino": 160, "fire": 200, "pirate": 250, "crown": 400},
	"figure": {"shark": 150, "dragon": 200, "unicorn": 250, "catfish": 300, "penguin": 500, "kraken": -1},
	"flag": {"star": 40, "heart": 40, "sun": 60, "bolt": 60, "bones": 80},
	"paint": {"red": 50, "orange": 50, "yellow": 50, "green": 50, "teal": 50, "blue": 50, "purple": 80, "pink": 80, "white": 100, "black": 120},
}

## Pirate fame (Save.sea.fame): stars for everything that is fun at sea, and pictures behind the ship with the medal that brings them.
const SEA_FAME: Dictionary[String, int] = {"small": 1, "win": 3, "flag": 2, "lost": 1, "kraken": 8, "storm": 2, "chest": 2, "bottle": 1, "quest": 2, "whale": 1, "star": 2, "island": 4, "fish": 1, "dolphins": 2, "rainbow": 2, "whirl": 2}
const SEA_FOAMS: Dictionary[String, int] = {"bubbles": 2, "hearts": 3, "stars": 5, "fish": 7, "flowers": 9, "notes": 11, "snow": 13, "candy": 15, "leaves": 17, "fire": 19, "gold": 22, "rainbow": 25}


## Stars from this medal to the next one.
static func sea_rank_need(rank: int) -> int:
	return mini(3 + 2 * rank, 31)


## What the medal with this number brings: {foam: id} or {coins: how many}.
static func sea_rank_gives(rank: int) -> Dictionary:
	for id in SEA_FOAMS:
		if SEA_FOAMS[id] == rank:
			return {"foam": id}
	return {"coins": 300 if rank % 10 == 0 else mini(40 + 10 * rank, 200)}


## Fame in the city of the heroes (Save.hero.fame): stars for everything a hero does, pictures behind the hero and surprises all over the city (hero_glory.gd) with the
## medal that brings them. The statue grows with every medal after its own.
const HERO_FAME: Dictionary[String, int] = {"help": 2, "gang": 3, "foe": 8, "rings": 2, "fish": 1, "gem": 1, "snow": 1}
const HERO_SNOW := 5
const HERO_GLORY: Dictionary[String, int] = {"posters": 3, "statue": 5, "fans": 7, "fireworks": 9, "balloon": 11}
const HERO_TRAILS: Dictionary[String, int] = {"stars": 2, "hearts": 4, "bubbles": 6, "fish": 8, "fire": 10, "confetti": 12, "snow": 14, "notes": 16, "flowers": 18, "comet": 20, "candy": 22, "leaves": 24, "paws": 26, "gold": 28, "rainbow": 30}


## {foam: id}, {glory: id} or {coins: how many}.
static func hero_rank_gives(rank: int) -> Dictionary:
	for id in HERO_TRAILS:
		if HERO_TRAILS[id] == rank:
			return {"foam": id}
	for id in HERO_GLORY:
		if HERO_GLORY[id] == rank:
			return {"glory": id}
	return {"coins": 300 if rank % 10 == 0 else mini(40 + 10 * rank, 200)}


## The building site (site.gd): every machine and its price, 0 = there from the start.
const SITE_MACHINES: Dictionary[String, int] = {"excavator": 0, "dozer": 0, "truck": 0, "roller": 120, "crane": 200, "mixer": 250, "drill": 300, "magnet": 350, "jaws": 400, "firetruck": 450, "snowball": 500, "vacuum": 550, "tank": 600, "monster": 700, "robot": 800}
## Coins for a site with all orders done, and for a whole dinosaur in the museum.
const SITE_COINS := 80
const SITE_DINO := 150
## Coins for a whole town that is flat; for the copy of one's own town so many for every house.
const SITE_TOWN := 120
const SITE_OWN := 10
## The hug game (hugs.gd): prices of its lands, and of things made better for ever.
const HUGS_LANDS: Dictionary[String, int] = {"meadow": 0, "fair": 150, "candy": 300, "beach": 500, "room": 750, "moon": 1000}
const HUGS_PARTS: Dictionary[String, Array] = {"heart": [150, 400, 900], "strong": [80, 160, 300, 500, 800], "speed": [60, 120, 240, 400, 700], "quick": [100, 200, 350, 600, 1000],
	"magnet": [60, 120, 240, 400, 700], "coins": [150, 300, 500, 850, 1400]}

## The penguin crowd (flock.gd): so many penguins reach each step of the tower at the end, and coins for that step.
const FLOCK_STEPS: Array[int] = [1, 10, 25, 45, 70, 100]
const FLOCK_COINS: Array[int] = [20, 30, 40, 55, 70, 90]


# --- the ice house (house.gd) ---

## Rooms in the order of the arrows: price and what the walls and the floor look like at first.
const ROOMS: Dictionary[String, Dictionary] = {
	"living": {"price": 0, "wall": "ice", "floor": "wood"},
	"kitchen": {"price": 200, "wall": "ice", "floor": "checker"},
	"bathroom": {"price": 300, "wall": "ice", "floor": "bath"},
	"playroom": {"price": 400, "wall": "ice", "floor": "puzzle"},
}
## Patterns: assets/house/wall_<id>.jpg and floor_<id>.jpg. The first of each belongs to everybody.
const WALLS: Array[String] = ["ice", "wood", "fish", "snow", "stripes", "stars", "waves", "rainbow"]
const FLOORS: Array[String] = ["wood", "parquet", "checker", "bath", "puzzle", "grass", "fluff", "ice", "sand"]
const PATTERN_PRICE := 30
## Furniture: price, size of its place on the floor in metres (width, depth, before turning), on = floor, rug (others may stand on it) or wall
## (size = width and height); room = where it is in the shop. Any piece may stand in any room. A piece without a model is not in the shop yet.
const FURNITURE: Dictionary[String, Dictionary] = {
	"bed": {"room": "living", "price": 120, "size": Vector2(1.75, 2.6), "on": "floor"},
	"bedside": {"room": "living", "price": 40, "size": Vector2(0.9, 0.85), "on": "floor"},
	"rug": {"room": "living", "price": 30, "size": Vector2(3.9, 2.75), "on": "rug"},
	"sofa": {"room": "living", "price": 100, "size": Vector2(2.5, 1.25), "on": "floor"},
	"coffeetable": {"room": "living", "price": 35, "size": Vector2(1.3, 1.3), "on": "floor"},
	"plant": {"room": "living", "price": 20, "size": Vector2(0.9, 0.9), "on": "floor"},
	"coatrack": {"room": "living", "price": 30, "size": Vector2(0.95, 0.95), "on": "floor"},
	"shelf": {"room": "living", "price": 25, "size": Vector2(1.35, 0.65), "on": "wall"},
	"armchair": {"room": "living", "price": 70, "size": Vector2(1.7, 1.35), "on": "floor"},
	"rockingchair": {"room": "living", "price": 60, "size": Vector2(1.4, 1.95), "on": "floor"},
	"roundrug": {"room": "living", "price": 30, "size": Vector2(3.0, 3.0), "on": "rug"},
	"cushions": {"room": "living", "price": 70, "size": Vector2(2.5, 2.4), "on": "floor"},
	"hammock": {"room": "living", "price": 90, "size": Vector2(3.2, 1.4), "on": "floor"},
	"boatbed": {"room": "living", "price": 140, "size": Vector2(1.75, 2.8), "on": "floor"},
	"bunkbed": {"room": "living", "price": 160, "size": Vector2(2.05, 2.6), "on": "floor"},
	"bookshelf": {"room": "living", "price": 70, "size": Vector2(1.95, 0.7), "on": "floor"},
	"wardrobe": {"room": "living", "price": 90, "size": Vector2(1.65, 0.95), "on": "floor"},
	"jellylamp": {"room": "living", "price": 50, "size": Vector2(1.2, 1.2), "on": "floor"},
	"clock": {"room": "living", "price": 60, "size": Vector2(1.0, 0.7), "on": "floor"},
	"tv": {"room": "living", "price": 90, "size": Vector2(1.6, 1.1), "on": "floor"},
	"fireplace": {"room": "living", "price": 130, "size": Vector2(2.2, 1.15), "on": "floor"},
	"aquarium": {"room": "living", "price": 120, "size": Vector2(2.0, 1.05), "on": "floor"},
	"piano": {"room": "living", "price": 150, "size": Vector2(2.0, 2.15), "on": "floor"},
	"fridge": {"room": "kitchen", "price": 110, "size": Vector2(1.15, 1.1), "on": "floor"},
	"stove": {"room": "kitchen", "price": 90, "size": Vector2(1.25, 1.15), "on": "floor"},
	"sink": {"room": "kitchen", "price": 80, "size": Vector2(2.0, 1.1), "on": "floor"},
	"table": {"room": "kitchen", "price": 80, "size": Vector2(2.9, 2.5), "on": "floor"},
	"jars": {"room": "kitchen", "price": 50, "size": Vector2(1.4, 0.55), "on": "floor"},
	"toaster": {"room": "kitchen", "price": 40, "size": Vector2(1.4, 0.85), "on": "floor"},
	"cake": {"room": "kitchen", "price": 60, "size": Vector2(1.3, 1.35), "on": "floor"},
	"pancakes": {"room": "kitchen", "price": 120, "size": Vector2(1.95, 1.3), "on": "floor"},
	"popcorn": {"room": "kitchen", "price": 110, "size": Vector2(1.2, 1.2), "on": "floor"},
	"icecreamer": {"room": "kitchen", "price": 120, "size": Vector2(1.0, 1.3), "on": "floor"},
	"bath": {"room": "bathroom", "price": 130, "size": Vector2(2.45, 1.4), "on": "floor"},
	"shower": {"room": "bathroom", "price": 150, "size": Vector2(1.6, 1.6), "on": "floor"},
	"toilet": {"room": "bathroom", "price": 60, "size": Vector2(1.2, 1.4), "on": "floor"},
	"basin": {"room": "bathroom", "price": 60, "size": Vector2(1.6, 0.95), "on": "floor"},
	"washer": {"room": "bathroom", "price": 100, "size": Vector2(1.1, 1.1), "on": "floor"},
	"towels": {"room": "bathroom", "price": 30, "size": Vector2(1.4, 0.75), "on": "floor"},
	"bigduck": {"room": "bathroom", "price": 100, "size": Vector2(1.35, 1.9), "on": "floor"},
	"blocks": {"room": "playroom", "price": 40, "size": Vector2(1.6, 1.2), "on": "floor"},
	"easel": {"room": "playroom", "price": 50, "size": Vector2(1.15, 1.1), "on": "floor"},
	"toychest": {"room": "playroom", "price": 60, "size": Vector2(1.4, 1.3), "on": "floor"},
	"rockseal": {"room": "playroom", "price": 80, "size": Vector2(1.3, 2.05), "on": "floor"},
	"teddy": {"room": "playroom", "price": 90, "size": Vector2(1.5, 1.3), "on": "floor"},
	"minitramp": {"room": "playroom", "price": 90, "size": Vector2(2.1, 2.1), "on": "floor"},
	"dollhouse": {"room": "playroom", "price": 100, "size": Vector2(1.6, 1.6), "on": "floor"},
	"swing": {"room": "playroom", "price": 120, "size": Vector2(2.5, 1.6), "on": "floor"},
	"tent": {"room": "playroom", "price": 130, "size": Vector2(2.35, 2.35), "on": "floor"},
	"houseslide": {"room": "playroom", "price": 130, "size": Vector2(1.3, 2.9), "on": "floor"},
	"train": {"room": "playroom", "price": 140, "size": Vector2(2.7, 2.7), "on": "floor"},
	"football": {"room": "playroom", "price": 140, "size": Vector2(1.85, 1.6), "on": "floor"},
	"drums": {"room": "playroom", "price": 150, "size": Vector2(2.2, 2.0), "on": "floor"},
	"arcade": {"room": "playroom", "price": 150, "size": Vector2(1.1, 1.25), "on": "floor"},
	"ballpit": {"room": "playroom", "price": 160, "size": Vector2(2.7, 2.7), "on": "floor"},
}
## So many pieces fit in one room.
const ROOM_PIECES := 15
## Everybody has these from the beginning. Places: x and z in metres (on the wall: the angle and the height), turn = steps of 45 degrees.
const FIRST_FURNITURE: Dictionary[String, Dictionary] = {
	"bed": {"room": "living", "x": -1.45, "z": -2.05, "turn": 1},
	"bedside": {"room": "living", "x": 0.35, "z": -3.25, "turn": 0},
	"rug": {"room": "living", "x": 0.7, "z": 1.3, "turn": 1},
}


## Pieces whose model is ready.
static func furniture() -> Array[String]:
	var out: Array[String] = []
	out.assign(FURNITURE.keys().filter(func(id: String) -> bool: return ResourceLoader.exists("res://assets/models/house/%s.glb" % id)))
	return out
