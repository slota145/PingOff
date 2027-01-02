class_name HeroBook
extends RefCounted
## The heroes of the city and all their numbers.

## way = how one gets about; fish = so many golden fish open the suit, or helps = so many good deeds; color, trail = of its buttons and of what flies behind.
const HEROES: Dictionary[String, Dictionary] = {
	"captain": {"way": "fly", "fish": 0, "color": Color("#2f7fe0"), "trail": Color("#ffb347"), "move": "hero_cape", "power": "hero_glove"},
	"rope": {"way": "swing", "fish": 4, "color": Color("#8a4fd0"), "trail": Color("#b8f04a"), "move": "hero_rope", "power": "hero_knot"},
	"ice": {"way": "slide", "fish": 10, "color": Color("#45b6ea"), "trail": Color("#d8f6ff"), "move": "hero_slide", "power": "hero_frost"},
	"bugs": {"way": "buzz", "helps": 3, "color": Color("#6fae3c"), "trail": Color("#ffd93d"), "move": "hero_beetle", "power": "hero_bees"},
	"wave": {"way": "surf", "helps": 6, "color": Color("#1fb0b8"), "trail": Color("#a5f3f5"), "move": "hero_wave", "power": "hero_water"},
	"bolt": {"way": "run", "fish": 15, "color": Color("#e5392f"), "trail": Color("#ffe24a"), "move": "hero_shoe", "power": "hero_bolt"},
	"puff": {"way": "leap", "helps": 10, "color": Color("#9a7350"), "trail": Color("#ffffff"), "move": "hero_paw", "power": "hero_snowball"},
	"robo": {"way": "boost", "fish": 21, "color": Color("#2aa7b5"), "trail": Color("#6fe6ff"), "move": "hero_jet", "power": "hero_rocket"},
	"night": {"way": "soar", "helps": 15, "color": Color("#34509e"), "trail": Color("#9db8ff"), "move": "hero_bat", "power": "hero_boomerang"},
	"magic": {"way": "portal", "fish": 28, "color": Color("#7d3fc4"), "trail": Color("#ff9af0"), "move": "hero_portal", "power": "hero_crystal"},
}
const ORDER: Array[String] = ["captain", "rope", "ice", "bugs", "wave", "bolt", "puff", "robo", "night", "magic"]
## The robots: how many crystals of energy wake one, its colour, how it gets about in its two shapes (beast: crawl, stomp, charge, glide, prowl; machine: jet, drive, drill, hover, ride), and the pictures of the
## shapes, of the button that moves it in each of them and of its power.
const ROBOTS: Dictionary[String, Dictionary] = {
	"spider": {"crystals": 5, "color": Color("#3a84e6"), "beast": "robot_spider", "machine": "robot_jet", "beast_move": "hero_up", "machine_move": "robot_jet",
		"beast_way": "crawl", "machine_way": "jet", "beast_power": "robot_rocket", "machine_power": "robot_rocket"},
	"gorilla": {"crystals": 10, "color": Color("#e2483f"), "beast": "robot_gorilla", "machine": "robot_truck", "beast_move": "hero_up", "machine_move": "kart_turbo",
		"beast_way": "stomp", "machine_way": "drive", "beast_power": "robot_fist", "machine_power": "race_snowball"},
	"rhino": {"crystals": 15, "color": Color("#7fa84e"), "beast": "robot_rhino", "machine": "robot_tank", "beast_move": "robot_charge", "machine_move": "site_drill",
		"beast_way": "charge", "machine_way": "drill", "beast_power": "robot_stamp", "machine_power": "site_tank"},
	"shark": {"crystals": 20, "color": Color("#2fa9ad"), "beast": "robot_shark", "machine": "robot_hovercraft", "beast_move": "robot_breach", "machine_move": "robot_cushion",
		"beast_way": "glide", "machine_way": "hover", "beast_power": "robot_bite", "machine_power": "hero_wave"},
	"tiger": {"crystals": 25, "color": Color("#ff8f2e"), "beast": "robot_tiger", "machine": "robot_bike", "beast_move": "robot_pounce", "machine_move": "robot_flip",
		"beast_way": "prowl", "machine_way": "ride", "beast_power": "robot_blades", "machine_power": "robot_slash"},
	# all five together: no second shape, its third button is the beam from its chest
	"mech": {"crystals": 25, "color": Color("#ffb02e"), "beast": "robot_mech", "machine": "robot_mech", "beast_move": "robot_rocket", "machine_move": "robot_rocket",
		"beast_way": "giant", "machine_way": "giant", "beast_power": "robot_sword", "machine_power": "robot_sword", "third": "robot_beam"},
}
## The great one, when all the others are awake.
const MECH := "mech"
const ROBOT_ORDER: Array[String] = ["spider", "gorilla", "rhino", "shark", "tiger"]

