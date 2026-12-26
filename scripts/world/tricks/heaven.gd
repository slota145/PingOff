extends RefCounted
## Signature tricks of: angel, devil, knight.

## The visor of the knight is shut (channel "flame"; LIFT in tools/blender/species/heaven.py).
const SHUT := 0.92


## Fills the trick of this species; false = not one of this family. size = 1 for a penguin as tall as Kaniek.
static func make(m: PenguinMove, species: String, size: float, _body: Vector3) -> bool:
	match species:
		"angel": _heaven(m, size)
		"devil": _pepper(m, size)
		"knight": _duel(m, size)
		_: return false
	return true


## The angel floats up like in a holy picture... a feather tickles it, ACHOO! Down it comes, and the halo slides onto its head.
static func _heaven(m: PenguinMove, size: float) -> void:
	m.to(0.20, {"squash": -0.12, "flame": -0.45, "nod": 0.15, "lift": 0.1}, PenguinMove.OUT)
	m.sound(0.10, "choir", -11.0, 1.15)
	m.also(0.05, 0.25, {"fwd": 1.95, "lift": 0.42})
	for i in 5:  # up with every beat of the wings
		m.to(0.13, {"flame": 0.65, "y": (0.09 * i + 0.03) * size, "squash": -0.03}, PenguinMove.OUT)
		m.to(0.13, {"flame": -0.40, "y": (0.09 * i + 0.13) * size, "squash": 0.06, "feet_p": 0.75}, PenguinMove.OUT)
		if i == 0:
			m.also(0.0, 0.2, {"shut": 1.0, "nod": -0.22, "tilt": 0.0})
		m.also(0.0, 0.25, {"cock": 0.10 if i % 2 == 0 else -0.10, "sx": 0.02 * (1 if i % 2 == 0 else -1)})
		m.puff(0.0, {"from": "Head", "at": Vector3(0, 0.45, 0), "color": Color("#ffe9a0") if i % 2 == 0 else Color("#ffffff"), "amount": 9, "size": 0.026, "speed": 1.5, "spread": 180.0, "time": 1.0, "fall": -0.8})
	# aah... aaah...
	m.to(0.22, {"flame": 0.35, "nod": -0.42, "jaw": 0.7, "bend": -0.12, "shut": 0.0, "cock": 0.0, "sx": 0.0, "squash": 0.08}, PenguinMove.OUT)
	m.puff(0.0, {"from": "Head", "at": Vector3(0.05, 0.5, 0.35), "color": Color("#ffffff"), "amount": 2, "size": 0.05, "speed": 0.3, "spread": 60.0, "time": 0.9, "way": Vector3.DOWN, "fall": -0.5})
	m.to(0.10, {"nod": -0.32, "jaw": 0.4})
	m.to(0.18, {"nod": -0.52, "jaw": 1.1, "shut": 1.0, "bend": -0.18, "squash": 0.12, "flame": 0.75, "fwd": 0.9, "lift": 0.9}, PenguinMove.OUT)
	# CHOO!
	m.squeak = m.length
	m.to(0.07, {"nod": 0.55, "jaw": 0.9, "bend": 0.38, "squash": -0.14, "flame": -0.75, "z": -0.10 * size, "fwd": -0.7, "lift": 0.7, "feet_p": 0.0, "feet_z": 0.10 * size}, PenguinMove.IN)
	m.sound(0.0, "poof", -7.0, 1.2)
	for cloud: Array in [["#ffffff", 22, 0.055, 3.2], ["#e6ecfb", 16, 0.045, 2.4], ["#fff3c4", 8, 0.03, 3.8]]:
		m.puff(0.0, {"from": "Body", "at": Vector3(0, 0.25, -0.2), "color": Color(str(cloud[0])), "amount": cloud[1], "size": cloud[2], "speed": cloud[3], "spread": 180.0, "time": 1.7, "fall": -1.1})
	m.to(0.17, {"y": 0.0}, PenguinMove.IN)
	m.sound(0.17, "egg_land", -11.0, 1.2)
	m.to(0.09, {"squash": -0.26, "nod": 0.20, "bend": 0.05, "lift": 1.1, "fwd": 0.0, "feet_x": 0.06 * size, "feet_z": 0.0, "jaw": 0.3, "z": -0.13 * size}, PenguinMove.OUT)
	# the halo comes last: plonk
	m.also(0.10, 0.12, {"flame": -0.68}, PenguinMove.IN)
	m.sound(0.20, "bell", -12.0, 1.3)
	m.to(0.22, {"squash": 0.0, "lift": 0.12, "jaw": 0.0, "feet_x": 0.0, "shut": 0.0, "nod": 0.05}, PenguinMove.BACK)
	m.to(0.14, {"nod": -0.26, "turn": 0.22})  # is it up there?
	m.wait(0.16)
	m.to(0.18, {"turn": -0.22})
	m.wait(0.10)
	# hop! and it floats again. Nobody has seen anything.
	m.to(0.13, {"turn": 0.0, "squash": -0.14, "nod": 0.12}, PenguinMove.OUT)
	m.to(0.14, {"y": 0.13 * size, "squash": 0.08, "flame": 0.55, "nod": -0.10, "joy": 1.0, "fwd": 1.9, "lift": 0.35, "z": 0.0}, PenguinMove.OUT)
	m.sound(0.05, "star_ready", -14.0, 1.2)
	m.to(0.12, {"y": 0.0, "flame": 0.0}, PenguinMove.IN)
	m.to(0.12, {"squash": -0.07, "cock": 0.20, "tilt": 0.05}, PenguinMove.OUT)
	m.to(0.12, {"squash": 0.0, "flame": 0.22})
	m.wait(0.30)
	m.rest(0.26)


