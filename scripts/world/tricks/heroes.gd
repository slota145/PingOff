extends RefCounted
## Signature tricks of: firefighter, ninja, wizard, hero.


## Fills the trick of this species; false = not one of this family. size = 1 for a penguin as tall as Kaniek.
static func make(m: PenguinMove, species: String, size: float, _body: Vector3) -> bool:
	match species:
		"firefighter": _fire(m, size)
		"ninja": _kata(m, size)
		"wizard": _spell(m, size)
		"hero": _fly(m, size)
		_: return false
	return true


## Alarm! The firefighter looks for the fire, runs on the spot, and then the hose shakes it more than it holds the hose.
static func _fire(m: PenguinMove, size: float) -> void:
	m.squeak = 0.06
	m.to(0.10, {"y": 0.12 * size, "squash": 0.12, "lift": 1.5, "jaw": 1.0, "nod": -0.2, "feet_p": 0.4}, PenguinMove.OUT)
	m.to(0.10, {"y": 0.0, "squash": -0.12, "feet_p": 0.0, "lift": 0.9}, PenguinMove.IN)
	m.to(0.16, {"turn": 0.85, "twist": 0.15, "squash": 0.05, "jaw": 0.3, "nod": 0.0}, PenguinMove.OUT)
	m.wait(0.08)
	m.to(0.22, {"turn": -0.85, "twist": -0.15})
	m.wait(0.08)
	# runs, but stays where it is
	for i in 8:
		var right := i % 2 == 0
		m.to(0.055, {"ry" if right else "ly": 0.15 * size, "rz" if right else "lz": 0.10 * size, "tilt": 0.09 if right else -0.09, "squash": 0.05}, PenguinMove.OUT)
		m.also(0.0, 0.11, {"fwd_l": 1.0 if right else -0.7, "fwd_r": -0.7 if right else 1.0})
		if i == 0:
			m.also(0.0, 0.14, {"turn": 0.0, "twist": 0.0, "bend": 0.16, "lift": 0.45, "nod": -0.10})
		m.to(0.055, {"ry": 0.0, "ly": 0.0, "rz": 0.0, "lz": 0.0, "squash": -0.04}, PenguinMove.IN)
	# out with the hose: feet wide, both wings in front
	m.to(0.20, {"fwd": 1.45, "lift": 0.62, "tilt": 0.0, "bend": 0.05, "squash": -0.15, "feet_x": 0.06 * size, "nod": 0.10, "jaw": 0.0, "flame": 8.0}, PenguinMove.BACK)
	m.wait(0.10)
	m.sound(0.20, "shower", -8.0, 1.1)
	m.to(0.10, {"bend": -0.17, "sz": -0.06 * size, "z": -0.05 * size, "nod": -0.05, "lift": 1.05}, PenguinMove.OUT)
	for i in 16:
		var side := 1.0 if i % 2 == 0 else -1.0
		var sweep := sin(i * 0.42)
		m.to(0.085, {"sx": 0.022 * side * size, "tilt": 0.035 * side, "squash": -0.09 + 0.03 * side, "twist": 0.22 * sweep, "lift": 1.06 + 0.06 * side})
		m.also(0.0, 0.085, {"turn": 0.15 * sweep, "cock": 0.05 * side, "z": -0.05 * size - 0.006 * i * size})
		if i == 6:
			m.also(0.0, 0.1, {"joy": 1.0, "jaw": 0.7})
		var way := Vector3(0.22 * sweep, 0.34, 1.0).normalized()
		for drop: Array in [["#5cc4f2", 0.055, 0.0], ["#c9f1ff", 0.040, 0.04]]:
			m.puff(drop[2], {"from": "WingR", "at": Vector3(0.05, -0.78, 0.0), "color": Color(str(drop[0])), "amount": 14, "size": drop[1], "speed": 5.6, "spread": 7.0, "time": 0.8, "way": way, "fall": -7.0})
	m.to(0.16, {"bend": 0.10, "sz": 0.0, "sx": 0.0, "tilt": 0.0, "twist": 0.0, "turn": 0.0, "cock": 0.0, "z": 0.0, "squash": -0.08, "jaw": 0.0, "flame": 0.0, "lift": 0.4, "fwd": 0.8})
	# done: salute
	m.sound(0.10, "success", -13.0)
	m.to(0.18, {"squash": 0.09, "bend": -0.11, "nod": -0.12, "lift_r": 1.62, "fwd_r": 0.85, "lift_l": 0.0, "fwd_l": 0.0, "feet_x": 0.0}, PenguinMove.BACK)
	m.wait(0.50)
	m.to(0.12, {"lift_r": 0.3, "fwd_r": 0.2}, PenguinMove.IN)
	m.rest(0.28)


