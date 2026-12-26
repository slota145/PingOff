extends RefCounted
## Signature tricks of: vampire, viking, bee.


## Fills the trick of this species; false = not one of this family. size = 1 for a penguin as tall as Kaniek.
static func make(m: PenguinMove, species: String, size: float, _body: Vector3) -> bool:
	match species:
		"vampire": _boo(m, size)
		"viking": _roar(m, size)
		"bee": _waggle(m, size)
		_: return false
	return true


## Sneaks up on tiptoe behind his cape, BOO! ... and falls asleep in the middle of being terrible.
static func _boo(m: PenguinMove, size: float) -> void:
	# both wings before the beak, only the eyes look over them
	m.to(0.28, {"fwd": 1.75, "lift": 1.05, "nod": 0.22, "squash": -0.10, "bend": 0.12}, PenguinMove.BACK)
	m.to(0.14, {"turn": 0.55})
	m.to(0.22, {"turn": -0.55})
	for i in 4:
		var right := i % 2 == 0
		var side := 1.0 if right else -1.0
		m.to(0.13, {"ry" if right else "ly": 0.13 * size, "rz" if right else "lz": 0.07 * size, "tilt": 0.10 * side, "squash": 0.02, "z": (0.03 + 0.045 * i) * size, "turn": 0.0}, PenguinMove.OUT)
		m.to(0.10, {"ry": 0.0, "ly": 0.0, "rz": 0.0, "lz": 0.0, "squash": -0.10, "tilt": 0.03 * side}, PenguinMove.IN)
		m.sound(0.06, "click", -20.0, 0.6 + 0.1 * i)
	m.to(0.16, {"squash": -0.24, "bend": 0.22, "nod": 0.10, "tilt": 0.0}, PenguinMove.OUT)
	# BOO!
	m.sound(0.0, "roar", -13.0, 1.9)
	m.sound(0.02, "poof", -10.0, 1.2)
	for bat: Array in [["#463c66", 0.075], ["#8a70c8", 0.055], ["#d8323a", 0.045]]:
		m.puff(0.02, {"from": "Body", "at": Vector3(0, 0.35, -0.3), "color": Color(str(bat[0])), "amount": 16, "size": bat[1], "speed": 3.6, "spread": 80.0, "time": 0.9, "fall": 1.5})
	m.to(0.12, {"y": 0.22 * size, "squash": 0.17, "bend": -0.10, "nod": -0.20, "lift": 1.85, "fwd": 0.15, "jaw": 1.2, "feet_p": 0.5}, PenguinMove.OUT)
	m.to(0.14, {"y": 0.0, "feet_p": 0.0, "squash": 0.10}, PenguinMove.IN)
	for i in 4:
		m.to(0.07, {"lift": 1.70 if i % 2 == 0 else 1.90, "cock": 0.06 if i % 2 == 0 else -0.06})
	# the terrible jaw stays open: a yawn
	m.to(0.32, {"shut": 1.0, "nod": -0.45, "lift": 1.25, "jaw": 1.3, "bend": -0.12, "cock": 0.0, "squash": 0.13})
	m.also(0.05, 0.3, {"twist": 0.10})
	m.wait(0.14)
	m.to(0.34, {"jaw": 0.0, "lift": 0.0, "fwd": 0.0, "nod": 0.42, "cock": 0.24, "bend": 0.08, "squash": -0.08, "tilt": 0.10, "twist": 0.0})
	m.sound(0.25, "bubbles", -18.0, 0.7)
	m.to(0.30, {"tilt": 0.24, "sx": -0.02 * size, "squash": -0.05})
	m.puff(0.05, {"from": "Head", "at": Vector3(0.1, 0.35, 0.1), "color": Color("#e9e2ff"), "amount": 4, "size": 0.06, "speed": 0.5, "spread": 20.0, "time": 0.9, "fall": 0.4})
	m.to(0.16, {"tilt": 0.42, "ly": 0.09 * size}, PenguinMove.IN)
	# hop! awake again, nothing happened
	m.to(0.12, {"tilt": -0.12, "ly": 0.0, "nod": -0.10, "cock": 0.0, "shut": 0.0, "squash": 0.10, "lift": 0.9, "sx": 0.0, "bend": 0.0}, PenguinMove.OUT)
	m.to(0.18, {"tilt": 0.0, "squash": 0.0, "lift": 0.25, "fwd": 0.9, "joy": 1.0, "nod": 0.12})
	m.wait(0.22)
	m.rest(0.28)


