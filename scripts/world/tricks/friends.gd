extends RefCounted
## Signature tricks of: olek, alchemist, propeller, ola.


## Fills the trick of this species; false = not one of this family. size = 1 for a penguin as tall as Kaniek.
static func make(m: PenguinMove, species: String, size: float, body: Vector3) -> bool:
	match species:
		"olek": _play(m, size)
		"alchemist": _brew(m, size)
		"propeller": _fly(m)
		"ola": _tidy(m, size)
		_: return false
	return true


## Olek plays on his phone: he leans with the game, taps like mad with the other wing... and wins!
static func _play(m: PenguinMove, size: float) -> void:
	# the phone comes before his eyes and he sinks into the game
	m.to(0.16, {"squash": -0.08, "lift_l": -0.15, "nod": -0.10}, PenguinMove.OUT)
	m.to(0.34, {"fwd_l": 2.05, "lift_l": 0.12, "grip": 0.92, "fwd_r": 1.75, "lift_r": 0.45, "squash": 0.0, "nod": 0.20, "turn": -0.10}, PenguinMove.BACK)
	m.sound(0.20, "click", -10.0, 1.2)
	for i in 4:
		var side := 1.0 if i % 2 == 0 else -1.0
		var strong := 0.75 + 0.12 * i
		m.to(0.32 - 0.02 * i, {"tilt": 0.25 * side * strong, "sx": -0.07 * side * size * strong, "twist": 0.16 * side * strong, "cock": 0.15 * side * strong, "bend": 0.05 + 0.02 * i})
		m.also(0.0, 0.22, {"ry" if side > 0.0 else "ly": 0.05 * size * strong, "ly" if side > 0.0 else "ry": 0.0, "lift_l": 0.14 + 0.08 * side})
		for j in 2:  # tap, tap
			m.also(0.14 * j, 0.06, {"fwd_r": 2.0, "lift_r": 0.62, "jaw": 0.35 if j == 0 else 0.0}, PenguinMove.OUT)
			m.also(0.14 * j + 0.06, 0.07, {"fwd_r": 1.70, "lift_r": 0.38})
		m.sound(0.05, "click", -13.0, 1.5 + 0.12 * i)
	# he holds his breath...
	m.to(0.20, {"tilt": 0.0, "sx": 0.0, "twist": 0.0, "cock": 0.0, "bend": 0.12, "nod": 0.30, "squash": -0.10, "feet_y": 0.0, "lift_l": 0.18, "jaw": 0.0, "fwd_r": 1.55}, PenguinMove.OUT)
	m.wait(0.22)
	# yes, yes, yes! The phone goes up and shows the winner
	m.to(0.10, {"squash": -0.20, "nod": 0.05}, PenguinMove.OUT)
	m.to(0.20, {"y": 0.34 * size, "squash": 0.13, "bend": -0.08, "nod": -0.22, "joy": 1.0, "jaw": 1.0, "feet_p": 0.6}, PenguinMove.OUT)
	m.also(0.0, 0.24, {"fwd_l": 0.0, "lift_l": 1.35, "grip": 0.0, "fwd_r": 0.0, "lift_r": 1.60}, PenguinMove.OUT)
	m.sound(0.06, "success", -8.0, 1.15)
	m.sound(0.14, "confetti", -11.0)
	var colors: Array[Color] = [Color("#ffd23f"), Color("#ff6b9d"), Color("#4cc9f0"), Color("#7ae582")]
	for i in colors.size():
		m.puff(0.12 + 0.05 * i, {"at": Vector3((-0.45 + 0.3 * i) * size, 1.25 * size, 0.1), "color": colors[i], "amount": 9, "size": 0.032, "speed": 2.9, "spread": 65.0, "time": 1.2, "fall": -4.5})
	m.to(0.17, {"y": 0.0, "feet_p": 0.0}, PenguinMove.IN)
	m.to(0.08, {"squash": -0.14}, PenguinMove.OUT)
	for i in 2:
		m.to(0.13, {"y": 0.12 * size, "squash": 0.07, "tilt": 0.09 if i == 0 else -0.09, "lift_r": 1.75}, PenguinMove.OUT)
		m.to(0.11, {"y": 0.0, "squash": -0.09, "lift_r": 1.25}, PenguinMove.IN)
	m.to(0.22, {"squash": 0.05, "tilt": 0.09, "cock": 0.16, "lift_r": 0.95, "jaw": 0.7}, PenguinMove.BACK)
	m.wait(0.45)
	m.rest(0.40)


