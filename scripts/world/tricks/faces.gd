extends RefCounted
## Signature tricks of: adelie, chef, sleepy, rich, goofy.

const GOLD := Color("#ffc62e")


## Fills the trick of this species; false = not one of this family. size = 1 for a penguin as tall as Kaniek.
static func make(m: PenguinMove, species: String, size: float, body: Vector3) -> bool:
	match species:
		"adelie": _peekaboo(m, size)
		"chef": _pancake(m, size)
		"sleepy": _doze(m, size)
		"rich": _money(m, size)
		"goofy": _tongue(m, size, body)
		_: return false
	return true


## Where is the penguin? Behind its wings! It peeks out on one side, on the other... BOO!
static func _peekaboo(m: PenguinMove, size: float) -> void:
	m.to(0.18, {"squash": 0.06, "nod": -0.12, "lift": 0.6, "fwd": 0.8}, PenguinMove.OUT)
	m.to(0.24, {"squash": -0.12, "nod": 0.30, "bend": 0.05, "lift": 1.92, "fwd": 2.05, "shut": 1.0})
	m.wait(0.32)
	for i in 2:
		var side := 1.0 if i == 0 else -1.0
		var near := "r" if side > 0.0 else "l"
		m.to(0.26, {"tilt": -0.17 * side, "sx": 0.05 * side * size, "cock": -0.26 * side, "turn": -0.18 * side, "nod": 0.06, "squash": -0.02, "shut": 0.0})
		m.also(0.0, 0.24, {"lift_" + near: 1.20, "fwd_" + near: 1.90})
		m.sound(0.10, "click", -14.0, 1.5 + 0.2 * i)
		m.wait(0.22)
		m.to(0.14, {"tilt": 0.0, "sx": 0.0, "cock": 0.0, "turn": 0.0, "nod": 0.30, "squash": -0.12, "lift": 1.92, "fwd": 2.05, "shut": 1.0}, PenguinMove.OUT)
		m.wait(0.10)
	# it giggles behind the wings
	for i in 4:
		m.to(0.06, {"squash": -0.17 if i % 2 == 0 else -0.11})
	m.to(0.12, {"squash": -0.24, "nod": 0.28}, PenguinMove.OUT)
	m.to(0.18, {"y": 0.38 * size, "squash": 0.14, "bend": -0.12, "nod": -0.22, "jaw": 1.2, "feet_p": 0.6, "shut": 0.0}, PenguinMove.OUT)
	m.also(0.0, 0.13, {"lift": 1.25, "fwd": 0.25}, PenguinMove.BACK)
	m.also(0.02, 0.15, {"feet_x": 0.06 * size})
	m.sound(0.0, "boing", -8.0, 1.25)
	m.puff(0.0, {"color": Color("#f4fbff"), "amount": 16, "speed": 2.6, "spread": 75.0, "size": 0.045, "time": 0.6})
	m.to(0.17, {"y": 0.0, "feet_p": 0.0}, PenguinMove.IN)
	m.also(0.06, 0.12, {"lift": 1.45})
	m.to(0.09, {"squash": -0.16, "joy": 1.0, "nod": 0.05, "lift": 0.95}, PenguinMove.OUT)
	for i in 4:  # ha, ha, ha!
		var side := 1.0 if i % 2 == 0 else -1.0
		m.to(0.10, {"squash": 0.03 if i % 2 == 0 else -0.07, "tilt": 0.05 * side, "cock": 0.10 * side, "jaw": 0.9 if i % 2 == 0 else 0.4, "bend": -0.08})
	m.wait(0.10)
	m.rest(0.36)


