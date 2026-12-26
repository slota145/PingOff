extends FurnitureStory
## The washing machine: turns quietly. Tapped: it spins, hops about, and spits out a sock - onto a head if there is one.

const LONG := 6.6

var _door: Node3D
var _drum: Node3D
var _lamp: Node3D
var _knob: Node3D
var _basket: Node3D
var _cloths: Array[Node3D] = []
var _sock: Node3D
var _from := Vector3.ZERO
var _speed := 1.6
## Another sock every time.
var _which := 0


func setup() -> void:
	stay = Vector2(6.0, 8.0)
	_door = part("Door")
	_drum = part("Drum")
	_lamp = part("Lamp")
	_knob = part("Knob")
	_basket = part("Basket")
	for i in 4:
		_cloths.append(part("Cloth%d" % i))
	_sock = copy_of(node("Sock0"))
	_from = node("Bubbles").position


func live(delta: float) -> void:
	var wild := smoothstep(0.2, 2.2, clock) * (1.0 - smoothstep(2.9, 3.4, clock))
	_speed = lerpf(_speed, 1.6 + 22.0 * wild if clock < 3.4 or clock > 5.8 else 0.0, 1.0 - exp(-5.0 * delta))
	_drum.rotation.z -= _speed * delta
	_knob.rotation.z = -TAU * smoothstep(0.0, 0.4, clock) * float(telling(LONG))
	_lamp.visible = fmod(time, 0.3) < 0.15 if telling(3.4) else fmod(time, 2.4) < 1.9
	# hops from one foot to the other
	var beat_ := clock * 9.5
	model.position = Vector3(0.05 * sin(beat_), 0.17 * absf(sin(beat_)), 0.03 * sin(clock * 5.0)) * wild
	model.rotation = Vector3(0, 0.10 * sin(clock * 4.3), 0.09 * cos(beat_)) * wild
	_basket.position = rest[_basket] + Vector3(0, 0.12 * absf(sin(beat_ + 0.8)) * wild, 0)
	for i in 4:
		_cloths[i].position = rest[_cloths[i]] + Vector3(0, 0.20 * maxf(0.0, sin(beat_ * 2.0 + i * 1.6)) * wild, 0)
	for k in 7:
		if past(0.8 + 0.33 * k):
			Sounds.play(self, "chug", -13.0, 0.8 + 0.08 * k)
			puff(_from, 3, Color("#dff6ff"), 0.06, 1.6, 0.6)
	if past(0.05):
		Sounds.play(self, "beep", -14.0, 1.3)
		Sounds.play(self, "washer", -10.0)
	if past(3.4):
		Sounds.play(self, "bell", -12.0, 1.4)
	# the door, and the sock
	var open := swell(3.6, 5.8, 0.25)
	_door.rotation.y = -2.0 * open
	if past(3.6):
		_choose()
		Sounds.play(self, "boing", -8.0, 1.0)
		puff(_from, 16, Color("#eefaff"), 0.08, 2.2, 0.5)
	_throw()
	if past(5.75):
		Sounds.play(self, "click", -8.0, 0.8)


func _choose() -> void:
	var other := node("Sock%d" % _which)
	_which = (_which + 1) % 3
	if other is MeshInstance3D and _sock is MeshInstance3D:
		(_sock as MeshInstance3D).mesh = (other as MeshInstance3D).mesh


func _throw() -> void:
	_sock.visible = clock > 3.65 and clock < LONG
	if not _sock.visible:
		return
	var who := here(stands[0])
	var goal := top_of(who) + Vector3(0, 0.04, 0) if who else Vector3(0.75, 0.10, 0.95)
	var k := way(3.65, 4.5)
	_sock.position = _from.lerp(goal, k) + Vector3(0, 0.8 * 4.0 * k * (1.0 - k), 0)
	_sock.rotation = Vector3(TAU * 2.0 * k, 0, 0.2 * sin(time * 7.0) * float(k >= 1.0))
	_sock.scale = Vector3.ONE * (1.5 * (1.0 - smoothstep(LONG - 0.25, LONG, clock)) + 0.01)
	if past(4.5):
		Sounds.play(self, "splash", -14.0, 1.5)
		puff(goal, 6, Color("#c9efff"), 0.035, 1.6)
		if who:
			who.quack()
			who.trick("wobble")
	if past(5.7) and who:
		who.trick("shake")


func at_work(who: Resident, _slot: Node3D, t: float, delta: float) -> void:
	if telling(3.4):  # shakes along with it
		var wild := smoothstep(0.4, 2.2, clock)
		who.position.y += 0.05 * absf(sin(clock * 9.5)) * wild
		who.wings = 0.35 * wild
	elif not telling(LONG):
		who.wings = 0.0
		who.lean.y = 0.12 * sin(_drum.rotation.z * 1.0)  # the head goes round with the washing
		who.lean.x = 0.07 * cos(_drum.rotation.z)
		if beat(t, delta, 9.0, 2.6):
			begin()


func play() -> void:
	if not telling(LONG):
		begin()
	super()
