class_name DanceMoves
extends RefCounted
## Eight victory dances for every species (docs/references/trail_dances.jpg). Each is 4 seconds = 8 beats of 120 a minute long, begins and ends
## in the usual pose, and so can go round and round to any song. Times here are seconds from the beginning (PenguinMove.also), not one after another.
## How high a penguin lies on its belly or stands on its head comes from its model: tools/trail/dance_fit.gd measures all of them.

const BEAT := 0.5
const LONG := 4.0
## Place of the guitar on the belly: part of the half height of the body above its middle.
const GUITAR_AT := 0.02
const SNOW := Color("#f4f9ff")
const STAR := Color("#ffe27a")
const SKY := Color("#a9e2ff")

## The poses in which something else than the feet carries the penguin, or its gown may touch the ground.
const HELD: Dictionary[String, Dictionary] = {
	"top": {"pitch": 1.06, "nod": -0.80, "lift": 1.0, "fwd": -0.35, "feet_p": 1.15, "feet_z": -0.10, "squash": 0.03},
	"head": {"roll": PI, "lift": 1.95, "fwd": 0.10, "feet_x": 0.07},
	"side": {"roll": -PI * 0.5, "lift_l": 1.4, "lift_r": 0.0, "feet_x": 0.10},
	"sway": {"sx": 0.19, "tilt": 0.31, "squash": -0.07},
}

static var _fits: Dictionary = {}


static func make(m: PenguinMove, what: String, species: String, size: float, shape: Dictionary) -> void:
	m.to(0.0, {})
	match what:
		"dance_top": _top(m, size, fit(species, "top", shape))
		"dance_hips": _hips(m, size, fit(species, "sway", shape))
		"dance_juggle": _juggle(m)
		"dance_star": _star(m, size)
		"dance_robot": _robot(m, size)
		"dance_guitar": _guitar(m, size, clampf((shape["body"] as Vector3).y / 0.45, 0.4, 1.0))
		"dance_wave": _wave(m, size)
		"dance_head": _head(m, size, shape, fit(species, "head", shape), fit(species, "wings", shape), fit(species, "side", shape))
	m.rest(maxf(0.05, LONG - m.length))


## How high the penguin has to be in one of the HELD poses to touch the ground ("wings": how far they are lifted so that they
## only just reach it; "sway": which part of the lean of the hips it can do).
static func fit(species: String, what: String, shape: Dictionary) -> float:
	if _fits.is_empty():
		var data: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://assets/models/dance/fit.json"))
		_fits = data if data is Dictionary else {"": {}}
	var own: Dictionary = _fits.get(species, {})
	match what:
		"top": return float(own.get("top", PenguinTricks.lying(shape["body"], 1.06)))
		"wings": return float(own.get("wings", 1.7))
		"side": return float(own.get("side", (shape["body"] as Vector3).x + 0.1))
		"sway": return float(own.get("sway", 1.0))
	return float(own.get(what, float(shape["top"])))


## The left or the right one of a pair: "lift" + side.
static func _side(i: int) -> String:
	return "l" if i % 2 == 0 else "r"


