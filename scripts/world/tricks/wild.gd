extends RefCounted
## Signature tricks of: dino, diver, dragon, husky.

const SNOW := Color("#f4fbff")
const WATER := Color("#9fe0f8")
## From the outside of a flame to its middle.
const FIRE: Array[Color] = [Color("#f0421c"), Color("#ff8a1f"), Color("#ffd84a")]


## Fills the trick of this species; false = not one of this family. size = 1 for a penguin as tall as Kaniek.
static func make(m: PenguinMove, species: String, size: float, body: Vector3) -> bool:
	match species:
		"dino": _t_rex(m, size, body)
		"diver": _belly_flop(m, size, body)
		"dragon": _fire(m, size)
		"husky": _howl(m, size)
		_: return false
	return true


## The terrible T-rex: the ground shakes, the little arms wave, and the great roar... goes "peep".
static func _t_rex(m: PenguinMove, size: float, body: Vector3) -> void:
	m.to(0.26, {"bend": 0.20, "sz": -0.05, "nod": -0.16, "squash": -0.06, "lift": 0.30, "fwd": 1.45, "feet_x": 0.03}, PenguinMove.BACK)
	for i in 4:
		var right := i % 2 == 0
		var side := 1.0 if right else -1.0
		m.to(0.21, {"ry" if right else "ly": 0.17 * size, "rp" if right else "lp": -0.45, "tilt": 0.17 * side, "sx": -0.06 * side, "squash": 0.05}, PenguinMove.OUT)
		m.also(0.0, 0.21, {"cock": -0.10 * side, "turn": 0.22 * side, "lift_r" if right else "lift_l": 0.62, "jaw": 0.35})
		m.to(0.09, {"ry" if right else "ly": 0.0, "rp" if right else "lp": 0.0, "tilt": -0.04 * side, "sx": 0.0, "squash": -0.13}, PenguinMove.IN)
		m.also(0.02, 0.10, {"lift": 0.22, "nod": -0.04, "jaw": 0.0})
		m.puff(0.08, {"at": Vector3(body.x * 0.55 * side, 0.04, 0.08), "color": SNOW, "amount": 9, "size": 0.035, "speed": 1.7, "spread": 70.0, "time": 0.45})
		m.sound(0.07, "egg_land", -11.0 + i, 0.75)
		m.also(0.09, 0.08, {"nod": -0.16})
	# breathes in...
	m.to(0.42, {"bend": -0.16, "sz": 0.02, "tilt": 0.0, "cock": 0.0, "turn": 0.0, "squash": 0.10, "nod": 0.14, "lift": 0.55, "fwd": 0.9})
	m.also(0.10, 0.2, {"shut": 1.0})
	m.wait(0.10)
	# ...and roars
	m.squeak = m.length + 0.06
	m.to(0.13, {"bend": 0.12, "nod": -0.62, "jaw": 1.3, "squash": 0.02, "lift": 0.85, "fwd": 1.25}, PenguinMove.OUT)
	for i in 6:
		var side := 1.0 if i % 2 == 0 else -1.0
		m.to(0.06, {"turn": 0.09 * side, "sx": 0.012 * side, "lift_l": 0.85 + 0.12 * side, "lift_r": 0.85 - 0.12 * side}, PenguinMove.LINEAR)
	m.to(0.12, {"jaw": 0.0, "nod": -0.05, "turn": 0.0, "sx": 0.0, "bend": 0.04})
	m.also(0.02, 0.05, {"shut": 0.0})
	# did everybody hear that?
	m.to(0.13, {"turn": 0.50, "cock": 0.10})
	m.wait(0.08)
	m.to(0.17, {"turn": -0.50, "cock": -0.10})
	m.wait(0.06)
	m.to(0.28, {"turn": 0.0, "cock": 0.0, "bend": -0.17, "nod": -0.20, "squash": 0.10, "lift": 0.35, "fwd": -0.75, "joy": 1.0, "feet_x": 0.02}, PenguinMove.BACK)
	m.wait(0.35)
	m.rest(0.34, PenguinMove.BACK)