## A quick kata: a bow, three chops, a flying kick - and gone in a cloud of smoke!
static func _kata(m: PenguinMove, size: float) -> void:
	m.to(0.22, {"fwd": 1.75, "lift": 0.35, "squash": 0.03})
	m.to(0.22, {"bend": 0.42, "nod": 0.30, "sz": -0.07 * size, "shut": 1.0})
	m.wait(0.12)
	m.to(0.18, {"bend": 0.0, "nod": -0.05, "sz": 0.0, "shut": 0.0, "squash": -0.12, "feet_x": 0.06 * size, "lift": 0.9, "fwd": 0.2}, PenguinMove.BACK)
	for i in 3:
		var right := i % 2 == 0
		var side := 1.0 if right else -1.0
		m.to(0.10, {"lift_r" if right else "lift_l": 1.85, "fwd_r" if right else "fwd_l": 0.7, "twist": -0.28 * side, "squash": 0.02}, PenguinMove.OUT)
		m.to(0.07, {"lift_r" if right else "lift_l": 0.70, "fwd_r" if right else "fwd_l": 1.35, "lift_l" if right else "lift_r": 0.45, "fwd_l" if right else "fwd_r": -0.5,
			"twist": 0.30 * side, "squash": -0.15, "bend": 0.08, "jaw": 0.9}, PenguinMove.IN)
		m.also(0.05, 0.10, {"jaw": 0.0})
		m.sound(0.04, "brush", -12.0, 1.7 + 0.15 * i)
		m.wait(0.07)
	# the kick: a full turn in the air with one leg stretched out
	m.to(0.16, {"squash": -0.22, "yaw": -0.6, "twist": 0.0, "bend": 0.12, "lift": 0.3, "fwd": 0.0}, PenguinMove.OUT)
	m.sound(0.14, "jump", -9.0, 1.2)
	m.to(0.22, {"y": 0.55 * size, "squash": 0.08}, PenguinMove.OUT)
	m.also(0.0, 0.46, {"yaw": TAU}, PenguinMove.SMOOTH)
	m.also(0.02, 0.14, {"lx": 0.05, "ly": 0.02, "rx": 0.15 * size, "ry": 0.13 * size, "rp": -0.8, "tilt": 0.50, "lift_l": 1.7, "lift_r": 0.95, "bend": 0.0, "jaw": 1.0}, PenguinMove.OUT)
	m.to(0.22, {"y": 0.0}, PenguinMove.IN)
	m.also(0.06, 0.16, {"rx": 0.06 * size, "ry": 0.0, "rp": 0.0, "lx": 0.06 * size, "ly": 0.0, "tilt": 0.0, "jaw": 0.0})
	m.to(0.12, {"squash": -0.24, "lift": 0.2, "fwd": 1.7, "nod": 0.2}, PenguinMove.OUT)
	# smoke, and a somersault round the middle of the body
	m.sound(0.0, "snow_boom", -10.0, 1.3)
	for cloud: Array in [["#8d93a6", 0.22, 0.45], ["#c3c8d6", 0.19, 0.85], ["#eceff6", 0.15, 0.3], ["#d6dae6", 0.20, 1.15]]:
		m.puff(0.0, {"at": Vector3(0, cloud[2] * size, 0.22), "color": Color(str(cloud[0])), "amount": 30, "size": cloud[1], "speed": 1.5, "spread": 180.0, "time": 0.7, "fall": 0.8})
	m.wait(0.10)
	var middle := 0.62 * size
	for i in range(1, 9):
		var angle := TAU * i / 8.0
		var high := sin(PI * i / 8.0) * 0.62 * size
		m.to(0.066, {"pitch": angle, "y": high + middle * (1.0 - cos(angle)), "z": -middle * sin(angle)}, PenguinMove.LINEAR)
		if i == 1:
			m.also(0.0, 0.12, {"squash": -0.16, "nod": 0.5, "fwd": 1.5, "lift": 0.3, "feet_p": 0.5, "feet_x": 0.0})
		elif i == 6:
			m.also(0.0, 0.14, {"squash": 0.05, "nod": 0.0, "feet_p": 0.0, "feet_x": 0.08 * size, "lift": 1.1, "fwd": 0.0})
	m.puff(0.05, {"color": Color("#dfe4ee"), "amount": 14, "size": 0.07, "speed": 1.6, "spread": 85.0, "time": 0.5, "fall": -1.0})
	# the stance
	m.to(0.12, {"squash": -0.24, "bend": 0.10}, PenguinMove.OUT)
	m.to(0.18, {"squash": -0.12, "yaw": TAU - 0.35, "turn": 0.35, "lift_l": 0.80, "fwd_l": 1.15, "lift_r": 1.75, "fwd_r": -0.35, "bend": 0.0, "tilt": 0.08, "lx": 0.10 * size}, PenguinMove.BACK)
	m.wait(0.50)
	m.to(0.10, {"joy": 1.0, "nod": 0.10})
	m.wait(0.12)
	m.rest(0.32)


