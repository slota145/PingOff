extends RefCounted
## Signature tricks of: domka, gocha, kacha.

const ROSE: Array[Color] = [Color("#ff9cc2"), Color("#ffd0df"), Color("#f4709a")]
const MAGIC: Array[Color] = [Color("#a35cff"), Color("#e2b8ff"), Color("#6a35d9")]


## Fills the trick of this species; false = not one of this family. size = 1 for a penguin as tall as Kaniek.
static func make(m: PenguinMove, species: String, size: float, _body: Vector3) -> bool:
	match species:
		"domka": _powder(m, size)
		"gocha": _portals(m, size)
		"kacha": _egg(m, size)
		_: return false
	return true


## Domka powders her face before the mirror... the powder tickles... ATCHOO! Out of the pink cloud comes a wink and a kiss.
## (prop: 1 = the puff, 2 = the wink, 3 = the wink and the kiss; flame = how far the kiss has flown, forward is below zero)
static func _powder(m: PenguinMove, size: float) -> void:
	# how pretty, from the left and from the right
	m.to(0.30, {"fwd_r": 1.60, "lift_r": 0.62, "turn": 0.30, "cock": 0.14, "squash": 0.03, "twist": 0.10}, PenguinMove.BACK)
	m.sound(0.12, "crystal", -14.0, 1.5)
	m.to(0.24, {"cock": -0.16, "turn": 0.18, "tilt": -0.05, "nod": -0.06})
	# the powder: pat, pat, pat, faster and faster
	m.also(0.10, 0.01, {"prop": 1.0}, PenguinMove.LINEAR)
	m.also(0.08, 0.20, {"fwd_l": 1.70, "lift_l": 0.95}, PenguinMove.OUT)
	m.to(0.12, {"cock": 0.0, "tilt": 0.0})
	for i in 5:
		var side := 1.0 if i % 2 == 0 else -1.0
		m.to(0.105 - 0.008 * i, {"fwd_l": 2.18, "lift_l": 1.22, "nod": 0.10, "cock": 0.10 * side, "turn": 0.12 + 0.10 * side, "shut": 1.0, "squash": -0.03}, PenguinMove.OUT)
		m.sound(0.06, "pillow_puff", -15.0, 1.7 + 0.08 * i)
		m.puff(0.07, {"from": "Head", "at": Vector3(0.12 * side, -0.05, 0.42), "color": ROSE[i % 3], "amount": 9, "size": 0.036, "speed": 0.9, "spread": 85.0, "time": 0.9, "way": Vector3(0, 0.6, 1), "fall": 0.25})
		m.to(0.085 - 0.006 * i, {"fwd_l": 1.75, "lift_l": 1.0, "squash": 0.02, "nod": 0.0})
	# oh... it tickles... ah... aah...
	m.to(0.12, {"shut": 0.0, "cock": 0.0, "turn": 0.0, "nod": -0.08, "fwd_l": 1.2, "lift_l": 0.7, "fwd_r": 0.7, "lift_r": 0.45})
	for i in 3:
		m.to(0.13, {"nod": -0.20 - 0.11 * i, "jaw": 0.4 + 0.25 * i, "shut": 1.0, "squash": 0.05 + 0.04 * i, "bend": -0.05 - 0.04 * i, "lift_l": 0.7 + 0.15 * i}, PenguinMove.OUT)
		m.to(0.07, {"nod": -0.13 - 0.11 * i, "squash": 0.02 + 0.04 * i})
	# ...tchoo!
	m.squeak = m.length + 0.02
	m.to(0.09, {"nod": 0.52, "bend": 0.34, "squash": -0.20, "jaw": 1.2, "lift_l": 1.25, "fwd_l": -0.35, "lift_r": 1.0, "fwd_r": -0.2, "y": 0.05 * size}, PenguinMove.IN)
	m.sound(0.03, "poof", -8.0, 1.35)
	m.also(0.02, 0.01, {"prop": 0.0}, PenguinMove.LINEAR)
	for k: Array in [[0, 26, 0.105, 1.9], [1, 26, 0.12, 1.3], [2, 14, 0.06, 2.8]]:
		m.puff(0.05, {"at": Vector3(0, 0.95, 0.45) * size, "color": ROSE[k[0]], "amount": k[1], "size": k[2], "speed": k[3], "spread": 110.0, "time": 1.0, "way": Vector3(0, 0.35, 1), "fall": 0.35})
	m.to(0.12, {"y": 0.0, "squash": -0.10}, PenguinMove.IN)
	m.to(0.26, {"nod": -0.05, "bend": 0.0, "squash": 0.0, "jaw": 0.0, "lift_l": 0.15, "fwd_l": 0.0, "lift_r": 0.25, "fwd_r": 0.35}, PenguinMove.BACK)
	# blink, blink. Did anybody see that?
	m.to(0.08, {"shut": 0.0, "turn": -0.45}, PenguinMove.OUT)
	m.wait(0.12)
	m.to(0.14, {"turn": 0.45})
	m.wait(0.10)
	# never mind: a wink...
	m.to(0.18, {"turn": -0.10, "cock": 0.22, "tilt": -0.10, "sx": 0.05 * size, "twist": 0.18, "lift_r": 0.55, "jaw": 0.25}, PenguinMove.BACK)
	m.also(0.10, 0.01, {"prop": 2.0}, PenguinMove.LINEAR)
	m.sound(0.10, "crystal", -11.0, 1.9)
	m.puff(0.11, {"from": "Head", "at": Vector3(0.24, 0.10, 0.36), "color": Color("#fff3b0"), "amount": 7, "size": 0.028, "speed": 1.2, "spread": 80.0, "time": 0.5, "way": Vector3(0.6, 0.6, 0.6), "fall": 0.0})
	# ...and a kiss
	m.to(0.20, {"fwd_l": 1.95, "lift_l": 1.02, "nod": 0.10, "bend": 0.07, "jaw": 0.0}, PenguinMove.OUT)
	m.to(0.16, {"fwd_l": 1.05, "lift_l": 0.85, "nod": -0.12, "bend": -0.05, "jaw": 0.55, "squash": 0.06}, PenguinMove.OUT)
	m.also(0.0, 0.01, {"prop": 3.0}, PenguinMove.LINEAR)
	m.also(0.0, 0.62, {"flame": -1.05}, PenguinMove.OUT)
	m.sound(0.0, "kiss", -7.0)
	for i in 4:
		m.puff(0.08 + 0.11 * i, {"from": "Head", "at": Vector3(0.05 * (-1.0 if i % 2 == 0 else 1.0), -0.02 + 0.09 * i, 0.55 + 0.24 * i), "color": ROSE[i % 3], "amount": 5, "size": 0.030, "speed": 0.5, "spread": 180.0, "time": 0.7, "fall": -0.4})
	m.wait(0.46)
	m.also(0.61, 0.01, {"prop": 2.0}, PenguinMove.LINEAR)
	m.to(0.30, {"cock": 0.10, "jaw": 0.2})
	m.also(0.16, 0.01, {"prop": 0.0, "joy": 1.0}, PenguinMove.LINEAR)
	m.also(0.02, 0.01, {"flame": 0.0}, PenguinMove.LINEAR)
	m.wait(0.16)
	m.rest(0.36)


