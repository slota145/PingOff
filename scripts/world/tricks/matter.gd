extends RefCounted
## Signature tricks of: gold, lava, robot, watermelon, bottle.


## Fills the trick of this species; false = not one of this family. size = 1 for a penguin as tall as Kaniek.
static func make(m: PenguinMove, species: String, size: float, body: Vector3) -> bool:
	match species:
		"gold": _statue(m, size)
		"lava": _volcano(m, size)
		"robot": _robot(m)
		"watermelon": _melon(m, body)
		"bottle": _fountain(m)
		_: return false
	return true


## A statue on tiptoes in a champion's pose: it glints, comes to life and twirls in a golden rain.
static func _statue(m: PenguinMove, size: float) -> void:
	m.to(0.22, {"squash": -0.14, "nod": 0.18, "lift": 0.0, "fwd": 0.4}, PenguinMove.OUT)
	m.to(0.24, {"squash": 0.10, "y": 0.075 * size, "feet_p": 0.42, "nod": -0.20, "turn": -0.30, "twist": 0.16, "lift_r": 1.75, "fwd_r": 0.1,
		"lift_l": 0.55, "fwd_l": 1.0, "fwd": 0.2, "tilt": 0.05}, PenguinMove.BACK)
	m.sound(0.14, "choir", -11.0, 1.25)
	# quite still: only the light runs over the gold, from the feet to the tip of the wing
	m.wait(0.95)
	for i in 7:
		var side := -1.0 if i % 2 == 0 else 1.0
		m.puff(0.28 + 0.12 * i, {"at": Vector3(0.26 * side, 0.25 + 0.22 * i, 0.36) * size, "color": Color("#fffbe0") if i % 2 == 0 else Color("#ffd84a"),
			"amount": 5, "size": 0.024, "speed": 0.7, "spread": 180.0, "time": 0.5, "fall": 0.0})
	# one eye on you... and it is alive
	m.to(0.07, {"shut": 1.0})
	m.to(0.12, {"shut": 0.0, "turn": 0.0, "cock": 0.14})
	m.wait(0.12)
	m.to(0.20, {"squash": -0.14, "y": 0.0, "feet_p": 0.0, "yaw": -0.5, "twist": 0.0, "tilt": 0.0, "cock": 0.0, "nod": 0.10, "lift": 0.3, "fwd": 0.7, "joy": 1.0}, PenguinMove.SMOOTH)
	m.to(1.30, {"yaw": TAU * 2.0}, PenguinMove.SMOOTH)
	m.also(0.0, 0.28, {"squash": 0.10, "y": 0.09 * size, "feet_p": 0.45, "nod": -0.22, "lift": 1.75, "fwd": 0.0}, PenguinMove.OUT)
	m.also(0.45, 0.40, {"lift": 1.0})
	m.also(0.95, 0.30, {"y": 0.0, "feet_p": 0.0, "lift": 1.5})
	for i in 6:
		m.puff(0.12 + 0.16 * i, {"at": Vector3(0, 1.75 * size, 0), "color": Color("#ffc42e") if i % 2 == 0 else Color("#fff0a0"), "amount": 14,
			"size": 0.032, "speed": 2.6, "spread": 65.0, "time": 1.2, "fall": -5.0})
	m.sound(0.15, "coin", -9.0, 1.1)
	m.sound(0.60, "coin", -11.0, 1.35)
	# a champion takes a bow
	m.to(0.14, {"squash": -0.08}, PenguinMove.OUT)
	m.to(0.26, {"squash": 0.07, "lift": 1.35, "fwd": 0.1, "nod": -0.24, "bend": -0.10, "rz": 0.10 * size, "rp": -0.30, "jaw": 0.5}, PenguinMove.BACK)
	m.wait(0.28)
	m.rest(0.40)