## Hocus-pocus... BANG! Nobody is more surprised than the wizard himself.
static func _spell(m: PenguinMove, size: float) -> void:
	m.to(0.22, {"lift": 0.6, "fwd": 1.2, "nod": 0.12, "squash": -0.05, "shut": 1.0})
	for i in 10:  # the wings draw circles, one after the other
		var a := TAU * (i + 1) / 5.0
		m.to(0.115, {"lift_r": 0.80 + 0.42 * sin(a), "fwd_r": 0.95 + 0.50 * cos(a), "lift_l": 0.80 - 0.42 * sin(a), "fwd_l": 0.95 + 0.50 * cos(a)}, PenguinMove.LINEAR)
		m.also(0.0, 0.115, {"tilt": 0.07 * cos(a), "sx": 0.03 * sin(a) * size, "cock": -0.08 * cos(a), "jaw": 0.4 if i % 2 == 0 else 0.0})
		m.puff(0.05, {"from": "WingR" if i % 2 == 0 else "WingL", "at": Vector3(0, -0.52, 0), "color": Color("#c58bff") if i % 3 else Color("#ffd76a"), "amount": 5, "size": 0.028,
			"speed": 0.9, "spread": 180.0, "time": 0.6, "fall": 0.8})
	m.sound(-0.45, "rise", -10.0, 1.3)
	# harder... harder...
	m.to(0.16, {"lift": 0.55, "fwd": 1.6, "squash": -0.18, "nod": 0.32, "tilt": 0.0, "sx": 0.0, "cock": 0.0, "jaw": 0.0, "bend": 0.08})
	for i in 7:
		var side := 1.0 if i % 2 == 0 else -1.0
		m.to(0.05, {"sx": 0.018 * side, "twist": 0.05 * side, "squash": -0.18 - 0.008 * i, "cock": 0.03 * side})
	# BANG
	m.sound(0.0, "confetti", -7.0)
	m.sound(0.02, "fireworks", -13.0, 1.25)
	for star: Array in [["#ffd23f", 0.065, 4.6], ["#ff6fb1", 0.055, 3.9], ["#62d9ff", 0.055, 4.3], ["#9dff7a", 0.045, 3.4], ["#ffffff", 0.035, 5.2], ["#b77bff", 0.060, 3.0]]:
		m.puff(0.02, {"from": "Head", "at": Vector3(0.05, 0.80, -0.20), "color": Color(str(star[0])), "amount": 20, "size": star[1], "speed": star[2], "spread": 62.0, "time": 1.25, "fall": -4.2})
	m.to(0.12, {"y": 0.24 * size, "z": -0.14 * size, "squash": 0.13, "bend": -0.20, "nod": -0.22, "jaw": 1.2, "shut": 0.0, "lift": 1.6, "fwd": 0.0, "cock": 0.0, "sx": 0.0, "twist": 0.0, "feet_p": 0.5},
		PenguinMove.OUT)
	m.also(0.02, 0.22, {"cock": 0.34, "tilt": 0.06})
	m.to(0.14, {"y": 0.0, "feet_p": 0.0, "z": -0.20 * size}, PenguinMove.IN)
	m.to(0.10, {"squash": -0.12, "lift": 1.2}, PenguinMove.OUT)
	m.to(0.16, {"squash": 0.0, "bend": -0.06, "nod": -0.30, "jaw": 0.5, "lift": 0.55})
	m.also(0.25, 0.06, {"shut": 1.0})
	m.also(0.36, 0.06, {"shut": 0.0})
	m.wait(0.34)
	# ahem. The hat.
	m.to(0.20, {"lift_r": 1.85, "fwd_r": 0.15, "lift_l": 0.1, "nod": 0.0, "jaw": 0.0, "bend": 0.0})
	m.to(0.10, {"cock": 0.18, "lift_r": 2.05, "squash": -0.03}, PenguinMove.OUT)
	m.to(0.10, {"lift_r": 1.80, "cock": 0.22})
	m.to(0.12, {"cock": -0.05, "lift_r": 2.10, "tilt": 0.0, "joy": 1.0}, PenguinMove.OUT)
	m.wait(0.12)
	m.to(0.22, {"lift_r": 0.5, "fwd_r": 0.0, "cock": 0.0, "nod": 0.14, "z": 0.0, "squash": 0.04})
	m.rest(0.30)