## Wheee! Flops down on its belly and spins like a top, wings out.
static func _top(m: PenguinMove, size: float, high: float) -> void:
	var away := -0.62 * size  # its middle over the line it turns round
	m.free_wings = true
	m.also(0.0, 0.22, {"squash": -0.18, "lift": 0.35, "fwd": -0.6, "nod": 0.15, "whirl": -0.45, "joy": 1.0}, PenguinMove.OUT)
	m.also(0.22, 0.14, {"y": 0.36 * size, "squash": 0.10, "lift": 1.5, "nod": -0.3}, PenguinMove.OUT)
	m.sound(0.20, "jump", -14.0)
	m.also(0.24, 0.26, {"pitch": HELD.top.pitch, "z": away}, PenguinMove.SMOOTH)
	m.also(0.36, 0.14, {"y": high, "feet_p": HELD.top.feet_p, "feet_z": HELD.top.feet_z, "nod": HELD.top.nod, "fwd": HELD.top.fwd}, PenguinMove.IN)
	m.also(0.50, 0.08, {"squash": -0.10, "lift": 0.7, "jaw": 0.9, "y": high + 0.05 * size}, PenguinMove.OUT)
	m.also(0.58, 0.14, {"y": high})
	m.also(0.58, 0.18, {"squash": HELD.top.squash, "lift": HELD.top.lift}, PenguinMove.BACK)
	m.sound(0.48, "snow_flop", -11.0)
	m.puff(0.50, {"color": SNOW, "amount": 22, "size": 0.05, "speed": 2.6, "spread": 80.0, "time": 0.6})
	# round and round: quicker, quicker... and slower
	m.also(0.42, 0.83, {"whirl": TAU}, PenguinMove.IN)
	m.also(1.25, 1.25, {"whirl": TAU * 4.0}, PenguinMove.LINEAR)
	m.also(2.50, 0.87, {"whirl": TAU * 5.0}, PenguinMove.OUT)
	m.sound(1.0, "flake_spin", -14.0, 1.1)
	m.sound(2.0, "flake_spin", -14.0, 1.3)
	for i in 5:  # a top sways, and hops a little on every beat
		var from := 1.0 + BEAT * i - 0.10
		var side := 1.0 if i % 2 == 0 else -1.0
		m.also(from, 0.10, {"y": high + 0.05 * size, "squash": 0.07}, PenguinMove.OUT)
		m.also(from + 0.10, 0.10, {"y": high, "squash": -0.03}, PenguinMove.IN)
		m.also(from, 0.45, {"cock": 0.16 * side, "lift_l": 1.0 + 0.22 * side, "lift_r": 1.0 - 0.22 * side, "lp": 1.20 - 0.25 * side, "rp": 1.20 + 0.25 * side, "jaw": 0.9 if i % 2 == 0 else 0.4})
		m.puff(from + 0.10, {"at": Vector3(0, 0.04, 0), "color": SNOW, "amount": 12, "size": 0.04, "speed": 2.6, "spread": 82.0, "time": 0.45})
	# up again, a bit dizzy
	m.also(3.20, 0.10, {"squash": -0.08, "lift": 0.9, "fwd": 0.1, "cock": 0.0}, PenguinMove.OUT)
	m.also(3.26, 0.24, {"pitch": 0.0, "z": 0.0, "feet_p": 0.0, "feet_z": 0.0, "nod": 0.0}, PenguinMove.SMOOTH)
	m.also(3.20, 0.18, {"y": high + 0.14 * size}, PenguinMove.OUT)
	m.also(3.38, 0.12, {"y": 0.0, "lift": 1.6, "fwd": 0.0}, PenguinMove.IN)
	m.also(3.50, 0.08, {"squash": -0.14}, PenguinMove.OUT)
	m.sound(3.48, "snow_step", -12.0)
	m.also(3.58, 0.14, {"squash": 0.05, "tilt": 0.10, "cock": 0.20, "lift_l": 1.0, "lift_r": 1.7})
	m.also(3.72, 0.12, {"tilt": -0.05, "cock": -0.10, "squash": 0.0, "lift": 0.8, "jaw": 0.0})


## Hips to the left, hips to the right, one wing on the hip and the other one to the sky. sway < 1: a gown down to the ground does not let it lean so far.
static func _hips(m: PenguinMove, size: float, sway: float) -> void:
	# the hips are there on the beat; twice they go double quick
	var when: Array[float] = [0.5, 1.0, 1.25, 1.5, 2.0, 2.5, 3.0, 3.25, 3.5]
	m.also(0.0, 0.20, {"squash": -0.12, "joy": 1.0, "nod": 0.10, "lift": 0.15}, PenguinMove.OUT)
	_point(m, 0.18, 0)
	for i in when.size():
		var side := -1.0 if i % 2 == 0 else 1.0
		var before := 0.24 if i == 0 or when[i] - when[i - 1] > 0.3 else 0.22
		var quick := i > 0 and when[i] - when[i - 1] < 0.3
		m.also(when[i] - before, before, {"sx": HELD.sway.sx * side * size, "tilt": HELD.sway.tilt * side * sway, "twist": -0.18 * side, "cock": -0.24 * side}, PenguinMove.OUT if quick else PenguinMove.BACK)
		m.also(when[i] - before, before * 0.5, {"squash": 0.05}, PenguinMove.OUT)
		m.also(when[i] - before * 0.5, before * 0.5, {"squash": -0.07}, PenguinMove.IN)
		# the leg without weight: the heel up, a little to the side
		var free := "l" if side > 0.0 else "r"
		var full := "r" if side > 0.0 else "l"
		m.also(when[i] - before, before, {free + "p": 0.42, free + "x": 0.06 * size, free + "y": 0.035 * size, full + "p": 0.0, full + "x": 0.02 * size, full + "y": 0.0})
		m.sound(when[i] - 0.02, "snow_step", -17.0, 1.2 if quick else 1.0)
		if not quick:
			m.puff(when[i], {"at": Vector3(0.38 * side * size, 0.45 * size, 0.15), "color": STAR, "amount": 5, "size": 0.025, "speed": 1.6, "spread": 40.0, "time": 0.5, "way": Vector3(side, 0.3, 0), "fall": -1.0})
	# the other wing: you there!
	_point(m, 1.80, 1)
	m.also(3.60, 0.12, {"tilt": 0.0, "sx": 0.0, "twist": 0.0, "squash": 0.06, "cock": 0.0}, PenguinMove.OUT)