## The alchemist shakes the flask, has a sniff... and poof! But that was exactly what he wanted.
static func _brew(m: PenguinMove, size: float) -> void:
	var mouth := {"from": "WingL", "at": Vector3(-0.02, -0.30, 0.16)}
	m.to(0.26, {"lift_l": 0.35, "fwd_l": 0.55, "turn": -0.40, "nod": 0.12, "tilt": 0.05}, PenguinMove.BACK)
	m.sound(0.20, "shake", -11.0, 1.2)
	for i in 6:  # shake, shake
		var side := 1.0 if i % 2 == 0 else -1.0
		m.to(0.085, {"lift_l": 0.40 + 0.20 * side, "grip": 0.5 if side > 0.0 else 0.15, "sx": 0.02 * side, "squash": 0.03 * side, "cock": 0.05 * side})
	m.to(0.30, {"lift_l": 0.66, "fwd_l": 1.50, "grip": 0.0, "sx": 0.0, "squash": 0.0, "cock": 0.0, "turn": -0.28, "nod": 0.22, "bend": 0.10, "tilt": 0.0})
	m.sound(0.05, "bubbles", -9.0, 1.25)
	for i in 2:  # sniff, sniff
		m.to(0.10, {"nod": 0.10, "squash": 0.05, "shut": 1.0}, PenguinMove.OUT)
		m.to(0.11, {"nod": 0.24, "squash": 0.0})
	for i in 3:
		m.puff(-0.25 + 0.17 * i, _with(mouth, {"color": Color("#c58bff"), "amount": 5, "size": 0.030, "speed": 0.9, "spread": 35.0, "time": 0.7, "fall": 0.8}))
	# it boils over: he looks, leans away...
	m.to(0.14, {"shut": 0.0, "nod": -0.05, "jaw": 0.5, "bend": -0.10, "lift_l": 0.72, "lift_r": 0.5}, PenguinMove.OUT)
	for i in 4:
		m.to(0.045, {"sx": 0.018 if i % 2 == 0 else -0.018, "lift_l": 0.76 if i % 2 == 0 else 0.67})
	# ...poof!
	m.to(0.10, {"bend": -0.24, "nod": -0.22, "squash": -0.14, "sz": -0.05, "shut": 1.0, "lift_r": 1.3, "jaw": 0.0, "sx": 0.0}, PenguinMove.OUT)
	m.sound(0.0, "snow_boom", -8.0, 1.5)
	for k: Array in [[Color("#a455ec"), 0.0, 16], [Color("#5fd38d"), 0.05, 12], [Color("#ff9ad5"), 0.09, 12], [Color("#eef0f5"), 0.02, 10]]:
		m.puff(k[1], _with(mouth, {"color": k[0], "amount": k[2], "size": 0.085, "speed": 1.5, "spread": 85.0, "time": 0.85, "fall": 1.2}))
	m.to(0.26, {"squash": 0.0, "bend": -0.06, "nod": 0.0, "sz": 0.0, "lift_r": 0.35, "lift_l": 0.35}, PenguinMove.BACK)
	# blink... blink
	m.also(0.10, 0.02, {"shut": 0.0})
	m.to(0.12, {"turn": 0.0, "fwd_l": 0.9})
	m.to(0.08, {"shut": 1.0})
	m.to(0.08, {"shut": 0.0})
	m.to(0.22, {"cock": 0.20, "jaw": 0.4})
	# eureka!
	m.to(0.12, {"squash": -0.15, "cock": 0.0, "lift": 0.1, "jaw": 0.0}, PenguinMove.OUT)
	m.to(0.17, {"y": 0.17 * size, "squash": 0.11, "bend": -0.12, "nod": -0.20, "joy": 1.0, "jaw": 0.9, "fwd_l": 0.10, "lift_l": 1.0, "lift_r": 1.75, "fwd_r": 0.25, "feet_p": 0.4}, PenguinMove.OUT)
	m.sound(0.05, "success", -9.0)
	m.puff(0.12, {"at": Vector3(0.45, 1.55, 0.1) * size, "color": Color("#ffe066"), "amount": 14, "size": 0.032, "speed": 2.0, "spread": 80.0, "time": 0.8, "fall": -2.0})
	m.to(0.14, {"y": 0.0, "feet_p": 0.0}, PenguinMove.IN)
	m.to(0.09, {"squash": -0.08}, PenguinMove.OUT)
	m.to(0.20, {"squash": 0.07, "tilt": -0.06, "cock": -0.10, "jaw": 0.4}, PenguinMove.BACK)
	m.wait(0.45)
	m.rest(0.40)


static func _with(place: Dictionary, what: Dictionary) -> Dictionary:
	var out := what.duplicate()
	out.merge(place)
	return out


