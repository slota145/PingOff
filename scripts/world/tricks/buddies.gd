extends RefCounted
## Signature tricks of: waldek, tofina, pug.

## The arms of the strongman under a barbell: lifted, and bent at the elbow (channel "flame"; BENT in tools/blender/species/buddies.py).
const UP := 2.55
const BENT := 0.9
const SNOW := Color("#f4f9ff")


## Fills the trick of this species; false = not one of this family. size = 1 for a penguin as tall as Kaniek.
static func make(m: PenguinMove, species: String, size: float, body: Vector3) -> bool:
	match species:
		"waldek": _muscles(m)
		"tofina": _fetch(m, size)
		"pug": _doze(m, size, body)
		_: return false
	return true


static func _prop(m: PenguinMove, delay: float, state: float) -> void:
	m.also(delay, 0.01, {"prop": state}, PenguinMove.LINEAR)


## Look at that biceps! And now the barbell with the frozen fish... too heavy, he bends over backwards... and holds it on one finger.
static func _muscles(m: PenguinMove) -> void:
	m.to(0.16, {"squash": -0.12, "lift": 0.35, "nod": 0.15, "bend": 0.08}, PenguinMove.OUT)
	m.to(0.20, {"squash": 0.05, "lift": 1.42, "flame": 1.75, "nod": -0.10, "bend": -0.06, "joy": 1.0}, PenguinMove.BACK)
	m.sound(0.10, "glove_boing", -10.0, 0.8)
	for i in 2:  # pop, pop
		m.to(0.10, {"flame": 1.35, "squash": 0.0, "tilt": 0.0})
		m.to(0.12, {"flame": 2.05, "squash": -0.04, "tilt": 0.07 if i == 0 else -0.07}, PenguinMove.BACK)
		m.sound(0.03, "glove_boing", -11.0, 0.95 + 0.15 * i)
	# a kiss for the best one
	m.to(0.18, {"turn": 1.15, "nod": 0.06, "tilt": -0.06, "reach": 0.03, "shut": 1.0, "joy": 0.0})
	m.to(0.08, {"jaw": 0.5, "sx": 0.05}, PenguinMove.OUT)
	m.to(0.07, {"jaw": 0.0}, PenguinMove.IN)
	m.sound(0.03, "bubble_pop", -8.0, 0.8)
	m.puff(0.05, {"from": "Head", "at": Vector3(0.25, 0.0, 0.25), "color": Color("#ff6f8f"), "amount": 8, "size": 0.035, "speed": 1.2, "spread": 60.0, "time": 0.9, "fall": 1.0})
	m.to(0.16, {"turn": 0.0, "sx": 0.0, "nod": 0.0, "reach": 0.0, "tilt": 0.0, "shut": 0.0, "lift": 0.45, "flame": 0.0})
	# something heavy lands before his feet
	_prop(m, 0.04, 1.0)
	m.puff(0.04, {"at": Vector3(0, 0.05, 0.6), "color": SNOW, "amount": 22, "size": 0.05, "speed": 2.0, "spread": 85.0, "time": 0.6})
	m.sound(0.04, "iron_clang", -8.0)
	m.also(0.05, 0.10, {"squash": -0.06, "nod": 0.25})
	m.to(0.20, {"bend": 0.42, "nod": -0.05, "squash": -0.16, "fwd": 1.25, "lift": 0.30}, PenguinMove.OUT)
	m.to(0.12, {"squash": -0.20, "shut": 1.0})
	m.sound(0.0, "strong_grunt", -7.0)
	m.to(0.16, {"bend": 0.02, "squash": 0.0, "lift": 0.95, "flame": 1.1, "fwd": 1.15, "nod": -0.08}, PenguinMove.OUT)
	_prop(m, 0.02, 4.0)
	for i in 4:  # grrr...
		m.to(0.05, {"tilt": 0.035 if i % 2 == 0 else -0.035, "squash": -0.08 - 0.02 * i})
	m.to(0.17, {"tilt": 0.0, "squash": 0.10, "lift": UP, "flame": BENT, "fwd": 0.0, "bend": 0.0}, PenguinMove.OUT)
	_prop(m, 0.07, 2.0)
	# ...and over it goes
	m.to(0.34, {"bend": -0.44, "nod": -0.15, "squash": -0.08, "jaw": 0.8, "shut": 0.0, "feet_p": -0.2}, PenguinMove.SMOOTH)
	m.sound(0.05, "creak", -9.0, 0.8)
	for i in 5:
		m.to(0.09, {"bend": -0.52 if i % 2 == 0 else -0.40, "tilt": 0.09 if i % 2 == 0 else -0.09, ("rp" if i % 2 == 0 else "lp"): -0.55, ("lp" if i % 2 == 0 else "rp"): 0.0})
		m.puff(0.0, {"from": "Head", "at": Vector3(0.18 if i % 2 == 0 else -0.18, 0.15, 0.15), "color": Color("#9fdcff"), "amount": 3, "size": 0.028, "speed": 1.6, "spread": 35.0, "time": 0.6})
	# hop: only joking
	m.to(0.16, {"bend": 0.0, "tilt": -0.10, "nod": 0.0, "squash": 0.04, "jaw": 0.35, "feet_p": 0.0, "lift_l": 0.75, "joy": 1.0}, PenguinMove.BACK)
	_prop(m, 0.06, 3.0)
	m.sound(0.04, "fanfare", -13.0, 1.2)
	m.puff(0.10, {"from": "Head", "at": Vector3(0, 0.45, 0), "color": Color("#ffd75e"), "amount": 16, "size": 0.03, "speed": 2.4, "spread": 120.0, "time": 0.9, "fall": -2.0})
	for i in 3:
		m.to(0.17, {"tilt": -0.06, "squash": -0.02, "cock": 0.12, "sx": 0.02})
		m.to(0.17, {"tilt": -0.12, "squash": 0.03, "cock": -0.04, "sx": -0.02})
	m.to(0.08, {"squash": -0.10, "lift_r": 2.2, "jaw": 0.0}, PenguinMove.OUT)
	m.to(0.10, {"squash": 0.06, "lift_r": 2.8, "tilt": 0.0}, PenguinMove.OUT)
	_prop(m, 0.05, 0.0)
	m.sound(0.05, "poof", -10.0)
	m.puff(0.05, {"at": Vector3(-0.1, 1.9, 0.0), "color": SNOW, "amount": 26, "size": 0.05, "speed": 2.0, "spread": 180.0, "time": 0.7, "fall": -3.0})
	m.rest(0.32)


