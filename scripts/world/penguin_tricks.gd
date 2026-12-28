class_name PenguinTricks
extends RefCounted
## What penguins can do: each trick is a list of key poses (PenguinMove). "signature" is different for every species.
## Sizes come from the shape of the species, so a chick and the king do the same trick in their own way.

const ALL: Array[String] = ["hop", "flap", "spin", "wobble", "shake", "dance", "flop",
	"stretch", "scratch", "preen", "sneeze", "slip", "wave", "admire", "signature"]
## Victory dances, 4 seconds each and on the beat (120 a minute), for every species: scripts/world/tricks/dances.gd.
const DANCES: Array[String] = ["dance_top", "dance_hips", "dance_juggle", "dance_star", "dance_robot", "dance_guitar", "dance_wave", "dance_head"]

## More signature tricks; each file knows some species.
const FAMILIES: Array[String] = ["faces", "heroes", "wild", "matter", "friends", "forest", "heaven", "night", "silly", "ladies", "buddies"]

static var _made: Dictionary[String, PenguinMove] = {}


## The trick of this species, or null for an unknown name.
static func find(what: String, species: String, shape: Dictionary) -> PenguinMove:
	var key := species + " " + what
	if not _made.has(key):
		var m := PenguinMove.new()
		if not _make(m, what, species, shape):
			return null
		_made[key] = m
	return _made[key]


static func _make(m: PenguinMove, what: String, species: String, shape: Dictionary) -> bool:
	var body: Vector3 = shape["body"]
	var size: float = float(shape["head_z"]) / 1.2
	if what in DANCES:
		(load("res://scripts/world/tricks/dances.gd") as GDScript).call("make", m, what, species, size, shape)
		return true
	match what:
		"hop": _hop(m, size)
		"flap": _flap(m)
		"spin": _spin(m, size)
		"wobble": _wobble(m)
		"shake": _shake(m)
		"dance": _dance(m, size)
		"flop": _flop(m, body)
		"stretch": _stretch(m)
		"scratch": _scratch(m, body.x)
		"preen": _preen(m)
		"sneeze": _sneeze(m, size, body)
		"slip": _slip(m, size)
		"wave": _wave(m)
		"admire": _admire(m)
		"kick": _kick(m, size)
		"overhead": _overhead(m, size)
		"signature":
			match species:
				"kaniek": _hug(m, size)
				"emperor": _bow(m)
				"rockhopper": _headbang(m, size)
				"chick": _beg(m, body)
				"blue": _whirl(m, size)
				"gentoo": _march(m)
				"chubby": _drum(m)
				"beanie": _shiver(m, size)
				"hawaii": _hula(m, size)
				"pirate": _fence(m, size)
				"astronaut": _moon_jump(m)
				"ice": _pirouette(m, size)
				"rainbow": _disco(m, size)
				"king": _royal(m, size)
				_:
					for family in FAMILIES:
						if (load("res://scripts/world/tricks/%s.gd" % family) as GDScript).call("make", m, species, size, body):
							return true
					_dance(m, size)
		_:
			return false
	return true


## How high the penguin has to be when it leans this far (forward or back) for its body to touch the ground.
static func lying(body: Vector3, angle: float) -> float:
	var half := Vector2(body.y * cos(angle), body.x * 0.92 * sin(angle)).length()
	return half - (body.y + 0.09) * cos(angle)


# --- everybody ---

## Football: a swing of the right foot, the body leans back.
static func _kick(m: PenguinMove, size: float) -> void:
	m.to(0.07, {"rz": -0.22 * size, "ry": 0.10 * size, "bend": 0.20, "lift": 0.8}, PenguinMove.OUT)
	m.to(0.09, {"rz": 0.42 * size, "ry": 0.30 * size, "rp": -0.9, "bend": -0.35, "y": 0.10 * size, "lift": 1.3}, PenguinMove.OUT)
	m.to(0.12, {"rz": 0.36 * size, "ry": 0.26 * size, "joy": 1.0})
	m.to(0.20, {"rz": 0.0, "ry": 0.0, "rp": 0.0, "bend": 0.0, "y": 0.0, "lift": 0.0, "joy": 0.0}, PenguinMove.SMOOTH)


## Football: crouches, jumps up and kicks the ball over its own head, turning once round in the air.
static func _overhead(m: PenguinMove, size: float) -> void:
	m.to(0.45, {"squash": -0.22, "lift": -0.2, "bend": 0.25}, PenguinMove.SMOOTH)
	m.to(0.32, {"squash": 0.12, "y": 1.35 * size, "bend": -0.2, "lift": 1.6, "pitch": -2.4}, PenguinMove.OUT)
	m.to(0.14, {"rz": 0.45 * size, "ry": 0.3 * size, "pitch": -3.6, "joy": 1.0}, PenguinMove.OUT)
	m.to(0.30, {"y": 0.0, "pitch": -TAU, "rz": 0.0, "ry": 0.0, "squash": -0.15, "bend": 0.0}, PenguinMove.IN)
	m.to(0.22, {"squash": 0.0, "lift": 0.0, "joy": 0.0}, PenguinMove.BACK)


static func _hop(m: PenguinMove, size: float) -> void:
	for i in 2:
		var high := (0.26 if i == 0 else 0.42) * size
		m.to(0.13, {"squash": -0.17, "lift": -0.05, "fwd": -0.5, "nod": 0.15, "feet_y": 0.0}, PenguinMove.OUT)
		m.to(0.17, {"y": high, "squash": 0.10, "lift": 1.25, "fwd": 0.0, "nod": -0.18, "joy": 1.0}, PenguinMove.OUT)
		m.also(0.04, 0.12, {"feet_p": 0.6})
		m.to(0.16, {"y": 0.0, "squash": 0.04, "feet_p": -0.1}, PenguinMove.IN)
		m.also(0.05, 0.16, {"lift": 1.45})
	m.to(0.09, {"squash": -0.20, "nod": 0.16, "feet_p": 0.0}, PenguinMove.OUT)
	m.also(0.03, 0.16, {"lift": 0.15})
	m.to(0.38, {"squash": 0.0, "nod": 0.0}, PenguinMove.ELASTIC)
	m.rest(0.12)