## The imp has pinched a chili pepper. One bite... two bites... and now it wants to be a dragon. Hot, hot, hot!
static func _pepper(m: PenguinMove, size: float) -> void:
	# has anybody seen it?
	m.to(0.14, {"squash": -0.14, "bend": 0.10, "fwd": 1.75, "lift": 0.35, "turn": 0.65, "flame": -0.35}, PenguinMove.OUT)
	m.wait(0.10)
	m.to(0.18, {"turn": -0.65, "cock": 0.08})
	m.wait(0.10)
	for i in 4:  # hee hee hee
		m.to(0.055, {"squash": -0.05, "turn": 0.0, "joy": 1.0, "jaw": 0.4, "flame": 0.35, "cock": 0.0}, PenguinMove.OUT)
		m.to(0.055, {"squash": -0.14, "jaw": 0.1, "flame": -0.15})
	# om nom
	for i in 2:
		m.to(0.10, {"jaw": 1.2, "nod": -0.20, "joy": 0.0, "fwd": 1.95, "lift": 0.75, "squash": 0.02}, PenguinMove.OUT)
		m.to(0.07, {"jaw": 0.0, "nod": 0.12, "squash": -0.06}, PenguinMove.IN)
		m.sound(0.05, "munch", -10.0, 1.25)
		m.puff(0.05, {"from": "Jaw", "at": Vector3(0, 0, 0.12), "color": Color("#f0312c"), "amount": 7, "size": 0.026, "speed": 1.5, "spread": 60.0, "time": 0.5, "way": Vector3(0, 0.4, 1)})
	m.to(0.12, {"lift": 0.1, "fwd": 0.3, "bend": 0.0, "nod": 0.0, "flame": 0.0})
	m.wait(0.14)
	# oh.
	m.to(0.06, {"squash": 0.10, "nod": -0.08, "lift": 0.25})
	m.sound(0.0, "whistle", -15.0, 1.5)
	for i in 9:  # it boils from below
		var side := 1.0 if i % 2 == 0 else -1.0
		m.to(0.05, {"sx": 0.02 * side, "tilt": 0.03 * side, "squash": 0.10 - 0.030 * i, "lift": 0.25 + 0.04 * i, "flame": 0.25 * side, "shut": 1.0 if i > 4 else 0.0})
		if i % 3 == 2:
			for ear: float in [-1.0, 1.0]:
				m.puff(0.0, {"from": "Head", "at": Vector3(0.30 * ear, 0.10, 0), "color": Color("#f4f6fb"), "amount": 9, "size": 0.05, "speed": 2.2, "spread": 16.0, "time": 0.6, "way": Vector3(ear, 0.5, 0), "fall": 1.0})
	# FWOOOSH: it flies backwards
	m.sound(0.0, "fire", -9.0, 1.3)
	m.to(0.07, {"bend": 0.22, "nod": -0.12, "jaw": 1.3, "squash": 0.06, "lift": 1.3, "fwd": -0.8, "flame": 0.85, "sx": 0.0, "tilt": 0.0, "shut": 0.0}, PenguinMove.OUT)
	for i in 7:
		m.to(0.055, {"z": -0.055 * (i + 1) * size, "turn": 0.10 * (1 if i % 2 == 0 else -1), "squash": 0.06 - 0.03 * (i % 2)}, PenguinMove.LINEAR)
		for fire: Array in [["#ff7a1f", 0.085, 3.8], ["#ffd23f", 0.055, 4.4], ["#f0312c", 0.06, 3.2]]:
			m.puff(0.0, {"from": "Jaw", "at": Vector3(0, 0, 0.16), "color": Color(str(fire[0])), "amount": 7, "size": fire[1], "speed": fire[2], "spread": 13.0, "time": 0.45, "way": Vector3(0, 0.18, 1), "fall": 1.5})
	# hot feet, hot beak
	m.to(0.08, {"bend": 0.0, "jaw": 0.8, "turn": 0.0})
	m.sound(0.0, "sizzle", -14.0, 1.3)
	for i in 6:
		var right := i % 2 == 0
		m.to(0.065, {"ry" if right else "ly": 0.14 * size, "y": 0.05 * size, "tilt": 0.12 if right else -0.12, "fwd": 1.7, "lift_r" if right else "lift_l": 0.95, "lift_l" if right else "lift_r": 0.45,
			"z": (-0.385 + 0.064 * (i + 1)) * size, "flame": 0.6}, PenguinMove.OUT)
		m.to(0.065, {"ry": 0.0, "ly": 0.0, "y": 0.0, "flame": -0.3}, PenguinMove.IN)
	# phew: a ring of smoke. Who, me?
	m.to(0.14, {"tilt": 0.0, "lift": 0.3, "fwd": 0.4, "squash": -0.10, "nod": 0.05, "jaw": 0.5, "z": 0.0, "flame": 0.0})
	m.sound(0.05, "poof", -13.0, 1.4)
	m.puff(0.05, {"from": "Jaw", "at": Vector3(0, 0, 0.12), "color": Color("#d9dde6"), "amount": 12, "size": 0.06, "speed": 0.8, "spread": 25.0, "time": 1.0, "way": Vector3(0, 0.8, 0.6), "fall": 0.9})
	m.to(0.18, {"squash": 0.07, "bend": -0.10, "nod": -0.08, "cock": 0.16, "jaw": 0.0, "joy": 1.0, "lift": 0.55, "fwd": -0.4, "flame": 0.70}, PenguinMove.BACK)
	m.wait(0.42)
	m.rest(0.26)