## Which wing points up from now on: 0 = left, 1 = right; the other one goes to the hip.
static func _point(m: PenguinMove, from: float, which: int) -> void:
	var up := _side(which)
	var hip := _side(which + 1)
	m.also(from, 0.22, {"lift_" + up: 2.0, "fwd_" + up: 0.10, "lift_" + hip: 0.40, "fwd_" + hip: 0.35, "turn": 0.22 if which == 0 else -0.22, "nod": -0.12, "jaw": 0.7}, PenguinMove.BACK)
	m.sound(from + 0.12, "gold_ting", -17.0, 1.0 + 0.2 * which)
	m.puff(from + 0.16, {"at": Vector3(-0.5 if which == 0 else 0.5, 1.5, 0.1), "color": STAR, "amount": 9, "size": 0.03, "speed": 1.6, "spread": 180.0, "time": 0.6, "fall": -1.0})
	for i in 3:  # it stabs at the sky
		m.also(from + 0.32 + BEAT * i + 0.25, 0.10, {"lift_" + up: 1.62}, PenguinMove.OUT)
		m.also(from + 0.32 + BEAT * i + 0.35, 0.15, {"lift_" + up: 2.0}, PenguinMove.BACK)


## Three snowballs in the air. The last one comes down... where is it?
static func _juggle(m: PenguinMove) -> void:
	m.gear = "balls"
	m.free_wings = true
	m.also(0.0, 0.22, {"lift": 1.25, "fwd": 0.45, "squash": -0.10, "nod": 0.05}, PenguinMove.OUT)
	m.sound(0.12, "poof", -16.0, 1.3)
	m.puff(0.12, {"from": "WingL", "at": Vector3(0, -0.4, 0), "color": SNOW, "amount": 8, "size": 0.03, "speed": 1.2, "spread": 180.0, "time": 0.4})
	m.puff(0.12, {"from": "WingR", "at": Vector3(0, -0.4, 0), "color": SNOW, "amount": 8, "size": 0.03, "speed": 1.2, "spread": 180.0, "time": 0.4})
	m.also(0.22, 0.12, {"squash": 0.0, "nod": -0.18, "jaw": 0.7})
	for i in DanceGear.LAST + 1:
		var throw := DanceGear.FIRST + DanceGear.STEP * i
		var side := -1.0 if i % 2 == 0 else 1.0
		var wing := _side(i)
		# down with the ball, up with a throw
		m.also(throw - 0.20, 0.12, {"lift_" + wing: 1.02}, PenguinMove.SMOOTH)
		m.also(throw - 0.08, 0.13, {"lift_" + wing: 1.62}, PenguinMove.OUT)
		m.also(throw + 0.05, 0.22, {"lift_" + wing: 1.28})
		m.also(throw - 0.08, 0.22, {"tilt": -0.07 * side, "sx": 0.04 * side, "turn": 0.22 * side, "cock": -0.08 * side})
		if i % 2 == 0:  # the knees, on the beat
			m.also(throw - 0.12, 0.12, {"squash": -0.08}, PenguinMove.OUT)
			m.also(throw, 0.18, {"squash": 0.04}, PenguinMove.OUT)
		var foot := _side(i / 2)
		if i % 2 == 0 and i < DanceGear.LAST - 1:
			m.also(throw - 0.10, 0.10, {foot + "p": -0.40, foot + "y": 0.035}, PenguinMove.OUT)
			m.also(throw + 0.05, 0.15, {foot + "p": 0.0, foot + "y": 0.0})
		m.sound(throw, "ball_catch", -19.0, 1.3 + 0.12 * (i % 3))
	# up, up, up...
	m.also(2.90, 0.20, {"nod": -0.50, "jaw": 1.0, "tilt": 0.0, "sx": 0.0, "turn": 0.0, "cock": 0.0, "bend": -0.05})
	m.also(3.16, 0.20, {"lift": 0.95})
	# bonk
	m.also(3.42, 0.08, {"nod": 0.0, "bend": 0.0}, PenguinMove.IN)
	m.also(3.50, 0.07, {"squash": -0.20, "nod": 0.12, "shut": 1.0, "jaw": 0.2, "lift": 0.75}, PenguinMove.OUT)
	m.sound(3.49, "snow_hit", -11.0)
	m.puff(3.50, {"from": "Head", "at": Vector3(0, 0.4, 0), "color": SNOW, "amount": 14, "size": 0.035, "speed": 1.8, "spread": 80.0, "time": 0.5})
	m.also(3.57, 0.17, {"squash": 0.03, "nod": 0.0}, PenguinMove.BACK)
	m.also(3.66, 0.02, {"shut": 0.0, "joy": 1.0})
	m.sound(DanceGear.GOES, "poof", -17.0, 1.4)