static func _flap(m: PenguinMove) -> void:
	m.to(0.14, {"squash": -0.10, "lift": 0.0, "nod": 0.12}, PenguinMove.OUT)
	for i in 6:
		m.to(0.075, {"lift": 1.55, "squash": 0.0}, PenguinMove.OUT)
		m.to(0.075, {"lift": 0.35, "squash": 0.09, "y": 0.05 + 0.02 * (i % 2)}, PenguinMove.OUT)
		if i == 0:
			m.also(0.0, 0.2, {"nod": -0.22, "jaw": 0.5, "joy": 1.0, "feet_p": 0.35})
	m.to(0.13, {"y": 0.0, "squash": -0.10, "feet_p": 0.0, "lift": 1.0, "nod": 0.1, "jaw": 0.0}, PenguinMove.IN)
	m.to(0.32, {"squash": 0.0, "lift": 0.0}, PenguinMove.BACK)
	m.rest(0.14)


static func _spin(m: PenguinMove, size: float) -> void:
	m.to(0.22, {"yaw": -0.45, "squash": -0.13, "lift": 0.2, "fwd_r": 1.0, "fwd_l": -0.5, "turn": 0.3}, PenguinMove.OUT)
	m.to(0.62, {"yaw": TAU + 0.25, "lift": 1.0, "fwd": 0.0}, PenguinMove.OUT)
	m.also(0.0, 0.2, {"squash": 0.09, "joy": 1.0, "turn": 0.0})
	m.also(0.02, 0.2, {"y": 0.16 * size, "feet_p": 0.5}, PenguinMove.OUT)
	m.also(0.22, 0.2, {"y": 0.0, "feet_p": 0.0}, PenguinMove.IN)
	m.also(0.42, 0.12, {"squash": -0.08})
	m.to(0.26, {"yaw": TAU, "squash": 0.0, "lift": 0.75})
	m.also(0.02, 0.18, {"cock": 0.16, "tilt": 0.05})
	m.rest(0.26, PenguinMove.SMOOTH)


## A roly-poly toy pushed to the side.
static func _wobble(m: PenguinMove) -> void:
	m.to(0.16, {"tilt": -0.10, "squash": -0.06}, PenguinMove.OUT)
	var side := 1.0
	for angle: float in [0.34, 0.30, 0.22, 0.13]:
		m.to(0.24, {"tilt": angle * side, "sx": -0.12 * angle * side, "squash": 0.02, "joy": 1.0})
		m.also(0.03, 0.22, {"ry" if side > 0.0 else "ly": angle * 0.32, "ly" if side > 0.0 else "ry": 0.0})
		m.also(0.05, 0.22, {"lift_l": 0.95 if side < 0.0 else 0.15, "lift_r": 0.95 if side > 0.0 else 0.15})
		m.also(0.07, 0.22, {"cock": -angle * 0.8 * side})
		side = -side
	m.rest(0.35, PenguinMove.BACK)


## Water flies everywhere: the body first, the head a moment later, like a wet dog.
static func _shake(m: PenguinMove) -> void:
	m.to(0.16, {"squash": -0.12, "bend": 0.22, "sz": -0.06, "nod": 0.2, "shut": 1.0, "lift": 0.25}, PenguinMove.OUT)
	for i in 8:
		var side := (1.0 if i % 2 == 0 else -1.0) * (1.0 if i < 6 else 0.5)
		m.to(0.075, {"twist": 0.46 * side, "sx": 0.03 * side, "lift_l": 0.75 if side > 0.0 else 0.35, "lift_r": 0.35 if side > 0.0 else 0.75})
		m.also(0.045, 0.075, {"turn": -0.75 * side, "cock": 0.16 * side})
	m.to(0.14, {"twist": 0.0, "sx": 0.0, "bend": -0.08, "sz": 0.0, "squash": 0.08, "nod": -0.12, "lift": 0.5}, PenguinMove.OUT)
	m.also(0.05, 0.12, {"turn": 0.0, "cock": 0.0, "shut": 0.0})
	m.rest(0.32, PenguinMove.BACK)


static func _dance(m: PenguinMove, size: float) -> void:
	m.to(0.14, {"squash": -0.10, "joy": 1.0}, PenguinMove.OUT)
	for i in 8:
		var side := 1.0 if i % 2 == 0 else -1.0
		m.to(0.11, {"y": 0.09 * size, "squash": 0.05, "tilt": 0.0, "nod": -0.10}, PenguinMove.OUT)
		m.also(0.0, 0.20, {"lift_r": 1.6 if side > 0.0 else 0.45, "lift_l": 1.6 if side < 0.0 else 0.45})
		m.also(0.0, 0.16, {"rx": 0.035 if side > 0.0 else 0.0, "lx": 0.035 if side < 0.0 else 0.0})
		m.to(0.12, {"y": 0.0, "squash": -0.09, "tilt": -0.20 * side, "sx": 0.09 * side, "nod": 0.12}, PenguinMove.IN)
		m.also(0.03, 0.14, {"cock": 0.24 * side, "ry" if side < 0.0 else "ly": 0.07, "ly" if side < 0.0 else "ry": 0.0})
	m.to(0.14, {"y": 0.0, "squash": 0.07, "tilt": 0.0, "sx": 0.0, "lift": 1.7, "nod": -0.2, "jaw": 0.7, "cock": 0.0, "feet_y": 0.0, "feet_x": 0.0}, PenguinMove.OUT)
	m.wait(0.12)
	m.rest(0.30, PenguinMove.BACK)


