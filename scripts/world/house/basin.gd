extends FurnitureStory
## The washbasin: light runs over the mirror. Tapped: a mountain of foam, and whoever washes here gets a beard.

const LONG := 4.8

var _handles: Array[Node3D] = []
var _frame: Node3D
var _shine: Node3D
var _ring: Node3D
var _towel: Node3D
var _head: Node3D
var _water: Node3D
var _foam: Node3D
var _beard: Node3D
var _full := 0.0
var _run := 0.0


func setup() -> void:
	stay = Vector2(6.8, 7.4)
	_handles = [part("HandleL"), part("HandleR")]
	_frame = part("Frame")
	_shine = part("Shine")
	_ring = part("Ring")
	_towel = part("Towel")
	_head = part("SoapHead")
	_water = part("Water")
	_foam = part("Foam")
	_beard = copy_of(_foam)


func live(delta: float) -> void:
	var who := here(stands[0])
	if who == null:
		_beard.hide()
	var running := telling(3.0) or (who != null and who.stance == "stand" and _beard.visible)
	_run = lerpf(_run, 1.0 if running else 0.0, 1.0 - exp(-8.0 * delta))
	size_of(_water, _run)
	_water.scale.x *= 1.0 + 0.15 * sin(time * 31.0)
	for i in 2:
		_handles[i].rotation.y = 1.2 * _run * (1.0 if i == 0 else -1.0)
	_full = lerpf(_full, 1.0 + 0.9 * swell(0.6, 3.4, 0.6) if running or telling(3.4) else 0.0, 1.0 - exp(-(2.4 if running else 1.4) * delta))
	_foam.visible = _full > 0.03
	_foam.scale = Vector3(minf(_full, 1.25), maxf(_full * 1.05, 0.02), minf(_full, 1.2)) * (1.0 + 0.03 * sin(time * 6.0))
	_shine.position = rest[_shine] + Vector3(0.16 * sin(time * 0.8), 0, 0)
	_frame.rotation.z = 0.09 * sin(clock * 9.0) * exp(-1.1 * clock)
	_ring.rotation.x = 0.03 * sin(time * 1.4)
	_towel.rotation = Vector3(0.07 * sin(time * 1.4 + 0.6) + 0.9 * sin(clock * 6.0) * exp(-0.9 * clock), 0, 0)
	_head.position = rest[_head] + Vector3(0, -0.05 * (swell(0.2, 0.5, 0.1) + swell(0.6, 0.9, 0.1) + swell(1.0, 1.3, 0.1)), 0)
	for k in 3:
		if past(0.25 + 0.4 * k):
			Sounds.play(self, "chug", -14.0, 1.7 + 0.1 * k)
			puff(rest_top(), 4, Color.WHITE, 0.04, 1.4, -2.0)
	if past(0.1):
		Sounds.play(self, "bubbles", -11.0, 1.2)
	for k in 6:
		if past(1.2 + 0.35 * k):
			puff(Vector3(randf_range(-0.25, 0.25), 1.15, 0.1), 2, Color("#eefaff"), 0.07, 1.5, 0.5)
	if past(3.4):
		Sounds.play(self, "splash", -13.0, 1.5)
		puff(Vector3(0, 1.1, 0.1), 16, Color("#f2fbff"), 0.05, 2.6, -4.0)


func rest_top() -> Vector3:
	return to_local(_head.global_position) + Vector3(0, 0.12, 0.05)


func at_work(who: Resident, _slot: Node3D, t: float, delta: float) -> void:
	var on := smoothstep(0.9, 1.4, t)
	_beard.visible = t > 0.9 and t < 5.6
	_beard.position = beak_of(who) + Vector3(0, -0.12, 0)
	_beard.scale = Vector3(0.55, 1.15, 0.8) * maxf(on, 0.01) * who.tall() / 1.25
	who.lean.x = 0.12 * (1.0 - smoothstep(1.4, 1.8, t))
	if t < 1.3:
		who.wings = 0.3 + 0.2 * sin(t * 16.0)
		if beat(t, delta, 0.5, 0.4):
			Sounds.play(self, "scrub", -16.0, 1.5)
			puff(beak_of(who), 5, Color("#e2f6ff"), 0.035, 1.6, -3.0)
	if beat(t, delta, 60.0, 2.1):  # what a handsome old penguin
		who.wings = 0.0
		who.trick("admire")
		twinkle(Vector3(0.25, 1.75, 0.0), 0.2)
		Sounds.play(self, "crystal", -14.0, 1.6)
	if beat(t, delta, 60.0, 5.0):
		who.trick("shake")
	if t >= 5.6 and t - delta < 5.6:
		Sounds.play(self, "splash", -14.0, 1.7)
		puff(beak_of(who), 14, Color("#f2fbff"), 0.05, 2.6, -4.0)
		MenuBay.hearts(house, who, 2)


func leave(who: Resident, slot: Node3D) -> void:
	super(who, slot)
	_beard.hide()


func play() -> void:
	if not telling(LONG):
		begin()
	super()