## Three jumps, each a star, the last one the biggest.
static func _star(m: PenguinMove, size: float) -> void:
	var high: Array[float] = [0.34, 0.44, 0.78]
	for i in 3:
		var top := 0.5 + 1.0 * i
		var air := 0.24 if i < 2 else 0.30
		var from := top - air
		m.also(maxf(0.0, from - 0.24), minf(from, 0.24), {"squash": -0.22, "lift": 0.05, "fwd": -0.35, "nod": 0.16, "jaw": 0.0}, PenguinMove.OUT)
		m.also(from, air, {"y": high[i] * size}, PenguinMove.OUT)
		m.also(from, 0.12, {"squash": 0.12, "nod": -0.22, "jaw": 1.0, "joy": 1.0})
		m.also(from + 0.02, air - 0.04, {"lift": 1.42, "fwd": 0.0}, PenguinMove.BACK)
		# the legs fly out, soles to the front
		m.also(from + 0.04, air - 0.04, {"feet_x": 0.15 * size, "feet_y": 0.10 * size, "feet_z": 0.13 * size, "feet_p": -1.10}, PenguinMove.BACK)
		m.sound(from, "jump", -14.0, 1.0 + 0.1 * i)
		m.puff(from + 0.02, {"color": SNOW, "amount": 14, "size": 0.045, "speed": 2.6, "spread": 55.0, "time": 0.55})
		m.puff(top, {"at": Vector3(0, high[i] * size + 0.9 * size, -0.05), "color": STAR if i != 1 else SKY, "amount": 14 + 5 * i, "size": 0.03, "speed": 2.4 + 0.5 * i, "spread": 180.0, "time": 0.6, "fall": -2.0})
		m.sound(top, "gold_ting", -16.0, 1.0 + 0.15 * i)
		var hang := 0.06 if i < 2 else 0.04
		var down := top + hang
		m.also(top, hang, {"squash": 0.08})
		m.also(down, air - 0.02, {"y": 0.0}, PenguinMove.IN)
		m.also(down + 0.04, air - 0.10, {"feet_x": 0.0, "feet_y": 0.0, "feet_z": 0.0, "feet_p": 0.0}, PenguinMove.SMOOTH)
		m.also(down, air, {"lift": 1.65, "nod": 0.0})
		var land := down + air - 0.02
		m.also(land, 0.08, {"squash": -0.18, "nod": 0.12}, PenguinMove.OUT)
		m.also(land + 0.02, 0.16, {"lift": 0.5, "jaw": 0.4})
		m.sound(land - 0.01, "snow_step", -13.0)
		if i == 2:
			m.also(from - 0.22, 0.22, {"whirl": -0.40}, PenguinMove.OUT)
			m.also(from, 0.34, {"whirl": TAU}, PenguinMove.OUT)
			# here I am!
			m.also(3.0, 0.24, {"squash": 0.07, "lift": 1.30, "feet_x": 0.06 * size, "nod": -0.16, "jaw": 0.9}, PenguinMove.BACK)
			m.sound(3.0, "gold_ting", -14.0, 1.5)
			m.puff(3.02, {"at": Vector3(0, 1.1 * size, 0.1), "color": STAR, "amount": 16, "size": 0.03, "speed": 2.8, "spread": 180.0, "time": 0.7, "fall": -3.0})
			m.also(3.38, 0.12, {"squash": -0.05, "tilt": 0.08, "cock": 0.14}, PenguinMove.SMOOTH)
			m.also(3.50, 0.14, {"squash": 0.04}, PenguinMove.OUT)


