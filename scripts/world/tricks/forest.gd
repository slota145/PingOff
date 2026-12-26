extends RefCounted
## Signature tricks of: daniel, krzychu, unicorn.

const PASTEL: Array[Color] = [Color("#f59fbb"), Color("#f9dd8c"), Color("#8fdcb6"), Color("#93c4f3"), Color("#bb9be8")]


## Fills the trick of this species; false = not one of this family. size = 1 for a penguin as tall as Kaniek.
static func make(m: PenguinMove, species: String, size: float, _body: Vector3) -> bool:
	match species:
		"daniel": _lights(m, size)
		"krzychu": _archer(m, size)
		"unicorn": _gallop(m, size)
		_: return false
	return true


## Daniel's antlers are full of snow. He shakes it off - and there are fairy lights! They flicker, go out... one stomp, they shine,
## two robins sit down, and he pushes his glasses up: that is how it is done.
## (prop: 1, 2 = every other lamp, 3 = all, 4 = snow, 5 = only the wire is dark, 6 = lights and birds)
static func _lights(m: PenguinMove, size: float) -> void:
	# snow falls on him: plop
	m.to(0.12, {"squash": -0.05, "nod": -0.10}, PenguinMove.OUT)
	m.also(0.10, 0.02, {"prop": 4.0}, PenguinMove.LINEAR)
	m.sound(0.08, "poof", -10.0, 0.9)
	m.puff(0.08, {"from": "Head", "at": Vector3(0, 0.55, 0), "color": Color("#f7fbff"), "amount": 16, "size": 0.055, "speed": 1.2, "spread": 85.0, "time": 0.7, "fall": -3.0})
	m.to(0.12, {"squash": -0.16, "nod": 0.22, "shut": 1.0}, PenguinMove.OUT)
	m.to(0.18, {"squash": 0.0, "nod": -0.22, "shut": 0.0, "lift": 0.18}, PenguinMove.BACK)
	m.to(0.16, {"cock": 0.20, "jaw": 0.3})
	m.wait(0.10)
	# he shakes himself like a deer, the snow flies
	m.to(0.14, {"nod": 0.34, "bend": 0.12, "squash": -0.10, "cock": 0.0, "jaw": 0.0, "shut": 1.0}, PenguinMove.OUT)
	m.sound(0.08, "shake", -9.0, 0.85)
	for i in 6:
		var side := 1.0 if i % 2 == 0 else -1.0
		m.to(0.075, {"cock": 0.34 * side, "turn": 0.30 * side, "tilt": -0.07 * side, "lift": 0.55, "squash": 0.02 * side})
		if i in [1, 3]:
			m.puff(0.0, {"from": "Head", "at": Vector3(0.35 * side, 0.5, 0.05), "color": Color("#f7fbff"), "amount": 14, "size": 0.06, "speed": 2.6, "spread": 70.0, "time": 0.7, "fall": -6.0})
		if i == 3:
			m.also(0.0, 0.02, {"prop": 5.0}, PenguinMove.LINEAR)
	# what is that? The lamps flicker...
	m.to(0.20, {"cock": 0.0, "turn": 0.0, "tilt": 0.0, "nod": -0.24, "bend": -0.05, "squash": 0.04, "shut": 0.0, "lift": 0.12}, PenguinMove.BACK)
	for state: float in [1.0, 5.0, 2.0, 1.0, 5.0]:
		m.also(0.0, 0.01, {"prop": state}, PenguinMove.LINEAR)
		if state != 5.0:
			m.sound(0.0, "click", -11.0, 1.3 + 0.2 * state)
		m.to(0.10 if state != 5.0 else 0.13, {"cock": 0.10 * (1.0 if state == 1.0 else -1.0), "jaw": 0.35})
	# ...and out. He thinks
	m.to(0.18, {"cock": 0.26, "nod": -0.10, "jaw": 0.0, "lift_r": 0.95, "fwd_r": 1.75}, PenguinMove.BACK)
	m.wait(0.22)
	# STOMP
	m.to(0.18, {"cock": 0.0, "roll": -0.13, "ry": 0.17 * size, "rp": 0.35, "lift_r": 0.7, "fwd_r": 0.1, "lift_l": 0.8, "squash": 0.06}, PenguinMove.OUT)
	m.to(0.09, {"roll": 0.0, "ry": 0.0, "rp": 0.0, "squash": -0.17, "nod": 0.15}, PenguinMove.IN)
	m.sound(0.07, "snow_hit", -7.0, 0.9)
	m.puff(0.08, {"at": Vector3(0.17, 0.03, 0.15) * size, "color": Color("#f4fbff"), "amount": 12, "size": 0.05, "speed": 1.7, "spread": 80.0, "time": 0.5})
	# they shine!
	m.also(0.09, 0.01, {"prop": 3.0}, PenguinMove.LINEAR)
	m.sound(0.12, "success", -9.0, 1.05)
	for i in 4:
		m.puff(0.10 + 0.03 * i, {"from": "Head", "at": Vector3(-0.42 + 0.28 * i, 0.60, 0.05), "color": [Color("#ff5a52"), Color("#ffd23f"), Color("#4fc3ff"), Color("#7ae582")][i], "amount": 7, "size": 0.030, "speed": 1.7, "spread": 80.0, "time": 0.8, "fall": -1.5})
	m.to(0.20, {"squash": 0.10, "nod": -0.16, "lift": 1.25, "fwd": 0.0, "joy": 1.0, "jaw": 0.9, "y": 0.07 * size}, PenguinMove.OUT)
	m.to(0.12, {"y": 0.0, "squash": -0.05}, PenguinMove.IN)
	# two birds like it there
	m.also(0.10, 0.01, {"prop": 6.0}, PenguinMove.LINEAR)
	m.sound(0.10, "coo", -9.0, 1.3)
	m.puff(0.10, {"from": "Head", "at": Vector3(0, 0.75, 0), "color": Color("#c9b7a6"), "amount": 8, "size": 0.03, "speed": 1.0, "spread": 85.0, "time": 0.6, "fall": -1.0})
	m.to(0.22, {"squash": 0.0, "lift": 0.25, "nod": 0.10, "jaw": 0.0, "joy": 0.0, "turn": -0.12})
	# the glasses: up with one wing, proud
	m.to(0.26, {"fwd_l": 2.00, "lift_l": 1.25, "nod": 0.24, "bend": 0.04}, PenguinMove.OUT)
	m.to(0.14, {"fwd_l": 2.12, "lift_l": 1.55, "nod": -0.14, "bend": -0.10, "squash": 0.06, "shut": 1.0}, PenguinMove.OUT)
	m.puff(0.12, {"from": "Head", "at": Vector3(0.20, 0.10, 0.50), "color": Color("#ffffff"), "amount": 7, "size": 0.034, "speed": 1.1, "spread": 85.0, "time": 0.45, "fall": 0.0})
	m.sound(0.10, "crystal", -10.0, 1.4)
	m.wait(0.16)
	m.to(0.24, {"fwd_l": 0.0, "lift": 0.30, "shut": 0.0, "joy": 1.0, "jaw": 0.55, "cock": 0.12, "turn": 0.10, "tilt": 0.05}, PenguinMove.BACK)
	m.wait(0.42)
	m.also(0.60, 0.01, {"prop": 0.0}, PenguinMove.LINEAR)
	m.rest(0.38)