const WALK := 12.0
const SWIM := 14.0
const FALL := 34.0
## How high one may fly.
const ROOF := 210.0
const CRYSTAL_COINS := 15
## Rockets: how fast, how far round them they work.
const ROCKET := 105.0
const BLAST := 7.0
const SNOWMAN_COINS := 3
const FISH_COINS := 10
const RASCAL_COINS := 5
const HELP_COINS := 15
## A great foe is beaten: coins and hearts.
const FOE_COINS := 60
const FOE_HELPS := 2
## Running with the beetle; the wave of the captain of the waves: how high it may grow.
const GALLOP := 23.0
## The robot spider, on streets and walls.
const CRAWL := 27.0
const TALL_WAVE := 22.0
const RING_COINS: Array[int] = [10, 20, 30]
## Seconds for a snowman and a coin to come back.
const AGAIN := 45.0

## Golden fish: name: [x, z, how high over what stands there], or with a fourth number the height itself. Names are kept in the saved game: never change them, only add.
const FISH: Dictionary[String, Array] = {
	# the park
	"fountain": [0, 0, 2.2], "kiosk": [-20, 24, 1.8], "pond": [27, -24, 1.6], "bounce": [20, 22, 0, 15.0],
	# tops of towers
	"star": [-28, -84, 3.0], "twist": [-84, -84, 2.2], "round": [-140, -84, 2.2], "bridge_house": [28, -84, 2.0], "fish_tower": [-83, -28, 2.5], "lilac": [76.5, 84, 3.0], "mint": [132.5, -84, 3.0],
	"yellow": [188.5, 84, 3.0], "twin": [-41, 84, 3.0], "round_2": [28, -140, 2.2],
	# places
	"arch": [28, -84, 0, 27.0], "station": [-140, -252, 2.0], "bell": [-183.5, 143.5, 2.0], "dino": [97.5, 39.5, 8.0], "hospital": [-251, -26, 1.8], "bank": [-84, 26, 1.8], "cinema": [18.5, 261, 1.8],
	"yard_1": [-196, -252, 1.5], "yard_2": [140, -196, 1.5], "yard_3": [196, -28, 1.5], "yard_4": [-140, 196, 1.5], "yard_5": [28, 196, 1.5],
	"square_1": [-252, -140, 1.6], "square_2": [252, 252, 1.6],
	# the bay and the mountains
	"lighthouse": [-150, 415, 2.0], "red_tower": [64.2, 350, 2.0], "under_bridge": [56, 415, 0, 3.2], "red_gate": [56, 480, 0, 37.5], "far_shore": [50, 560, 1.6], "floe": [-76, 350, 3.0],
	"lookout_east": [322, -110, 2.0], "lookout_west": [-322, 70, 2.0], "north": [60, -324, 2.0], "cloud": [0, -30, 0, 158.0],
}
## Crystals of energy, written like the fish; the same rule: names are kept in the saved game.
const CRYSTALS: Dictionary[String, Array] = {
	"c_park": [-40, 34, 2.2], "c_street": [56, 96, 4.0], "c_roof": [84, 28, 2.4], "c_avenue": [-112, -4, 4.5], "c_tower": [-84, 84, 2.6],
	"c_shop": [168, 112, 3.0], "c_yard": [196, -28, 2.2], "c_beach": [-112, 290, 2.4], "c_bridge": [56, 376, 3.0], "c_north": [56, -224, 5.0],
	"c_west": [-196, 168, 2.6], "c_corner": [224, 224, 2.4], "c_far": [-224, -112, 3.0], "c_high": [-196, 28, 2.6], "c_yard2": [140, -200, 2.4],
	"c_floe": [-76, 352, 6.0], "c_gate": [56, 460, 3.0], "c_square": [-240, -130, 3.0], "c_cinema": [28, 240, 4.5], "c_lookout": [314, -104, 3.0],
	"c_lighthouse": [-142, 408, 3.0], "c_hospital": [-251, -26, 4.5], "c_bell": [-168, 120, 4.0], "c_south": [84, 252, 2.6], "c_top": [28, -140, 4.5],
}
## Courses of rings: points [x, y, z] from the start to the end, and the seconds for three stars.
const COURSES: Array[Dictionary] = [
	{"id": "park", "par": 16.0, "way": [[0, 9, 56], [34, 11, 56], [56, 14, 34], [56, 18, 0], [56, 22, -34], [34, 24, -56], [0, 24, -56], [-34, 22, -56], [-56, 17, -34], [-56, 12, 4]]},
	{"id": "towers", "par": 20.0, "way": [[-56, 24, -66], [-56, 34, -96], [-34, 42, -112], [0, 46, -112], [28, 36, -112], [28, 26, -84], [30, 24, -56], [56, 32, -66], [56, 44, -98], [62, 56, -126], [56, 66, -166]]},
	{"id": "bay", "par": 24.0, "way": [[0, 8, 300], [28, 9, 330], [56, 3.9, 372], [70, 8, 420], [30, 16, 452], [-20, 24, 446], [-76, 28, 438], [-122, 27, 432], [-170, 27, 436], [-184, 20, 404], [-160, 12, 362], [-118, 8, 326]]},
	{"id": "avenue", "par": 18.0, "way": [[-112, 7, 150], [-112, 10, 112], [-112, 16, 70], [-112, 22, 30], [-112, 18, -10], [-112, 12, -50], [-112, 16, -92], [-112, 26, -134], [-112, 36, -176], [-118, 40, -216]]},
	{"id": "roofs", "par": 22.0, "way": [[168, 26, 224], [168, 30, 184], [190, 34, 168], [224, 34, 160], [226, 30, 120], [224, 28, 78], [216, 28, 40], [224, 30, 0], [212, 34, -40], [180, 40, -56], [168, 42, -92], [168, 34, -130]]},
	{"id": "sky", "par": 26.0, "way": [[-56, 60, 60], [-60, 78, 20], [-44, 96, -20], [-10, 112, -46], [30, 124, -40], [64, 132, -6], [66, 134, 40], [34, 130, 78], [-10, 120, 96], [-54, 104, 88], [-70, 84, 52]]},
]