## Holds its nose, bounces on an invisible board and flops on its swim ring like on a ball. Then the snorkel spouts.
static func _belly_flop(m: PenguinMove, size: float, body: Vector3) -> void:
	var down := PenguinTricks.lying(body, 1.42) + 0.17  # lies on the ring
	var back := -body.y * 0.95  # the middle of the body stays where the feet were
	m.to(0.30, {"lift_r": 1.25, "fwd_r": 2.05, "nod": 0.10, "reach": 0.03, "squash": 0.05, "lift_l": 0.4})
	m.also(0.20, 0.10, {"shut": 1.0})
	for i in 2:
		m.to(0.13, {"squash": -0.14, "feet_p": 0.0, "lift_l": 0.15}, PenguinMove.OUT)
		m.to(0.12, {"y": 0.10 * size, "squash": 0.06, "feet_p": 0.4, "lift_l": 0.8}, PenguinMove.OUT)
		m.to(0.11, {"y": 0.0, "feet_p": 0.0}, PenguinMove.IN)
		m.sound(0.09, "boing", -16.0 + 2.0 * i, 1.35)
	m.to(0.17, {"squash": -0.24, "bend": 0.16, "sz": -0.05, "lift_l": -0.05}, PenguinMove.OUT)
	m.sound(0.14, "jump", -9.0, 0.95)
	# up, turning over in the air
	m.to(0.27, {"y": 0.95 * size, "z": back * 0.35, "pitch": 0.45, "squash": 0.12, "bend": 0.0, "sz": 0.0}, PenguinMove.OUT)
	m.also(0.05, 0.20, {"lift": 1.15, "fwd": 0.0, "reach": 0.0, "nod": -0.35, "feet_p": 0.9})
	m.to(0.24, {"y": down, "z": back, "pitch": 1.42, "squash": 0.0}, PenguinMove.IN)
	m.also(0.05, 0.19, {"nod": -0.95, "jaw": 0.8})
	m.puff(0.23, {"at": Vector3(0, 0.12, 0.0), "color": WATER, "amount": 34, "size": 0.05, "speed": 4.2, "spread": 62.0, "time": 0.8})
	m.sound(0.20, "splash", -8.0)
	m.also(0.24, 0.07, {"squash": -0.14, "lift": 0.75})
	m.also(0.22, 0.05, {"shut": 0.0, "joy": 1.0})
	m.wait(0.07)
	for high: float in [0.36, 0.17]:
		m.to(0.10 + 0.22 * high, {"y": down + high * size, "squash": 0.07, "pitch": 1.30, "lift": 1.2}, PenguinMove.OUT)
		m.sound(0.0, "boing", -12.0 - 10.0 * (0.36 - high), 0.85 + (0.36 - high))
		m.also(0.0, 0.16, {"jaw": 0.8, "feet_p": 1.35})
		m.to(0.09 + 0.20 * high, {"y": down, "pitch": 1.42, "lift": 0.8, "feet_p": 0.85}, PenguinMove.IN)
		m.also(0.07 + 0.20 * high, 0.07, {"squash": -0.20 * (0.4 + high)})
		m.wait(0.05)
	m.to(0.18, {"squash": 0.03, "jaw": 0.0, "lift": 1.0, "nod": -1.0}, PenguinMove.BACK)
	# thar she blows
	m.also(0.0, 0.01, {"joy": 0.0})
	m.also(0.02, 0.05, {"shut": 1.0})
	m.sound(0.12, "bubbles", -9.0, 1.2)
	m.to(0.12, {"squash": 0.08, "nod": -1.08})
	for i in 5:
		m.puff(0.05 + 0.09 * i, {"from": "Head", "at": Vector3(0.43, 0.54, -0.09), "color": WATER if i % 2 == 0 else SNOW, "amount": 11, "size": 0.036, "speed": 3.6,
			"spread": 13.0, "time": 0.75, "way": Vector3(0.05, 1.0, 0.0)})
	m.to(0.12, {"squash": -0.06, "nod": -0.95})
	m.also(0.10, 0.05, {"shut": 0.0, "joy": 1.0})
	m.to(0.30, {"squash": 0.02, "lift_l": 1.25, "lift_r": 0.8, "feet_p": 1.3})
	# one push and it stands again
	m.to(0.10, {"squash": -0.10, "lift": 0.4}, PenguinMove.OUT)
	m.to(0.17, {"y": down + 0.24 * size, "pitch": 0.75, "z": back * 0.5, "squash": 0.08, "lift": 1.2, "nod": -0.4}, PenguinMove.OUT)
	m.to(0.18, {"y": 0.0, "pitch": -0.04, "z": 0.0, "feet_p": 0.0, "nod": 0.0}, PenguinMove.IN)
	m.to(0.09, {"squash": -0.16, "pitch": 0.0, "lift": 0.5}, PenguinMove.OUT)
	m.rest(0.32, PenguinMove.ELASTIC)