## Falls on its back, waves its feet and wings, rocks and gets up.
static func _flop(m: PenguinMove, body: Vector3) -> void:
	m.to(0.20, {"bend": 0.14, "lift": 0.9, "nod": -0.2, "feet_p": -0.35}, PenguinMove.OUT)
	m.also(0.05, 0.12, {"jaw": 0.8})
	m.to(0.42, {"pitch": -1.42, "y": lying(body, 1.42), "bend": 0.0}, PenguinMove.BOUNCE)
	m.also(0.0, 0.3, {"lift": 1.5, "nod": 0.35, "joy": 1.0})
	m.also(0.22, 0.10, {"squash": -0.10})
	m.also(0.32, 0.16, {"squash": 0.0, "jaw": 0.0})
	for i in 4:
		var side := 1.0 if i % 2 == 0 else -1.0
		m.to(0.16, {"roll": 0.09 * side, "lift_l": 1.5 if side > 0.0 else 0.6, "lift_r": 0.6 if side > 0.0 else 1.5})
		m.also(0.0, 0.16, {"lp": -0.7 if side > 0.0 else 0.35, "rp": 0.35 if side > 0.0 else -0.7, "cock": -0.2 * side})
	m.to(0.18, {"pitch": -1.58, "roll": 0.0, "cock": 0.0, "lift": 1.6, "feet_p": -0.4}, PenguinMove.OUT)
	m.to(0.30, {"pitch": 0.10, "y": 0.0, "lift": 0.3, "fwd": 0.9, "nod": 0.1, "feet_p": 0.0}, PenguinMove.IN)
	m.to(0.12, {"pitch": 0.0, "squash": -0.14}, PenguinMove.OUT)
	m.rest(0.40, PenguinMove.ELASTIC)


## A long stretch up to the wing tips with a great yawn.
static func _stretch(m: PenguinMove) -> void:
	m.to(0.32, {"squash": -0.12, "nod": 0.28, "lift": 0.1, "fwd": 0.5, "shut": 1.0})
	m.to(0.75, {"squash": 0.15, "lift": 1.75, "fwd": -0.25, "bend": -0.13, "nod": -0.42})
	m.also(0.12, 0.55, {"jaw": 1.25})
	m.also(0.35, 0.4, {"feet_p": 0.22, "y": 0.03})
	m.to(0.13, {"tilt": 0.07, "lift_l": 1.9})
	m.to(0.18, {"tilt": -0.07, "lift_r": 1.95, "cock": 0.1})
	m.to(0.14, {"tilt": 0.0, "cock": 0.0})
	m.to(0.36, {"squash": -0.08, "lift": 0.35, "fwd": 0.0, "bend": 0.03, "nod": 0.12, "jaw": 0.0, "feet_p": 0.0, "y": 0.0}, PenguinMove.IN)
	m.also(0.30, 0.10, {"shut": 0.0, "joy": 1.0})
	m.also(0.36, 0.09, {"jaw": 0.3})
	m.also(0.46, 0.12, {"jaw": 0.0})
	m.rest(0.45, PenguinMove.BACK)


## Leans over and scratches its side with a foot, quicker and quicker.
static func _scratch(m: PenguinMove, wide: float) -> void:
	m.to(0.30, {"tilt": 0.19, "sx": -0.05, "cock": -0.30, "turn": 0.35, "lift_r": 1.15, "lift_l": 0.75}, PenguinMove.SMOOTH)
	m.also(0.05, 0.28, {"rx": wide * -0.16, "ry": wide * 0.62, "rz": wide * 0.60, "rp": -1.1})
	m.also(0.15, 0.15, {"joy": 1.0})
	for i in 7:
		m.to(0.065, {"ry": wide * 0.86, "rp": -1.35, "cock": -0.36, "squash": -0.03})
		m.to(0.065, {"ry": wide * 0.54, "rp": -0.90, "cock": -0.28, "squash": 0.0})
	m.also(0.0, 0.1, {"jaw": 0.4})
	m.wait(0.12)
	m.to(0.24, {"tilt": -0.07, "sx": 0.03, "rx": 0.0, "ry": 0.0, "rz": 0.0, "rp": 0.0, "lift": 0.3}, PenguinMove.SMOOTH)
	m.also(0.05, 0.2, {"cock": 0.08, "turn": 0.0, "jaw": 0.0})
	m.rest(0.30, PenguinMove.BACK)


## Lifts a wing, sticks its head under it and tidies the feathers.
static func _preen(m: PenguinMove) -> void:
	m.to(0.30, {"turn": -0.6, "nod": -0.12, "cock": -0.1})
	m.also(0.10, 0.32, {"lift_l": 1.20, "fwd_l": -0.25})
	m.to(0.34, {"turn": -1.35, "nod": 0.42, "cock": 0.0, "reach": 0.05, "twist": -0.22, "tilt": 0.10, "shut": 1.0})
	for i in 5:
		m.to(0.09, {"nod": 0.62, "jaw": 0.35, "lift_l": 1.30})
		m.to(0.09, {"nod": 0.40, "jaw": 0.0, "lift_l": 1.16})
	m.to(0.34, {"turn": 0.0, "nod": -0.14, "reach": 0.0, "twist": 0.0, "tilt": 0.0, "shut": 0.0, "lift_l": 0.4, "fwd_l": 0.0})
	m.to(0.10, {"lift": 0.75, "squash": 0.05, "joy": 1.0})
	m.to(0.10, {"lift": 0.2})
	m.to(0.10, {"lift": 0.6})
	m.rest(0.34, PenguinMove.BACK)


## Aaa... aaa... tschoo! It lands on its bottom and is very surprised.
static func _sneeze(m: PenguinMove, size: float, body: Vector3) -> void:
	m.to(0.28, {"nod": -0.22, "jaw": 0.35, "squash": 0.04, "shut": 1.0, "lift": 0.3})
	m.to(0.14, {"nod": -0.12, "jaw": 0.15, "squash": 0.02})
	m.to(0.32, {"nod": -0.48, "jaw": 0.8, "squash": 0.11, "bend": -0.18, "lift": 0.65, "fwd": -0.4})
	m.wait(0.16)
	m.squeak = m.length
	m.to(0.09, {"nod": 0.62, "jaw": 1.2, "squash": -0.20, "bend": 0.42, "sz": -0.10, "lift": 1.0, "fwd": -0.9}, PenguinMove.OUT)
	m.to(0.22, {"pitch": -0.52, "z": -0.22 * size, "y": lying(body, 0.46), "bend": 0.12, "nod": 0.05, "jaw": 0.0, "sz": 0.0}, PenguinMove.OUT)
	m.also(0.0, 0.2, {"feet_p": -0.45, "lift": 1.35, "fwd": 0.7, "squash": 0.0})
	m.also(0.10, 0.06, {"shut": 0.0})
	m.to(0.18, {"pitch": -0.36, "lift": 0.8, "fwd": 0.9})
	m.to(0.18, {"pitch": -0.44, "cock": 0.24})
	m.wait(0.18)
	m.to(0.26, {"pitch": 0.07, "y": 0.0, "z": -0.10 * size, "feet_p": 0.0, "bend": 0.0, "lift": 0.4, "fwd": 0.2}, PenguinMove.IN)
	m.also(0.16, 0.2, {"squash": -0.08, "cock": 0.0})
	m.rest(0.36, PenguinMove.BACK)