## A knightly bow - CLAP, down goes the visor. Who has put out the light? DONG!
static func _duel(m: PenguinMove, size: float) -> void:
	m.to(0.18, {"squash": 0.07, "bend": -0.10, "nod": -0.10, "lift_l": 1.5, "fwd_l": 0.9}, PenguinMove.BACK)
	m.sound(0.0, "horn", -15.0, 1.5)
	m.wait(0.16)
	m.to(0.22, {"bend": 0.36, "nod": 0.26, "sz": -0.05 * size, "lift_l": 0.55, "fwd_l": 1.7, "squash": -0.03, "lz": -0.06 * size})
	m.also(0.20, 0.09, {"flame": SHUT}, PenguinMove.IN)
	m.sound(0.28, "chest", -9.0, 1.7)
	m.wait(0.12)
	m.to(0.12, {"bend": -0.06, "nod": 0.0, "sz": 0.0, "lift": 0.85, "fwd_l": 0.0, "lz": 0.0, "squash": 0.06, "y": 0.05 * size}, PenguinMove.OUT)
	m.also(0.0, 0.05, {"flame": SHUT - 0.12})
	m.also(0.05, 0.07, {"flame": SHUT})
	m.to(0.08, {"y": 0.0, "squash": -0.06, "bend": 0.0})
	# it feels its way in the dark
	for i in 4:
		var right := i % 2 == 0
		m.to(0.10, {"ry" if right else "ly": 0.09 * size, "tilt": 0.10 if right else -0.10, "turn": 0.5 if right else -0.5, "fwd_l": 1.3 if right else 0.8, "lift_l": 0.7 if right else 1.0, "z": 0.035 * i * size,
			"yaw": 0.14 if right else -0.14}, PenguinMove.OUT)
		m.to(0.08, {"ry": 0.0, "ly": 0.0}, PenguinMove.IN)
	# aha, there is somebody! The shield comes round...
	m.to(0.16, {"turn": 0.0, "tilt": 0.0, "yaw": 0.0, "squash": -0.08, "bend": -0.12, "lift_l": 0.4, "fwd_l": -0.5, "fwd_r": 0.6, "lift_r": 0.6}, PenguinMove.OUT)
	m.to(0.15, {"fwd_r": 2.05, "lift_r": 0.72, "grip": 0.85, "bend": 0.06}, PenguinMove.IN)
	# ...DONG: he has knocked at his own helmet
	m.sound(0.14, "dong", -8.0, 1.5)
	m.puff(0.15, {"from": "Head", "at": Vector3(0.1, 0.10, 0.55), "color": Color("#ffe27a"), "amount": 14, "size": 0.035, "speed": 3.0, "spread": 180.0, "time": 0.5, "fall": -3.0})
	m.to(0.06, {"bend": -0.22, "nod": -0.20, "z": -0.04 * size, "squash": -0.10, "fwd_r": 1.2}, PenguinMove.OUT)
	for i in 9:  # everything rings
		var k := (1.0 if i % 2 == 0 else -1.0) * (1.0 - i / 9.0)
		m.to(0.045, {"sx": 0.035 * k, "turn": 0.30 * k, "cock": 0.10 * k, "flame": SHUT - 0.12 * absf(k), "tilt": 0.05 * k, "bend": -0.22 + 0.024 * i, "nod": -0.20 + 0.02 * i})
	# the visor springs open; stars before the eyes
	m.to(0.14, {"flame": -0.12, "sx": 0.0, "turn": 0.0, "cock": 0.0, "tilt": 0.0, "bend": 0.0, "nod": 0.0, "squash": 0.04, "jaw": 0.5, "fwd_r": 0.3, "lift_r": 0.3, "grip": 0.0}, PenguinMove.BACK)
	m.sound(0.0, "boing", -12.0, 1.3)
	m.also(0.10, 0.10, {"flame": 0.0})
	m.to(0.18, {"cock": 0.24, "tilt": 0.08, "shut": 1.0, "sx": 0.03})
	m.to(0.20, {"cock": -0.20, "tilt": -0.08, "sx": -0.03, "shut": 0.0, "jaw": 0.2})
	# victory, of course
	m.to(0.12, {"cock": 0.0, "tilt": 0.0, "sx": 0.0, "squash": -0.12, "nod": 0.10, "jaw": 0.0}, PenguinMove.OUT)
	m.sound(0.05, "success", -13.0)
	m.to(0.20, {"squash": 0.10, "bend": -0.12, "nod": -0.12, "lift_r": 1.45, "fwd_r": 0.35, "lift_l": 0.35, "fwd_l": 1.5, "joy": 1.0, "z": 0.0, "feet_x": 0.05 * size}, PenguinMove.BACK)
	m.wait(0.42)
	m.rest(0.28)