## What was that? Her ears fly up. Oh, a tail! She runs after it, digs in the snow... a ball! She brings it, sits down and begs: throw it!
static func _fetch(m: PenguinMove, size: float) -> void:
	m.to(0.10, {"squash": -0.14, "nod": 0.12}, PenguinMove.OUT)
	m.to(0.13, {"y": 0.20 * size, "squash": 0.10, "nod": -0.15, "lift": 0.9, "feet_p": 0.6}, PenguinMove.OUT)
	m.sound(0.0, "dog_bark", -9.0, 1.05)
	m.to(0.12, {"y": 0.0, "feet_p": 0.0}, PenguinMove.IN)  # the ears stay up in the air
	m.to(0.10, {"squash": -0.10, "lift": 0.25}, PenguinMove.OUT)
	m.to(0.16, {"squash": 0.03, "cock": 0.42, "turn": 0.45, "flame": 0.5}, PenguinMove.BACK)
	m.wait(0.12)
	m.to(0.16, {"cock": -0.30, "turn": -0.95, "flame": -0.6, "nod": 0.05})  # is that MY tail?
	m.wait(0.08)
	# round and round
	m.to(0.14, {"bend": 0.18, "squash": -0.08, "lift": 0.7, "fwd": 0.6, "cock": -0.1, "joy": 1.0}, PenguinMove.OUT)
	m.to(0.98, {"yaw": -TAU * 2.0}, PenguinMove.SMOOTH)
	m.sound(0.05, "flake_spin", -12.0, 1.2)
	for i in 8:
		var left := i % 2 == 0
		m.also(0.122 * i, 0.06, {"ly" if left else "ry": 0.09 * size, "sx": 0.05 if left else -0.05, "flame": 0.7 if left else -0.7}, PenguinMove.OUT)
		m.also(0.122 * i + 0.06, 0.06, {"ly" if left else "ry": 0.0}, PenguinMove.IN)
		if i % 2 == 0:
			m.puff(0.122 * i, {"color": SNOW, "amount": 6, "size": 0.035, "speed": 1.6, "spread": 70.0, "time": 0.5})
	# dizzy... but something is under the snow
	m.to(0.13, {"tilt": 0.14, "turn": 0.2, "sx": 0.0, "bend": 0.0, "cock": 0.25, "joy": 0.0, "flame": 0.0})
	m.to(0.15, {"tilt": -0.10, "turn": 0.0, "cock": -0.2})
	m.to(0.14, {"tilt": 0.0, "cock": 0.0, "bend": 0.50, "nod": 0.10, "squash": -0.12, "fwd": 1.2, "lift": 0.35}, PenguinMove.OUT)
	m.sound(0.08, "paw_dig", -6.0, 1.1)
	for i in 6:
		var one := i % 2 == 0
		m.to(0.085, {"fwd_l": 1.75 if one else 0.45, "fwd_r": 0.45 if one else 1.75, "twist": 0.10 if one else -0.10, "flame": 0.65 if one else -0.65})
		m.puff(0.02, {"at": Vector3(0.12 if one else -0.12, 0.08, 0.35 * size), "color": SNOW, "amount": 9, "size": 0.05, "speed": 3.4, "spread": 28.0, "time": 0.7, "way": Vector3(0.25 if one else -0.25, 1.0, -0.55)})
	# there it is
	m.to(0.12, {"bend": 0.62, "nod": 0.25, "twist": 0.0, "fwd": 0.6, "jaw": 1.0, "flame": 0.0}, PenguinMove.IN)
	m.to(0.16, {"bend": -0.05, "nod": -0.22, "squash": 0.08, "jaw": 0.75, "joy": 1.0, "fwd": 0.0, "lift": 0.8}, PenguinMove.BACK)
	_prop(m, 0.0, 1.0)
	m.sound(0.03, "ball_catch", -8.0, 1.3)
	for i in 4:
		m.to(0.08, {"cock": 0.16 if i % 2 == 0 else -0.16, "flame": 0.7 if i % 2 == 0 else -0.7})
	# here you are. Throw it!
	m.to(0.13, {"bend": 0.45, "nod": 0.20, "cock": 0.0, "squash": -0.05, "lift": 0.2})
	_prop(m, 0.11, 2.0)
	m.also(0.10, 0.06, {"jaw": 0.0})
	m.sound(0.11, "tennis_bounce", -10.0)
	m.to(0.20, {"bend": -0.08, "nod": -0.12, "y": -0.05 * size, "squash": -0.10, "feet_z": 0.22 * size, "feet_y": 0.09 * size, "feet_x": 0.05, "feet_p": -0.9, "fwd": 1.35, "lift": 0.35, "joy": 0.0, "jaw": 0.55}, PenguinMove.BACK)
	for i in 6:
		m.to(0.085, {"flame": 0.75 if i % 2 == 0 else -0.75, "fwd": 1.55 if i % 4 < 2 else 1.25, "cock": 0.20 if i < 3 else -0.20, "squash": -0.07 if i % 2 == 0 else -0.11})
		if i == 3:
			m.sound(0.0, "dog_bark", -8.0, 1.2)
	m.to(0.10, {"cock": 0.0, "flame": 0.0, "jaw": 0.0, "joy": 1.0})
	_prop(m, 0.08, 0.0)
	m.puff(0.08, {"at": Vector3(0, 0.1, 0.5), "color": Color("#c5e85a"), "amount": 10, "size": 0.03, "speed": 1.5, "spread": 90.0, "time": 0.6})
	m.rest(0.30)