## The feet run away on the ice; the penguin windmills its wings and just about stays up.
static func _slip(m: PenguinMove, size: float) -> void:
	m.to(0.10, {"feet_z": 0.20 * size, "pitch": -0.20, "jaw": 0.8, "lift": 1.3}, PenguinMove.OUT)
	for i in 9:
		var side := 1.0 if i % 2 == 0 else -1.0
		var tired := 1.0 - i * 0.05
		m.to(0.10, {"lz": 0.21 * side * size * tired, "rz": -0.21 * side * size * tired, "ly": 0.07 if side > 0.0 else 0.0, "ry": 0.0 if side > 0.0 else 0.07})
		m.also(0.0, 0.10, {"lift_l": 1.8 if side > 0.0 else 0.5, "lift_r": 0.5 if side > 0.0 else 1.8, "fwd_l": 0.8 * side, "fwd_r": -0.8 * side})
		if i % 3 == 0:
			var back := -1.0 if i % 2 == 0 else 1.0
			m.also(0.0, 0.30, {"pitch": 0.0, "bend": 0.30 * back * tired, "tilt": 0.10 * back, "nod": -0.22 * back, "sz": 0.06 * back})
	m.to(0.16, {"pitch": 0.0, "bend": 0.16, "tilt": 0.0, "squash": -0.18, "lift": 0.85, "fwd": 0.0, "feet_x": 0.05, "feet_y": 0.0, "feet_z": 0.0, "nod": -0.12, "jaw": 0.0, "sz": -0.04}, PenguinMove.OUT)
	m.to(0.14, {"tilt": 0.05, "turn": 0.4})
	m.to(0.20, {"tilt": -0.05, "turn": -0.4})
	m.to(0.22, {"tilt": 0.0, "turn": 0.0, "bend": 0.0, "sz": 0.0, "squash": 0.05, "joy": 1.0, "feet_x": 0.0, "lift": 0.3, "nod": 0.0})
	m.rest(0.34, PenguinMove.BACK)


## Hello, you there!
static func _wave(m: PenguinMove) -> void:
	m.to(0.16, {"squash": -0.08, "lift_r": -0.1, "tilt": -0.04}, PenguinMove.OUT)
	m.to(0.24, {"squash": 0.06, "lift_r": 1.75, "tilt": 0.09, "sx": -0.03, "joy": 1.0, "nod": -0.10}, PenguinMove.BACK)
	m.also(0.08, 0.2, {"cock": -0.20, "jaw": 0.6, "lift_l": 0.22})
	for i in 4:
		m.to(0.14, {"lift_r": 0.95, "tilt": 0.05})
		m.also(0.0, 0.14, {"jaw": 0.0 if i % 2 == 0 else 0.5})
		m.to(0.14, {"lift_r": 1.70, "tilt": 0.10})
	m.to(0.26, {"lift_r": 0.2, "cock": 0.05, "tilt": -0.03, "jaw": 0.0, "nod": 0.12, "squash": -0.05})
	m.rest(0.30, PenguinMove.BACK)


## Chest out, beak up: look at my beautiful bay.
static func _admire(m: PenguinMove) -> void:
	m.to(0.22, {"squash": -0.08, "nod": 0.14}, PenguinMove.OUT)
	m.to(0.36, {"squash": 0.09, "bend": -0.13, "nod": -0.24, "lift": 0.18, "fwd": -0.55}, PenguinMove.BACK)
	m.to(0.38, {"turn": 0.95, "twist": 0.12})
	m.wait(0.40)
	m.to(0.55, {"turn": -0.95, "twist": -0.12})
	m.also(0.20, 0.10, {"shut": 1.0})
	m.also(0.36, 0.10, {"shut": 0.0})
	m.wait(0.40)
	m.to(0.32, {"turn": 0.0, "twist": 0.0})
	m.to(0.18, {"nod": 0.15, "joy": 1.0, "squash": 0.02})
	m.rest(0.40)


# --- signature tricks, one for each species ---

## Kaniek hugs himself, rocks blissfully and throws his wings open: this is for you!
static func _hug(m: PenguinMove, size: float) -> void:
	m.to(0.24, {"lift": 0.75, "fwd": 0.2, "squash": 0.05, "bend": -0.08, "nod": -0.10}, PenguinMove.OUT)
	m.to(0.32, {"lift": 0.10, "fwd": 2.25, "squash": -0.07, "bend": 0.06, "nod": 0.14, "joy": 1.0})
	for side: float in [1.0, -1.0, 1.0]:
		m.to(0.32, {"tilt": -0.11 * side, "sx": 0.04 * side, "cock": 0.16 * side, "squash": -0.04 - 0.03 * side})
	m.to(0.20, {"tilt": 0.0, "sx": 0.0, "cock": 0.0, "squash": -0.20, "nod": 0.28}, PenguinMove.OUT)
	m.to(0.18, {"y": 0.26 * size, "squash": 0.12, "bend": -0.16, "nod": -0.30, "lift": 1.15, "fwd": -0.15, "jaw": 1.0}, PenguinMove.OUT)
	m.also(0.03, 0.12, {"feet_p": 0.5})
	m.to(0.16, {"y": 0.0, "feet_p": 0.0}, PenguinMove.IN)
	m.also(0.05, 0.16, {"lift": 1.3})
	m.to(0.10, {"squash": -0.10}, PenguinMove.OUT)
	m.to(0.34, {"squash": 0.05, "lift": 1.0}, PenguinMove.BACK)
	m.to(0.10, {"lift": 1.15})
	m.to(0.10, {"lift": 0.95, "jaw": 0.3})
	m.to(0.10, {"lift": 1.15})
	m.rest(0.42, PenguinMove.BACK)