## A volcano: it rumbles, the flame goes down, the pressure up... and out of the head it all goes. Phew!
static func _volcano(m: PenguinMove, size: float) -> void:
	var top := {"from": "Head", "at": Vector3(0, 0.55 * size, 0)}
	m.to(0.22, {"squash": -0.07, "lift": 0.15, "nod": 0.12, "feet_x": 0.03, "flame": -0.35})
	m.sound(0.0, "shake", -10.0, 0.7)
	for i in 20:
		var side := 1.0 if i % 2 == 0 else -1.0
		var power := 0.35 + 0.65 * i / 19.0
		m.to(0.065, {"sx": 0.028 * side * power, "twist": 0.09 * side * power, "tilt": 0.03 * side * power, "turn": -0.12 * side * power,
			"squash": -0.07 - 0.13 * power, "lift_l": 0.15 + 0.25 * power + 0.10 * side, "lift_r": 0.15 + 0.25 * power - 0.10 * side})
		if i == 8:
			m.also(0.0, 0.7, {"flame": -0.80, "nod": 0.26, "fwd": 0.5})
			m.also(0.0, 0.05, {"shut": 1.0})
		if i in [4, 10, 15]:
			m.puff(0.0, top.merged({"color": Color("#77706f"), "amount": 4, "size": 0.05, "speed": 0.8, "spread": 25.0, "time": 0.7, "fall": 0.8}))
	m.to(0.12, {"sx": 0.0, "twist": 0.0, "tilt": 0.0, "turn": 0.0, "squash": -0.26, "lift": 0.05}, PenguinMove.OUT)
	# boom
	m.to(0.11, {"squash": 0.17, "y": 0.16 * size, "nod": -0.10, "bend": -0.06, "lift": 1.65, "fwd": 0.0, "jaw": 1.2, "shut": 0.0, "feet_p": 0.5}, PenguinMove.OUT)
	m.also(0.0, 0.12, {"flame": 1.9}, PenguinMove.OUT)
	m.also(0.11, 0.13, {"y": 0.0, "feet_p": 0.0}, PenguinMove.IN)
	m.sound(0.0, "cannon", -8.0, 0.85)
	for i in 6:
		m.puff(0.08 + 0.11 * i, top.merged({"color": Color(["#ff7a1e", "#ffc53a", "#e8431a"][i % 3]), "amount": 20 if i < 3 else 10, "size": 0.05 if i < 3 else 0.035,
			"speed": 5.2 - 0.5 * i, "spread": 24.0 + 4.0 * i, "time": 1.1, "fall": -9.0}))
	for i in 6:
		m.also(0.24 + 0.075 * i, 0.075, {"squash": 0.03 if i % 2 == 0 else 0.10, "sx": 0.015 if i % 2 == 0 else -0.015, "flame": 1.3 if i % 2 == 0 else 1.8})
	m.wait(0.60)
	# phew: wipes its forehead, smokes a little
	m.to(0.24, {"squash": -0.10, "sx": 0.0, "flame": -0.45, "jaw": 0.0, "lift": 0.10, "bend": 0.05, "nod": 0.14})
	m.to(0.22, {"lift_r": 1.80, "fwd_r": 1.55, "nod": 0.16, "cock": -0.28, "turn": 0.25, "shut": 1.0, "squash": -0.02})
	m.puff(0.05, top.merged({"color": Color("#a39c9b"), "amount": 5, "size": 0.05, "speed": 0.7, "spread": 18.0, "time": 1.1, "fall": 0.7}))
	m.to(0.30, {"fwd_r": 0.45, "turn": -0.22, "cock": 0.14, "jaw": 0.45})
	m.puff(0.10, top.merged({"color": Color("#c4bebc"), "amount": 4, "size": 0.04, "speed": 0.6, "spread": 18.0, "time": 1.0, "fall": 0.7}))
	m.to(0.16, {"lift_r": 0.3, "fwd_r": 0.0, "turn": 0.0, "shut": 0.0, "joy": 1.0, "squash": -0.07, "jaw": 0.0})
	m.wait(0.14)
	m.rest(0.36, PenguinMove.BACK)