## Stir, stir, stir... hop! The pancake flies out of the hat, turns up there and falls back into it. A kiss for the cook!
static func _pancake(m: PenguinMove, size: float) -> void:
	m.to(0.26, {"lift_l": 0.30, "fwd_l": 1.55, "lift_r": 0.75, "fwd_r": 1.35, "nod": 0.22, "bend": 0.05, "turn": 0.10, "squash": -0.04})
	for i in 4:  # one wing is the bowl, the other one the spoon
		m.to(0.11, {"fwd_r": 1.75, "lift_r": 0.80, "sx": 0.025 * size, "twist": 0.05, "cock": 0.06})
		if i % 2 == 0:
			m.sound(0.0, "brush", -14.0, 1.3)
		m.to(0.11, {"fwd_r": 1.30, "lift_r": 0.55, "sx": -0.025 * size, "twist": -0.05, "cock": -0.06})
		m.also(-0.05, 0.11, {"squash": -0.07 if i % 2 == 0 else -0.03})
	m.to(0.16, {"squash": -0.22, "lift": 0.10, "fwd": 1.0, "nod": 0.12, "sx": 0.0, "twist": 0.0, "cock": 0.0, "turn": 0.0}, PenguinMove.OUT)
	m.to(0.16, {"squash": 0.12, "y": 0.14 * size, "lift": 1.55, "fwd": 0.55, "nod": -0.12, "bend": -0.04, "jaw": 0.8, "feet_p": 0.5}, PenguinMove.OUT)
	m.sound(0.02, "jump", -8.0, 1.1)
	m.also(0.02, 0.50, {"flame": 3.1}, PenguinMove.OUT)
	m.puff(0.06, {"from": "Head", "at": Vector3(0, 0.62, -0.05), "color": Color.WHITE, "amount": 9, "speed": 1.6, "spread": 60.0, "size": 0.035, "time": 0.5})
	m.to(0.15, {"y": 0.0, "squash": -0.04, "feet_p": 0.0}, PenguinMove.IN)
	m.also(0.05, 0.22, {"lift": 1.25, "fwd": 0.9, "nod": -0.24})
	m.to(0.22, {"tilt": 0.05, "squash": 0.03, "ly": 0.04 * size})
	m.to(0.20, {"tilt": -0.05, "ly": 0.0, "ry": 0.04 * size})
	m.also(0.0, 0.40, {"flame": 0.0}, PenguinMove.IN)
	m.to(0.20, {"tilt": 0.0, "ry": 0.0, "squash": 0.06, "nod": -0.02, "lift": 1.5})
	m.to(0.10, {"squash": -0.22, "nod": 0.10, "jaw": 0.0, "shut": 1.0, "lift": 0.75, "fwd": 0.2}, PenguinMove.OUT)
	m.sound(0.0, "boing", -10.0, 0.85)
	m.puff(0.0, {"from": "Head", "at": Vector3(0, 0.60, -0.05), "color": Color.WHITE, "amount": 14, "speed": 2.0, "spread": 80.0, "size": 0.045, "time": 0.6})
	m.to(0.26, {"squash": 0.0, "shut": 0.0}, PenguinMove.ELASTIC)
	# mmm... mwah!
	m.to(0.22, {"lift_r": 1.22, "fwd_r": 2.35, "lift_l": 0.15, "fwd_l": -0.35, "nod": 0.10, "squash": -0.05, "shut": 1.0, "turn": 0.10})
	m.wait(0.16)
	m.to(0.18, {"lift_r": 1.35, "fwd_r": 0.55, "nod": -0.20, "bend": -0.12, "squash": 0.08, "jaw": 0.7, "turn": 0.22, "cock": 0.12, "shut": 0.0, "joy": 1.0}, PenguinMove.BACK)
	m.puff(0.05, {"from": "Jaw", "at": Vector3(0, 0.05, 0.20), "way": Vector3(0.7, 0.8, 0.5), "color": Color("#ffe27a"), "amount": 12, "speed": 2.4, "spread": 28.0,
		"size": 0.035, "time": 0.7, "fall": -2.0})
	m.sound(0.04, "success", -13.0, 1.15)
	m.wait(0.42)
	m.rest(0.36)