## Stamps, beats his chest, breathes in, and in... and the mighty roar is a tiny peep. He finds it the funniest of all.
static func _roar(m: PenguinMove, size: float) -> void:
	for i in 3:
		var right := i % 2 == 0
		var side := 1.0 if right else -1.0
		m.to(0.15, {"ry" if right else "ly": 0.20 * size, "tilt": 0.15 * side, "sx": -0.05 * side * size, "lift_l": 0.9, "lift_r": 0.9, "squash": 0.05, "nod": 0.08}, PenguinMove.OUT)
		m.to(0.08, {"ry": 0.0, "ly": 0.0, "tilt": 0.0, "sx": 0.0, "squash": -0.13}, PenguinMove.IN)
		m.sound(0.06, "egg_land", -11.0, 0.7 + 0.05 * i)
		m.puff(0.07, {"at": Vector3(0.22 * side, 0.03, 0.1), "color": Color("#eef6ff"), "amount": 12, "size": 0.06, "speed": 2.3, "spread": 80.0, "time": 0.5})
	for i in 4:  # the drum of a chest
		var right := i % 2 == 0
		m.to(0.085, {"fwd_r" if right else "fwd_l": 1.9, "lift_r" if right else "lift_l": 0.55, "fwd_l" if right else "fwd_r": 0.9, "lift_l" if right else "lift_r": 1.15,
			"squash": -0.04 if right else 0.03, "nod": -0.12, "twist": 0.10 if right else -0.10}, PenguinMove.OUT)
		m.sound(0.07, "dig", -13.0, 0.7 + 0.04 * i)
	# in goes the air
	m.sound(0.0, "rise", -15.0, 0.75)
	m.to(0.55, {"squash": 0.17, "bend": -0.24, "nod": -0.30, "lift": 0.75, "fwd": -0.5, "twist": 0.0, "jaw": 0.5}, PenguinMove.OUT)
	for i in 4:
		m.to(0.05, {"sx": 0.012 * (1.0 if i % 2 == 0 else -1.0) * size, "squash": 0.18 + 0.006 * i})
	m.squeak = m.length + 0.07
	m.to(0.12, {"squash": -0.14, "bend": 0.26, "nod": -0.12, "jaw": 0.35, "lift": 1.1, "fwd": 0.3, "sx": 0.0}, PenguinMove.OUT)
	m.puff(0.06, {"from": "Jaw", "at": Vector3(0, 0, 0.18), "color": Color("#ffffff"), "amount": 3, "size": 0.05, "speed": 0.8, "spread": 15.0, "time": 0.6, "way": Vector3(0, 0.3, 1), "fall": 0.0})
	m.wait(0.32)
	# was that me? He looks to both sides
	m.to(0.14, {"jaw": 0.0, "bend": 0.05, "squash": 0.0, "lift": 0.2, "fwd": 0.0, "turn": 0.6, "nod": 0.0}, PenguinMove.OUT)
	m.wait(0.14)
	m.to(0.18, {"turn": -0.6})
	m.wait(0.14)
	# ho ho ho: the whole belly laughs
	m.to(0.12, {"turn": 0.0, "joy": 1.0, "jaw": 0.8, "bend": -0.12, "nod": -0.2, "fwd": 1.45, "lift": 0.35})
	m.sound(0.0, "quack_2", -9.0, 0.62)
	for i in 6:
		var up := i % 2 == 0
		m.to(0.09, {"squash": 0.06 if up else -0.09, "nod": -0.24 if up else -0.08, "jaw": 1.1 if up else 0.5, "y": 0.02 * size if up else 0.0})
		if i == 3:
			m.sound(0.0, "quack_1", -9.0, 0.6)
	m.rest(0.30)