## A real dragon: three breaths, each deeper, a river of fire... a small burp, very embarrassing... and nobody saw anything.
## The channel "flame" stretches its leather wings.
static func _fire(m: PenguinMove, size: float) -> void:
	for i in 3:
		var deep := (i + 1) / 3.0
		m.to(0.24 + 0.07 * i, {"squash": 0.05 + 0.10 * deep, "bend": -0.05 - 0.15 * deep, "nod": -0.05 - 0.28 * deep,
			"lift": 0.2 + 0.55 * deep, "fwd": -0.5 * deep, "flame": 0.55 * deep})
		if i == 2:
			m.also(0.06, 0.28, {"y": 0.05 * size, "feet_p": 0.62})
			m.also(0.0, 0.1, {"shut": 1.0})
			m.sound(0.0, "rise", -12.0, 1.1)
		else:
			m.to(0.13, {"squash": 0.0 + 0.04 * i, "bend": 0.02, "nod": 0.08, "lift": 0.2, "flame": 0.1 * i})
	for i in 4:  # it is full up to the horns
		m.to(0.05, {"tilt": 0.03 if i % 2 == 0 else -0.03, "flame": 0.75 if i % 2 == 0 else 0.5}, PenguinMove.LINEAR)
	m.to(0.10, {"y": 0.0, "feet_p": 0.0, "tilt": 0.0, "bend": 0.24, "sz": -0.07, "nod": -0.52, "jaw": 1.3, "squash": -0.05, "lift": 1.05, "fwd": -0.7}, PenguinMove.OUT)
	m.also(0.0, 0.06, {"shut": 0.0, "flame": 0.9})
	m.sound(0.0, "rocket", -7.0, 0.85)
	m.sound(0.0, "cannon", -15.0, 0.8)
	var ticks := 11
	for i in ticks:
		var t := float(i) / (ticks - 1)
		var power := 1.0 - 0.45 * t * t
		var sweep := 0.30 * sin(t * TAU)
		for k in 3:
			m.puff(0.05 + 0.095 * i + 0.012 * k, {"from": "Jaw", "at": [Vector3(0, 0.20, 0.32), Vector3(0, 0.09, 0.20), Vector3(0, 0.02, 0.10)][k],
				"color": FIRE[k], "amount": [9, 12, 12][k], "size": [0.095, 0.100, 0.078][k] * size * power,
				"speed": [4.6, 5.2, 5.6][k] * power, "spread": [21.0, 13.0, 8.0][k], "time": [0.68, 0.60, 0.50][k], "way": Vector3(sweep, 0.72, 1.0), "fall": 3.2})
	for i in 5:
		var side := 1.0 if i % 2 == 0 else -1.0
		m.to(0.21, {"turn": 0.24 * sin((i + 1) * 0.2 * TAU), "sz": -0.07 - 0.015 * side, "squash": -0.05 - 0.035 * i / 4.0, "flame": 0.9 if side < 0.0 else 0.45,
			"lift": 1.05 + 0.10 * side, "jaw": 1.3 if i < 4 else 0.9})
	m.to(0.14, {"jaw": 0.0, "nod": 0.05, "bend": 0.06, "sz": 0.0, "turn": 0.0, "squash": -0.05, "lift": 0.2, "fwd": 0.0, "flame": -0.15})
	m.wait(0.13)
	# hic!
	m.squeak = m.length + 0.02
	m.to(0.07, {"y": 0.06 * size, "squash": 0.09, "nod": -0.24, "jaw": 0.75, "lift": 0.45, "flame": 0.35}, PenguinMove.OUT)
	m.puff(0.03, {"from": "Jaw", "at": Vector3(0, 0.04, 0.20), "color": Color("#8d9099"), "amount": 7,
		"size": 0.085 * size, "speed": 0.9, "spread": 28.0, "time": 1.1, "way": Vector3(0, 0.8, 0.6), "fall": 0.9})
	m.to(0.08, {"y": 0.0, "squash": -0.05, "jaw": 0.0, "nod": 0.0}, PenguinMove.IN)
	# oops: both wings before the beak
	m.to(0.17, {"lift": 1.32, "fwd": 2.0, "nod": 0.20, "bend": 0.05, "squash": -0.08, "flame": -0.55}, PenguinMove.OUT)
	m.to(0.13, {"turn": 0.32, "cock": 0.10})
	m.to(0.18, {"turn": -0.32, "cock": -0.10, "joy": 1.0})
	# nobody saw it: the king of all dragons
	m.to(0.12, {"turn": 0.0, "cock": 0.0, "squash": -0.12, "lift": 0.2, "fwd": 0.6, "nod": 0.15}, PenguinMove.OUT)
	m.also(0.05, 0.05, {"joy": 0.0})
	m.to(0.22, {"squash": 0.11, "bend": -0.16, "nod": -0.26, "lift": 1.15, "fwd": -0.25, "flame": 1.0}, PenguinMove.BACK)
	m.sound(0.0, "success", -12.0, 0.8)
	for side: float in [-1.0, 1.0]:
		m.puff(0.06, {"from": "Body", "at": Vector3(0.62 * side, 0.45, -0.3), "color": Color("#ffd75e"), "amount": 12,
			"size": 0.032, "speed": 2.6, "spread": 42.0, "time": 0.8, "fall": -3.5})
	m.to(0.12, {"flame": 0.7})
	m.to(0.12, {"flame": 1.0})
	m.rest(0.36, PenguinMove.BACK)