## A yawn, and it sleeps on its feet: it sways to one side, to the other, further and further... Whoops! No, no, I was not sleeping.
static func _doze(m: PenguinMove, size: float) -> void:
	m.to(0.34, {"squash": 0.07, "nod": -0.30, "bend": -0.10, "jaw": 1.1, "lift": 0.95, "shut": 1.0})
	m.sound(0.06, "coo", -10.0, 0.7)
	m.wait(0.16)
	m.to(0.36, {"squash": -0.08, "nod": 0.36, "bend": 0.08, "jaw": 0.0, "lift": 0.0})
	var side := 1.0
	for angle: float in [0.10, 0.17, 0.27]:
		m.to(0.36, {"tilt": angle * side, "sx": -0.10 * angle * side, "cock": 0.7 * angle * side})
		m.also(0.05, 0.32, {"lift_l": 0.9 * angle, "lift_r": 0.9 * angle, "ly" if side < 0.0 else "ry": 0.16 * angle * size, "ry" if side < 0.0 else "ly": 0.0})
		m.puff(0.16, {"from": "Head", "at": Vector3(0.10, 0.02, 0.45), "color": Color("#cfeaff"), "amount": 2, "speed": 0.5, "spread": 25.0, "size": 0.035, "time": 0.9, "fall": 0.5})
		side = -side
	m.to(0.42, {"tilt": -0.50, "sx": 0.06 * size, "cock": -0.25, "ry": 0.0, "ly": 0.13 * size, "lp": 0.3}, PenguinMove.IN)
	m.also(0.10, 0.30, {"lift": 0.4})
	# awake!
	m.to(0.09, {"shut": 0.0, "jaw": 1.2, "lift_l": 1.7, "lift_r": 0.9, "nod": -0.15, "cock": 0.10}, PenguinMove.OUT)
	m.sound(0.0, "boing", -9.0, 1.3)
	for i in 3:
		m.to(0.06, {"lift_l": 1.2 if i % 2 == 0 else 1.8, "lift_r": 1.3 if i % 2 == 0 else 0.7, "tilt": -0.46 if i % 2 == 0 else -0.50})
	m.to(0.17, {"tilt": 0.10, "sx": 0.0, "cock": 0.0, "ly": 0.0, "lp": 0.0, "squash": 0.10, "bend": -0.05, "y": 0.10 * size, "lift": 1.1}, PenguinMove.OUT)
	m.to(0.11, {"y": 0.0, "tilt": 0.0, "squash": -0.12, "jaw": 0.0, "lift": 0.4}, PenguinMove.IN)
	m.to(0.12, {"squash": 0.05, "nod": -0.05, "turn": 0.70})  # did anybody see that?
	m.wait(0.14)
	m.to(0.14, {"turn": -0.70})
	m.wait(0.14)
	# la, la, la...
	m.to(0.22, {"turn": 0.25, "nod": -0.24, "cock": 0.12, "lift": 0.02, "fwd": -0.75, "bend": -0.06, "sx": 0.03 * size, "jaw": 0.25})
	m.to(0.16, {"sx": -0.03 * size, "cock": -0.06, "turn": 0.10})
	m.rest(0.32)


