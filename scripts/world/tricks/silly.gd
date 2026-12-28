extends RefCounted
## Signature tricks of: fijap (a washing machine), banana, catfish.

const FOAM := Color("#f2fbff")
const SOAP := Color("#a9dff8")


## Fills the trick of this species; false = not one of this family. size = 1 for a penguin as tall as Kaniek.
static func make(m: PenguinMove, species: String, size: float, body: Vector3) -> bool:
	match species:
		"fijap": _spin_cycle(m, size)
		"banana": _peel(m, size, body)
		"catfish": _own_tail(m, size)
		_: return false
	return true


## Presses its own button, washes faster and faster, hops across the floor on spin cycle... ding! And where is the other sock?
static func _spin_cycle(m: PenguinMove, size: float) -> void:
	# click
	m.to(0.22, {"nod": 0.24, "turn": -0.10, "lift_r": 0.75, "fwd_r": 1.9, "squash": -0.03})
	m.to(0.10, {"fwd_r": 2.25, "lift_r": 0.95, "squash": -0.08}, PenguinMove.OUT)
	m.sound(0.05, "click", -7.0, 0.9)
	m.to(0.16, {"fwd_r": 0.0, "lift": 0.10, "nod": 0.0, "turn": 0.0, "squash": 0.03}, PenguinMove.BACK)
	m.sound(0.02, "washer", -9.0, 1.0)
	m.also(0.0, 1.75, {"spin": TAU * 9.0}, PenguinMove.IN)
	# a hum in the belly that grows, until the whole box hops over the floor
	const BEATS := 22
	for i in BEATS:
		var side := 1.0 if i % 2 == 0 else -1.0
		var power := pow((i + 1.0) / BEATS, 1.5)
		var walk := 0.40 * sin(TAU * maxf(0.0, (i + 1.0) / BEATS - 0.36) / 0.64) * size if i < BEATS - 1 else 0.0
		m.to(lerpf(0.095, 0.060, power), {"x": walk, "roll": 0.135 * side * power, "y": 0.105 * size * power * (1.0 if i % 2 == 0 else 0.35), "twist": 0.10 * side * power,
			"squash": 0.05 * side * power - 0.02, "cock": -0.14 * side * power, "yaw": 0.20 * sin(i * 0.8) * power, "lift_l": 0.15 + 0.75 * power * (1.0 if side > 0.0 else 0.5),
			"lift_r": 0.15 + 0.75 * power * (1.0 if side < 0.0 else 0.5), "jaw": 0.55 * power})
		if i == 9:
			m.sound(0.0, "washer", -8.0, 1.35)
		if i > 5 and i % 3 == 0:
			m.puff(0.0, {"from": "Head", "at": Vector3(0, 0.45, 0) * size, "color": FOAM if i % 2 == 0 else SOAP, "amount": 5 + i / 3, "size": 0.035 + 0.001 * i, "speed": 1.6 + 0.08 * i,
				"spread": 70.0, "time": 0.7, "fall": -2.0})
			m.sound(0.0, "bubble_pop", -14.0, 0.9 + 0.02 * i)
	# stands stock still: ding!
	m.to(0.08, {"x": 0.0, "y": 0.0, "roll": 0.0, "yaw": 0.0, "twist": 0.0, "cock": 0.0, "squash": -0.17, "lift": 0.0, "jaw": 0.0, "shut": 1.0}, PenguinMove.OUT)
	m.to(0.14, {"squash": 0.06, "shut": 0.0}, PenguinMove.BACK)
	m.sound(0.02, "bell", -7.0, 1.5)
	m.wait(0.12)
	# the door gives way: foam everywhere, and a sock
	m.also(0.24, 0.02, {"prop": 2.0}, PenguinMove.LINEAR)
	m.to(0.09, {"squash": -0.10, "bend": -0.20, "sz": -0.05, "lift": 1.45, "jaw": 1.0, "feet_p": -0.25}, PenguinMove.OUT)
	m.sound(0.0, "plop", -6.0, 0.8)
	for i in 3:
		m.puff(0.02 + 0.05 * i, {"at": Vector3(0, 0.48, 0.55) * size, "color": [FOAM, SOAP, Color.WHITE][i], "amount": 18, "size": 0.075 - 0.012 * i, "speed": 3.4 - 0.5 * i, "spread": 62.0,
			"way": Vector3(0, 0.55, 1), "time": 0.95, "fall": -4.5})
	m.also(0.07, 0.01, {"prop": 3.0}, PenguinMove.LINEAR)
	m.also(0.19, 0.01, {"prop": 1.0}, PenguinMove.LINEAR)
	m.wait(0.10)
	m.to(0.12, {"nod": 0.16, "squash": -0.06, "bend": 0.05, "sz": 0.0, "lift": 0.35, "jaw": 0.0, "feet_p": 0.0}, PenguinMove.OUT)
	m.sound(0.0, "snow_flop", -10.0, 1.5)
	# dizzy: the head goes round, the feet do not know where
	for i in 6:
		var turn := TAU * i / 5.0
		m.to(0.105, {"cock": 0.26 * sin(turn), "nod": 0.10 + 0.14 * cos(turn), "sx": 0.055 * sin(turn), "tilt": -0.09 * sin(turn), "lift_l": 0.55 + 0.4 * sin(turn), "lift_r": 0.55 - 0.4 * sin(turn)},
			PenguinMove.LINEAR)
	# shakes it off and laughs
	m.to(0.08, {"turn": 0.42, "cock": 0.0, "nod": 0.0, "sx": 0.0, "tilt": 0.0, "shut": 1.0})
	m.to(0.08, {"turn": -0.42})
	m.puff(0.0, {"from": "Head", "at": Vector3(0, 0.30, 0.35) * size, "color": FOAM, "amount": 12, "size": 0.045, "speed": 2.2, "spread": 80.0, "time": 0.6})
	m.also(0.03, 0.01, {"prop": 0.0}, PenguinMove.LINEAR)
	m.to(0.12, {"turn": 0.0, "shut": 0.0, "joy": 1.0, "squash": 0.07, "lift": 1.25, "jaw": 0.5}, PenguinMove.BACK)
	m.wait(0.10)
	m.rest(0.30, PenguinMove.BACK)