## The emperor bows deeply: one wing on the belly, the other one behind.
static func _bow(m: PenguinMove) -> void:
	m.to(0.45, {"squash": 0.06, "bend": -0.12, "nod": -0.20, "lift_r": 0.75, "fwd_r": 0.2})
	m.wait(0.10)
	m.to(0.75, {"squash": -0.03, "bend": 0.66, "sz": -0.15, "nod": 0.55, "reach": 0.05})
	m.also(0.0, 0.55, {"lift_r": 0.05, "fwd_r": 2.1, "lift_l": 0.70, "fwd_l": -0.75})
	m.also(0.35, 0.15, {"shut": 1.0})
	m.wait(0.50)
	m.to(0.70, {"squash": 0.05, "bend": -0.08, "sz": 0.0, "nod": -0.14, "reach": 0.0, "lift": 0.3, "fwd": 0.0})
	m.also(0.45, 0.12, {"shut": 0.0})
	m.to(0.20, {"nod": 0.16, "joy": 1.0})
	m.rest(0.45)


## The rockhopper has a crest and a drum solo in its head.
static func _headbang(m: PenguinMove, size: float) -> void:
	m.to(0.20, {"squash": 0.07, "nod": -0.45, "bend": -0.12, "lift": 0.8, "fwd": -0.5, "feet_x": 0.03}, PenguinMove.OUT)
	for i in 8:
		var side := 1.0 if i % 2 == 0 else -1.0
		m.to(0.10, {"nod": 0.72, "bend": 0.36, "sz": -0.09, "squash": -0.12, "cock": 0.22 * side, "shut": 1.0, "lift": 0.35}, PenguinMove.IN)
		m.also(0.0, 0.10, {"ry": 0.0, "ly": 0.0}, PenguinMove.IN)
		m.to(0.12, {"nod": -0.42, "bend": -0.04, "sz": 0.0, "squash": 0.05, "cock": 0.0, "lift": 0.95}, PenguinMove.OUT)
		m.also(0.0, 0.12, {"ry" if side > 0.0 else "ly": 0.085 * size, "jaw": 0.9 if i > 4 else 0.25})
	m.to(0.12, {"squash": -0.18, "nod": 0.5, "bend": 0.3, "ry": 0.0, "ly": 0.0, "jaw": 0.0, "lift": 0.1}, PenguinMove.IN)
	m.to(0.18, {"y": 0.34 * size, "squash": 0.12, "nod": -0.35, "bend": -0.12, "jaw": 1.1, "lift_r": 1.85, "lift_l": 0.6, "fwd": 0.0, "feet_p": 0.5}, PenguinMove.OUT)
	m.to(0.16, {"y": 0.0, "feet_p": 0.0}, PenguinMove.IN)
	m.to(0.10, {"squash": -0.14, "shut": 0.0, "joy": 1.0}, PenguinMove.OUT)
	m.wait(0.12)
	# dizzy
	m.to(0.22, {"tilt": 0.10, "cock": 0.22, "squash": 0.0, "jaw": 0.0, "nod": 0.0, "lift": 0.4, "bend": 0.0})
	m.to(0.24, {"tilt": -0.08, "cock": -0.18})
	m.rest(0.34)


## The chick jumps for a fish, please, please, please! And falls flat on its belly.
static func _beg(m: PenguinMove, body: Vector3) -> void:
	m.to(0.16, {"nod": -0.38, "jaw": 0.8, "lift": 0.7, "fwd": 0.7, "squash": -0.10}, PenguinMove.OUT)
	for i in 5:
		m.to(0.08, {"y": 0.10 + 0.015 * i, "squash": 0.07, "lift": 1.30, "jaw": 0.9, "feet_p": 0.4}, PenguinMove.OUT)
		m.to(0.08, {"y": 0.0, "squash": -0.09, "lift": 0.55, "jaw": 0.2, "feet_p": 0.0}, PenguinMove.IN)
	m.to(0.16, {"squash": -0.20, "lift": 0.0, "fwd": -0.5}, PenguinMove.OUT)
	m.to(0.17, {"y": 0.34, "squash": 0.12, "lift": 1.6, "fwd": 0.5, "jaw": 1.0}, PenguinMove.OUT)
	m.also(0.05, 0.40, {"pitch": 1.30, "nod": -0.60, "z": -0.15}, PenguinMove.IN)
	m.also(0.10, 0.25, {"feet_p": 0.9})
	m.to(0.28, {"y": lying(body, 1.30)}, PenguinMove.IN)
	m.to(0.07, {"squash": -0.16, "lift": 0.95, "fwd": 0.0, "shut": 1.0, "nod": -0.55, "jaw": 0.0}, PenguinMove.OUT)
	m.to(0.30, {"squash": 0.0}, PenguinMove.ELASTIC)
	m.wait(0.18)
	m.to(0.20, {"nod": -1.05, "shut": 0.0, "lift": 0.6})
	m.to(0.16, {"turn": 0.35, "lp": 0.2})
	m.to(0.18, {"turn": -0.35, "lp": 0.9, "rp": 0.2})
	m.to(0.16, {"turn": 0.0, "rp": 0.9, "squash": -0.10, "lift": 0.1, "fwd": 0.8}, PenguinMove.OUT)
	m.to(0.26, {"pitch": -0.10, "y": 0.0, "z": 0.0, "squash": 0.06, "lift": 1.0, "nod": 0.0, "feet_p": 0.0})
	m.also(0.05, 0.16, {"y": 0.24}, PenguinMove.OUT)
	m.also(0.19, 0.09, {"y": 0.0}, PenguinMove.IN)
	m.to(0.12, {"pitch": 0.0, "squash": -0.10, "joy": 1.0}, PenguinMove.OUT)
	m.rest(0.36, PenguinMove.ELASTIC)