## The flame on Gocha's wing grows, she draws a circle with it - a portal! In she goes... and comes out behind, and flicks her hair.
## (prop: 1 = a small portal on the ground, 2 = the big one. It hangs on her left foot, which stays up on the ground while she sinks.)
static func _portals(m: PenguinMove, size: float) -> void:
	var down := 2.5 * size
	var hand := {"from": "WingL", "at": Vector3(-0.05, -0.42, 0.06)}
	# watch this
	m.to(0.34, {"lift_l": 0.16, "fwd_l": 0.55, "turn": -0.42, "nod": 0.05, "squash": 0.03, "cock": -0.08}, PenguinMove.BACK)
	m.also(0.10, 0.45, {"flame": 1.3}, PenguinMove.BACK)
	m.sound(0.10, "flame_puff", -9.0, 1.3)
	m.puff(0.22, _with(hand, {"color": MAGIC[1], "amount": 12, "size": 0.034, "speed": 1.6, "spread": 35.0, "time": 0.7, "fall": 1.0}))
	m.wait(0.12)
	# the circle: wing and hips
	m.to(0.12, {"fwd_l": 1.0, "lift_l": -0.45, "turn": -0.15, "flame": 0.7, "squash": -0.08, "nod": 0.12, "cock": 0.0}, PenguinMove.OUT)
	m.sound(0.0, "portal", -7.0)
	for i in range(1, 13):
		var a := TAU * i / 12.0
		m.to(0.062, {"fwd_l": 1.05 + 0.65 * sin(a), "lift_l": 0.15 - 0.60 * cos(a), "tilt": 0.10 * sin(a), "sx": -0.04 * sin(a) * size, "squash": -0.08 * cos(a)}, PenguinMove.LINEAR)
		m.puff(0.0, {"at": Vector3(-0.30 + 0.42 * sin(a), 0.92 - 0.46 * cos(a), 0.72) * size, "color": MAGIC[i % 3], "amount": 7, "size": 0.042, "speed": 0.35, "spread": 180.0, "time": 0.85, "fall": 0.0})
	# down with it: the portal opens under her feet
	m.to(0.13, {"lift_l": 1.0, "fwd_l": 0.7, "tilt": 0.0, "sx": 0.0, "squash": 0.06, "nod": -0.12}, PenguinMove.OUT)
	m.to(0.12, {"lift_l": -0.35, "fwd_l": 0.55, "squash": -0.12, "nod": 0.30, "flame": 0.0}, PenguinMove.IN)
	m.also(0.10, 0.01, {"prop": 1.0}, PenguinMove.LINEAR)
	m.also(0.19, 0.01, {"prop": 2.0}, PenguinMove.LINEAR)
	_ring(m, 0.12, size)
	m.sound(0.10, "flame_puff", -10.0, 0.8)
	m.wait(0.22)
	# a little bow of the head, a hop - and gone
	m.to(0.18, {"y": 0.22 * size, "ly": -0.22 * size, "squash": 0.08, "nod": -0.08, "lift_l": 0.35, "lift_r": 0.85, "fwd_l": 0.2, "joy": 1.0}, PenguinMove.OUT)
	m.also(0.0, 0.52, {"yaw": TAU}, PenguinMove.SMOOTH)
	m.to(0.34, {"y": -down, "ly": down, "lift_r": 1.7, "lift_l": 0.75}, PenguinMove.IN)
	m.sound(0.10, "ninja_vanish", -10.0, 0.8)
	_ring(m, 0.28, size)
	m.wait(0.10)
	m.to(0.01, {"prop": 1.0}, PenguinMove.LINEAR)
	m.wait(0.08)
	m.to(0.01, {"prop": 0.0, "ly": 0.0}, PenguinMove.LINEAR)
	# where is she?
	m.wait(0.20)
	m.to(0.01, {"z": -0.75 * size, "lift": 0.2, "fwd": 0.0, "nod": 0.0, "joy": 0.0}, PenguinMove.LINEAR)
	m.to(0.01, {"ly": down, "prop": 1.0}, PenguinMove.LINEAR)
	m.sound(0.0, "portal", -9.0, 1.25)
	m.wait(0.07)
	m.to(0.01, {"prop": 2.0}, PenguinMove.LINEAR)
	_ring(m, 0.0, size, -0.75)
	m.wait(0.12)
	# up out of another one
	m.to(0.32, {"y": 0.20 * size, "ly": -0.20 * size, "lift": 1.25, "squash": 0.10}, PenguinMove.OUT)
	m.also(0.0, 0.48, {"yaw": TAU * 2.0}, PenguinMove.OUT)
	m.to(0.15, {"y": 0.0, "ly": 0.0}, PenguinMove.IN)
	m.sound(0.12, "egg_land", -14.0, 1.4)
	m.to(0.10, {"squash": -0.12, "lift": 0.35}, PenguinMove.OUT)
	m.also(0.05, 0.01, {"prop": 1.0}, PenguinMove.LINEAR)
	m.also(0.14, 0.01, {"prop": 0.0}, PenguinMove.LINEAR)
	# the hair falls forward... and flies back
	m.to(0.20, {"z": -0.42 * size, "nod": 0.40, "bend": 0.15, "turn": 0.35, "cock": 0.14, "squash": -0.06, "lift_r": 0.2, "fwd_r": 0.7, "ry": 0.06 * size}, PenguinMove.OUT)
	m.also(0.10, 0.10, {"ry": 0.0})
	m.to(0.22, {"z": 0.0, "nod": -0.30, "bend": -0.14, "turn": -0.38, "cock": -0.14, "squash": 0.07, "lift_r": 1.05, "fwd_r": 0.9, "ly": 0.05 * size}, PenguinMove.BACK)
	m.also(0.12, 0.10, {"ly": 0.0})
	m.sound(0.02, "glide", -13.0, 1.5)
	m.puff(0.10, {"from": "Head", "at": Vector3(0, 0.1, -0.35), "color": MAGIC[1], "amount": 14, "size": 0.030, "speed": 1.6, "spread": 80.0, "time": 0.8, "way": Vector3(0.6, 0.7, -0.3), "fall": -0.6})
	# that is how it is done
	m.to(0.24, {"nod": -0.08, "bend": -0.04, "turn": 0.05, "cock": 0.12, "tilt": -0.09, "sx": 0.05 * size, "twist": 0.12, "squash": 0.02, "lift_l": 0.10, "fwd_l": 0.35, "lift_r": 0.45, "fwd_r": 0.25}, PenguinMove.BACK)
	m.also(0.06, 0.30, {"flame": 1.0}, PenguinMove.BACK)
	m.sound(0.08, "star_dust", -12.0, 1.1)
	m.puff(0.16, _with(hand, {"color": MAGIC[0], "amount": 14, "size": 0.036, "speed": 1.7, "spread": 45.0, "time": 0.8, "fall": 0.6}))
	m.wait(0.42)
	m.rest(0.38)