## Bling! It shakes its golden bracelet, throws money into the air and swaggers in the golden rain.
static func _money(m: PenguinMove, size: float) -> void:
	m.to(0.30, {"lift_l": 1.05, "fwd_l": 1.05, "turn": -0.50, "nod": 0.10, "tilt": -0.05, "squash": 0.03, "lift_r": 0.12, "fwd_r": -0.35}, PenguinMove.BACK)
	m.wait(0.08)
	for i in 3:
		m.to(0.07, {"lift_l": 1.30, "fwd_l": 0.90})
		m.to(0.07, {"lift_l": 0.95, "fwd_l": 1.10})
		if i != 1:
			m.puff(0.0, {"from": "WingL", "at": Vector3(0, -0.36, 0), "color": Color("#ffe88a"), "amount": 5, "speed": 1.4, "spread": 90.0, "size": 0.022, "time": 0.4, "fall": -2.0})
			m.sound(0.0, "coin", -13.0, 1.5 + 0.1 * i)
	m.to(0.20, {"squash": -0.20, "lift": 0.10, "fwd": 0.9, "turn": 0.0, "nod": 0.16, "tilt": 0.0, "bend": 0.08}, PenguinMove.OUT)
	m.to(0.17, {"squash": 0.12, "lift": 1.65, "fwd": 0.25, "nod": -0.24, "bend": -0.12, "jaw": 0.7, "y": 0.10 * size}, PenguinMove.OUT)
	for i in 2:
		var side := -1.0 if i == 0 else 1.0
		m.puff(0.05, {"at": Vector3(0.55 * side, 1.25, 0.25) * size, "way": Vector3(0.12 * side, 1.0, 0.10), "color": GOLD, "amount": 20, "speed": 5.2, "spread": 26.0,
			"size": 0.045, "time": 1.7, "fall": -6.5})
	m.sound(0.03, "confetti", -12.0, 1.0)
	m.sound(0.35, "coin", -10.0, 1.0)
	m.to(0.13, {"y": 0.0, "squash": -0.06}, PenguinMove.IN)
	m.to(0.18, {"squash": 0.04, "lift": 1.15, "fwd": 0.0, "jaw": 0.0, "nod": -0.18})
	# the swagger: shoulders and hips against each other
	for i in 4:
		var side := 1.0 if i % 2 == 0 else -1.0
		var up := "r" if side > 0.0 else "l"
		var down := "l" if side > 0.0 else "r"
		m.to(0.24, {"sx": -0.07 * side * size, "tilt": -0.13 * side, "twist": 0.22 * side, "cock": 0.16 * side, "turn": -0.12 * side, "squash": 0.04})
		m.also(0.0, 0.12, {up + "y": 0.07 * size, up + "z": 0.05 * size, up + "p": -0.2}, PenguinMove.OUT)
		m.also(0.12, 0.12, {up + "y": 0.0, up + "z": 0.0, up + "p": 0.0}, PenguinMove.IN)
		m.also(0.03, 0.24, {"lift_" + up: 0.75, "fwd_" + up: -0.5, "lift_" + down: 0.45, "fwd_" + down: 0.95})
		m.also(0.18, 0.08, {"squash": -0.05})
		if i == 1:
			m.sound(0.0, "coin", -12.0, 1.2)
	m.to(0.24, {"sx": 0.0, "tilt": -0.07, "twist": -0.28, "turn": 0.30, "cock": -0.12, "nod": -0.20, "bend": -0.14, "squash": 0.07}, PenguinMove.BACK)
	m.also(0.0, 0.26, {"lift_l": 1.25, "fwd_l": 0.55, "lift_r": 0.20, "fwd_r": -0.50}, PenguinMove.BACK)
	m.puff(0.14, {"from": "WingL", "at": Vector3(0, -0.36, 0), "color": Color("#ffe88a"), "amount": 7, "speed": 1.4, "spread": 90.0, "size": 0.025, "time": 0.5, "fall": -2.0})
	m.sound(0.14, "coin", -11.0, 1.6)
	m.wait(0.42)
	m.rest(0.38)