## The little blue one is so excited that it whirls on tiptoes from side to side.
static func _whirl(m: PenguinMove, size: float) -> void:
	m.to(0.16, {"squash": -0.16, "yaw": -0.6, "lift": 0.1, "fwd": 0.6, "joy": 1.0}, PenguinMove.OUT)
	m.to(1.28, {"yaw": TAU * 3.0}, PenguinMove.SMOOTH)
	m.also(0.0, 0.18, {"lift": 1.0, "fwd": 0.0, "squash": 0.08, "jaw": 0.7})
	for i in 4:
		m.also(0.32 * i, 0.32, {"x": (0.24 if i % 2 == 0 else -0.24) * size if i < 3 else 0.0})
	for i in 10:
		m.also(0.128 * i, 0.064, {"y": 0.07 * size, "ry" if i % 2 == 0 else "ly": 0.09 * size, "lift": 1.2}, PenguinMove.OUT)
		m.also(0.128 * i + 0.064, 0.064, {"y": 0.0, "ry" if i % 2 == 0 else "ly": 0.0, "lift": 0.85}, PenguinMove.IN)
	m.to(0.12, {"squash": -0.16, "lift": 0.4}, PenguinMove.OUT)
	m.to(0.15, {"y": 0.22 * size, "squash": 0.12, "lift": 1.8, "nod": -0.25, "jaw": 1.0}, PenguinMove.OUT)
	m.to(0.13, {"y": 0.0}, PenguinMove.IN)
	m.to(0.09, {"squash": -0.12, "jaw": 0.2}, PenguinMove.OUT)
	m.to(0.18, {"squash": 0.0, "nod": 0.0, "cock": 0.2, "tilt": 0.07, "lift": 0.8})
	m.rest(0.34, PenguinMove.BACK)


## The gentoo marches like a guard: knees up, chin up, and a salute.
static func _march(m: PenguinMove) -> void:
	m.to(0.24, {"squash": 0.07, "bend": -0.10, "nod": -0.22, "lift": -0.05})
	for i in 8:
		var side := 1.0 if i % 2 == 0 else -1.0
		m.to(0.15, {"ry" if side > 0.0 else "ly": 0.15, "rz" if side > 0.0 else "lz": 0.17, "rp" if side > 0.0 else "lp": -0.45,
			"tilt": 0.12 * side, "sx": -0.05 * side, "squash": 0.08}, PenguinMove.OUT)
		m.also(0.0, 0.2, {"fwd_l": 1.25 if side > 0.0 else -0.7, "fwd_r": -0.7 if side > 0.0 else 1.25, "twist": -0.13 * side})
		m.also(0.0, 0.2, {"lift_l": 0.35 if side > 0.0 else 0.05, "lift_r": 0.05 if side > 0.0 else 0.35, "turn": 0.10 * side})
		m.to(0.10, {"ry": 0.0, "ly": 0.0, "rz": 0.0, "lz": 0.0, "rp": 0.0, "lp": 0.0, "squash": -0.02}, PenguinMove.IN)
	m.to(0.12, {"tilt": 0.0, "sx": 0.0, "twist": 0.0, "turn": 0.0, "squash": -0.08, "fwd": 0.0, "lift": 0.0}, PenguinMove.OUT)
	m.to(0.16, {"squash": 0.10, "lift_r": 1.50, "fwd_r": 0.75, "bend": -0.13, "cock": 0.0}, PenguinMove.BACK)
	m.wait(0.55)
	m.to(0.16, {"lift_r": 0.1, "fwd_r": 0.0, "joy": 1.0}, PenguinMove.IN)
	m.rest(0.36)


## Boom, boom, boom: the chubby one plays its belly, and everything shakes like jelly.
static func _drum(m: PenguinMove) -> void:
	m.to(0.26, {"lift": 0.75, "fwd": 1.25, "bend": -0.13, "nod": 0.12, "joy": 1.0, "squash": 0.04, "feet_x": 0.04})
	for i in 10:
		var right := i % 2 == 0
		var quick := 0.13 if i < 6 else 0.085
		m.to(quick, {"lift_r" if right else "lift_l": 0.10, "fwd_r" if right else "fwd_l": 1.85,
			"lift_l" if right else "lift_r": 0.80, "fwd_l" if right else "fwd_r": 1.25}, PenguinMove.IN)
		m.also(quick, 0.05, {"squash": -0.10, "sx": -0.035 if right else 0.035, "tilt": 0.05 if right else -0.05, "cock": -0.12 if right else 0.12}, PenguinMove.OUT)
		m.also(quick + 0.05, 0.07, {"squash": 0.03})
	m.to(0.26, {"lift": 1.0, "fwd": 0.7, "squash": 0.08, "nod": -0.15, "bend": -0.18, "sx": 0.0, "tilt": 0.0, "cock": 0.0, "jaw": 0.8}, PenguinMove.OUT)
	m.to(0.10, {"lift": 0.10, "fwd": 1.85, "squash": -0.24, "nod": 0.15}, PenguinMove.IN)
	var strength := 1.0
	for i in 9:
		var side := 1.0 if i % 2 == 0 else -1.0
		m.to(0.085, {"squash": 0.15 * side * strength, "sx": 0.06 * side * strength, "twist": 0.12 * side * strength})
		if i == 1:
			m.also(0.0, 0.3, {"lift": 0.8, "fwd": 0.0, "jaw": 0.3, "bend": 0.0})
		strength *= 0.78
	m.rest(0.34)


## Brrr! The beanie penguin shivers all over, has an idea and warms itself up with jumping jacks.
static func _shiver(m: PenguinMove, size: float) -> void:
	m.to(0.30, {"lift": 0.05, "fwd": 2.1, "squash": -0.13, "nod": 0.24, "bend": 0.08})
	for i in 14:
		var side := 1.0 if i % 2 == 0 else -1.0
		m.to(0.05, {"sx": 0.022 * side, "twist": 0.07 * side, "turn": -0.10 * side, "jaw": 0.35 if side > 0.0 else 0.0})
		if i == 3:
			m.also(0.0, 0.05, {"shut": 1.0})
	m.to(0.14, {"sx": 0.0, "twist": 0.0, "turn": 0.0, "nod": -0.20, "shut": 0.0, "squash": 0.05, "jaw": 0.0}, PenguinMove.OUT)
	m.wait(0.12)
	m.to(0.12, {"squash": -0.14, "lift": 0.0, "fwd": 0.0, "nod": 0.05}, PenguinMove.OUT)
	for i in 6:
		var open := i % 2 == 0
		m.to(0.12, {"y": 0.17 * size, "squash": 0.07, "lift": 1.0, "joy": 1.0}, PenguinMove.OUT)
		m.to(0.11, {"y": 0.0, "feet_x": 0.07 * size if open else 0.0, "lift": 1.75 if open else 0.05}, PenguinMove.IN)
		m.also(0.09, 0.07, {"squash": -0.08}, PenguinMove.OUT)
	m.to(0.24, {"squash": 0.06, "nod": -0.22, "jaw": 0.7, "shut": 1.0, "lift": 0.35})
	m.to(0.34, {"squash": -0.05, "nod": 0.10, "jaw": 0.0, "lift": 0.0})
	m.rest(0.34)


