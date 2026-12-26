extends Buddy
## A little ice dragon: waddles, flutters up for a moment, sleeps curled round its tail. Tapped: breathes a cone of snowflakes and glitter.

const STRIDE := 0.34
const ICE: Array[Color] = [Color("#ffffff"), Color("#c9f0ff"), Color("#8fdcff"), Color("#e9dcff")]

var _arms: Array[Limb] = []
var _feet: Array[Limb] = []
var _wings: Array[Limb] = []
var _tail: Limb
var _tip: Limb
## How wide the wings are open, and their beat.
var _spread := 0.0


func setup() -> void:
	radius = 0.48
	tall = 0.95
	gait = 0.6
	super()


func parts() -> void:
	super()
	for side: String in ["L", "R"]:
		_arms.append(limb("Arm" + side))
		_feet.append(limb("Foot" + side))
		_wings.append(limb("Wing" + side))
	_tail = limb("Tail")
	_tip = limb("TailTip")


func whim() -> void:
	var roll := randf()
	if roll < 0.26:
		begin("flutter", 4.0)
	elif roll < 0.42:
		begin("stretch", 2.8)
	elif roll < 0.56 and visit():
		pass
	elif roll < 0.76:
		rest_somewhere("stretch", 2.8)
	else:
		rest_somewhere("rest", 13.0)


func trick() -> void:
	begin("breathe", 4.2)


func pose(delta: float) -> void:
	var breath := sin(time * 2.2)
	body.to_size = Vector3(1.0 + breath * 0.008, 1.0 + breath * 0.008, 1.0 + breath * 0.014)
	head.to_turn = Vector3(_gaze.y, _gaze.x * 0.9, sin(time * 0.8) * 0.06)
	_tail.to_turn = Vector3(0, 0.28 * sin(time * 1.6), 0)
	_tip.to_turn = Vector3(0, 0.35 * sin(time * 1.6 - 0.9), 0)
	var step_ := walked / STRIDE * PI
	var roll := sin(step_) * pace
	body.to_turn = Vector3(0.05 * pace, 0.10 * cos(step_) * pace, 0.10 * roll)
	body.to_shift.y = 0.02 * absf(cos(step_)) * pace
	_tail.to_turn.y += 0.25 * cos(step_) * pace
	for i in 2:
		var s := 1.0 - 2.0 * i
		var up := maxf(0.0, s * sin(step_)) * pace
		_feet[1 - i].to_shift.y = 0.055 * up
		_feet[1 - i].to_turn.x = -0.2 * up
		_feet[i].to_shift.z = 0.08 * cos(step_) * s * pace
		_arms[i].to_turn = Vector3(0.10 * sin(time * 2.2 + i) - 0.25 * s * cos(step_) * pace, 0, 0)
	_beat_wings(0.35 + 0.10 * sin(time * 1.3), 0.05 * sin(time * 2.6))
	match doing:
		"flutter":
			_flutter()
		"stretch":
			var on := hump(0.2, 0.8, 1.9, 2.5)
			body.to_turn.x = -0.20 * on
			head.to_turn = Vector3(-0.35 * on, 0, 0.05 * sin(clock * 3.0))
			_beat_wings(0.35 + 0.75 * on, 0.25 * on + 0.06 * sin(clock * 24.0) * on)
			for i in 2:
				_arms[i].to_turn = Vector3(-0.5, 0, 0.9 * (1.0 - 2.0 * i)) * on
			_tip.to_turn.x = -0.4 * on
			eyes = "shut" if on > 0.3 else "open"
		"rest":
			_curl()
		"breathe":
			face_player(delta, 0.45 if position.x < 0.0 else -0.45)
			_breathe()
		"leap":
			_beat_wings(1.0, 0.7 * sin(clock * 30.0))
			quick = 34.0
			body.to_turn.x = 0.25
			for i in 2:
				_feet[i].to_turn.x = 0.5
			eyes = "happy"


## open: 0 = folded on the back, 1 = wide; lift: up and down.
func _beat_wings(open: float, lift: float) -> void:
	for i in 2:
		var s := 1.0 - 2.0 * i
		_wings[i].to_turn = Vector3(0, s * lerpf(1.10, -0.10, open), s * lift)
		_wings[i].to_size = Vector3.ONE * lerpf(0.72, 1.12, open)