## Kyubi sits up and sings to the moon, then his bottom wags and he goes after his own tail.
static func _howl(m: PenguinMove, size: float) -> void:
	m.to(0.30, {"squash": -0.13, "lift": 0.25, "fwd": 1.45, "nod": 0.12, "feet_x": 0.03, "feet_p": -0.12}, PenguinMove.BACK)
	m.to(0.14, {"nod": 0.22, "squash": -0.16})
	m.to(0.42, {"bend": -0.24, "sz": 0.05, "nod": -0.72, "squash": 0.10, "lift": 0.35, "fwd": -0.55, "feet_p": 0.0})
	m.also(0.05, 0.10, {"shut": 1.0})
	m.also(0.10, 0.25, {"jaw": 0.55})
	m.sound(0.12, "coo", -5.0, 0.72)
	for i in 3:
		var side := 1.0 if i % 2 == 0 else -1.0
		m.to(0.24, {"cock": 0.13 * side, "tilt": 0.05 * side, "nod": -0.80 + 0.10 * (i % 2), "jaw": 0.85 if i % 2 == 0 else 0.55, "squash": 0.12 if i % 2 == 0 else 0.07})
		if i == 1:
			m.sound(0.0, "coo", -7.0, 0.86)
	m.to(0.22, {"bend": 0.12, "sz": -0.04, "nod": -0.14, "squash": -0.08, "cock": 0.0, "tilt": 0.0, "jaw": 0.6, "lift": 0.55, "fwd": -0.2})
	m.also(0.10, 0.05, {"shut": 0.0, "joy": 1.0})
	# the whole bottom wags
	for i in 8:
		var side := 1.0 if i % 2 == 0 else -1.0
		m.to(0.085, {"sx": 0.075 * side * size, "tilt": 0.11 * side, "twist": 0.20 * side, "jaw": 0.75 if i % 4 < 2 else 0.4})
		m.also(0.0, 0.085, {"cock": -0.12 * side, "turn": -0.16 * side, "ry" if side > 0.0 else "ly": 0.035, "ly" if side > 0.0 else "ry": 0.0})
	# what is that behind me?
	m.to(0.20, {"sx": 0.0, "tilt": 0.0, "twist": 0.32, "turn": 1.25, "cock": 0.0, "nod": 0.18, "bend": 0.08, "jaw": 0.0, "feet_y": 0.0, "feet_x": 0.0})
	m.also(0.02, 0.05, {"joy": 0.0})
	m.wait(0.14)
	m.to(0.86, {"yaw": TAU})
	m.also(0.0, 0.15, {"lift": 1.05, "bend": 0.16, "tilt": -0.12, "jaw": 0.5})
	m.also(0.05, 0.05, {"joy": 1.0})
	for i in 6:
		m.also(0.14 * i, 0.07, {"y": 0.075 * size, "ry" if i % 2 == 0 else "ly": 0.08 * size, "squash": 0.04}, PenguinMove.OUT)
		m.also(0.14 * i + 0.07, 0.07, {"y": 0.0, "ry" if i % 2 == 0 else "ly": 0.0, "squash": -0.05}, PenguinMove.IN)
		m.puff(0.14 * i + 0.12, {"color": SNOW, "amount": 5, "size": 0.03, "speed": 1.4, "spread": 75.0, "time": 0.4})
	# not caught, but what fun
	m.to(0.18, {"twist": 0.0, "turn": 0.0, "bend": -0.12, "tilt": 0.0, "nod": -0.24, "squash": 0.08, "lift": 0.85, "jaw": 0.8}, PenguinMove.BACK)
	for i in 4:
		var side := 1.0 if i % 2 == 0 else -1.0
		m.to(0.08, {"sx": 0.05 * side * size, "tilt": 0.07 * side, "cock": -0.10 * side})
	m.rest(0.32, PenguinMove.BACK)