static func move_art(hero: String) -> String:
	return HEROES[hero].move


static func open(hero: String, fish: int, helps: int) -> bool:
	return fish >= int(HEROES[hero].get("fish", 0)) and helps >= int(HEROES[hero].get("helps", 0))


static func robots(crystals: int) -> Array[String]:
	return ROBOT_ORDER.filter(func(id: String) -> bool: return crystals >= int(ROBOTS[id].crystals))


## The four friends: those chosen in the base (as far as they are there), then others, and if there are too few penguins some from the city.
static func crew(own: String, chosen: Array, penguins: Array) -> Array[String]:
	var out: Array[String] = []
	for one: Variant in chosen.filter(func(who: Variant) -> bool: return who in penguins) + penguins + ["king", "pirate", "diver", "chef", "kaniek"]:
		if out.size() < 4 and one is String and one != own and not one in out:
			out.append(one)
	return out


## The suits of the four friends: the newest ones that are there, then those still to come.
static func others(own: String, fish: int, helps: int) -> Array[String]:
	var there: Array[String] = []
	var later: Array[String] = []
	for hero in ORDER:
		if hero != own:
			(there if open(hero, fish, helps) else later).append(hero)
	there.reverse()
	there.append_array(later)
	return there.slice(0, 4)


## Who comes next, or "".
static func next(fish: int, helps: int) -> String:
	for hero in ORDER:
		if not open(hero, fish, helps):
			return hero
	return ""
