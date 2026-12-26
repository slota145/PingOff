extends FurnitureStory
## The toaster: ticks and shakes, then the bread flies to the ceiling.

const LONG := 5.4

var _toasts: Array[Node3D] = []
var _bite: Node3D
var _lever: Node3D
var _dial: Node3D
var _heat: Node3D
var _light: Node3D


func setup() -> void:
	stay = Vector2(6.0, 8.0)
	_toasts = [part("ToastA"), part("ToastB")]
	_bite = copy_of(_toasts[0])
	_lever = part("Lever")
	_dial = part("Dial")
	_heat = part("Heat")
	_light = part("Light")


func live(delta: float) -> void:
	var down := smoothstep(0.05, 0.35, clock) * (1.0 - smoothstep(2.55, 2.62, clock))
	var nerves := down * way(0.4, 2.5)
	_lever.position = rest[_lever] + Vector3(0, -0.28 * down, 0)
	_dial.rotation.z = -PI * 1.5 * way(0.3, 2.5) * (1.0 - smoothstep(2.6, 3.0, clock))
	_heat.visible = down > 0.5 or fmod(time, 9.0) < 1.2
	_heat.scale.y = 1.0 + 0.6 * sin(time * 9.0) * nerves
	_light.visible = fmod(time, 0.4) < 0.2 if down > 0.5 else true
	model.position = Vector3(0.018 * sin(time * 47.0), 0.05 * absf(sin(clock * (8.0 + 5.0 * nerves))), 0) * nerves
	model.rotation.z = 0.05 * sin(clock * 21.0) * nerves
	for i in 2:
		var up := way(2.6 + 0.08 * i, 3.9 + 0.16 * i) if telling(LONG) else 0.0
		var bow := 4.0 * up * (1.0 - up)
		_toasts[i].position = rest[_toasts[i]] + Vector3((0.28 if i == 0 else -0.28) * sin(up * PI), -0.33 * down + 1.75 * bow, 0.25 * sin(up * PI))
		_toasts[i].rotation = Vector3(TAU * (1.0 + i) * up, 0, (0.7 if i == 0 else -0.7) * sin(up * TAU))
		if past(3.9 + 0.16 * i):
			Sounds.play(self, "click", -12.0, 1.0 + 0.2 * i)
			puff(rest[_toasts[i]], 7, Color("#e0a45c"), 0.03, 1.6)
	for k in 8:
		if past(0.5 + 0.26 * k):
			Sounds.play(self, "click", -17.0, 1.7 if k % 2 == 0 else 1.45)
	if past(0.05):
		Sounds.play(self, "click", -8.0, 0.8)
	if past(2.6):
		Sounds.play(self, "bell", -9.0, 1.6)
		Sounds.play(self, "boing", -10.0, 1.1)
		puff(Vector3(0, 0.85, 0), 14, Color.WHITE, 0.08, 2.0, 0.4)
	if past(4.1):
		feed(_bite, stands[0], rest[_toasts[0]], 0.5)
	if past(4.6):
		feed(_bite, stands[1], rest[_toasts[1]], 0.5)


func at_work(who: Resident, slot: Node3D, t: float, delta: float) -> void:
	super(who, slot, t, delta)
	if telling(LONG):
		who.wings = 0.55 * swell(2.6, 3.9)
		if past(2.62):  # a fright
			who.trick("hop")
			who.quack()
	elif beat(t, delta, 9.0, 0.8):
		begin()


func play() -> void:
	if not telling(LONG):
		begin()
	super()
	invite(true)