## The robot dances in right angles, runs down, is wound up by its key and springs back to life.
static func _robot(m: PenguinMove) -> void:
	var poses: Array[Dictionary] = [
		{"twist": 0.50, "turn": -0.50, "lift_r": 0.95, "fwd_r": 0.0, "lift_l": 0.0, "fwd_l": 1.2},
		{"twist": 0.50, "turn": 0.45, "lift_r": 1.75, "lift_l": 0.95, "fwd_l": 0.0},
		{"twist": -0.50, "turn": 0.0, "lift_r": 0.95, "lift_l": 1.75},
		{"twist": -0.50, "turn": -0.50, "lift_r": 0.0, "fwd_r": 1.2, "lift_l": 0.95},
		{"twist": 0.0, "turn": 0.0, "lift": 0.95, "fwd": 1.2, "cock": 0.35, "ry": 0.12},
		{"cock": -0.35, "fwd": 0.0, "ry": 0.0, "ly": 0.12},
		{"cock": 0.0, "lift_l": 0.0, "lift_r": 1.75, "ly": 0.0, "bend": 0.30, "nod": -0.30},
	]
	for i in poses.size():
		m.to(0.085, poses[i], PenguinMove.OUT)
		m.also(0.0, 0.05, {"squash": 0.03}, PenguinMove.OUT)
		m.also(0.06, 0.06, {"squash": -0.04}, PenguinMove.OUT)  # a hard stop
		m.sound(0.05, "click", -10.0, 0.75 if i % 2 == 0 else 0.95)
		m.wait(0.115)
	# out of power: slower and slower, then everything hangs
	m.to(0.20, {"lift_r": 1.2, "bend": 0.12, "nod": 0.0, "squash": -0.03})
	m.wait(0.08)
	m.to(0.26, {"lift_r": 0.8, "bend": 0.24, "nod": 0.20, "turn": 0.12})
	m.wait(0.10)
	m.to(0.34, {"lift": 0.0, "fwd": 0.45, "bend": 0.50, "sz": -0.10, "nod": 0.26, "turn": 0.0, "cock": 0.20, "squash": -0.05}, PenguinMove.BOUNCE)
	m.also(0.10, 0.02, {"shut": 1.0})
	m.wait(0.14)
	# crank, crank, crank
	for i in 5:
		m.to(0.13, {"spin": TAU * 0.6 * (i + 1), "bend": 0.50 - 0.05 * (i + 1), "squash": -0.05 - 0.025 * i, "sx": 0.015 if i % 2 == 0 else -0.015}, PenguinMove.OUT)
		m.sound(0.0, "click", -8.0, 1.15 + 0.12 * i)
		m.wait(0.035)
	# full of energy
	m.to(0.13, {"squash": 0.16, "bend": -0.12, "sz": 0.0, "sx": 0.0, "nod": -0.25, "cock": 0.0, "shut": 0.0, "lift": 1.75, "fwd": 0.0, "y": 0.14, "jaw": 0.9}, PenguinMove.OUT)
	m.also(0.0, 0.75, {"spin": TAU * 5.0}, PenguinMove.OUT)
	m.also(0.02, 0.05, {"joy": 1.0})
	m.sound(0.0, "boing", -8.0, 1.1)
	for i in 3:
		m.puff(0.10 + 0.12 * i, {"from": "Head", "at": Vector3(0, 0.62, 0), "color": Color("#7ff4ff") if i % 2 == 0 else Color("#ffe25a"), "amount": 12, "size": 0.022,
			"speed": 3.4, "spread": 85.0, "time": 0.5, "fall": -5.0})
	m.to(0.12, {"y": 0.0}, PenguinMove.IN)
	m.to(0.08, {"squash": -0.12}, PenguinMove.OUT)
	m.to(0.30, {"squash": 0.03, "lift": 0.95, "bend": 0.0, "nod": 0.0, "jaw": 0.0}, PenguinMove.ELASTIC)
	m.wait(0.06)
	m.rest(0.24, PenguinMove.OUT)


## How high the melon has to be when it lies on this side (angle of a roll), so that it touches the ground with its skin.
static func _rolling(body: Vector3, angle: float) -> float:
	var middle := body.y + 0.09
	var low := cos(angle)
	# from the middle: the feet below, the head and the stalk above, the round belly at the sides
	var reach := lerpf(body.x + 0.03, middle, low * low * low) if low > 0.0 else lerpf(body.x + 0.03, 1.02, low * low)
	return reach - middle * low


## The watermelon rolls: left, right, once round itself, and then it spits its seeds, rat-tat-tat!
static func _melon(m: PenguinMove, body: Vector3) -> void:
	m.to(0.18, {"squash": -0.10, "lift": -0.20, "fwd": 0.3, "joy": 1.0}, PenguinMove.OUT)
	m.also(0.06, 0.12, {"feet_y": 0.05})
	for angle: float in [-0.42, 0.62, -0.85]:
		m.to(0.26, {"roll": angle, "x": -0.42 * angle, "squash": 0.0})
		m.also(0.0, 0.13, {"y": 0.0}, PenguinMove.IN)
		m.also(0.13, 0.13, {"y": _rolling(body, angle)}, PenguinMove.OUT)
	m.sound(0.0, "slide", -12.0, 1.2)
	# all the way round
	const STEPS := 14
	for i in STEPS:
		var angle := lerpf(-0.85, TAU + 0.30, (i + 1.0) / STEPS)
		m.to(0.105 if i == 0 else 0.062, {"roll": angle, "x": 0.357 - 0.62 * (i + 1.0) / STEPS, "y": _rolling(body, wrapf(angle, -PI, PI))}, PenguinMove.LINEAR)
	m.also(0.0, 0.06, {"joy": 0.0})
	m.sound(0.0, "boing", -11.0, 0.8)
	m.to(0.22, {"roll": TAU - 0.18, "x": -0.12, "y": 0.0, "lift": 0.8, "fwd": 0.0, "feet_y": 0.0})
	m.to(0.18, {"roll": TAU + 0.06, "x": -0.02, "cock": 0.20})
	m.to(0.14, {"roll": TAU, "x": 0.0, "cock": 0.0, "lift": 0.4})
	# a deep breath... and fire
	m.to(0.30, {"squash": 0.10, "bend": -0.16, "nod": -0.18, "jaw": 0.35, "lift": 0.75, "fwd": -0.4})
	m.wait(0.05)
	for i in 8:
		var aim := 0.32 * sin(i * 0.9)
		m.to(0.045, {"bend": 0.10, "nod": 0.02, "jaw": 1.1, "squash": -0.05, "turn": aim}, PenguinMove.OUT)
		m.puff(0.02, {"from": "Jaw", "at": Vector3(0, 0.03, 0.16), "color": Color("#1f1412"), "amount": 3, "size": 0.028, "speed": 6.0, "spread": 4.0, "time": 0.8,
			"way": Vector3(sin(aim), 0.22, cos(aim)), "fall": -7.0})
		m.sound(0.0, "click", -7.0, 1.5 + 0.06 * (i % 3))
		m.to(0.050, {"bend": 0.0, "nod": -0.08, "jaw": 0.3, "squash": 0.03})
	m.to(0.20, {"jaw": 0.0, "turn": 0.0, "nod": 0.06, "squash": 0.05, "bend": -0.08, "lift": 0.35, "fwd": 1.0, "joy": 1.0}, PenguinMove.BACK)
	m.wait(0.16)
	m.rest(0.34, PenguinMove.BACK)