## The propeller starts, faster, faster - he flies! Until it coughs: thump, on the bottom, and what a laugh.
static func _fly(m: PenguinMove) -> void:
	# he looks up at it, it starts
	m.to(0.30, {"nod": -0.30, "squash": -0.05, "lift": 0.25})
	m.also(0.0, 0.85, {"spin": TAU * 3.0}, PenguinMove.IN)
	m.sound(0.0, "rise", -11.0, 1.1)
	m.to(0.30, {"nod": -0.10, "squash": -0.15, "lift": 0.05, "fwd": -0.4, "bend": 0.06})
	# up on tiptoes and away
	m.to(0.25, {"squash": 0.14, "lift": 0.7, "fwd": 0.0, "bend": 0.0, "nod": -0.18, "feet_p": 0.35, "jaw": 0.7}, PenguinMove.OUT)
	m.also(0.25, 1.62, {"spin": TAU * 17.0}, PenguinMove.LINEAR)
	m.to(0.55, {"y": 0.90, "squash": 0.09, "joy": 1.0, "feet_p": 0.95, "lift": 1.05})
	m.puff(0.05, {"color": Color("#eef6fb"), "amount": 12, "size": 0.05, "speed": 1.8, "spread": 85.0, "time": 0.5, "fall": 0.0})
	m.also(0.0, 0.45, {"roll": 0.16, "x": -0.10, "lz": 0.09, "rz": -0.07})
	for i in 5:  # wobbly, wings like little oars, feet dangling
		var side := 1.0 if i % 2 == 0 else -1.0
		m.also(0.45 + 0.21 * i, 0.21, {"roll": -0.18 * side, "x": 0.13 * side, "yaw": 0.22 * side, "lz": -0.08 * side, "rz": 0.09 * side, "cock": 0.10 * side})
		m.also(0.45 + 0.21 * i, 0.105, {"lift": 1.35}, PenguinMove.OUT)
		m.also(0.555 + 0.21 * i, 0.105, {"lift": 0.75})
	m.to(0.55, {"y": 0.80})
	m.to(0.40, {"y": 0.92})
	# cough, cough
	for i in 2:
		m.to(0.10, {"y": 0.84 - 0.06 * i, "squash": 0.0, "joy": 0.0, "jaw": 0.0, "nod": -0.35, "roll": 0.0, "x": 0.0, "yaw": 0.0, "cock": 0.0}, PenguinMove.OUT)
		m.puff(0.0, {"at": Vector3(0, 2.55, -0.1), "color": Color("#9aa3ad"), "amount": 7, "size": 0.055, "speed": 0.9, "spread": 60.0, "time": 0.6, "fall": 1.0})
		m.sound(0.0, "click", -8.0, 0.55)
		m.to(0.09, {"y": 0.86 - 0.06 * i, "squash": 0.08})
	m.also(0.0, 0.7, {"spin": TAU * 18.0}, PenguinMove.OUT)
	# he hangs for a moment, then drops
	m.to(0.10, {"nod": 0.20, "jaw": 0.8, "lift": 1.5})
	m.to(0.26, {"y": -0.03, "pitch": -0.30, "z": 0.10, "squash": 0.10, "lift": 1.85, "feet_p": -0.5, "feet_z": 0.10, "feet_x": 0.05, "nod": 0.10}, PenguinMove.IN)
	m.also(0.10, 0.16, {"feet_y": 0.16})
	m.to(0.08, {"squash": -0.24, "shut": 1.0, "lift": 0.6, "jaw": 0.0}, PenguinMove.OUT)
	m.sound(0.0, "boing", -8.0, 0.9)
	m.puff(0.0, {"color": Color("#f4fbff"), "amount": 16, "size": 0.06, "speed": 2.0, "spread": 80.0, "time": 0.6})
	m.to(0.22, {"squash": 0.0}, PenguinMove.BACK)
	# and laughs
	m.to(0.08, {"shut": 0.0, "joy": 1.0, "jaw": 0.9, "nod": -0.20})
	for i in 5:
		m.to(0.085, {"squash": -0.05 if i % 2 == 0 else 0.03, "jaw": 0.4 if i % 2 == 0 else 1.0, "lift": 0.45 if i % 2 == 0 else 0.65, "tilt": 0.04 if i % 2 == 0 else -0.04, "lp": -0.7 if i % 2 == 0 else -0.35, "rp": -0.35 if i % 2 == 0 else -0.7})
	m.to(0.12, {"squash": -0.12, "tilt": 0.0, "lift": 0.2, "fwd": 0.4}, PenguinMove.OUT)
	m.rest(0.32)