## Beep. Boop. Every move is one click, then it stands still.
static func _robot(m: PenguinMove, size: float) -> void:
	_click(m, 0.0, {"lift": 0.82, "squash": 0.05, "nod": -0.05, "jaw": 0.0})
	_click(m, 0.25, {"turn": 0.55})
	for i in 2:  # one arm up, the other one down, and the leg goes forward
		var up := _side(i)
		var down := _side(i + 1)
		var side := -1.0 if i == 0 else 1.0
		var from := 0.5 + 0.5 * i
		_click(m, from, {"lift_" + up: 1.95, "lift_" + down: 0.28, "fwd_" + up: 0.0, "fwd_" + down: 0.0, "turn": 0.0, "tilt": 0.10 * side, "sx": -0.05 * side * size,
			up + "y": 0.17 * size, up + "z": 0.24 * size, up + "p": -0.75, down + "y": 0.0, down + "z": 0.0, down + "p": 0.0})
		_click(m, from + 0.25, {"lift_" + down: 0.82, "turn": 0.55 * side, "cock": 0.14 * side})
		m.sound(from, "beep", -17.0, 1.0 + 0.25 * i)
	# turns round in four clicks, the arms go like pistons
	_click(m, 1.5, {"feet_y": 0.0, "feet_z": 0.0, "feet_p": 0.0, "tilt": 0.0, "sx": 0.0, "turn": 0.0, "cock": 0.0, "lift": 0.45, "fwd_l": 1.45, "fwd_r": -0.6, "whirl": PI * 0.5})
	for i in 3:
		var flip := i % 2 == 0
		_click(m, 1.75 + 0.25 * i, {"whirl": PI * 0.5 * (i + 2), "fwd_l": -0.6 if flip else 1.45, "fwd_r": 1.45 if flip else -0.6})
	m.sound(1.5, "robot_gears", -17.0, 1.1)
	# a bow of iron
	_click(m, 2.5, {"fwd": 0.0, "lift": 0.82, "squash": 0.05})
	m.sound(2.5, "beep", -17.0, 1.0)
	_click(m, 2.75, {"bend": 0.42, "sz": -0.08 * size, "nod": -0.05, "lift_l": 1.25, "lift_r": 0.40})
	_click(m, 3.0, {"bend": 0.0, "sz": 0.0, "lift_l": 1.95, "lift_r": 1.95, "joy": 1.0, "jaw": 0.8})
	m.sound(3.0, "beep", -16.0, 1.5)
	m.puff(3.02, {"at": Vector3(0, 1.45 * size, 0.0), "color": SKY, "amount": 12, "size": 0.028, "speed": 2.2, "spread": 90.0, "time": 0.5})
	_click(m, 3.125, {"cock": 0.20, "lift_l": 1.70})
	_click(m, 3.25, {"cock": -0.20, "lift_l": 1.95, "lift_r": 1.70})
	# the battery is empty
	m.also(3.5, 0.24, {"nod": 0.50, "bend": 0.16, "squash": -0.12, "lift": 0.10, "cock": 0.0, "jaw": 0.0, "joy": 0.0}, PenguinMove.BOUNCE)
	m.also(3.5, 0.02, {"shut": 1.0}, PenguinMove.LINEAR)
	m.sound(3.5, "beep", -18.0, 0.6)
	m.also(3.78, 0.02, {"shut": 0.0}, PenguinMove.LINEAR)