## Up it goes for a moment, a little wobbly, looking proud.
func _flutter() -> void:
	var up := hump(0.4, 1.0, 2.9, 3.5)
	var beat_ := sin(clock * 27.0)
	quick = 36.0
	_beat_wings(1.0, (0.62 * beat_ + 0.15) * hump(0.0, 0.2, 3.4, 3.7))
	whole.put(Vector3(0.12 * up, 0.35 * sin(clock * 1.9) * up, 0.12 * sin(clock * 3.3) * up), Vector3(0.22 * sin(clock * 2.1), 0.62 + 0.05 * beat_ + 0.10 * sin(clock * 4.0), 0) * up)
	body.to_turn = Vector3.ZERO
	for i in 2:
		_feet[i].to_shift = Vector3(0, 0.02, 0) * up
		_feet[i].to_turn.x = (0.5 + 0.25 * sin(clock * 9.0 + i * PI)) * up
		_arms[i].to_turn = Vector3(-0.3, 0, 0.6 * (1.0 - 2.0 * i)) * up
	_tail.to_turn.x = 0.35 * up
	eyes = "happy" if up > 0.6 else "open"
	if passed(0.4):
		say("glide", -19.0, 1.8)
		puff(12)
	if up > 0.5 and fposmod(clock - _delta, 0.2) > fposmod(clock, 0.2):
		glitter(whole.shift + Vector3(0, 0.15, -0.1), 3, ICE.pick_random(), 0.5, Vector3.DOWN, 60.0, 0.9, -1.5)
	if passed(3.45):
		say("egg_land", -18.0, 1.3)
		puff(12)


func _curl() -> void:
	body.to_shift = Vector3(0, -0.085, 0)
	body.to_turn = Vector3(0.38, 0.20, 0)
	body.to_size.y += 0.015 * sin(time * 1.6)
	head.to_turn = Vector3(-0.16 + 0.02 * sin(time * 1.6), 0.30, 0.22)
	head.to_shift = Vector3(0, -0.075, 0.05)
	_tail.to_turn = Vector3(-0.30, 1.15, 0)
	_tip.to_turn = Vector3(0, 1.3, 0)
	_beat_wings(0.05, -0.15)
	for i in 2:
		var s := 1.0 - 2.0 * i
		_feet[i].to_shift = Vector3(0.02 * s, 0, 0.04)
		_arms[i].to_turn = Vector3(-0.2, 0, 0)
	if clock > 1.4:
		eyes = "shut"
	if fposmod(clock, 3.4) < _delta and clock > 3.0:  # snores a flake
		glitter(Vector3(0.10, 0.42, 0.36), 2, ICE[1], 0.35, Vector3.UP, 20.0, 1.4, 0.0)


## A deep breath, and out comes winter.
func _breathe() -> void:
	var in_ := hump(0.1, 0.8, 0.9, 1.1)
	var out := hump(0.95, 1.1, 3.0, 3.3)
	quick = 18.0
	body.to_turn.x = -0.24 * in_ + 0.16 * out
	body.to_size = Vector3.ONE * (1.0 + 0.07 * in_)
	head.to_turn = Vector3(-0.45 * in_ - 0.05 * out, 0.35 * sin((clock - 1.0) * 2.6) * out, 0)
	head.to_shift = Vector3(0, 0, -0.03 * in_ + 0.05 * out)
	_beat_wings(0.35 + 0.75 * maxf(in_, out), 0.30 * in_ + 0.12 * sin(clock * 18.0) * out)
	_tail.to_turn.x = -0.25 * out
	for i in 2:
		_arms[i].to_turn = Vector3(-0.2, 0, 0.7 * (1.0 - 2.0 * i)) * out
	if passed(1.0):
		say("glide", -11.0, 0.8)
		say("crystal", -13.0, 1.4)
	if clock > 1.05 and clock < 3.0 and fposmod(clock - _delta, 0.09) > fposmod(clock, 0.09):
		var way := Basis(Vector3.UP, head.turn.y) * Vector3(0, 0.05, 1)
		glitter(Vector3(0, 0.60, 0.20) + way * 0.16, 9, ICE.pick_random(), 3.2, way, 17.0, 1.1, -0.9, [0.022, 0.034, 0.045].pick_random())
	if clock > 3.3:
		eyes = "happy"
		head.to_turn.z = 0.15 * sin(clock * 9.0)


func leave(_what: String) -> void:
	whole.to_shift = Vector3.ZERO
	whole.to_turn = Vector3.ZERO
