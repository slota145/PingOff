extends FurnitureStory
## The shower: the curtain closes, it rains, it steams, somebody sings behind it - and comes out with a hat of foam.
## Tapped while somebody is in there: peekaboo!

const LONG := 3.6
## The rail of the curtain (tools/blender/furniture_2.py: RAIL): half length of the sides, radius of the bend, height.
const HALF := 0.67
const BEND := 0.5
const HIGH := 2.12
const FIRST := 2.0 * HALF - BEND
const WHOLE := 2.0 * FIRST + BEND * PI / 2.0
const COLD := Color("#a8e2ff")

var _folds: Array[Node3D] = []
var _foam: Node3D
var _hat: Node3D
var _tap: Node3D
var _rain: CPUParticles3D
var _steam: CPUParticles3D
## 0 = open, 1 = closed.
var _shut := 0.0
var _want := 0.0
var _hatted := 0.0
var _drip := 1.0


func setup() -> void:
	stay = Vector2(8.4, 8.6)
	for i in 8:
		_folds.append(part("Fold%d" % i))
	_foam = part("Foam")
	_hat = copy_of(_foam)
	_tap = part("Tap")
	_rain = spray(node("Rain").position, 34, COLD, 0.035, 0.42, 4.2, -5.0, Vector3(0.12, 0, 0.10))
	_steam = spray(Vector3(0, 1.7, 0), 9, Color(1, 1, 1), 0.10, 1.7, 0.7, 0.3, Vector3(0.4, 0.1, 0.4))


func live(delta: float) -> void:
	var who := here(stands[0])
	if who == null:  # on its own: a quick shower for nobody
		_want = swell(0.0, LONG, 0.1) if telling(LONG) else 0.0
		_hatted = 0.0
		_hat.hide()
	var wet := _want > 0.5
	var closed := _shut
	_shut = move_toward(_shut, _want, delta * 1.9)
	if (closed <= 0.0 and _shut > 0.0) or (closed >= 1.0 and _shut < 1.0):
		Sounds.play(self, "glide", -13.0, 1.7)
	if closed != _shut or _shut > 0.0:
		_draw(who)
	flow(_rain, wet)
	flow(_steam, wet and _shut > 0.8)
	_tap.rotation.z = lerpf(_tap.rotation.z, 3.0 * _want, 1.0 - exp(-6.0 * delta))
	_foam.scale = Vector3.ONE * (1.0 + 0.04 * sin(time * 1.9) + 0.45 * _shut)
	if past(0.05):
		Sounds.play(self, "shower", -12.0)
	_drip -= delta
	if _drip <= 0.0:
		_drip = 0.35 if wet else randf_range(1.2, 2.6)
		if wet:  # bubbles over the curtain
			puff(Vector3(randf_range(-0.4, 0.5), 2.05, randf_range(-0.3, 0.4)), 1, Color("#eefaff"), 0.08, 1.3, 0.3)
		else:
			puff(node("Drain").position + Vector3(-0.12, 0.04, -0.3), 3, COLD, 0.022, 0.9)


## The folds along the rail: s = metres from its left end.
func _draw(who: Resident) -> void:
	var step := lerpf(0.135, 0.296, _shut)
	var start := lerpf(WHOLE - 1.20, 0.05, _shut)
	for i in 8:
		var s := start + step * (i + 0.5)
		var fold := _folds[i]
		var turn := 0.0
		if s < FIRST:
			fold.position = Vector3(-HALF + s, HIGH, HALF)
		elif s < FIRST + BEND * PI / 2.0:
			turn = (s - FIRST) / BEND
			fold.position = Vector3(HALF - BEND + BEND * sin(turn), HIGH, HALF - BEND + BEND * cos(turn))
		else:
			turn = PI / 2.0
			fold.position = Vector3(HALF, HIGH, HALF - BEND - (s - FIRST - BEND * PI / 2.0))
		# an elbow here, a bottom there
		var poke := maxf(0.0, sin(time * 5.0 + i * 1.9)) * 0.16 * _shut if who else 0.03 * sin(time * 6.0 + i) * _shut
		fold.rotation = Vector3(-poke, turn, 0.0)
		fold.rotation_order = EULER_ORDER_YXZ
		fold.scale = Vector3(step, 1.0, 1.0)


func arrive(_who: Resident, _slot: Node3D) -> void:
	_want = 1.0
	Sounds.play(self, "shower", -11.0)


func at_work(who: Resident, _slot: Node3D, t: float, delta: float) -> void:
	who.rotate_object_local(Vector3.UP, PI * 2.0 * smoothstep(1.4, 5.0, t))  # washes on all sides
	var peeking := swell(0.0, 1.5, 0.1) > 0.5
	_want = 1.0 if t < 5.4 and not peeking else 0.0
	if t < 5.4:
		who.position.y += 0.07 * absf(sin(t * 7.0))
		who.wings = 0.14 + 0.12 * sin(t * 9.0)  # not through the walls
		if beat(t, delta, 1.3, 1.2):
			Sounds.play(self, "scrub", -17.0, 1.4)
		if past(0.15):
			who.quack()
	else:
		who.wings = 0.75 * swell_of(t, 5.8, 6.9)
	if beat(t, delta, 60.0, 5.9):
		Sounds.play(self, "success", -15.0, 1.5)
		MenuBay.hearts(house, who, 2)
	if beat(t, delta, 60.0, 7.0):  # and off with it
		who.trick("shake")
	_hatted = smoothstep(0.8, 3.0, t)
	_hat.visible = t < 7.35
	if t >= 7.35 and t - delta < 7.35:
		Sounds.play(self, "splash", -15.0, 1.6)
		puff(top_of(who), 22, Color("#f2fbff"), 0.06, 3.0, -4.0)
	_hat.position = top_of(who)
	_hat.scale = Vector3(1.0, 1.25, 1.0) * maxf(0.01, _hatted * (0.95 + 0.05 * sin(time * 8.0)))


static func swell_of(t: float, from: float, to: float) -> float:
	return smoothstep(from, from + 0.2, t) * (1.0 - smoothstep(to - 0.2, to, t))


func leave(who: Resident, slot: Node3D) -> void:
	super(who, slot)
	_want = 0.0
	_hat.hide()


func play() -> void:
	if not telling(1.8):
		begin()
	super()