## One move of a machine: there at once, shakes and stands.
static func _click(m: PenguinMove, from: float, pose: Dictionary) -> void:
	m.also(from, 0.09, pose, PenguinMove.LINEAR)
	if not "squash" in pose:
		m.also(from + 0.07, 0.03, {"squash": 0.02}, PenguinMove.LINEAR)
		m.also(from + 0.10, 0.04, {"squash": 0.05}, PenguinMove.LINEAR)


## A solo on a frozen fish. low < 1: the shoulders are so near the eyes that the playing wing has to stay down.
static func _guitar(m: PenguinMove, size: float, low: float) -> void:
	m.gear = "guitar"
	m.free_wings = true
	# the right one holds the neck, the left one plays
	m.also(0.0, 0.20, {"squash": -0.12, "lift_r": 0.80, "fwd_r": 1.05, "lift_l": 0.60 * low * low, "fwd_l": 1.5, "nod": 0.10}, PenguinMove.OUT)
	m.sound(0.10, "poof", -16.0, 1.2)
	m.puff(0.12, {"from": "Body", "at": Vector3(0, 0, 0.5 * size), "color": SKY, "amount": 14, "size": 0.035, "speed": 1.8, "spread": 180.0, "time": 0.5, "fall": -2.0})
	m.also(0.20, 0.16, {"squash": 0.04, "joy": 1.0, "nod": -0.15, "bend": -0.10}, PenguinMove.BACK)
	m.sound(0.44, "guitar_solo", -13.0)
	for i in 12:  # up and down over the strings, twice on every beat
		var hit := 0.5 + 0.25 * i
		if hit > 2.6 and hit < 3.1:
			continue
		m.also(hit - 0.07, 0.07, {"lift_l": 0.34 * low * low, "fwd_l": 1.80}, PenguinMove.IN)
		m.also(hit + 0.02, 0.12, {"lift_l": 0.66 * low * low, "fwd_l": 1.65}, PenguinMove.OUT)
	for i in 4:  # one foot kicks, the head bangs
		var beat := 0.5 + BEAT * i
		m.also(beat - 0.16, 0.16, {"ry": 0.17 * size, "rz": 0.26 * size, "rp": -0.95, "rx": 0.03 * size, "tilt": 0.13, "sx": -0.05 * size, "y": 0.05 * size, "nod": 0.24, "cock": 0.10}, PenguinMove.OUT)
		m.also(beat + 0.02, 0.10, {"y": 0.0}, PenguinMove.IN)
		m.also(beat + 0.12, 0.16, {"ry": 0.03 * size, "rz": 0.08 * size, "rp": -0.2, "tilt": 0.05, "nod": -0.22, "cock": -0.06, "squash": -0.05})
		m.also(beat + 0.30, 0.10, {"squash": 0.04})
		m.also(beat - 0.10, 0.12, {"lift_r": 0.90 if i % 2 == 0 else 0.72, "jaw": 0.9 if i % 2 == 0 else 0.4})
		m.puff(beat, {"at": Vector3(0.55 * size, 0.95 * size, 0.35 * size), "color": SKY if i % 2 == 0 else STAR, "amount": 5, "size": 0.03, "speed": 2.0, "spread": 30.0, "time": 0.5, "way": Vector3(0.5, 1, 0), "fall": -2.0})
	# leans back, the wing makes a great circle...
	m.also(2.45, 0.35, {"bend": -0.18, "nod": -0.36, "jaw": 1.1, "ry": 0.0, "rz": 0.05 * size, "rp": 0.0, "rx": 0.06 * size, "lx": 0.06 * size, "tilt": 0.0, "sx": 0.0, "cock": 0.0, "sz": 0.03 * size})
	m.also(2.52, 0.30, {"lift_l": 2.10, "fwd_l": 0.2, "lift_r": 0.90}, PenguinMove.SMOOTH)
	# ...and jrrrang!
	m.also(2.84, 0.16, {"lift_l": 0.32, "fwd_l": 1.80}, PenguinMove.IN)
	m.also(2.90, 0.10, {"bend": 0.10, "squash": -0.12, "nod": 0.20, "sz": 0.0}, PenguinMove.IN)
	m.sound(2.98, "hawaii_strum", -13.0, 0.8)
	m.puff(3.0, {"at": Vector3(0.1, 0.75 * size, 0.6 * size), "color": STAR, "amount": 20, "size": 0.035, "speed": 3.0, "spread": 100.0, "time": 0.6, "fall": -4.0})
	for i in 4:  # everything still shakes
		m.also(3.02 + 0.08 * i, 0.08, {"squash": 0.05 if i % 2 == 0 else -0.03, "bend": -0.08, "nod": -0.20, "cock": 0.06 if i % 2 == 0 else -0.06})
	m.also(3.36, 0.14, {"tilt": 0.10, "squash": 0.05, "cock": 0.14, "jaw": 0.6})
	m.sound(DanceGear.GOES, "poof", -17.0, 1.4)


