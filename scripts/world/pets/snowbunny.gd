extends Buddy
## A bunny made of snow: hops about, waves its paws, dozes like a snowman. Tapped: falls apart into snowballs and puts itself together again.

const HOP_AIR := 0.55

var _ears: Array[Limb] = []
var _arms: Array[Limb] = []
var _feet: Array[Limb] = []
var _tail: Limb
var _beat := 0.99
var _dash := 0.8


func setup() -> void:
	radius = 0.32
	tall = 0.6
	gait = 0.75
	super()


func parts() -> void:
	super()
	for side: String in ["L", "R"]:
		_ears.append(limb("Ear" + side))
		_arms.append(limb("Arm" + side))
		_feet.append(limb("Foot" + side))
	_tail = limb("Tail")


func walk(way: PackedVector3Array, speed: float) -> void:
	super(way, speed)
	_dash = speed


func whim() -> void:
	var roll := randf()
	if roll < 0.22:
		begin("wave", 2.8)
	elif roll < 0.40:
		begin("dance", 3.4)
	elif roll < 0.54 and visit():
		pass
	elif roll < 0.76:
		rest_somewhere("wave", 2.8)
	else:
		rest_somewhere("rest", 12.0)


func trick() -> void:
	begin("apart", 5.0)


func live(delta: float) -> void:
	if going():
		var before := _beat
		_beat = fposmod(_beat + delta * 2.3, 1.0)
		_speed = _dash * (1.7 if _beat < HOP_AIR else 0.15)
		if _beat < before:
			puff(4, Vector3.ZERO, 1.2)
	else:
		_beat = 0.99
	super(delta)


## All parts of the body up together (they do not hang on each other, so that it can fall apart).
func _rise(up: float, lean := 0.0) -> void:
	for one: Limb in [body, head, _tail, _arms[0], _arms[1]]:
		one.to_shift += Vector3(-sin(lean) * one.rest.origin.y, up, 0)


func pose(delta: float) -> void:
	var breath := sin(time * 2.2)
	body.to_size = Vector3(1.0 + breath * 0.008, 1.0 + breath * 0.012, 1.0 + breath * 0.008)
	head.to_shift.y = breath * 0.003
	head.to_turn = Vector3(_gaze.y, _gaze.x * 0.9, sin(time * 0.8) * 0.06)
	_tail.to_turn.y = 0.4 * sin(time * 15.0) * clampf(sin(time * 0.9) * 4.0 - 3.0, 0.0, 1.0)
	for i in 2:
		var s := 1.0 - 2.0 * i
		_ears[i].to_turn = Vector3(0.06 * sin(time * 1.5 + i), 0, s * 0.05 * sin(time * 1.2 + i * 2.0) - s * 0.45 * maxf(0.0, sin(time * 1.1 + i * 2.7) - 0.85) * 6.0)
	if going():
		_hop(_beat / HOP_AIR)
	match doing:
		"wave":
			face_player(delta)
			var up := hump(0.1, 0.4, 2.4, 2.7)
			_arms[1].to_turn = Vector3(-0.5, 0, -2.1 + 0.45 * sin(clock * 11.0)) * up
			_arms[1].to_shift = Vector3(-0.03, 0.02, 0.0) * up
			head.to_turn = Vector3(0, 0, 0.16 * sin(clock * 5.5)) * up
			eyes = "happy" if up > 0.5 else "open"
			quick = 18.0
		"dance":
			face_player(delta)
			var on := hump(0.0, 0.3, 3.0, 3.3)
			var sway := sin(clock * 6.0) * on
			_rise(0.035 * absf(sway), 0.16 * sway)
			body.to_turn.z = -0.10 * sway
			head.to_turn = Vector3(0, 0, 0.22 * sway)
			for i in 2:
				_arms[i].to_turn = Vector3(-0.7 - 0.5 * sin(clock * 12.0 + i * PI), 0, 0.5 * (1.0 - 2.0 * i)) * on
				_ears[i].to_turn.z = 0.25 * sin(clock * 6.0 - 0.6) * on
				_feet[i].to_shift.y = 0.03 * maxf(0.0, sway * (1.0 - 2.0 * i))
			eyes = "happy" if on > 0.5 else "open"
			quick = 18.0
		"rest":
			head.to_shift = Vector3(0, -0.022, 0.02)
			head.to_turn = Vector3(0.20 + 0.02 * sin(time * 1.6), 0, 0.14)
			body.to_size = Vector3(1.04, 0.95 + 0.010 * sin(time * 1.6), 1.04)
			for i in 2:
				_ears[i].to_turn = Vector3(0.25, 0, -0.55 * (1.0 - 2.0 * i))
			if clock > 1.0:
				eyes = "shut"
		"apart":
			if clock > 3.5 or clock < 0.3:
				face_player(delta)
			_apart()
		"leap":
			_hop(clampf(clock / 0.9, 0.0, 1.0))
			eyes = "happy"


