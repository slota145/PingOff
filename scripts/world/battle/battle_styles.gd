class_name BattleStyles
extends RefCounted
## All ways of throwing and all star shows of the snowball battle, as numbers. The rules (battle_round.gd) and the pictures (battle_flying.gd,
## battle_effects.gd) know only the building blocks below, so a new idea is a new line here. Strengths are set by tools/battle_balance.gd.
##
## A style: snow = what the penguin can take (always shown as three hearts), speed in m/s, load = seconds for a new snowball, pause = seconds
## between throws, range in metres, aim = what the aiming finger draws (line, fan, spot, cone, dash), throw = blocks.
## A block "shots": count snowballs in a fan of spread (radians), beside = in a row so wide, ring = all around, wobble = not exact.
## A snowball: way = straight, lob, boomerang; look (battle_flying.gd), fly = m/s, size = radius, damage (two = a heart), push, and extras:
##   grow (radius at the end), bounce (times), splash (radius where it ends), leave (a puddle: radius, seconds), split (into how many),
##   chain (leaps to so many others), wave (metres from side to side), turn (follows, radians in a second), pierce (flies on through penguins),
##   heavy (through walls, takes penguins along), gain (gets faster), slow and freeze (seconds), dizzy (seconds of staggering about),
##   fetch (a heart flies home and heals so much), smash (snowballs of the others break on it), over (flies over the walls)
##   curve (glides to the aimed place in an arc, radians to the side), mend (snow a touched friend gets back), hop (metres high, over the snow),
##   hot (seconds the one hit runs in circles with a steaming beak)
## A block "guard": the shield in front (seconds, radius, angle) sends snowballs back; a dash with upright = on the feet, ride = on the hobby horse.