## A wave runs in through one wing, over the shoulders and out through the other one, and back.
static func _wave(m: PenguinMove, size: float) -> void:
	m.also(0.0, 0.20, {"shut": 1.0, "squash": -0.05, "lift": 0.70, "fwd": -0.05})
	for way in 2:  # first from the left to the right, then back
		var first := _side(way)
		var second := _side(way + 1)
		var side := 1.0 if way == 0 else -1.0
		var from := 0.25 + 1.5 * way
		for i in 3:
			var up := i % 2 == 0
			var t := from + BEAT * i
			m.also(t, BEAT, {"lift_" + first: 1.50 if up else 0.25})
			m.also(t + 0.10, BEAT, {"fwd_" + first: 0.35 if up else -0.30})
			m.also(t + 0.14, BEAT, {"tilt": (-0.15 if up else 0.13) * side, "sx": (0.07 if up else -0.06) * side * size})
			m.also(t + 0.20, BEAT, {"cock": (-0.22 if up else 0.20) * side, "turn": (0.25 if up else -0.15) * side})
			m.also(t + 0.28, BEAT, {"lift_" + second: 1.50 if up else 0.25})
			m.also(t + 0.38, BEAT, {"fwd_" + second: 0.35 if up else -0.30})
			# the heel of the light leg
			var light := first if up else second
			var heavy := second if up else first
			m.also(t + 0.10, 0.30, {light + "p": 0.40, light + "x": 0.05 * size, light + "y": 0.035 * size, heavy + "p": 0.0, heavy + "x": 0.0, heavy + "y": 0.0})
			m.also(t + 0.02, 0.22, {"squash": 0.05})
			m.also(t + 0.26, 0.22, {"squash": -0.06})
			m.also(t + 0.10, 0.30, {"jaw": 0.65 if up else 0.3, "nod": -0.12 if up else 0.05})
			m.puff(t + 0.42, {"from": "Wing" + first.to_upper(), "at": Vector3(0, -0.45, 0), "color": SKY, "amount": 5, "size": 0.025, "speed": 0.9, "spread": 60.0, "time": 0.7, "fall": -0.8})
			m.puff(t + 0.70, {"from": "Wing" + second.to_upper(), "at": Vector3(0, -0.45, 0), "color": SKY, "amount": 5, "size": 0.025, "speed": 0.9, "spread": 60.0, "time": 0.7, "fall": -0.8})
		m.sound(from + 0.05, "glide", -18.0, 1.1 + 0.2 * way)
	m.also(3.66, 0.02, {"shut": 0.0, "joy": 1.0}, PenguinMove.LINEAR)