## Hm? Hmm? What a tiring day... It falls asleep on its feet, a bubble comes out of its nose, and slowly, slowly... boom.
static func _doze(m: PenguinMove, size: float, body: Vector3) -> void:
	m.to(0.18, {"cock": 0.46, "nod": -0.08, "tilt": 0.05}, PenguinMove.BACK)
	m.sound(0.0, "bubble_pop", -14.0, 1.5)
	m.wait(0.11)
	m.to(0.20, {"cock": -0.46, "tilt": -0.05}, PenguinMove.BACK)
	m.sound(0.0, "bubble_pop", -14.0, 1.2)
	m.wait(0.11)
	# a yawn with everything
	m.to(0.20, {"cock": 0.0, "tilt": 0.0, "nod": 0.12, "squash": -0.08, "shut": 1.0})
	m.to(0.40, {"nod": -0.42, "jaw": 1.3, "squash": 0.12, "bend": -0.10, "lift": 1.1, "feet_p": 0.15}, PenguinMove.SMOOTH)
	m.sound(0.05, "pug_yawn", -8.0)
	m.wait(0.10)
	m.to(0.24, {"nod": 0.30, "jaw": 0.0, "squash": -0.08, "bend": 0.05, "lift": 0.0, "feet_p": 0.0})
	# zzz: the bubble grows with every breath
	m.sound(0.20, "pug_snore", -9.0)
	m.to(0.34, {"prop": 3.0, "squash": 0.02, "tilt": 0.10, "nod": 0.22})
	m.to(0.30, {"prop": 1.0, "squash": -0.09, "tilt": 0.02, "nod": 0.32})
	m.to(0.34, {"prop": 5.0, "squash": 0.04, "tilt": 0.24, "nod": 0.18, "lp": 0.35})
	# timber!
	m.to(0.38, {"roll": 1.46, "y": PenguinTricks.lying(body, 1.46) + 0.02, "x": 0.30 * size, "tilt": 0.0, "squash": 0.0, "lp": 0.0}, PenguinMove.IN)
	m.sound(0.34, "snow_flop", -7.0)
	m.puff(0.36, {"at": Vector3(-0.35, 0.1, 0.1), "color": SNOW, "amount": 26, "size": 0.05, "speed": 2.4, "spread": 80.0, "time": 0.7})
	m.to(0.08, {"squash": -0.10, "y": PenguinTricks.lying(body, 1.46) + 0.08, "prop": 5.0}, PenguinMove.OUT)
	m.to(0.10, {"squash": 0.0, "y": PenguinTricks.lying(body, 1.46) + 0.02}, PenguinMove.IN)
	# pop! what? who? where?
	m.also(0.02, 0.01, {"prop": 0.0, "shut": 0.0}, PenguinMove.LINEAR)
	m.sound(0.02, "bubble_pop", -6.0)
	m.also(0.04, 0.12, {"nod": -0.15, "jaw": 0.4, "feet_p": -0.4, "lift": 0.6})
	m.to(0.12, {"turn": 0.45})
	m.wait(0.10)
	m.to(0.14, {"turn": -0.45, "jaw": 0.0})
	m.wait(0.08)
	# up, and nothing has happened
	m.to(0.12, {"turn": 0.0, "squash": -0.12})
	m.to(0.28, {"roll": 0.0, "x": 0.0, "y": 0.12 * size, "squash": 0.08, "feet_p": 0.3, "joy": 1.0}, PenguinMove.OUT)
	m.to(0.11, {"y": 0.0, "feet_p": 0.0, "lift": 0.35}, PenguinMove.IN)
	m.sound(0.09, "dog_bark", -12.0, 0.75)
	m.to(0.09, {"squash": -0.12, "jaw": 0.6}, PenguinMove.OUT)
	for i in 6:  # the whole back half wags
		m.to(0.085, {"flame": 0.75 if i % 2 == 0 else -0.75, "twist": 0.16 if i % 2 == 0 else -0.16, "squash": -0.03, "cock": 0.14 if i % 2 == 0 else -0.14})
	m.rest(0.28)