const ALL: Dictionary[String, Dictionary] = {
	"ball": {"snow": 8.0, "speed": 4.1, "load": 1.1, "pause": 0.28, "range": 8.8, "aim": "line",
		"throw": [{"do": "shots", "shot": {"look": "snow", "fly": 14.0, "size": 0.27, "damage": 2.0}}]},
	"triple": {"snow": 8.0, "speed": 4.2, "load": 1.25, "pause": 0.34, "range": 7.0, "aim": "fan",
		"throw": [{"do": "shots", "count": 3, "spread": 0.42, "shot": {"look": "snow", "fly": 12.0, "size": 0.2, "damage": 1.0}}]},
	"roller": {"snow": 9.0, "speed": 3.8, "load": 1.8, "pause": 0.45, "range": 8.0, "aim": "line",
		"throw": [{"do": "shots", "shot": {"look": "snow", "fly": 7.0, "size": 0.34, "grow": 0.85, "damage": 2.0, "push": 6.0, "roll": true}}]},
	"lob": {"snow": 8.0, "speed": 4.0, "load": 1.7, "pause": 0.42, "range": 8.4, "aim": "spot",
		"throw": [{"do": "shots", "shot": {"way": "lob", "look": "snow", "fly": 9.5, "size": 0.32, "damage": 2.0, "splash": 1.35, "push": 3.0}}]},
	"frost": {"snow": 9.0, "speed": 4.3, "load": 1.5, "pause": 0.42, "range": 4.3, "aim": "cone",
		"throw": [{"do": "shots", "count": 5, "spread": 0.8, "once": true, "shot": {"look": "frost", "fly": 9.0, "size": 0.3, "grow": 0.75, "damage": 2.0, "push": 0.5, "slow": 1.1, "pierce": true, "soft": true}}]},
	"bouncer": {"snow": 8.0, "speed": 4.2, "load": 1.35, "pause": 0.34, "range": 11.0, "aim": "line",
		"throw": [{"do": "shots", "shot": {"look": "rubber", "fly": 12.0, "size": 0.29, "damage": 2.0, "bounce": 4}}]},
	"boomerang": {"snow": 8.0, "speed": 4.2, "load": 1.7, "pause": 0.40, "range": 6.8, "aim": "line",
		"throw": [{"do": "shots", "shot": {"way": "boomerang", "look": "boomerang", "fly": 12.0, "size": 0.36, "damage": 1.5}}]},
	"slider": {"snow": 9.0, "speed": 4.5, "load": 1.3, "pause": 0.15, "range": 5.2, "aim": "dash",
		"throw": [{"do": "dash", "fly": 12.0, "damage": 2.0, "push": 7.0}]},
	"cannon": {"snow": 9.0, "speed": 3.8, "load": 2.15, "pause": 0.55, "range": 9.6, "aim": "line",
		"throw": [{"do": "shots", "shot": {"look": "cannonball", "fly": 11.5, "size": 0.36, "damage": 2.0, "push": 7.0, "splash": 1.2}}]},
	"potion": {"snow": 8.0, "speed": 4.0, "load": 2.25, "pause": 0.45, "range": 7.2, "aim": "spot",
		"throw": [{"do": "shots", "shot": {"way": "lob", "look": "bottle", "fly": 9.5, "size": 0.32, "damage": 1.5, "splash": 1.2, "slow": 1.0, "leave": {"radius": 1.35, "seconds": 2.0, "damage": 0.3}}}]},
	"rocket": {"snow": 8.0, "speed": 4.1, "load": 1.45, "pause": 0.42, "range": 9.8, "aim": "line",
		"throw": [{"do": "shots", "shot": {"look": "rocket", "fly": 7.5, "gain": 22.0, "size": 0.3, "damage": 2.25, "splash": 1.35, "push": 3.0}}]},
	"rainbow": {"snow": 8.0, "speed": 4.2, "load": 1.6, "pause": 0.36, "range": 8.0, "aim": "line",
		"throw": [{"do": "shots", "shot": {"look": "rainbow", "fly": 12.0, "size": 0.27, "damage": 1.75, "chain": 2}}]},
	"fish": {"snow": 8.0, "speed": 4.3, "load": 1.3, "pause": 0.36, "range": 8.4, "aim": "line",
		"throw": [{"do": "shots", "shot": {"look": "icefish", "fly": 10.0, "size": 0.38, "damage": 2.0, "wave": 0.55, "pierce": true}}]},
	"melon": {"snow": 9.0, "speed": 3.9, "load": 1.4, "pause": 0.42, "range": 7.0, "aim": "line",
		"throw": [{"do": "shots", "shot": {"look": "melon", "fly": 10.5, "size": 0.36, "damage": 2.0, "split": 5, "pieces": "seed"}}]},
	"gold": {"snow": 8.0, "speed": 4.0, "load": 1.4, "pause": 0.36, "range": 8.4, "aim": "line",
		"throw": [{"do": "shots", "times": 2, "every": 0.13, "shot": {"look": "gold", "fly": 13.0, "size": 0.23, "damage": 1.25}}]},
	"drone": {"snow": 8.0, "speed": 4.3, "load": 1.75, "pause": 0.36, "range": 8.6, "aim": "line",
		"throw": [{"do": "shots", "shot": {"look": "cursor", "fly": 8.6, "size": 0.28, "damage": 2.0, "turn": 3.0}}]},
	"antlers": {"snow": 9.0, "speed": 4.2, "load": 1.65, "pause": 0.42, "range": 6.0, "aim": "charge",
		"throw": [{"do": "dash", "fly": 9.5, "seconds": 0.30, "damage": 1.0, "push": 6.0, "wide": 1.05, "charge": true},
			{"do": "shots", "at": 0.30, "count": 5, "spread": 0.80, "shot": {"look": "snow", "fly": 11.0, "size": 0.24, "damage": 0.75, "far": 3.4, "from": 0.6}}]},
	"bow": {"snow": 8.5, "speed": 4.2, "load": 1.1, "pause": 0.32, "range": 7.8, "aim": "line", "draw": {"seconds": 0.75, "far": 1.55, "fly": 1.45, "damage": 1.6, "shake": 0.05},
		"throw": [{"do": "shots", "shot": {"look": "icearrow", "fly": 13.5, "size": 0.30, "damage": 2.3, "slow": 0.5}}]},
	"stardust": {"snow": 8.5, "speed": 4.2, "load": 1.2, "pause": 0.36, "range": 8.0, "aim": "line",
		"throw": [{"do": "shots", "shot": {"look": "comet", "fly": 12.0, "size": 0.32, "damage": 2.0, "trail": {"every": 0.06, "radius": 0.6, "seconds": 2.4, "fast": 0.6, "slip": 0.6, "look": "dust"}}}]},
	"mop": {"snow": 8.0, "speed": 4.1, "load": 2.1, "pause": 0.40, "range": 4.6, "aim": "cone",
		"throw": [{"do": "sweep", "radius": 2.4, "angle": 1.1, "damage": 1.25, "push": 5.0},
			{"do": "shots", "count": 3, "spread": 0.7, "shot": {"look": "suds", "fly": 10.0, "size": 0.24, "damage": 0.75, "from": 1.2}}]},
	"winged": {"snow": 8.0, "speed": 4.2, "load": 1.4, "pause": 0.36, "range": 8.4, "aim": "line",
		"throw": [{"do": "shots", "shot": {"look": "heartwing", "fly": 9.5, "size": 0.32, "damage": 2.0, "curve": 0.55, "turn": 1.2, "mend": 1.5}}]},
	"pepper": {"snow": 8.0, "speed": 4.4, "load": 1.3, "pause": 0.36, "range": 7.6, "aim": "line",
		"throw": [{"do": "shots", "times": 2, "every": 0.16, "wobble": 0.05, "shot": {"look": "chili", "fly": 10.0, "size": 0.29, "damage": 1.35, "hop": 1.0, "hot": 0.9}}]},
	"bash": {"snow": 8.0, "speed": 4.2, "load": 1.85, "pause": 0.45, "range": 3.2, "aim": "dash",
		"throw": [{"do": "guard", "seconds": 0.62, "radius": 1.5, "angle": 1.15}, {"do": "dash", "at": 0.26, "fly": 11.0, "damage": 1.7, "push": 10.0, "wide": 1.15, "upright": true}]},
	"bat": {"snow": 8.0, "speed": 4.2, "load": 1.85, "pause": 0.40, "range": 7.6, "aim": "fan",
		"throw": [{"do": "shots", "count": 3, "spread": 0.55, "shot": {"look": "bat", "fly": 7.6, "size": 0.24, "damage": 0.62, "wave": 0.35, "turn": 1.3, "fetch": 0.25}}]},
	"disc": {"snow": 9.0, "speed": 3.8, "load": 2.3, "pause": 0.55, "range": 8.6, "aim": "line",
		"throw": [{"do": "shots", "shot": {"look": "disc", "fly": 9.0, "size": 0.5, "damage": 2.0, "push": 7.0, "pierce": true, "smash": true}}]},
	"honey": {"snow": 8.0, "speed": 4.2, "load": 1.65, "pause": 0.38, "range": 8.0, "aim": "line",
		"throw": [{"do": "shots", "shot": {"look": "honey", "fly": 11.0, "size": 0.27, "damage": 1.6, "slow": 1.0, "leave": {"radius": 1.15, "seconds": 2.8, "damage": 0.15, "stick": 0.8, "look": "honey"}}}]},
}