## Shake well before use: bubbles rise, the water shoots out of the spout, and the beak tries to catch it.
static func _fountain(m: PenguinMove) -> void:
	m.to(0.16, {"squash": -0.10, "lift": 0.35, "fwd": 1.0, "nod": 0.08}, PenguinMove.OUT)
	m.sound(0.0, "bubbles", -8.0, 1.1)
	for i in 10:
		var side := 1.0 if i % 2 == 0 else -1.0
		m.to(0.075, {"y": 0.10 if side > 0.0 else 0.0, "squash": 0.07 if side > 0.0 else -0.09, "tilt": 0.12 * side, "twist": 0.16 * side, "cock": -0.10 * side})
		if i % 2 == 1:
			m.puff(0.0, {"from": "Body", "at": Vector3(0.05 * (i - 5) * 0.8, -0.24, 0.37), "color": Color("#e4f8ff"), "amount": 5, "size": 0.017, "speed": 0.7, "spread": 25.0,
				"time": 0.65, "fall": 0.4})
	# the pressure rises
	m.to(0.16, {"y": 0.0, "tilt": 0.0, "twist": 0.0, "cock": 0.0, "squash": -0.10, "shut": 1.0, "lift": 0.0, "fwd": 0.6}, PenguinMove.OUT)
	for i in 6:
		m.to(0.05, {"sx": 0.014 if i % 2 == 0 else -0.014, "squash": -0.10 + 0.03 * (i + 1)})
	m.to(0.08, {"squash": -0.17, "sx": 0.0, "nod": 0.10}, PenguinMove.OUT)
	# pop
	m.to(0.10, {"squash": 0.12, "nod": -0.05, "lift": 1.4, "fwd": 0.0, "shut": 0.0, "jaw": 0.5, "y": 0.06}, PenguinMove.OUT)
	m.sound(0.0, "splash", -8.0, 1.15)
	m.also(0.10, 0.10, {"y": 0.0}, PenguinMove.IN)
	for i in 10:
		m.puff(0.10 + 0.11 * i, {"from": "Head", "at": Vector3(-0.105, 0.74, 0.01), "color": Color("#86d2f7") if i % 3 else Color("#ffffff"), "amount": 14, "size": 0.032,
			"speed": 4.6 - 0.18 * i, "spread": 13.0, "time": 1.05, "way": Vector3(0, 1, 0.24), "fall": -9.0})
	m.wait(0.16)
	# where are they falling? here... no, there!
	for i in 4:
		var side := 1.0 if i % 2 == 0 else -1.0
		m.to(0.20, {"sx": 0.10 * side, "tilt": -0.10 * side, "nod": -0.50, "turn": 0.30 * side, "jaw": 1.0, "squash": 0.05, "lift_l": 1.25 if side < 0.0 else 0.6,
			"lift_r": 0.6 if side < 0.0 else 1.25, "ry" if side < 0.0 else "ly": 0.07, "ly" if side < 0.0 else "ry": 0.0})
		m.also(0.20, 0.05, {"jaw": 0.1})
		m.wait(0.06)
	# gulp, and a round of patting the belly
	m.to(0.18, {"sx": 0.0, "tilt": 0.0, "turn": 0.0, "nod": 0.10, "jaw": 0.0, "squash": -0.08, "lift": 0.15, "fwd": 1.7, "feet_y": 0.0, "joy": 1.0})
	m.sound(0.0, "munch", -11.0, 1.3)
	m.to(0.14, {"squash": 0.05, "cock": 0.12, "lift_r": 0.45})
	m.to(0.12, {"squash": -0.03, "lift_r": 0.10})
	m.rest(0.36, PenguinMove.BACK)