## Violet sparks that jump out of a portal on the ground.
static func _ring(m: PenguinMove, delay: float, size: float, z := 0.0) -> void:
	for i in 3:
		m.puff(delay + 0.02 * i, {"at": Vector3(0, 0.12, z * size), "color": MAGIC[i], "amount": 16, "size": [0.05, 0.036, 0.065][i], "speed": [2.4, 3.2, 1.7][i], "spread": 62.0, "time": 0.8, "fall": -3.0})


static func _with(place: Dictionary, what: Dictionary) -> Dictionary:
	var out := what.duplicate()
	out.merge(place)
	return out


## Kacha tosses an egg in the pan: up, higher, up to the sky! ...Where is it? PLOP. She laughs so much that it hops back into the pan.
## (prop: 1 = the flat pan with the egg, 2 = the egg goes straight up, 3 = it flies between the pan and her head, 4 = it is on her head;
## flame = how far it has flown: radians on its lever)
static func _egg(m: PenguinMove, size: float) -> void:
	var over := 3.794  # the whole way from the pan to the head
	var pan := {"at": Vector3(-0.29, 0.86, 1.0)}
	m.to(0.10, {"squash": -0.08, "nod": 0.10}, PenguinMove.OUT)
	m.to(0.20, {"fwd_l": 1.15, "lift_l": 0.35, "squash": 0.0, "turn": -0.12, "nod": 0.24, "fwd_r": 0.5, "lift_r": 0.35}, PenguinMove.BACK)
	m.also(0.06, 0.01, {"prop": 1.0}, PenguinMove.LINEAR)
	m.sound(0.05, "sizzle", -14.0, 1.2)
	m.puff(0.20, _with(pan, {"color": Color("#ffffff"), "amount": 5, "size": 0.045, "speed": 0.6, "spread": 25.0, "time": 0.9, "fall": 0.5}))
	m.wait(0.06)
	for i in 2:  # one, two: each time higher
		var high: float = [0.42, 0.98][i]
		var half: float = [0.16, 0.25][i]
		m.to(0.13, {"squash": -0.13 - 0.04 * i, "bend": 0.07, "nod": 0.28, "lift_l": 0.35 - 0.10 * i}, PenguinMove.OUT)
		m.to(0.09, {"squash": 0.08 + 0.03 * i, "bend": -0.03, "nod": 0.05, "lift_l": 0.46, "lift_r": 0.6 + 0.4 * i, "y": 0.05 * i * size}, PenguinMove.OUT)
		m.also(0.04, 0.01, {"prop": 2.0}, PenguinMove.LINEAR)
		m.also(0.05, half, {"flame": high}, PenguinMove.OUT)
		m.also(0.05 + half, half, {"flame": 0.0}, PenguinMove.IN)
		m.also(0.09, half - 0.04, {"nod": -0.24 - 0.18 * i, "y": 0.0, "jaw": 0.45 + 0.3 * i}, PenguinMove.OUT)
		m.sound(0.02, "throw", -13.0, 1.2 + 0.25 * i)
		m.to(half * 2.0 - 0.10, {"squash": 0.02, "lift_l": 0.35})
		m.also(0.06, half * 2.0 - 0.14, {"nod": 0.16}, PenguinMove.IN)
		# caught
		m.to(0.10, {"squash": -0.10, "nod": 0.24, "jaw": 0.0, "joy": 1.0, "lift_r": 0.45}, PenguinMove.OUT)
		m.also(0.0, 0.01, {"prop": 1.0}, PenguinMove.LINEAR)
		m.sound(0.0, "plop", -9.0, 1.1 + 0.15 * i)
		m.puff(0.02, _with(pan, {"color": Color("#ffe9b0"), "amount": 7, "size": 0.026, "speed": 1.5, "spread": 60.0, "time": 0.4}))
		m.to(0.10, {"squash": 0.02, "joy": 0.0})
	# and now with everything she has
	m.to(0.22, {"squash": -0.22, "bend": 0.12, "nod": 0.32, "lift_l": 0.12, "lift_r": 0.1, "shut": 0.0}, PenguinMove.OUT)
	m.to(0.10, {"squash": 0.15, "bend": -0.08, "nod": -0.30, "lift_l": 0.50, "lift_r": 1.5, "y": 0.11 * size, "feet_p": 0.4, "jaw": 0.8}, PenguinMove.OUT)
	m.also(0.05, 0.01, {"prop": 3.0}, PenguinMove.LINEAR)
	m.also(0.05, 0.36, {"flame": over * 0.56}, PenguinMove.OUT)
	m.also(0.41, 0.36, {"flame": over}, PenguinMove.IN)
	m.sound(0.04, "fall_whistle", -13.0, 1.5)
	m.to(0.13, {"y": 0.0, "feet_p": 0.0, "squash": 0.0}, PenguinMove.IN)
	m.also(0.05, 0.16, {"lift_l": 0.35, "lift_r": 0.4, "nod": -0.10, "bend": 0.0})
	# where is it? In the pan? Over there?
	m.to(0.13, {"nod": 0.26, "turn": -0.18, "jaw": 0.2})
	m.to(0.14, {"turn": 0.30, "nod": -0.02, "cock": -0.12})
	m.to(0.17, {"turn": 0.0, "nod": 0.0, "cock": 0.0, "jaw": 0.0})
	# plop
	m.to(0.08, {"squash": -0.17, "nod": 0.10, "shut": 1.0, "lift_r": 0.75}, PenguinMove.OUT)
	m.also(0.0, 0.01, {"prop": 4.0}, PenguinMove.LINEAR)
	m.sound(0.0, "pancake_splat", -7.0, 1.25)
	m.puff(0.01, {"from": "Head", "at": Vector3(0, 0.46, 0), "color": Color("#fffdf2"), "amount": 12, "size": 0.034, "speed": 1.9, "spread": 85.0, "time": 0.5})
	m.to(0.20, {"squash": 0.02, "nod": 0.0}, PenguinMove.BACK)
	m.to(0.05, {"shut": 0.0})
	m.to(0.12, {"nod": -0.22, "cock": 0.14, "lift_r": 0.3})  # she looks up: aha
	m.wait(0.08)
	m.to(0.10, {"cock": 0.0, "nod": -0.10, "joy": 1.0, "jaw": 1.0, "fwd_r": 1.35, "lift_r": 0.30})
	m.sound(0.0, "kacha_laugh", -7.0)
	for i in 4:
		var up := i % 2 == 0
		m.to(0.085, {"squash": 0.05 if up else -0.07, "jaw": 1.1 if up else 0.55, "bend": -0.05 if up else 0.02, "cock": 0.05 if up else -0.05})
	# a nod, and it flies back
	m.to(0.13, {"nod": -0.20, "squash": -0.10, "cock": 0.0, "bend": -0.05}, PenguinMove.OUT)
	m.to(0.08, {"nod": 0.24, "squash": 0.08, "bend": 0.08, "fwd_r": 0.4}, PenguinMove.OUT)
	m.also(0.02, 0.01, {"prop": 3.0}, PenguinMove.LINEAR)
	m.also(0.02, 0.26, {"flame": over * 0.46}, PenguinMove.OUT)
	m.also(0.28, 0.24, {"flame": 0.0}, PenguinMove.IN)
	m.sound(0.03, "throw", -13.0, 1.5)
	m.to(0.34, {"nod": -0.05, "bend": 0.0, "squash": 0.0, "lift_r": 0.9})
	m.to(0.12, {"nod": 0.12})
	m.to(0.10, {"squash": -0.10}, PenguinMove.OUT)
	m.also(0.0, 0.01, {"prop": 1.0}, PenguinMove.LINEAR)
	m.sound(0.0, "plop", -8.0, 1.4)
	# ta-da
	m.to(0.20, {"squash": 0.07, "nod": -0.12, "lift_r": 1.55, "fwd_r": 0.1, "tilt": -0.07, "cock": 0.12, "jaw": 0.7}, PenguinMove.BACK)
	m.sound(0.04, "success", -12.0, 1.2)
	m.puff(0.08, _with(pan, {"color": Color("#ffd23f"), "amount": 12, "size": 0.030, "speed": 2.0, "spread": 75.0, "time": 0.7, "fall": -2.0}))
	m.wait(0.18)
	m.also(0.28, 0.01, {"prop": 0.0}, PenguinMove.LINEAR)
	m.rest(0.30)