## More for the throws of the forest: a dash with "charge" runs upright with lowered antlers; draw = the bow: held for so many seconds the arrow flies
## farther, faster and hits harder (times), shake = how far a quick shot may miss; trail = small puddles on the way (fast: friends run, slip: enemies slide).

## The star shows. need = snow to hit before the star shines. Blocks as above and:
##   times and every = again and again, at = begins after so many seconds,
##   rain: snowballs fall into a circle (area) around the aimed place (here = around the penguin; grid = in neat columns),
##   boom: everybody within radius (damage, push, slow, freeze), orbit: circle around the penguin (count, seconds, wide),
##   dash: slides, steered (seconds, fly; clean = heals friends, turns snowballs back; boat = the one it sits in; over = high above the walls,
##   nothing can hit it; land = the block it ends with), sweep: the mop,
##   leap: over a rainbow to the aimed place, nobody can hit it there; herd = a row of animals from behind the penguin,
##   heal, shield, fast: friends within radius (snow or seconds), hide: nobody sees it (seconds), magnet: the fish come (radius), zone: a puddle
const STARS: Dictionary[String, Dictionary] = {
	"olek": {"need": 11.0, "blocks": [{"do": "rain", "at": 0.35, "times": 16, "every": 0.1, "area": 2.2, "grid": true, "shot": {"look": "pixel", "fly": 9.5, "size": 0.36, "damage": 1.0, "splash": 0.95, "fall": true}}]},
	"ola": {"need": 12.0, "blocks": [{"do": "dash", "seconds": 2.1, "fly": 6.0, "damage": 1.5, "push": 8.0, "wide": 1.5, "clean": true}, {"do": "heal", "radius": 2.2, "snow": 0.6, "times": 5, "every": 0.5}]},

	"daniel": {"need": 9.5, "blocks": [{"do": "shots", "at": 0.45, "times": 2, "every": 0.24, "count": 4, "beside": 5.6, "herd": true, "once": true, "shot": {"look": "deer", "fly": 9.0, "size": 0.62, "damage": 2.5, "heavy": true, "far": 19.0, "from": -1.6}}]},
	"krzychu": {"need": 8.5, "blocks": [{"do": "zone", "at": 0.85, "radius": 2.7, "seconds": 4.2, "damage": 0.35, "heal": 0.9, "look": "grove"}, {"do": "rain", "at": 0.3, "times": 15, "every": 0.1, "area": 2.7, "shot": {"look": "icearrow", "fly": 9.5, "size": 0.34, "damage": 0.9, "splash": 1.1, "slow": 0.5, "fall": true}}]},
	"unicorn": {"need": 8.0, "blocks": [{"do": "leap", "seconds": 1.25}, {"do": "rain", "at": 0.12, "here": true, "times": 9, "every": 0.12, "area": 1.1, "shot": {"look": "comet", "fly": 9.5, "size": 0.34, "damage": 1.5, "splash": 1.25, "fall": true}},
		{"do": "boom", "at": 1.27, "radius": 2.7, "damage": 1.5, "push": 7.0}]},
	"kaniek": {"need": 9.0, "blocks": [{"do": "shots", "times": 11, "every": 0.115, "wobble": 0.13, "shot": {"look": "heart", "fly": 14.5, "size": 0.26, "damage": 1.0}}, {"do": "heal", "radius": 4.0, "snow": 2.0}]},
	"gentoo": {"need": 9.0, "blocks": [{"do": "shots", "times": 3, "every": 0.32, "count": 6, "beside": 3.4, "shot": {"look": "snow", "fly": 9.5, "size": 0.26, "damage": 1.5}}]},
	"rockhopper": {"need": 9.0, "blocks": [{"do": "shots", "times": 3, "every": 0.3, "count": 9, "ring": true, "shot": {"look": "note", "fly": 10.0, "size": 0.26, "damage": 1.5}}]},
	"ninja": {"need": 9.0, "blocks": [{"do": "hide", "seconds": 3.0}, {"do": "shots", "count": 8, "ring": true, "shot": {"look": "flake", "fly": 12.0, "size": 0.25, "damage": 1.5}},
		{"do": "shots", "at": 1.0, "times": 3, "every": 0.5, "count": 3, "spread": 0.5, "shot": {"look": "flake", "fly": 13.0, "size": 0.25, "damage": 1.5, "turn": 3.0}}]},
	"emperor": {"need": 9.0, "blocks": [{"do": "shots", "shot": {"look": "snow", "fly": 7.2, "size": 0.8, "grow": 1.5, "damage": 3.0, "heavy": true, "roll": true, "far": 18.0}}]},
	"chubby": {"need": 8.0, "blocks": [{"do": "boom", "times": 3, "every": 0.4, "radius": 4.0, "damage": 1.5, "push": 6.0, "slow": 1.0}]},
	"husky": {"need": 9.0, "blocks": [{"do": "shots", "times": 5, "every": 0.22, "wobble": 0.5, "shot": {"look": "bone", "fly": 8.5, "size": 0.3, "damage": 1.75, "turn": 4.0, "far": 15.0}}]},
	"chef": {"need": 9.0, "blocks": [{"do": "rain", "times": 7, "every": 0.14, "area": 1.9, "shot": {"look": "pancake", "fly": 9.5, "size": 0.4, "damage": 1.75, "splash": 1.2, "slow": 0.6}}, {"do": "heal", "radius": 5.0, "snow": 2.0}]},
	"lava": {"need": 9.0, "blocks": [{"do": "boom", "radius": 2.6, "damage": 1.5, "push": 7.0}, {"do": "rain", "here": true, "times": 12, "every": 0.08, "area": 4.4, "ring": true, "shot": {"look": "fire", "fly": 9.0, "size": 0.32, "damage": 1.75, "splash": 1.2}}]},
	"sleepy": {"need": 10.5, "blocks": [{"do": "rain", "times": 5, "every": 0.2, "area": 1.8, "shot": {"look": "pillow", "fly": 8.5, "size": 0.42, "damage": 1.0, "splash": 1.4, "freeze": 1.0}}, {"do": "zone", "radius": 2.6, "seconds": 3.0, "damage": 0.4}]},
	"beanie": {"need": 9.0, "blocks": [{"do": "shots", "times": 4, "every": 0.3, "count": 9, "ring": true, "once": true, "shot": {"look": "frost", "fly": 8.0, "size": 0.35, "grow": 0.8, "damage": 1.25, "slow": 2.0, "pierce": true, "soft": true, "far": 4.2}}]},
	"ice": {"need": 10.0, "blocks": [{"do": "boom", "radius": 4.6, "damage": 2.0, "push": 0.0, "freeze": 1.2}]},
	"dragon": {"need": 9.0, "blocks": [{"do": "shots", "times": 10, "every": 0.13, "wobble": 0.28, "shot": {"look": "fire", "fly": 9.5, "size": 0.4, "grow": 0.95, "damage": 0.9, "pierce": true, "soft": true, "far": 6.4}}]},
	"firefighter": {"need": 10.0, "blocks": [{"do": "shots", "times": 16, "every": 0.09, "wobble": 0.08, "shot": {"look": "water", "fly": 13.0, "size": 0.27, "damage": 0.6, "push": 4.0, "far": 8.5}}, {"do": "heal", "radius": 3.0, "snow": 1.5}]},
	"blue": {"need": 9.0, "blocks": [{"do": "shots", "count": 6, "spread": 1.2, "shot": {"look": "rubber", "fly": 10.5, "size": 0.27, "damage": 1.5, "bounce": 9, "far": 25.0}}]},
	"goofy": {"need": 9.0, "blocks": [{"do": "shots", "times": 9, "every": 0.12, "wobble": 3.1, "shot": {"look": "party", "fly": 8.5, "size": 0.34, "damage": 1.5, "bounce": 6, "far": 22.0}}]},
	"robot": {"need": 9.0, "blocks": [{"do": "shield", "radius": 0.5, "seconds": 3.4}, {"do": "orbit", "count": 4, "seconds": 3.4, "wide": 2.2, "shot": {"look": "gear", "size": 0.42, "damage": 1.5}}]},
	"bottle": {"need": 9.0, "blocks": [{"do": "shots", "times": 4, "every": 0.24, "count": 4, "beside": 2.4, "shot": {"look": "bubble", "fly": 7.5, "size": 0.36, "damage": 1.0, "push": 5.0, "slow": 0.8, "far": 9.0}}]},
	"hawaii": {"need": 9.0, "blocks": [{"do": "zone", "here": true, "radius": 2.8, "seconds": 4.0, "damage": 0.4, "heal": 0.9, "flowers": true}, {"do": "orbit", "count": 5, "seconds": 3.4, "wide": 2.4, "shot": {"look": "flower", "size": 0.4, "damage": 1.25}}]},
	"propeller": {"need": 9.0, "blocks": [{"do": "fast", "radius": 0.5, "seconds": 3.6}, {"do": "orbit", "count": 3, "seconds": 3.6, "wide": 1.5, "speed": 9.0, "shot": {"look": "boomerang", "size": 0.5, "damage": 1.5}}]},
	"chick": {"need": 9.0, "blocks": [{"do": "shots", "times": 6, "every": 0.16, "wobble": 0.9, "shot": {"look": "chick", "fly": 7.0, "size": 0.3, "damage": 1.5, "turn": 5.0, "far": 16.0}}]},
	"dino": {"need": 9.0, "blocks": [{"do": "boom", "radius": 4.2, "damage": 2.0, "push": 9.0, "slow": 2.0}, {"do": "dash", "at": 0.45, "seconds": 1.3, "fly": 9.5, "damage": 2.0, "push": 8.0, "wide": 1.1}]},
	"pirate": {"need": 9.0, "blocks": [{"do": "shots", "times": 3, "every": 0.38, "count": 3, "spread": 0.5, "shot": {"look": "cannonball", "fly": 11.0, "size": 0.38, "damage": 1.75, "push": 7.0, "splash": 1.2, "far": 9.5}}, {"do": "magnet", "radius": 5.0}]},
	"alchemist": {"need": 10.5, "blocks": [{"do": "rain", "times": 4, "every": 0.22, "area": 1.7, "shot": {"look": "bottle", "fly": 9.5, "size": 0.36, "damage": 1.5, "splash": 1.3, "slow": 1.0, "leave": {"radius": 1.7, "seconds": 4.0, "damage": 0.7}}}]},
	"wizard": {"need": 10.5, "blocks": [{"do": "shots", "times": 7, "every": 0.16, "wobble": 1.4, "shot": {"look": "star", "fly": 8.5, "size": 0.3, "damage": 1.5, "turn": 4.5, "far": 16.0}}]},
	"hero": {"need": 7.5, "blocks": [{"do": "shield", "radius": 0.5, "seconds": 2.2}, {"do": "dash", "seconds": 2.0, "fly": 10.5, "damage": 2.0, "push": 9.0, "wide": 1.15}, {"do": "boom", "at": 2.0, "radius": 2.6, "damage": 1.5, "push": 7.0}]},
	"astronaut": {"need": 9.0, "blocks": [{"do": "rain", "times": 5, "every": 0.24, "area": 2.4, "shot": {"look": "moon", "fly": 8.0, "size": 0.5, "damage": 2.0, "splash": 1.5, "push": 6.0, "fall": true}}]},
	"rainbow": {"need": 9.0, "blocks": [{"do": "shots", "times": 2, "every": 0.5, "count": 7, "beside": 4.2, "shot": {"look": "arc", "fly": 8.5, "size": 0.34, "damage": 1.75, "pierce": true, "far": 11.0}}]},
	"diver": {"need": 8.0, "blocks": [{"do": "shots", "times": 9, "every": 0.12, "wobble": 0.45, "shot": {"look": "icefish", "fly": 9.5, "size": 0.34, "damage": 1.25, "wave": 0.7, "pierce": true, "far": 10.0}}]},
	"adelie": {"need": 9.0, "blocks": [{"do": "fast", "radius": 30.0, "seconds": 4.0}, {"do": "shots", "times": 4, "every": 0.2, "count": 2, "spread": 0.3, "shot": {"look": "icefish", "fly": 10.5, "size": 0.32, "damage": 1.5, "wave": 0.5, "pierce": true, "far": 9.0}}]},
	"watermelon": {"need": 8.0, "blocks": [{"do": "shots", "count": 3, "spread": 0.7, "shot": {"look": "melon", "fly": 9.0, "size": 0.55, "damage": 2.0, "split": 7, "pieces": "seed", "push": 5.0, "far": 5.2}}]},
	"gold": {"need": 9.0, "blocks": [{"do": "shots", "shot": {"look": "gold", "fly": 8.0, "size": 0.7, "grow": 1.25, "damage": 2.5, "heavy": true, "roll": true, "far": 18.0}}, {"do": "shield", "radius": 3.0, "seconds": 1.5}]},
	"rich": {"need": 9.0, "blocks": [{"do": "rain", "times": 14, "every": 0.09, "area": 2.4, "shot": {"look": "coin", "fly": 9.5, "size": 0.32, "damage": 1.0, "splash": 1.0, "fall": true}}, {"do": "magnet", "radius": 6.0}]},
	"king": {"need": 9.0, "blocks": [{"do": "shield", "radius": 5.0, "seconds": 2.6}, {"do": "heal", "radius": 5.0, "snow": 3.0}, {"do": "shots", "times": 2, "every": 0.4, "count": 10, "ring": true, "shot": {"look": "star", "fly": 10.0, "size": 0.27, "damage": 1.5, "far": 7.0}}]},
	"angel": {"need": 9.0, "blocks": [{"do": "heal", "radius": 40.0, "snow": 3.0}, {"do": "shield", "radius": 40.0, "seconds": 2.2}, {"do": "shots", "at": 0.5, "times": 2, "every": 0.5, "count": 7, "ring": true, "shot": {"look": "heartwing", "fly": 8.0, "size": 0.34, "damage": 1.5, "curve": 0.7, "mend": 1.0, "far": 6.5}}]},
	"devil": {"need": 9.0, "blocks": [{"do": "zone", "here": true, "radius": 2.6, "seconds": 2.6, "damage": 0.5, "look": "soup"}, {"do": "shots", "at": 0.3, "times": 5, "every": 0.28, "count": 6, "ring": true, "shot": {"look": "chili", "fly": 8.0, "size": 0.3, "damage": 1.25, "hop": 1.5, "hot": 1.2, "far": 7.0}}]},
	"knight": {"need": 10.5, "blocks": [{"do": "dash", "seconds": 2.2, "fly": 9.0, "damage": 1.75, "push": 11.0, "wide": 1.3, "upright": true, "ride": true}]},
	"vampire": {"need": 9.0, "blocks": [{"do": "dash", "seconds": 1.7, "fly": 7.5, "damage": 0.0, "push": 0.0, "over": true, "land": {"do": "boom", "radius": 3.0, "damage": 1.75, "push": 4.0, "slow": 2.0, "dizzy": 2.5}}]},
	"viking": {"need": 9.0, "blocks": [{"do": "dash", "seconds": 2.2, "fly": 8.5, "damage": 2.0, "push": 10.0, "wide": 1.35, "boat": true}]},
	"bee": {"need": 9.0, "blocks": [{"do": "shots", "times": 12, "every": 0.07, "wobble": 1.1, "shot": {"look": "bee", "fly": 7.0, "size": 0.27, "damage": 0.5, "over": true, "wave": 0.25, "turn": 5.0, "chain": 1, "dizzy": 1.0, "slow": 1.0, "far": 14.0}}]},
}
## Slow seconds and damage per second in a puddle of snow slush; how much slower.
const SLOWER := 0.55