## Krzychu shoots like a hero from a song: left, right, and one arrow up to the stars. He bows... he draws the next one - it is a fish.
## Well. Fish are good too. (prop: 1 = bow, 2 = drawn with an arrow of ice, 3 = with a fish)
static func _archer(m: PenguinMove, size: float) -> void:
	var tip := {"from": "WingL", "at": Vector3(0.0, -0.45, 0.35)}
	# the bow comes from the back
	m.to(0.16, {"fwd_l": -0.9, "lift_l": 0.65, "turn": -0.25, "squash": -0.07, "bend": 0.05}, PenguinMove.OUT)
	m.also(0.14, 0.01, {"prop": 1.0}, PenguinMove.LINEAR)
	m.sound(0.10, "jump", -11.0, 1.3)
	m.to(0.22, {"fwd_l": 1.45, "lift_l": 0.25, "turn": 0.0, "squash": 0.06, "bend": -0.05, "nod": -0.08}, PenguinMove.BACK)
	# two shots, quick and sure
	for i in 2:
		var side := -1.0 if i == 0 else 1.0
		m.to(0.20, {"yaw": 0.62 * side, "fwd_r": 1.50, "lift_r": 0.15, "squash": -0.06, "bend": 0.03, "nod": 0.04, "rz": -0.07 * size, "lz": 0.06 * size})
		m.also(0.16, 0.01, {"prop": 2.0}, PenguinMove.LINEAR)
		m.to(0.16, {"fwd_r": 0.95, "lift_r": 0.95, "bend": -0.08, "squash": 0.03}, PenguinMove.OUT)
		m.wait(0.07)
		_shot(m, tip, 1.2 + 0.15 * i)
		m.to(0.08, {"fwd_r": 0.35, "lift_r": 1.25, "bend": 0.05}, PenguinMove.OUT)
	# he turns once round with a flying cloak, jumps - and shoots at the stars
	m.to(0.13, {"squash": -0.17, "lift_r": 0.3, "feet_z": 0.0, "nod": 0.10}, PenguinMove.OUT)
	m.also(0.10, 0.50, {"yaw": TAU}, PenguinMove.SMOOTH)
	m.to(0.26, {"y": 0.40 * size, "squash": 0.13, "feet_p": 0.6, "lift_r": 0.9, "fwd_r": 0.6, "nod": -0.15}, PenguinMove.OUT)
	m.also(0.10, 0.01, {"prop": 2.0}, PenguinMove.LINEAR)
	m.to(0.17, {"fwd_l": 2.35, "bend": -0.18, "nod": -0.26}, PenguinMove.OUT)
	_shot(m, tip, 0.95, Vector3(0, 1, 0.35))
	m.to(0.17, {"y": 0.0, "feet_p": 0.0, "bend": 0.0}, PenguinMove.IN)
	m.to(0.09, {"squash": -0.13, "fwd_l": 1.0}, PenguinMove.OUT)
	m.sound(0.05, "crystal", -9.0, 1.1)
	for i in 3:
		m.puff(0.04 + 0.08 * i, {"at": Vector3((-0.5 + 0.5 * i) * size, (1.75 + 0.15 * (i % 2)) * size, 0), "color": [Color("#bfeaff"), Color("#ffffff"), Color("#8fe3b0")][i], "amount": 10, "size": 0.034, "speed": 1.3, "spread": 180.0, "time": 0.9, "fall": -1.6})
	# a bow for the audience
	m.to(0.22, {"squash": 0.0, "bend": 0.34, "nod": 0.26, "fwd_l": 0.2, "lift_l": 0.75, "fwd_r": 0.9, "lift_r": -0.1, "joy": 1.0})
	m.wait(0.12)
	# and one more... he does not look
	m.to(0.22, {"bend": -0.03, "nod": -0.12, "joy": 0.0, "shut": 1.0, "fwd_l": 1.45, "lift_l": 0.25, "fwd_r": 1.45, "lift_r": 0.2})
	m.also(0.20, 0.01, {"prop": 3.0}, PenguinMove.LINEAR)
	m.sound(0.20, "fish", -9.0, 1.2)
	m.to(0.18, {"fwd_r": 0.95, "lift_r": 0.9, "bend": -0.09}, PenguinMove.OUT)
	m.wait(0.16)
	# blink. That is a fish
	m.to(0.08, {"shut": 0.0, "turn": -0.32, "nod": 0.20})
	m.wait(0.14)
	m.to(0.07, {"shut": 1.0})
	m.to(0.07, {"shut": 0.0})
	m.to(0.14, {"jaw": 0.7, "squash": 0.07, "bend": -0.16, "lift_r": 1.2}, PenguinMove.BACK)
	m.wait(0.12)
	m.sound(0.0, "munch", -8.0, 1.1)
	# gulp - and he laughs
	m.also(0.0, 0.01, {"prop": 1.0}, PenguinMove.LINEAR)
	m.to(0.12, {"jaw": 0.0, "nod": -0.22, "squash": -0.10, "turn": 0.0, "shut": 1.0}, PenguinMove.OUT)
	m.to(0.16, {"squash": 0.08, "shut": 0.0, "joy": 1.0, "nod": -0.10, "jaw": 0.8, "bend": -0.06, "fwd_l": 0.35, "lift_l": 0.95, "fwd_r": 1.1, "lift_r": 0.05, "cock": 0.12}, PenguinMove.BACK)
	for i in 3:
		m.to(0.10, {"squash": -0.03 if i % 2 == 0 else 0.05, "jaw": 0.4 if i % 2 == 0 else 0.9, "tilt": 0.04 if i % 2 == 0 else -0.04})
	m.wait(0.22)
	m.also(0.34, 0.01, {"prop": 0.0}, PenguinMove.LINEAR)
	m.rest(0.38)