## Pops out of its peel like a star... steps on it, whoops, a long slide on the belly, and up again: all planned!
static func _peel(m: PenguinMove, size: float, body: Vector3) -> void:
	# takes hold of the stem and pulls
	m.to(0.22, {"squash": -0.15, "lift": 1.75, "fwd": 0.45, "nod": 0.10, "shut": 1.0}, PenguinMove.OUT)
	for i in 3:
		m.to(0.055, {"sx": 0.02 if i % 2 == 0 else -0.02, "squash": -0.17})
	m.to(0.13, {"squash": 0.17, "sx": 0.0, "y": 0.22 * size, "lift": 1.1, "fwd": 0.0, "nod": -0.15, "shut": 0.0, "joy": 1.0, "jaw": 0.7, "feet_p": 0.5}, PenguinMove.OUT)
	m.also(0.0, 0.42, {"yaw": TAU}, PenguinMove.OUT)
	m.sound(0.0, "plop", -6.0, 1.2)
	m.puff(0.0, {"at": Vector3(0, 0.95, 0) * size, "color": Color("#ffd84a"), "amount": 16, "size": 0.05, "speed": 2.6, "spread": 85.0, "time": 0.7})
	m.to(0.15, {"y": 0.0, "feet_p": 0.0, "squash": -0.09}, PenguinMove.IN)
	m.also(0.10, 0.01, {"prop": 1.0}, PenguinMove.LINEAR)
	# how beautiful I am: a nose in the air, and one step ahead
	m.to(0.18, {"squash": 0.05, "lift": 0.35, "fwd": 1.4, "nod": -0.28, "jaw": 0.0, "bend": -0.08}, PenguinMove.BACK)
	m.wait(0.16)
	m.to(0.13, {"ry": 0.08, "rz": 0.06, "tilt": 0.05, "sx": 0.03})
	m.to(0.08, {"ry": 0.0, "tilt": 0.0, "sx": 0.0}, PenguinMove.IN)
	# whoops
	m.to(0.13, {"rz": 0.52 * size, "rp": -0.55, "ry": 0.10, "pitch": -0.42, "joy": 0.0, "jaw": 1.1, "lift": 1.6, "fwd": 0.0, "nod": 0.20, "bend": -0.16}, PenguinMove.OUT)
	m.sound(0.0, "slime_slip", -7.0, 1.2)
	for i in 4:
		var side := 1.0 if i % 2 == 0 else -1.0
		m.to(0.075, {"lift_l": 1.9 if side > 0.0 else 0.7, "lift_r": 0.7 if side > 0.0 else 1.9, "lz": 0.22 * side, "ly": 0.09, "pitch": -0.42 + 0.16 * (i + 1), "rz": 0.52 * size * (1.0 - 0.25 * (i + 1)),
			"tilt": 0.09 * side})
		if i == 1:
			m.also(0.0, 0.01, {"prop": 0.0}, PenguinMove.LINEAR)
	# belly first, and away over the ice
	m.to(0.16, {"pitch": 1.36, "y": PenguinTricks.lying(body, 1.36) + 0.02, "z": -0.10 * size, "bend": 0.0, "nod": -0.95, "tilt": 0.0, "lift": 0.9, "fwd": -0.35, "feet_y": 0.0, "lz": 0.0, "rz": 0.0,
		"rp": 0.0, "feet_p": 1.1}, PenguinMove.IN)
	m.sound(0.10, "belly_flop", -7.0, 1.2)
	m.puff(0.15, {"at": Vector3(0, 0.05, 0.5) * size, "color": Color("#f4fbff"), "amount": 20, "size": 0.055, "speed": 2.4, "spread": 75.0, "time": 0.6})
	m.to(0.08, {"squash": -0.10}, PenguinMove.OUT)
	m.to(0.62, {"z": 0.42 * size, "squash": 0.04, "joy": 1.0}, PenguinMove.OUT)
	m.sound(0.0, "slide", -11.0, 1.3)
	m.also(0.0, 0.22, {"roll": 0.12, "lift": 1.25})
	m.also(0.22, 0.24, {"roll": -0.10})
	m.also(0.46, 0.16, {"roll": 0.0})
	for i in 3:
		m.puff(0.10 + 0.14 * i, {"at": Vector3(0.22 * (1.0 if i % 2 == 0 else -1.0), 0.03, 0.5 + 0.12 * i) * size, "color": Color("#f4fbff"), "amount": 6, "size": 0.04, "speed": 1.4, "spread": 60.0, "time": 0.4})
	# up with a hop, back to its place... ta-dah
	m.to(0.30, {"pitch": 0.0, "z": 0.0, "nod": 0.0, "feet_p": 0.0, "lift": 0.4, "fwd": 0.0, "squash": 0.06}, PenguinMove.SMOOTH)
	m.also(0.0, 0.16, {"y": 0.34 * size}, PenguinMove.OUT)
	m.also(0.16, 0.14, {"y": 0.0}, PenguinMove.IN)
	m.to(0.09, {"squash": -0.17}, PenguinMove.OUT)
	m.to(0.22, {"squash": 0.09, "lift_r": 1.80, "fwd_r": 0.1, "lift_l": 0.50, "fwd_l": 1.0, "nod": -0.20, "turn": -0.25, "tilt": 0.08, "bend": -0.08, "lx": 0.05, "lp": -0.25, "jaw": 0.6}, PenguinMove.BACK)
	m.sound(0.05, "gold_ting", -10.0, 1.2)
	for i in 2:
		m.puff(0.08 + 0.10 * i, {"at": Vector3(-0.3 + 0.6 * i, 1.75, 0.1) * size, "color": Color("#ffe25a") if i == 0 else Color("#fff6cf"), "amount": 10, "size": 0.032, "speed": 1.8, "spread": 90.0,
			"time": 0.7, "fall": -2.0})
	m.wait(0.34)
	m.rest(0.34, PenguinMove.BACK)