## Takes off, flies a loop and shows the others where the flowers are, as bees do: by wiggling the bottom.
static func _waggle(m: PenguinMove, size: float) -> void:
	m.to(0.18, {"squash": -0.18, "nod": 0.15, "lift": 0.1, "fwd": -0.3, "flame": 0.35}, PenguinMove.OUT)
	m.sound(0.05, "glide", -11.0, 1.8)
	m.to(0.20, {"y": 0.30 * size, "squash": 0.10, "nod": -0.12, "lift": 0.75, "fwd": 0.0, "feet_p": 0.9, "joy": 1.0, "flame": 0.6}, PenguinMove.OUT)
	# a flat eight, looking where it goes
	for i in range(1, 17):
		var a := TAU * i / 16.0
		m.to(0.085, {"x": 0.34 * sin(a) * size, "z": 0.20 * sin(a * 2.0) * size, "y": (0.40 + 0.08 * cos(a * 2.0)) * size, "roll": -0.30 * cos(a), "yaw": 0.55 * cos(a)}, PenguinMove.LINEAR)
		m.also(0.0, 0.085, {"lift": 0.85 + 0.2 * (1.0 if i % 2 == 0 else -1.0), "turn": 0.25 * cos(a)})
		if i % 3 == 0:
			m.puff(0.0, {"at": Vector3(0.34 * sin(a) * size, 0.30 * size, 0.2 * sin(a * 2.0) * size), "color": Color("#ffd84d"), "amount": 5, "size": 0.032, "speed": 0.7, "spread": 180.0, "time": 0.8, "fall": -0.8})
		if i == 8:
			m.sound(0.0, "glide", -11.0, 2.0)
	m.to(0.14, {"x": 0.0, "z": 0.0, "roll": 0.0, "yaw": PI, "turn": 0.0, "y": 0.30 * size})
	m.to(0.12, {"y": 0.0, "feet_p": 0.0, "squash": -0.12, "flame": 0.0}, PenguinMove.IN)
	# with its back to the viewer: wiggle, wiggle
	m.to(0.14, {"bend": 0.38, "sz": 0.05 * size, "squash": 0.0, "nod": -0.5, "lift": 0.8, "feet_x": 0.04 * size}, PenguinMove.OUT)
	for i in 9:
		var side := 1.0 if i % 2 == 0 else -1.0
		m.to(0.085, {"tilt": 0.20 * side, "sx": -0.055 * side * size, "twist": 0.22 * side, "lift_l": 0.8 + 0.3 * side, "lift_r": 0.8 - 0.3 * side})
		m.also(0.0, 0.085, {"cock": -0.16 * side, "flame": 0.35})
		if i % 3 == 1:
			m.sound(0.0, "boing", -17.0, 1.7 + 0.1 * i)
	m.to(0.12, {"tilt": 0.0, "sx": 0.0, "twist": 0.0, "bend": 0.0, "sz": 0.0, "squash": -0.16, "cock": 0.0, "nod": 0.0, "flame": 0.0, "feet_x": 0.0})
	m.to(0.30, {"yaw": TAU, "lift": 1.5}, PenguinMove.OUT)
	m.also(0.0, 0.14, {"y": 0.16 * size, "squash": 0.10}, PenguinMove.OUT)
	m.also(0.14, 0.14, {"y": 0.0}, PenguinMove.IN)
	m.puff(0.12, {"from": "Head", "at": Vector3(0, 0.4, 0), "color": Color("#ff9ac2"), "amount": 8, "size": 0.05, "speed": 1.8, "spread": 70.0, "time": 0.8, "fall": -2.0})
	m.sound(0.12, "crystal", -12.0, 1.4)
	m.wait(0.22)
	m.rest(0.28)