## Hula: the hips draw circles, both wings make waves to one side and then to the other.
static func _hula(m: PenguinMove, size: float) -> void:
	m.to(0.26, {"squash": -0.06, "lift": 0.75, "fwd": 0.4, "joy": 1.0})
	var beat := 0.23
	for i in 8:
		var side := 1.0 if i % 2 == 0 else -1.0
		var left := (i / 4) % 2 == 0
		# a circle of the hips: to the side while the body leans the other way
		m.to(beat, {"sx": 0.13 * side * size, "tilt": 0.17 * side, "squash": -0.07, "ry" if side < 0.0 else "ly": 0.05, "ly" if side < 0.0 else "ry": 0.0})
		m.also(-beat * 0.5, beat, {"sz": 0.06 * side * size, "bend": -0.07 * side})
		m.also(beat * 0.5, beat * 0.5, {"squash": 0.0})
		m.also(0.04, beat, {"cock": -0.13 * side, "turn": 0.40 if left else -0.40, "nod": 0.06})
		var wave := 0.22 * side
		m.also(0.0, beat, {"lift_l": 0.80 + wave if left else 0.70 + wave, "fwd_l": 0.15 if left else 1.75})
		m.also(0.05, beat, {"lift_r": 0.70 - wave if left else 0.80 - wave, "fwd_r": 1.75 if left else 0.15})
	m.to(0.30, {"sx": 0.0, "sz": 0.0, "tilt": 0.0, "bend": 0.12, "turn": 0.0, "cock": 0.16, "nod": 0.12, "lift": 0.8, "fwd": 0.0, "feet_y": 0.0, "squash": -0.05})
	m.wait(0.14)
	m.rest(0.40)


## En garde! The pirate fences with a wing for a sabre: three lunges, the last one furious.
static func _fence(m: PenguinMove, size: float) -> void:
	m.to(0.22, {"lift_r": 1.75, "lift_l": 0.5, "squash": 0.07, "nod": -0.12}, PenguinMove.BACK)
	m.wait(0.10)
	m.to(0.26, {"yaw": -0.45, "turn": 0.95, "lift_r": 0.80, "lift_l": 1.45, "fwd_l": -0.4, "fwd_r": 0.0, "squash": -0.09, "rx": 0.04 * size, "nod": 0.05})
	for i in 3:
		var far := 0.24 + 0.08 * i
		for j in 2:  # the blade draws little circles
			m.to(0.08, {"lift_r": 1.05, "fwd_r": 0.25})
			m.to(0.08, {"lift_r": 0.60, "fwd_r": -0.15})
		m.to(0.13, {"x": -0.10 * size, "tilt": 0.14, "squash": -0.13, "lift_r": 0.55, "fwd_r": 0.9}, PenguinMove.OUT)
		m.to(0.11, {"x": far * size, "tilt": -0.26, "sx": 0.10 * size, "squash": 0.02, "lift_r": 0.92, "fwd_r": 0.0, "cock": 0.12, "jaw": 0.8}, PenguinMove.OUT)
		m.also(0.0, 0.11, {"rx": 0.09 * size, "rp": -0.25, "lift_l": 1.75})
		m.also(0.09, 0.05, {"rp": 0.0})
		m.also(0.0, 0.20, {"lp": 0.45})
		m.wait(0.16)
		m.to(0.18, {"x": 0.05 * i * size, "tilt": 0.0, "sx": 0.0, "squash": -0.07, "lift_l": 1.45, "cock": 0.0, "jaw": 0.0, "rx": 0.04 * size, "lp": 0.0})
	# victory
	m.to(0.14, {"squash": -0.14, "lift_r": 0.1}, PenguinMove.OUT)
	m.to(0.22, {"yaw": 0.0, "turn": 0.0, "x": 0.0, "squash": 0.10, "lift_r": 1.9, "lift_l": 0.25, "fwd_l": 1.7, "bend": -0.12, "nod": -0.20, "jaw": 1.0, "joy": 1.0, "rx": 0.03}, PenguinMove.BACK)
	m.wait(0.35)
	m.rest(0.40)


## One small step: the astronaut jumps as on the Moon, slowly, slowly...
static func _moon_jump(m: PenguinMove) -> void:
	m.to(0.55, {"squash": -0.19, "fwd": -0.6, "lift": 0.3, "nod": 0.20})
	m.to(1.15, {"y": 0.95}, PenguinMove.OUT)
	m.also(0.0, 0.35, {"squash": 0.09, "nod": -0.25})
	m.also(0.10, 1.95, {"yaw": TAU})
	m.also(0.10, 0.70, {"lift": 1.25, "fwd": 0.3, "joy": 1.0})
	m.also(0.15, 0.50, {"feet_p": 0.75, "lz": 0.10, "rz": -0.08})
	m.also(0.45, 0.60, {"tilt": 0.10, "pitch": -0.12, "squash": 0.02})
	m.also(0.70, 0.60, {"lz": -0.08, "rz": 0.10})
	m.also(0.85, 0.60, {"lift": 0.90})
	m.to(1.05, {"y": 0.0}, PenguinMove.IN)
	m.also(0.10, 0.80, {"tilt": 0.0, "pitch": 0.0, "nod": 0.12, "feet_p": -0.12, "feet_z": 0.0})
	m.also(0.45, 0.60, {"lift": 1.45})
	m.to(0.24, {"squash": -0.17, "feet_p": 0.0, "lift": 0.8}, PenguinMove.OUT)
	m.to(0.42, {"y": 0.16, "squash": 0.04, "feet_p": 0.3, "lift": 1.1}, PenguinMove.OUT)
	m.to(0.38, {"y": 0.0, "feet_p": 0.0}, PenguinMove.IN)
	m.to(0.18, {"squash": -0.08, "lift": 0.5}, PenguinMove.OUT)
	m.rest(0.55)