## Washes its face with a paw, sees something orange behind itself, chases it round and round, and gets it. Purr...
static func _own_tail(m: PenguinMove, size: float) -> void:
	# lick, wipe, wipe
	m.to(0.20, {"squash": -0.07, "lift_r": 1.15, "fwd_r": 1.75, "nod": 0.20, "cock": -0.12, "shut": 1.0, "jaw": 0.35})
	for i in 3:
		m.to(0.13, {"lift_r": 1.75, "fwd_r": 1.55, "turn": 0.16, "cock": -0.24, "nod": 0.05, "jaw": 0.0})
		m.to(0.13, {"lift_r": 1.10, "fwd_r": 1.80, "turn": -0.04, "cock": -0.10, "nod": 0.24, "jaw": 0.3 if i < 2 else 0.0})
		m.sound(0.0, "brush", -16.0, 1.5 + 0.1 * i)
	# what was that?
	m.to(0.16, {"lift_r": 0.2, "fwd_r": 0.0, "shut": 0.0, "nod": -0.10, "cock": 0.0, "turn": 0.95, "twist": 0.35, "squash": 0.06}, PenguinMove.BACK)
	m.sound(0.02, "floe_catfish", -12.0, 1.35)
	m.wait(0.22)
	m.to(0.14, {"cock": 0.28}, PenguinMove.BACK)
	m.wait(0.08)
	# ready to pounce: the back end wiggles
	m.to(0.14, {"squash": -0.18, "bend": 0.14, "cock": 0.10, "lift": 0.45, "fwd": 0.6})
	for i in 4:
		m.to(0.065, {"tilt": 0.07 if i % 2 == 0 else -0.07, "sx": 0.03 if i % 2 == 0 else -0.03})
	# round and round
	m.to(0.08, {"tilt": 0.0, "sx": 0.0})
	m.also(0.0, 1.15, {"yaw": TAU * 3.0}, PenguinMove.SMOOTH)
	m.also(0.0, 0.16, {"tilt": 0.20, "bend": 0.20, "squash": 0.02, "lift_l": 1.35, "fwd_l": 0.7, "lift_r": 0.9, "fwd_r": -0.3, "turn": 0.85, "jaw": 0.7})
	m.sound(0.05, "flake_spin", -11.0, 1.2)
	m.wait(0.05)
	for i in 8:
		var step := 1.0 if i % 2 == 0 else 0.0
		m.to(0.125, {"y": 0.05 * size * step, "ly": 0.10 * step, "ry": 0.10 * (1.0 - step), "x": 0.12 * size * sin(TAU * (i + 1) / 8.0), "z": 0.12 * size * (cos(TAU * (i + 1) / 8.0) - 1.0)})
		if i % 2 == 0:
			m.puff(0.0, {"at": Vector3(0, 0.04, 0), "color": Color("#f4fbff"), "amount": 8, "size": 0.045, "speed": 1.7, "spread": 82.0, "time": 0.45})
	# got it! Sits down, amazed at itself
	m.to(0.13, {"x": 0.0, "z": 0.0, "y": 0.10 * size, "feet_y": 0.0, "tilt": 0.0, "bend": -0.05, "squash": 0.10, "lift": 1.3, "fwd": 0.2, "turn": 0.0, "cock": 0.0}, PenguinMove.OUT)
	m.also(0.12, 0.10, {"y": 0.0, "squash": -0.16, "feet_z": 0.10, "feet_p": -0.55, "feet_x": 0.03, "lift": 0.30, "fwd": 1.7, "jaw": 0.0}, PenguinMove.IN)
	m.sound(0.20, "bell", -13.0, 1.9)
	m.wait(0.12)
	# purrs
	m.to(0.16, {"joy": 1.0, "nod": 0.10, "cock": 0.20, "squash": -0.09}, PenguinMove.BACK)
	m.sound(0.0, "catfish_purr", -7.0)
	for i in 10:
		m.to(0.048, {"sx": 0.008 if i % 2 == 0 else -0.008, "cock": 0.20 - 0.036 * i, "lift": 0.30 + 0.05 * (i % 2)})
		if i % 4 == 0:
			m.puff(0.0, {"from": "Head", "at": Vector3(0.25 - 0.06 * i, 0.45, 0.15) * size, "color": Color("#ff8fae"), "amount": 4, "size": 0.04, "speed": 0.8, "spread": 40.0, "time": 0.9, "fall": 0.5})
	m.rest(0.34, PenguinMove.BACK)
