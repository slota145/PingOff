extends FurnitureStory
## The popcorn machine: single grains jump in the glass all the time. Tapped: it shakes, swells and shoots popcorn over the roof.

const LONG := 4.6
const CREAM := Color("#fdeab4")

var _kettle: Node3D
var _scoop: Node3D
var _knob: Node3D
var _corn: Array[Node3D] = []
var _turn := PackedFloat32Array()


func setup() -> void:
	stay = Vector2(6.0, 8.0)
	_kettle = part("Kettle")
	_scoop = part("Scoop")
	_knob = part("Knob")
	for i in 6:
		_corn.append(part("Corn%d" % i))
		_turn.append(i * TAU / 6.0 + 0.35)
		_corn[i].visible = i < 2


func live(_delta: float) -> void:
	var hot := swell(0.3, 3.4, 0.5)
	_kettle.rotation = Vector3(0.05 * sin(time * 1.7), 0, 0.08 * sin(time * 1.3)) + Vector3(sin(time * 41.0), 0, cos(time * 37.0)) * 0.10 * hot
	_scoop.rotation.z = 0.25 * sin(clock * 20.0) * hot
	_knob.rotation.z = -TAU * smoothstep(0.0, 0.5, clock) if telling(LONG) else 0.0
	model.position = Vector3(0.02 * sin(time * 53.0) * hot, 0.05 * absf(sin(clock * 13.0)) * swell(1.0, 3.2, 0.3), 0)
	if telling(LONG):
		_fountain()
	else:
		for i in 2:  # behind the glass, out of the kettle and down
			var k := fmod(time * 0.55 + i * 0.47, 1.0)
			var side := -1.0 if i == 0 else 1.0
			_corn[i].show()
			_corn[i].scale = Vector3.ONE * minf(1.0, minf(k, 1.0 - k) * 9.0)
			_corn[i].position = Vector3(side * 0.30 * smoothstep(0.0, 0.5, k), 1.30 + 0.75 * k - 1.42 * k * k, 0.05 + 0.22 * k)
			_corn[i].rotation = Vector3(k * 7.0, 0, side * k * 5.0)
	if past(LONG):
		for i in range(2, 6):
			_corn[i].hide()
	if past(0.1):
		Sounds.play(self, "rumble", -15.0, 1.6)
	for k in 7:
		if past(1.0 + 0.32 * k):
			Sounds.play(self, "click", -10.0, randf_range(1.3, 2.0))
			puff(Vector3(randf_range(-0.2, 0.2), 1.95, 0), 9, CREAM, 0.065, 4.6)
	if past(1.0):
		Sounds.play(self, "confetti", -9.0, 1.2)


## Six big ones fly over the roof, bounce on the floor and melt away.
func _fountain() -> void:
	for i in 6:
		var t := clock - 1.0 - 0.28 * i
		if t < 0.0 or t > 2.0:
			_corn[i].hide()
			continue
		var out := Vector3(sin(_turn[i]), 0, cos(_turn[i]))
		var high := 1.95 + 3.6 * t - 4.4 * t * t if t < 1.18 else 0.08 + 0.28 * absf(sin((t - 1.18) * PI / 0.41)) * (2.0 - t)
		_corn[i].show()
		_corn[i].scale = Vector3.ONE * (1.7 if t < 1.7 else 1.7 * (2.0 - t) / 0.3 + 0.01)
		_corn[i].position = out * minf(1.5, 0.15 + 0.95 * t) + Vector3(0, maxf(0.08, high), 0)
		_corn[i].rotation = Vector3(t * 6.0, t * 3.0, 0)


func at_work(who: Resident, slot: Node3D, t: float, delta: float) -> void:
	super(who, slot, t, delta)
	if telling(LONG):
		who.wings = 0.5 * swell(1.0, 3.2)
		if beat(t, delta, 0.5, 0.2) and clock > 1.2 and clock < 3.0:  # snaps at everything that flies by
			_chew[slot] = time + 0.4
	elif beat(t, delta, 1.7, 1.0):
		hop(_scoop, 0.10, 0.35)
		feed(_corn[4 if slot == stands[0] else 5], slot, Vector3(0.0, 1.0, 0.45) if slot == stands[0] else Vector3(0.45, 1.0, 0.0), 0.8)


func play() -> void:
	if not telling(LONG):
		for i in 6:
			_turn[i] += randf_range(0.3, 0.9)
		begin()
	super()
	invite(true)