## The ice penguin turns on one foot like a figure skater, wings out, then up, faster and faster.
static func _pirouette(m: PenguinMove, size: float) -> void:
	m.to(0.40, {"yaw": -0.7, "squash": -0.12, "lift_r": 0.75, "fwd_r": 1.0, "lift_l": 0.75, "fwd_l": -0.6, "turn": 0.5, "nod": 0.05})
	m.to(0.50, {"yaw": PI, "squash": 0.06}, PenguinMove.IN)
	m.also(0.0, 0.4, {"lift": 0.95, "fwd": 0.0, "turn": 0.0, "shut": 1.0})
	m.also(0.0, 0.4, {"lz": -0.17 * size, "ly": 0.15 * size, "lp": 1.0, "rx": -0.07 * size, "sx": 0.04, "tilt": -0.05, "rp": 0.35, "y": 0.04})
	m.to(1.30, {"yaw": TAU * 4.0}, PenguinMove.LINEAR)
	m.also(0.20, 0.6, {"lift": 1.85, "squash": 0.13, "ly": 0.12 * size, "lz": -0.05 * size, "lp": 0.6, "lx": -0.04 * size, "nod": -0.20, "tilt": 0.0, "sx": 0.0})
	m.also(1.0, 0.4, {"lift": 1.0, "nod": 0.0})
	m.to(0.60, {"yaw": TAU * 5.0}, PenguinMove.OUT)
	m.also(0.10, 0.35, {"ly": 0.0, "lz": -0.14 * size, "lx": 0.04 * size, "lp": 0.4, "rx": 0.0, "rp": 0.0, "y": 0.0, "squash": -0.10})
	# ta-dam!
	m.to(0.26, {"squash": 0.07, "bend": -0.14, "nod": -0.24, "lift_r": 1.75, "lift_l": 0.85, "shut": 0.0, "joy": 1.0, "tilt": 0.10, "cock": -0.14}, PenguinMove.BACK)
	m.wait(0.45)
	m.rest(0.42)


## Disco! One wing to the sky, one to the floor, and the hips to the side.
static func _disco(m: PenguinMove, size: float) -> void:
	m.to(0.20, {"squash": -0.10, "feet_x": 0.03 * size, "joy": 1.0}, PenguinMove.OUT)
	for i in 4:
		var side := 1.0 if i % 2 == 0 else -1.0
		var up := "r" if side > 0.0 else "l"
		var down := "l" if side > 0.0 else "r"
		m.to(0.17, {"lift_" + up: 1.70, "fwd_" + up: 0.0, "lift_" + down: 0.10, "fwd_" + down: -0.2,
			"sx": -0.11 * side * size, "tilt": -0.15 * side, "squash": 0.07}, PenguinMove.BACK)
		m.also(0.04, 0.16, {"turn": 0.45 * side, "nod": -0.26, "cock": 0.10 * side, up + "p": 0.0, down + "p": 0.45})
		m.to(0.10, {"squash": -0.05, "nod": -0.05})
		m.to(0.16, {"lift_" + up: 0.15, "fwd_" + up: 1.9, "sx": 0.09 * side * size, "tilt": 0.11 * side, "squash": -0.08}, PenguinMove.IN)
		m.also(0.03, 0.15, {"turn": -0.30 * side, "nod": 0.20})
		m.to(0.07, {"squash": -0.02})
	m.to(0.14, {"squash": -0.15, "yaw": -0.4, "tilt": 0.0, "sx": 0.0, "lift": 0.4, "fwd": 0.0, "feet_p": 0.0, "turn": 0.0, "nod": 0.0}, PenguinMove.OUT)
	m.to(0.55, {"yaw": TAU}, PenguinMove.OUT)
	m.also(0.0, 0.18, {"y": 0.15 * size, "squash": 0.08, "lift": 1.0}, PenguinMove.OUT)
	m.also(0.18, 0.18, {"y": 0.0}, PenguinMove.IN)
	m.to(0.18, {"lift_r": 1.75, "lift_l": 0.10, "sx": -0.12 * size, "tilt": -0.17, "turn": 0.45, "nod": -0.26, "jaw": 0.8, "squash": 0.08}, PenguinMove.BACK)
	m.wait(0.40)
	m.rest(0.36)


## The king waves to his people, sticks his chest out and turns so that the cape flies.
static func _royal(m: PenguinMove, size: float) -> void:
	m.to(0.40, {"squash": 0.08, "bend": -0.12, "nod": -0.16, "lift_l": 0.25, "fwd_l": 0.9})
	m.also(0.05, 0.40, {"lift_r": 1.45, "fwd_r": 0.35})
	m.also(0.20, 0.35, {"turn": 0.45})
	for i in 5:
		m.to(0.22, {"fwd_r": 0.75 if i % 2 == 0 else -0.10, "lift_r": 1.55 if i % 2 == 0 else 1.35, "tilt": 0.03 if i % 2 == 0 else -0.03})
		if i == 1:
			m.also(0.0, 0.7, {"turn": -0.45})
			m.also(0.2, 0.1, {"joy": 1.0})
	m.to(0.34, {"yaw": -0.65, "squash": -0.15, "bend": 0.05, "nod": 0.10, "turn": 0.45, "lift": 0.35, "fwd_r": 1.3, "fwd_l": -0.6, "tilt": 0.0, "joy": 0.0}, PenguinMove.OUT)
	m.to(0.75, {"yaw": TAU}, PenguinMove.OUT)
	m.also(0.0, 0.22, {"y": 0.14 * size, "squash": 0.08, "lift": 1.0, "fwd": 0.0, "turn": 0.0, "feet_p": 0.4}, PenguinMove.OUT)
	m.also(0.22, 0.18, {"y": 0.0, "feet_p": 0.0}, PenguinMove.IN)
	m.also(0.40, 0.12, {"squash": -0.10})
	m.to(0.30, {"squash": 0.10, "bend": -0.16, "nod": -0.28, "lift": 0.95, "fwd": -0.35, "joy": 1.0}, PenguinMove.BACK)
	m.wait(0.60)
	m.rest(0.50)