func _hop(t: float) -> void:
	var up := sin(clampf(t, 0.0, 1.0) * PI)
	quick = 24.0
	_rise(up * 0.10 - (0.015 if t > 1.0 else 0.0))
	body.to_size = Vector3(1.0 - 0.05 * up, 1.0 + 0.07 * up, 1.0 - 0.05 * up) if t <= 1.0 else Vector3(1.06, 0.92, 1.06)
	head.to_shift.y += -0.012 if t > 1.0 else 0.015 * up
	for i in 2:
		_feet[i].to_shift = Vector3(0, up * 0.075, 0.03 * up)
		_feet[i].to_turn.x = 0.45 * up
		_arms[i].to_turn = Vector3(-0.3 * up, 0, 0.55 * up * (1.0 - 2.0 * i))
		_ears[i].to_turn.x = -0.45 * up + (0.3 if t > 1.0 else 0.0)


## Shivers, falls into a heap; the head looks about surprised; then part after part jumps back.
func _apart() -> void:
	quick = 34.0
	var shiver := hump(0.0, 0.1, 0.45, 0.5) * sin(clock * 55.0) * 0.015
	body.to_shift.x = shiver
	head.to_shift.x = -shiver * 1.4
	# where they lie: shift and turn
	_fall(head, 0.5, 3.45, Vector3(0.27, -0.215, 0.13), Vector3(0.10, -0.25, -0.75))
	_fall(_arms[0], 0.52, 3.15, Vector3(0.15, -0.165, 0.20), Vector3(1.2, 0.5, 0))
	_fall(_arms[1], 0.56, 3.0, Vector3(-0.22, -0.165, 0.12), Vector3(0.6, -0.8, 1.0))
	_fall(_tail, 0.60, 2.85, Vector3(-0.30, -0.085, -0.02), Vector3(0, 1.0, 0.5))
	_fall(_feet[0], 0.5, 2.6, Vector3(0.10, 0, -0.10), Vector3(0, 0.8, 0))
	_fall(_feet[1], 0.5, 2.45, Vector3(-0.17, 0, 0.12), Vector3(0, -0.9, 0))
	var lying := hump(0.55, 0.75, 2.9, 3.2)
	body.to_shift += Vector3(-0.02, -0.018, 0) * lying
	body.to_turn = Vector3(0.25, 0.4, 0.35) * lying
	if clock > 0.9 and clock < 3.3:  # the head tries to look round
		head.to_turn.y += 0.45 * sin((clock - 0.9) * 3.4)
		for i in 2:
			_ears[i].to_turn.z = 0.4 * sin(clock * 9.0 + i)
	eyes = "open" if clock > 0.9 and clock < 3.7 else "shut" if clock < 0.9 and clock > 0.45 else "happy"
	if clock > 3.75:
		var joy := hump(3.75, 3.85, 4.6, 4.9)
		var up := absf(sin((clock - 3.75) * 7.5)) * joy
		_rise(0.09 * up)
		for i in 2:
			_feet[i].to_shift.y += 0.07 * up
			_arms[i].to_turn = Vector3(0, 0, 2.0 * (1.0 - 2.0 * i)) * joy
	if passed(0.5):
		say("snow_boom", -12.0, 1.5)
		puff(34, Vector3(0, 0.15, 0), 2.6)
	for moment: float in [2.45, 2.6, 2.85, 3.0, 3.15]:
		if passed(moment):
			say("boing", -19.0, 1.0 + (moment - 2.4) * 0.6)
	if passed(3.6):
		say("egg_land", -15.0, 1.6)
		puff(14, Vector3(0, 0.25, 0))


## One part lies there from one moment to the other; both ways in an arc.
func _fall(part: Limb, from: float, to: float, there: Vector3, turn: Vector3) -> void:
	var down := clampf((clock - from) / 0.28, 0.0, 1.0)
	var back := clampf((clock - to) / 0.32, 0.0, 1.0)
	if down <= 0.0 or back >= 1.0:
		return
	var on := down * (1.0 - back)
	part.to_shift = Vector3(there.x * on, there.y * down * down * (1.0 - back), there.z * on)
	part.to_shift.y += sin(back * PI) * 0.22 + absf(sin(clampf((clock - from - 0.28) / 0.25, 0.0, 1.0) * PI)) * 0.05
	part.to_turn = turn * on
