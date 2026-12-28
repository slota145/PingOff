class_name FootballShots
extends RefCounted
## The super shots (docs/references/football_shots.jpg), numbers only: how each flies and what it does to those it touches.

## speed in m/s; hit: tumble, freeze or nothing; wide: how far from the ball it touches.
const KINDS: Dictionary[String, Dictionary] = {
	"comet": {"speed": 19.0, "hit": "tumble", "wide": 0.9},
	"ice": {"speed": 15.0, "hit": "freeze", "wide": 1.2},
	"rainbow": {"speed": 13.0, "hit": "", "wide": 0.0},
	"snow": {"speed": 11.0, "hit": "tumble", "wide": 1.3},
	"fish": {"speed": 12.0, "hit": "", "wide": 0.0},
	"lightning": {"speed": 21.0, "hit": "tumble", "wide": 0.8},
	"ghost": {"speed": 12.0, "hit": "", "wide": 0.0},
	"triple": {"speed": 15.0, "hit": "", "wide": 0.0},
	# of one penguin only: its thing from the snowball battle (FootballBall.THINGS)
	"sock": {"speed": 13.0, "hit": "tumble", "wide": 1.0},
	"banana": {"speed": 16.0, "hit": "tumble", "wide": 1.1},
	"kitten": {"speed": 12.0, "hit": "", "wide": 0.0},
	"puff": {"speed": 12.0, "hit": "tumble", "wide": 1.2},
	"orb": {"speed": 15.0, "hit": "", "wide": 0.0},
	"egg": {"speed": 14.0, "hit": "", "wide": 0.0},
	"dumbbell": {"speed": 12.0, "hit": "tumble", "wide": 1.5},
	"tennis": {"speed": 20.0, "hit": "", "wide": 0.0},
	"sneeze": {"speed": 12.0, "hit": "tumble", "wide": 1.5},
}
## Who has which. A new penguin needs one, too.
const OF: Dictionary[String, String] = {
	"kaniek": "comet", "firefighter": "comet", "lava": "comet", "dragon": "comet", "devil": "comet", "dino": "comet",
	"emperor": "ice", "ice": "ice", "krzychu": "ice", "viking": "ice", "beanie": "ice",
	"rainbow": "rainbow", "unicorn": "rainbow", "ola": "rainbow", "hawaii": "rainbow", "angel": "rainbow",
	"chubby": "snow", "gentoo": "snow", "husky": "snow", "knight": "snow", "daniel": "snow", "goofy": "snow",
	"chef": "fish", "pirate": "fish", "adelie": "fish", "diver": "fish", "king": "fish",
	"rockhopper": "lightning", "robot": "lightning", "hero": "lightning", "bee": "lightning", "propeller": "lightning", "olek": "lightning",
	"vampire": "ghost", "sleepy": "ghost", "wizard": "ghost", "ninja": "ghost", "alchemist": "ghost",
	"chick": "triple", "blue": "triple", "astronaut": "triple", "rich": "triple", "bottle": "triple", "watermelon": "triple", "gold": "triple",
	"fijap": "sock", "banana": "banana", "catfish": "kitten", "domka": "puff", "gocha": "orb", "kacha": "egg", "waldek": "dumbbell", "tofina": "tennis", "pug": "sneeze",
}


static func of(species: String) -> String:
	return OF.get(species, "comet")


## The place of the ball: way 0..1 from the kick to the goal. Returns x, height, z.
static func path(kind: String, from: Vector2, to: Vector2, high: float, way: float) -> Vector3:
	var at := from.lerp(to, way)
	var side := (to - from).orthogonal().normalized()
	var up := lerpf(0.3, high, way)
	var calm := sin(way * PI)
	match kind:
		"rainbow":
			up += 3.6 * calm
		"fish":
			at += side * sin(way * TAU * 2.0) * 1.3 * calm
			up += 0.5 + 0.35 * sin(way * TAU * 4.0)
		"lightning":
			var zig := absf(fposmod(way * 4.0, 2.0) - 1.0) * 2.0 - 1.0
			at += side * zig * 1.4 * calm
		"ghost":
			at += side * sin(way * TAU) * 1.0
			up += 0.4 * calm
		"sock":
			at += side * sin(way * TAU * 1.5) * 0.9 * calm
			up += 1.2 * calm
		"banana":  # round everybody, like a boomerang
			at += side * 3.0 * calm
			up += 0.6 * calm
		"kitten":  # hop, hop, hop
			up += 1.3 * absf(sin(way * PI * 4.0)) * (1.0 - 0.6 * way)
			at += side * sin(way * TAU) * 0.6
		"puff":
			at += side * sin(way * TAU * 2.0) * 0.5 * calm
			up += 2.4 * calm
		"orb":  # a screw through the air
			at += side * sin(way * TAU * 3.0) * 1.1 * calm
			up += (0.9 + 0.8 * cos(way * TAU * 3.0)) * calm
		"egg":
			up += 5.0 * calm
		"tennis":  # from side to side with a bounce at every turn
			var wide := absf(fposmod(way * 3.0 + 0.5, 2.0) - 1.0) * 2.0 - 1.0
			at -= side * wide * 2.4 * calm
			up += 0.9 * absf(sin(way * PI * 6.0)) * calm
		"sneeze":
			at += side * sin(way * TAU * 1.5) * 0.4 * calm
			up += 0.5 * calm
		"comet", "triple", "ice":
			up += 0.7 * calm
	at.y = clampf(at.y, FootballPitch.BALL - FootballPitch.WIDE, FootballPitch.WIDE - FootballPitch.BALL) if absf(at.x) < FootballPitch.LONG - 0.5 else at.y
	return Vector3(at.x, up, at.y)
