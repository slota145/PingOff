extends Walker
## A baby mammoth: plods about, swings its trunk, throws snow over its back. Tapped: trumpets on its hind legs, with a fountain of snow.

var _trunk: Array[Limb] = []


func setup() -> void:
	radius = 0.58
	tall = 1.05
	gait = 0.5
	stride = 0.48
	lift = 0.055
	super()


func parts() -> void:
	super()
	for i in 4:
		_trunk.append(limb("Trunk%d" % (i + 1)))


func whim() -> void:
	var roll := randf()
	if roll < 0.26:
		begin("shower", 4.2)
	elif roll < 0.44:
		begin("swing", 3.6)
	elif roll < 0.58 and visit():
		pass
	elif roll < 0.80:
		rest_somewhere("swing", 3.6)
	else:
		rest_somewhere("rest", 13.0)


func trick() -> void:
	begin("trumpet", 4.4)


## Bends the whole trunk: curl over all links (positive = up and forward), side, and a wave running down.
func _bend(curl: float, side := 0.0, tip := 0.0) -> void:
	for i in 4:
		_trunk[i].to_turn = Vector3(-curl * [0.35, 0.22, 0.22, 0.21][i] - (tip if i > 1 else 0.0), side * [0.4, 0.25, 0.2, 0.15][i], 0)


func pose(delta: float) -> void:
	var breath := sin(time * 1.9)
	body.to_size = Vector3(1.0 + breath * 0.007, 1.0 + breath * 0.010, 1.0)
	head.to_turn = Vector3(_gaze.y * 0.8, _gaze.x * 0.7, sin(time * 0.7) * 0.03)
	tail.to_turn = Vector3(0, 0.5 * sin(time * 2.3) * clampf(sin(time * 0.6) * 3.0, 0.2, 1.0), 0)
	for i in 2:
		var s := 1.0 - 2.0 * i
		ears[i].to_turn = Vector3(0, s * (0.10 + 0.30 * maxf(0.0, sin(time * 2.4)) * clampf(sin(time * 0.5 + 1.0) * 3.0 - 1.0, 0.0, 1.0)), 0)
	_bend(0.55 + 0.12 * sin(time * 1.1), 0.25 * sin(time * 0.9), 0.35 + 0.15 * sin(time * 1.7))
	stroll(0.055)
	_trunk[0].to_turn.y += 0.10 * sin(walked / stride * TAU) * pace
	match doing:
		"swing":
			var on := hump(0.1, 0.6, 2.9, 3.4)
			_bend(0.25, 1.5 * sin(clock * 3.6) * on, 0.2)
			head.to_turn = Vector3(0, 0.22 * sin(clock * 3.6 - 0.3), 0.12 * sin(clock * 3.6 - 0.3)) * on
			body.to_turn.z = 0.04 * sin(clock * 3.6 - 0.5) * on
			eyes = "happy" if on > 0.6 else "open"
		"shower":
			_shower()
		"rest":
			_lie()
		"trumpet":
			face_player(delta, 0.55)
			_trumpet()
		"leap":
			fly()
			_bend(1.6)


## Down for some snow, up over the head, and it rains on its back.
func _shower() -> void:
	var down := hump(0.1, 0.6, 1.1, 1.5)
	var up := hump(1.3, 1.9, 3.2, 3.7)
	_bend(0.55 - 0.75 * down + 4.3 * up, 0.0, 0.35 * (1.0 - down))
	head.to_turn.x = 0.30 * down - 0.22 * up
	quick = 12.0
	if passed(0.8):
		say("dig", -17.0, 1.1)
		puff(6, basis * Vector3(0, 0, 0.75), 1.0)
	if clock > 1.9 and clock < 2.9 and fposmod(clock - _delta, 0.16) > fposmod(clock, 0.16):
		glitter(_tip(), 9, SNOW, 2.0, Vector3(0, 0.8, -0.8), 22.0, 0.9, -5.0, 0.040)
	if passed(1.9):
		say("shower", -20.0, 1.3)
	if up > 0.7:
		eyes = "happy"
	if clock > 3.6:  # shakes it off
		body.to_turn.z = 0.07 * sin(clock * 26.0)
		head.to_turn.z = 0.10 * sin(clock * 26.0 - 0.5)


## The end of the trunk in the space of the animal.
func _tip() -> Vector3:
	return global_transform.affine_inverse() * (_trunk[3].node.global_transform * Vector3(0, -0.05, 0.06))


func _lie() -> void:
	body.to_shift = Vector3(0, -0.135, 0)
	body.to_size.y += 0.015 * sin(time * 1.5)
	head.to_shift = Vector3(0, -0.06, 0)
	head.to_turn = Vector3(0.10 + 0.02 * sin(time * 1.5), 0.15, 0)
	_bend(0.95, 0.5, 0.45)
	for i in 2:
		var s := 1.0 - 2.0 * i
		paws[i].to_shift = Vector3(0.02 * s, -0.006, 0.15)
		paws[i + 2].to_shift = Vector3(0.05 * s, -0.006, 0.10)
	if clock > 1.4:
		eyes = "shut"


func _trumpet() -> void:
	var up := hump(0.25, 0.8, 2.9, 3.4)
	quick = 15.0
	if up > 0.03:
		loose[0] = 1.0
		loose[1] = 1.0
	body.to_turn.x = -0.62 * up
	body.to_shift = Vector3(0, 0.140, -0.06) * up
	rear.to_turn.x = 0.20 * up
	head.to_turn = Vector3(0.12 * up, 0, 0.04 * sin(clock * 8.0) * up)
	_bend(0.55 + 2.4 * up, 0.12 * sin(clock * 7.0) * up, 0.3 * (1.0 - up))
	for i in 2:
		var s := 1.0 - 2.0 * i
		paws[i].to_shift = Vector3(0.01 * s, 0.07 + 0.05 * sin(clock * 9.0 + i * PI), 0.10) * up
		paws[i].to_turn.x = -0.5 * up
		ears[i].to_turn.y = s * (-0.25 + 0.30 * sin(clock * 13.0)) * up
	tail.to_turn.x = -0.5 * up
	eyes = "happy" if up > 0.5 else "open"
	if passed(0.85):
		say("snow_boom", -13.0, 1.3)
	if clock > 0.85 and clock < 2.8 and fposmod(clock - _delta, 0.12) > fposmod(clock, 0.12):
		glitter(_tip(), 10, SNOW, 4.2, Vector3(0, 1, 0.12), 13.0, 1.2, -6.0, 0.045)
	if passed(3.15):
		say("egg_land", -13.0, 0.9)
		puff(24, basis * Vector3(0, 0, 0.3), 2.6)
	if clock > 3.15:
		body.to_shift.y -= 0.03 * hump(3.15, 3.25, 3.3, 3.6)