## Somebody called for help? The hero poses, flies, lands and poses again.
static func _fly(m: PenguinMove, size: float) -> void:
	m.to(0.12, {"squash": -0.10, "nod": 0.12}, PenguinMove.OUT)
	var proud := {"squash": 0.09, "bend": -0.15, "nod": -0.14, "lift": 0.42, "fwd": -0.35, "feet_x": 0.05 * size}
	m.to(0.22, proud, PenguinMove.BACK)
	m.also(0.10, 0.25, {"turn": 0.45})
	for i in 6:  # the wind plays with the cape
		m.to(0.10, {"z": 0.018 * size if i % 2 == 0 else -0.006 * size})
	m.to(0.22, {"squash": -0.22, "bend": 0.28, "nod": -0.15, "turn": 0.0, "lift": 0.45, "fwd": -0.9, "z": 0.0, "feet_x": 0.03 * size}, PenguinMove.OUT)
	m.wait(0.08)
	# up and away, turning round the middle of the body
	m.sound(0.0, "boost", -9.0, 1.1)
	m.puff(0.02, {"color": Color("#f4f9ff"), "amount": 22, "size": 0.07, "speed": 2.2, "spread": 80.0, "time": 0.6})
	var middle := 0.80 * size
	var lean := 1.02
	var flying := Vector2(1.20 * size - middle * cos(lean), -middle * sin(lean))
	m.to(0.16, {"y": 0.50 * size, "squash": 0.12, "bend": 0.0, "lift_r": 2.25, "fwd_r": 0.0, "lift_l": 0.10, "fwd_l": -0.35, "nod": -0.25, "feet_p": 0.7}, PenguinMove.OUT)
	m.to(0.30, {"pitch": lean, "y": flying.x, "z": flying.y, "nod": -0.70, "squash": 0.06, "feet_p": 1.15, "feet_x": 0.0, "feet_z": -0.08 * size}, PenguinMove.SMOOTH)
	for i in 6:
		var side := 1.0 if i % 2 == 0 else -1.0
		m.to(0.20, {"y": flying.x + 0.05 * side * size, "x": 0.07 * sin(i * 1.2) * size, "roll": 0.13 * sin(i * 1.2), "lp": 1.15 + 0.25 * side, "rp": 1.15 - 0.25 * side})
		m.also(0.0, 0.2, {"turn": 0.18 * side, "z": flying.y + 0.025 * side * size})
		if i == 2:
			m.also(0.0, 0.1, {"joy": 1.0})
	m.to(0.12, {"y": flying.x + 0.12 * size, "x": 0.0, "roll": 0.0, "turn": 0.0}, PenguinMove.OUT)
	m.to(0.24, {"pitch": 0.0, "z": 0.0, "y": 0.0, "feet_p": 0.0, "feet_z": 0.0, "nod": 0.1, "joy": 0.0, "lift_r": 1.2}, PenguinMove.IN)
	# the landing: one foot in front, one wing on the ground side, one to the back
	m.sound(0.0, "egg_land", -8.0, 0.9)
	m.puff(0.0, {"color": Color("#eaf4ff"), "amount": 26, "size": 0.075, "speed": 2.8, "spread": 88.0, "time": 0.6})
	m.to(0.10, {"squash": -0.20, "bend": 0.28, "nod": 0.20, "lift_r": 0.15, "fwd_r": 1.05, "lift_l": 1.25, "fwd_l": -0.7, "lz": 0.13 * size, "rz": -0.12 * size, "rp": 0.55, "lx": 0.05, "rx": 0.03}, PenguinMove.OUT)
	m.wait(0.26)
	m.to(0.14, {"nod": -0.35})
	m.wait(0.12)
	m.to(0.30, {"squash": 0.11, "bend": -0.17, "nod": -0.16, "lift": 0.42, "fwd": -0.35, "lz": 0.0, "rz": 0.0, "rp": 0.0, "feet_x": 0.05 * size, "joy": 1.0}, PenguinMove.BACK)
	m.wait(0.45)
	m.rest(0.32)