## How long a star show lasts: the penguin cannot throw until it ends.
static func seconds(species: String) -> float:
	if star_of(species).has("long"):
		return star_of(species).long
	var out := 0.35
	for block: Dictionary in star_of(species).blocks:
		out = maxf(out, float(block.get("at", 0.0)) + maxf(float(block.get("every", 0.0)) * (int(block.get("times", 1)) - 1), float(block.get("seconds", 0.0)) if block.do in ["dash", "leap"] else 0.0) + 0.15)
	return out


## What the finger draws for the star of this species, and how far it reaches.
static func star_aim(species: String) -> String:
	if star_of(species).has("aim"):
		return star_of(species).aim
	for block: Dictionary in star_of(species).blocks:
		if block.do == "leap":
			return "spot"
		if block.do == "rain" and not block.has("here"):
			return "spot"
	for block: Dictionary in star_of(species).blocks:
		if block.do == "dash":
			return "dash"
		if block.do == "shots" and not block.has("ring"):
			return "fan" if float(block.get("spread", 0.0)) + float(block.get("beside", 0.0)) > 0.0 else "line"
	return "around"


# --- the kits: penguins with something of their own (battle_kit.gd) ---

static var _kits: Dictionary[String, Script] = {}


## The script kits/<species>.gd, or null.
static func kit(species: String) -> Script:
	if not _kits.has(species):
		var file := "res://scripts/world/battle/kits/%s.gd" % species
		_kits[species] = load(file) as Script if ResourceLoader.exists(file) else null
	return _kits[species]


## A constant of the kit, or other.
static func own(species: String, what: String, other: Variant = null) -> Variant:
	return kit(species).get_script_constant_map().get(what, other) if kit(species) else other


static func throw_of(species: String) -> Dictionary:
	return own(species, "THROW", ALL[Catalog.THROWS[species]])


static func star_of(species: String) -> Dictionary:
	return own(species, "STAR", STARS.get(species, {}))