## A snowflake! Yum! It runs after it in a circle with its tongue out, gets dizzy and falls on its bottom. Hee, hee, hee!
static func _tongue(m: PenguinMove, size: float, body: Vector3) -> void:
	var flake := {"color": Color.WHITE, "amount": 1, "speed": 0.5, "spread": 10.0, "size": 0.05, "time": 1.0, "way": Vector3.DOWN, "fall": -0.4}
	m.to(0.22, {"nod": -0.28, "turn": 0.25, "squash": 0.05, "lift": 0.35, "cock": 0.12})
	m.puff(0.0, flake.merged({"at": Vector3(0.35, 1.95, 0.55) * size}))
	m.wait(0.16)
	for i in 2:  # slurp! missed
		m.to(0.10, {"squash": -0.10, "nod": -0.10, "bend": 0.05, "flame": 0.0}, PenguinMove.OUT)
		m.to(0.11, {"y": 0.13 * size, "squash": 0.10, "nod": -0.32, "bend": 0.12, "reach": 0.05, "jaw": 0.7, "flame": 1.5, "lift": 1.0, "turn": 0.3 if i == 0 else -0.3}, PenguinMove.OUT)
		m.sound(0.0, "munch", -13.0, 1.4)
		m.to(0.10, {"y": 0.0, "jaw": 0.2, "flame": 0.5}, PenguinMove.IN)
	# round and round
	var steps := 14
	for i in steps:
		var angle := TAU * 2.0 * float(i + 1) / steps
		var far := 0.26 * size * sin(PI * float(i + 1) / steps)
		var foot := "r" if i % 2 == 0 else "l"
		m.to(0.085, {"yaw": angle, "x": -far * cos(angle), "z": far * sin(angle)}, PenguinMove.LINEAR)
		m.also(0.0, 0.045, {foot + "y": 0.09 * size, "y": 0.035 * size}, PenguinMove.OUT)
		m.also(0.045, 0.04, {foot + "y": 0.0, "y": 0.0}, PenguinMove.IN)
		if i == 0:
			m.also(0.0, 0.18, {"bend": 0.22, "nod": -0.30, "tilt": 0.10, "lift": 1.1, "fwd": -0.3, "flame": 1.3, "jaw": 0.6, "turn": 0.35, "squash": -0.03, "reach": 0.05})
			m.sound(0.0, "slide", -15.0, 1.4)
		if i % 5 == 1:
			m.puff(0.0, flake.merged({"at": Vector3(0.3, 1.8, 0.6) * size, "time": 0.6}))
	# everything goes round
	m.to(0.20, {"bend": 0.0, "reach": 0.0, "turn": -0.2, "tilt": -0.16, "sx": 0.04 * size, "cock": 0.24, "nod": -0.05, "flame": 0.3, "lift": 0.5, "fwd": 0.0})
	m.to(0.20, {"tilt": 0.17, "sx": -0.04 * size, "cock": -0.24, "turn": 0.2, "nod": 0.12})
	# plop
	var lean := -0.42
	var drop := PenguinTricks.lying(body, lean)
	m.to(0.17, {"pitch": lean, "y": drop + 0.05 * size, "tilt": 0.0, "sx": 0.0, "cock": 0.0, "turn": 0.0, "nod": 0.05, "lift": 1.4, "jaw": 0.7}, PenguinMove.IN)
	m.also(0.02, 0.15, {"feet_z": 0.12 * size, "feet_p": -0.35, "feet_x": 0.03 * size})
	m.to(0.06, {"y": drop, "squash": -0.16}, PenguinMove.OUT)
	m.sound(0.0, "boing", -9.0, 0.8)
	m.puff(0.0, {"color": Color("#f4fbff"), "amount": 14, "speed": 2.0, "spread": 80.0, "size": 0.045, "time": 0.5, "at": Vector3(0, 0.05, -0.2)})
	m.also(0.06, 0.24, {"squash": 0.0, "lift": 0.75, "nod": 0.20, "joy": 1.0}, PenguinMove.ELASTIC)
	m.wait(0.24)
	for i in 6:  # the feet laugh too
		var side := 1.0 if i % 2 == 0 else -1.0
		m.to(0.085, {"squash": 0.03 * side, "cock": 0.10 * side, "jaw": 0.9 if i % 2 == 0 else 0.3, "lp": -0.35 + 0.22 * side, "rp": -0.35 - 0.22 * side, "flame": 0.4 * side})
	m.to(0.14, {"squash": -0.12, "nod": 0.3, "lift": 0.3, "fwd": 0.7, "cock": 0.0, "flame": 0.0}, PenguinMove.OUT)
	m.to(0.24, {"pitch": 0.0, "y": 0.0, "squash": 0.05, "feet_z": 0.0, "feet_p": 0.0, "feet_x": 0.0, "nod": 0.0, "jaw": 0.2})
	m.rest(0.26)