## Upside down: a cartwheel that stops half way, on the head. The feet say hello, once around, and the cartwheel goes on.
static func _head(m: PenguinMove, size: float, shape: Dictionary, high: float, wings: float, side_high: float) -> void:
	m.free_wings = true
	var middle := float(shape["head_z"])  # it rocks around the middle of its head
	var hop := maxf(0.42 * size, side_high)  # over its lower wing
	m.also(0.0, 0.26, {"squash": -0.20, "lift_l": 0.3, "lift_r": 1.2, "tilt": -0.12, "nod": 0.10}, PenguinMove.OUT)
	# up, over...
	m.also(0.26, 0.24, {"y": hop, "squash": 0.08, "tilt": 0.0, "nod": 0.0, "lift_l": 0.0, "lift_r": 1.3}, PenguinMove.OUT)
	m.also(0.28, 0.58, {"roll": PI}, PenguinMove.SMOOTH)
	m.also(0.28, 0.27, {"x": 0.52 * size}, PenguinMove.SMOOTH)
	m.also(0.55, 0.34, {"x": 0.0}, PenguinMove.SMOOTH)
	m.also(0.32, 0.25, {"feet_x": 0.14 * size, "jaw": 0.8})
	m.sound(0.26, "jump", -13.0)
	m.also(0.50, 0.18, {"y": high + 0.16 * size}, PenguinMove.OUT)
	m.also(0.68, 0.24, {"y": high}, PenguinMove.IN)
	m.also(0.60, 0.32, {"lift": wings, "fwd": HELD.head.fwd, "squash": 0.0})
	# ...and it stands
	m.also(0.92, 0.08, {"squash": -0.08, "y": high - 0.08 * middle}, PenguinMove.OUT)
	m.also(1.0, 0.16, {"squash": 0.0, "y": high}, PenguinMove.SMOOTH)
	m.also(0.92, 0.2, {"feet_x": HELD.head.feet_x})
	m.sound(0.92, "snow_step", -11.0, 0.8)
	m.puff(0.94, {"color": SNOW, "amount": 14, "size": 0.045, "speed": 2.0, "spread": 80.0, "time": 0.5})
	for i in 4:
		var beat := 1.0 + BEAT * i
		var side := 1.0 if i % 2 == 0 else -1.0
		var lean := 0.12 * side
		m.also(beat, 0.44, {"roll": PI + lean, "x": -middle * sin(lean)})
		if i > 0:
			m.also(beat - 0.02, 0.12, {"squash": -0.05, "y": high - 0.05 * middle}, PenguinMove.OUT)
			m.also(beat + 0.10, 0.22, {"squash": 0.02, "y": high + 0.02 * middle})
		for half in 2:  # the feet wave
			var one := half == 0
			m.also(beat + 0.25 * half, 0.22, {"lp": -0.75 if one else 0.55, "rp": 0.55 if one else -0.75, "lz": 0.13 * size if one else -0.07 * size, "rz": -0.07 * size if one else 0.13 * size})
		m.also(beat, 0.40, {"lift_l": wings + minf(0.0, -0.22 * side), "lift_r": wings + minf(0.0, 0.22 * side), "cock": -0.10 * side, "jaw": 0.9 if i % 2 == 0 else 0.3, "joy": 1.0 if i >= 2 else 0.0})
		m.sound(beat + 0.48, "tennis_bounce", -20.0, 1.2)
	m.also(2.0, 0.96, {"whirl": TAU}, PenguinMove.SMOOTH)
	m.sound(2.05, "flake_spin", -15.0, 1.1)
	# over to the other side, back on its feet
	m.also(2.98, 0.10, {"squash": -0.10, "y": high - 0.10 * middle, "cock": 0.0}, PenguinMove.OUT)
	m.also(3.08, 0.12, {"squash": 0.06, "y": high + 0.12 * size, "feet_p": 0.0, "feet_z": 0.0}, PenguinMove.OUT)
	m.sound(3.08, "jump", -14.0, 1.2)
	m.also(3.08, 0.40, {"roll": TAU}, PenguinMove.SMOOTH)
	m.also(3.08, 0.20, {"x": -0.52 * size}, PenguinMove.SMOOTH)
	m.also(3.28, 0.20, {"x": 0.0}, PenguinMove.SMOOTH)
	m.also(3.20, 0.12, {"y": hop + 0.06 * size}, PenguinMove.SMOOTH)
	m.also(3.08, 0.16, {"lift_l": 1.4, "lift_r": 0.0})  # (the lower one closer to the body)
	m.also(3.32, 0.18, {"y": 0.0, "feet_x": 0.0}, PenguinMove.IN)
	m.also(3.50, 0.08, {"squash": -0.16, "lift": 0.8}, PenguinMove.OUT)
	m.sound(3.48, "snow_step", -12.0)
	m.puff(3.50, {"color": SNOW, "amount": 12, "size": 0.045, "speed": 2.0, "spread": 80.0, "time": 0.5})
	m.also(3.58, 0.16, {"squash": 0.05, "tilt": 0.09, "cock": 0.18, "lift_l": 1.0, "lift_r": 1.6, "jaw": 0.8}, PenguinMove.BACK)