static func _shot(m: PenguinMove, tip: Dictionary, pitch: float, way := Vector3(0, 0.15, 1)) -> void:
	m.also(m._now - m._begin, 0.01, {"prop": 1.0}, PenguinMove.LINEAR)
	m.sound(m._now - m._begin, "throw", -8.0, pitch)
	for k in 2:
		var spark := tip.duplicate()
		spark.merge({"color": Color("#a8e4ff") if k == 0 else Color("#ffffff"), "amount": 9, "size": 0.034, "speed": 5.5 - 1.5 * k, "spread": 7.0 + 8.0 * k, "time": 0.55, "way": way, "fall": -0.5})
		m.puff(m._now - m._begin, spark)


## The unicorn scrapes the snow, gallops on the spot with a rainbow of dust behind it, leaps with a full turn in the air - ta-da!
## And the last star lands on the tip of the horn (it goes cross-eyed) and pops.
static func _gallop(m: PenguinMove, size: float) -> void:
	# scrape, scrape, snort
	m.to(0.16, {"nod": 0.26, "bend": 0.14, "squash": -0.07, "lift": 0.20, "fwd": -0.45}, PenguinMove.OUT)
	for i in 2:
		m.to(0.11, {"rz": 0.09 * size, "ry": 0.05 * size, "rp": 0.3, "roll": -0.05}, PenguinMove.OUT)
		m.to(0.11, {"rz": -0.12 * size, "ry": 0.0, "rp": -0.1})
		m.sound(0.0, "scrub", -12.0, 1.4)
		m.puff(0.04, {"at": Vector3(-0.15, 0.03, -0.15) * size, "color": Color("#f4fbff"), "amount": 8, "size": 0.05, "speed": 1.8, "spread": 25.0, "time": 0.5, "way": Vector3(0, 0.7, -1)})
	# gallop on the spot, dust of all colours
	m.to(0.10, {"rz": 0.0, "roll": 0.0, "squash": -0.12}, PenguinMove.OUT)
	m.sound(0.0, "pet_ponycorn", -9.0, 1.2)
	for i in 5:
		m.also(0.0, 0.10, {"feet_p": 0.5, "lz": 0.10 * size, "rz": -0.10 * size}, PenguinMove.OUT)
		m.to(0.10, {"y": 0.13 * size, "pitch": -0.13, "squash": 0.08, "nod": -0.12, "lift": 0.75, "fwd": 0.35, "joy": 1.0, "jaw": 0.5}, PenguinMove.OUT)
		m.puff(0.0, {"at": Vector3(0.12 if i % 2 == 0 else -0.12, 0.10, -0.35) * size, "color": PASTEL[i], "amount": 12, "size": 0.055, "speed": 2.0, "spread": 22.0, "time": 0.9, "way": Vector3(0, 0.9, -1), "fall": -0.5})
		m.also(0.10, 0.10, {"feet_p": 0.0, "lz": -0.06 * size, "rz": 0.06 * size})
		m.to(0.10, {"y": 0.0, "pitch": 0.12, "squash": -0.07, "nod": 0.12, "lift": 0.35, "fwd": -0.35}, PenguinMove.IN)
	# the great leap
	m.to(0.13, {"squash": -0.20, "pitch": 0.0, "feet_z": 0.0, "nod": 0.16, "lift": -0.05, "fwd": -0.6, "jaw": 0.0}, PenguinMove.OUT)
	m.sound(0.08, "rise", -9.0, 1.2)
	m.also(0.13, 0.62, {"yaw": TAU}, PenguinMove.SMOOTH)
	m.to(0.32, {"y": 0.72 * size, "squash": 0.14, "nod": -0.22, "lift": 1.45, "fwd": 0.0, "feet_p": 0.8, "jaw": 0.9}, PenguinMove.OUT)
	for i in 5:
		m.puff(0.05 + 0.08 * i, {"at": Vector3(0.62 * sin(i * 1.4), 0.35 + 0.18 * i, 0.62 * cos(i * 1.4)) * size, "color": PASTEL[i], "amount": 10, "size": 0.042, "speed": 1.1, "spread": 90.0, "time": 0.9, "fall": -0.8})
	m.to(0.30, {"y": 0.0, "feet_p": 0.0}, PenguinMove.IN)
	m.to(0.09, {"squash": -0.17, "lift": 0.8}, PenguinMove.OUT)
	m.puff(0.0, {"color": Color("#f4fbff"), "amount": 14, "size": 0.055, "speed": 1.9, "spread": 80.0, "time": 0.5})
	m.to(0.18, {"squash": 0.08, "lift_l": 1.55, "lift_r": 0.55, "fwd_r": 0.5, "tilt": 0.09, "cock": 0.14, "nod": -0.12, "rz": 0.08 * size, "rp": 0.35}, PenguinMove.BACK)
	m.sound(0.04, "success", -9.0, 1.25)
	m.wait(0.26)
	# a last star on the tip of the horn
	m.to(0.16, {"nod": 0.10, "cock": 0.0, "tilt": 0.0, "lift": 0.35, "joy": 0.0, "jaw": 0.3, "feet_z": 0.0, "feet_p": 0.0, "fwd": 0.0})
	m.sound(0.05, "crystal", -9.0, 1.5)
	m.puff(0.05, {"from": "Head", "at": Vector3(0, 0.80, 0.24), "color": Color("#ffd23f"), "amount": 5, "size": 0.05, "speed": 0.3, "spread": 180.0, "time": 0.5, "fall": 0.0})
	m.wait(0.24)
	m.to(0.09, {"squash": -0.10, "shut": 1.0, "nod": 0.04}, PenguinMove.OUT)
	m.puff(0.0, {"from": "Head", "at": Vector3(0, 0.80, 0.24), "color": Color("#fff3b0"), "amount": 18, "size": 0.032, "speed": 2.2, "spread": 180.0, "time": 0.6, "fall": -1.0})
	m.sound(0.0, "coin", -9.0, 1.3)
	m.to(0.18, {"squash": 0.06, "shut": 0.0, "joy": 1.0, "jaw": 0.9, "nod": -0.14, "lift": 0.8, "cock": -0.10}, PenguinMove.BACK)
	m.wait(0.34)
	m.rest(0.36)