## Ola "only tidies up": she polishes the air till the stars come out, waltzes with the mop, tosses her hair - and is a star herself.
static func _tidy(m: PenguinMove, size: float) -> void:
	var foam: Array[Color] = [Color("#e9fbff"), Color("#d9b8ff"), Color("#fff3b0")]
	m.to(0.22, {"lift_l": -0.35, "squash": -0.09, "sx": 0.05, "tilt": -0.08, "turn": -0.25, "joy": 1.0, "grip": 0.8}, PenguinMove.OUT)
	m.sound(0.05, "scrub", -10.0, 1.15)
	for i in 4:  # sweeping with the whole body, the hips go the other way
		var side := 1.0 if i % 2 == 0 else -1.0
		m.to(0.27, {"tilt": 0.20 * side, "sx": -0.09 * side * size, "lift_l": 0.02 - 0.45 * side, "squash": -0.07, "ry" if side > 0.0 else "ly": 0.05, "ly" if side > 0.0 else "ry": 0.0})
		m.also(0.0, 0.27, {"twist": 0.22 * side, "turn": -0.30 + 0.12 * side, "cock": -0.12 * side, "lift_r": 0.75 - 0.25 * side, "fwd_r": -0.35 * side})
		m.also(0.10, 0.17, {"squash": 0.02})
		m.puff(0.16, {"from": "WingL", "at": Vector3(-0.28 if side > 0.0 else 0.05, -0.20, 0.10), "color": foam[i % 3], "amount": 9, "size": 0.036, "speed": 1.3, "spread": 80.0, "time": 0.9, "fall": 0.7})
	# a waltz with the mop: one, two, three
	m.to(0.20, {"yaw": -0.40, "tilt": 0.0, "sx": 0.0, "twist": 0.0, "turn": -0.45, "cock": 0.10, "squash": -0.10, "lift_l": 0.10, "grip": 0.0, "fwd_l": 0.75, "fwd_r": 0.9, "lift_r": 0.7, "feet_y": 0.0}, PenguinMove.OUT)
	m.to(1.10, {"yaw": TAU * 2.0})
	m.sound(0.0, "glide", -12.0, 1.2)
	m.also(0.0, 0.30, {"squash": 0.09, "bend": -0.07, "nod": -0.10, "lift_r": 1.05, "fwd_r": 0.1})
	for i in 4:
		m.also(0.05 + 0.25 * i, 0.12, {"y": 0.06 * size, "ly" if i % 2 == 0 else "ry": 0.08, "tilt": 0.07 if i % 2 == 0 else -0.07}, PenguinMove.OUT)
		m.also(0.17 + 0.25 * i, 0.12, {"y": 0.0, "ly" if i % 2 == 0 else "ry": 0.0}, PenguinMove.IN)
		m.puff(0.15 + 0.25 * i, {"at": Vector3(0, 0.12, 0), "color": foam[(i + 1) % 3], "amount": 9, "size": 0.032, "speed": 2.0, "spread": 88.0, "time": 0.7, "fall": 0.4})
	# the hair falls forward... and flies back
	m.to(0.22, {"nod": 0.42, "bend": 0.16, "squash": -0.11, "turn": 0.30, "tilt": 0.05, "cock": 0.12, "lift_r": 0.15, "fwd_r": 0.5, "fwd_l": 0.25, "lift_l": 0.0}, PenguinMove.OUT)
	m.to(0.24, {"nod": -0.34, "bend": -0.15, "squash": 0.07, "turn": -0.32, "cock": -0.12, "tilt": -0.05}, PenguinMove.BACK)
	# a star
	m.to(0.12, {"squash": -0.13, "turn": 0.0, "nod": 0.05, "bend": 0.0, "lift_r": 0.2, "joy": 0.0}, PenguinMove.OUT)
	m.to(0.22, {"squash": 0.09, "bend": -0.10, "nod": -0.16, "lift_l": 0.60, "fwd_l": 0.0, "lift_r": 1.80, "fwd_r": 0.0, "tilt": -0.13, "sx": 0.05, "cock": 0.20, "feet_x": 0.03, "jaw": 0.7, "joy": 1.0}, PenguinMove.BACK)
	m.also(0.0, 0.22, {"rx": 0.10, "rp": -0.30})
	m.sound(0.0, "egg_upgrade", -10.0, 1.1)
	for i in 5:
		var way := TAU * i / 5.0
		m.puff(0.10 + 0.07 * i, {"at": Vector3(sin(way) * 0.75, 1.05 + cos(way) * 0.70, -0.05) * size, "color": [Color("#fff3b0"), Color("#ffffff"), Color("#c79bff")][i % 3], "amount": 9, "size": 0.028, "speed": 1.4, "spread": 180.0, "time": 1.0, "fall": -0.8})
	m.wait(0.75)
	m.rest(0.45)
