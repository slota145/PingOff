extends Walker
## A unicorn foal: prances about, tosses its rainbow mane. Tapped: rears up, and a rainbow comes out of its horn.

var _mane: Limb
var _brush: Limb
var _bow: PetRainbow


func setup() -> void:
	radius = 0.48
	tall = 0.95
	gait = 0.9
	stride = 0.52
	lift = 0.12
	beat = [0.0, 0.5, 0.5, 0.0]
	super()


func parts() -> void:
	super()
	_mane = limb("Mane")
	_brush = limb("TailTip")
	_bow = PetRainbow.make(2.5, 1.15, 0.046)
	add_child(_bow)


func whim() -> void:
	var roll := randf()
	if roll < 0.24:
		begin("prance", 3.8)
	elif roll < 0.42:
		begin("toss", 2.0)
	elif roll < 0.58 and visit():
		pass
	elif roll < 0.80:
		rest_somewhere("toss", 2.0)
	else:
		rest_somewhere("rest", 12.0)


func trick() -> void:
	begin("rear", 4.6)


func pose(delta: float) -> void:
	var breath := sin(time * 2.4)
	body.to_size = Vector3(1.0 + breath * 0.007, 1.0 + breath * 0.010, 1.0)
	head.to_turn = Vector3(_gaze.y, _gaze.x * 0.9, sin(time * 0.8) * 0.05)
	_mane.to_turn = Vector3(0.05 * sin(time * 1.6), 0, 0.05 * sin(time * 1.9) - head.to_turn.z)
	tail.to_turn = Vector3(0.06 * sin(time * 1.5), 0.28 * sin(time * 1.8), 0)
	_brush.to_turn = Vector3(0.10 * sin(time * 1.5 - 0.8), 0, 0.22 * sin(time * 1.8 - 0.9))
	for i in 2:
		ears[i].to_turn = Vector3(0.25 * maxf(0.0, sin(time * 1.5 + i * 2.2) - 0.8) * 5.0, 0, 0)
	stroll(0.04)
	_bounce(walked / stride, pace)
	match doing:
		"prance":
			face_player(delta, 0.9 * sin(clock * 0.8))
			_prance()
		"toss":
			_toss()
		"rest":
			_lie()
		"rear":
			face_player(delta, 0.75)
			_rear_up()
		"leap":
			fly()
	if doing != "rear" and _bow.visible:
		_bow.hide()


## Hair flies up and down with the steps.
func _bounce(round_: float, on: float) -> void:
	var up := absf(sin(round_ * TAU))
	body.to_shift.y += up * 0.045 * on
	_mane.to_turn.z += 0.25 * (up - 0.3) * on
	_brush.to_turn.x -= 0.25 * up * on
	tail.to_turn.x -= 0.25 * on


## High steps on the spot, the neck held proudly.
func _prance() -> void:
	var on := hump(0.0, 0.3, 3.3, 3.7)
	var beats := clock * 1.5
	for i in 4:
		var up := maxf(0.0, sin((beats + beat[i]) * TAU))
		paws[i].to_shift = Vector3(0, 0.13 * up, (0.09 if i < 2 else 0.02) * up) * on
		paws[i].to_turn.x = 0.7 * up * on
	_bounce(beats, on)
	head.to_turn = Vector3(0.16 + 0.10 * sin(beats * 2.0 * TAU), 0.15 * sin(beats * TAU), 0.06 * sin(beats * TAU)) * on
	body.to_turn.z = 0.05 * sin(beats * TAU) * on
	eyes = "happy" if on > 0.5 else "open"
	quick = 20.0


func _toss() -> void:
	var on := hump(0.1, 0.4, 1.4, 1.8)
	head.to_turn = Vector3(-0.35 * sin(clock * 6.5), 0.20 * sin(clock * 3.2), 0.38 * sin(clock * 6.5 + 0.7)) * on
	_mane.to_turn = Vector3(0.25 * sin(clock * 6.5 - 0.8), 0, -0.55 * sin(clock * 6.5 - 0.3)) * on
	eyes = "shut" if on > 0.4 else "open"
	quick = 18.0


func _lie() -> void:
	body.to_shift = Vector3(0, -0.150, 0)
	body.to_size.y += 0.015 * sin(time * 1.7)
	head.to_shift = Vector3(0, -0.03, 0)
	head.to_turn = Vector3(0.18 + 0.03 * sin(time * 1.7), -0.35, 0.05)
	for i in 2:
		var s := 1.0 - 2.0 * i
		paws[i].to_shift = Vector3(-0.01 * s, -0.006, 0.16)
		paws[i].to_turn.x = -0.5
		paws[i + 2].to_shift = Vector3(0.045 * s, -0.006, 0.15)
	if clock > 1.4:
		eyes = "shut"


func _rear_up() -> void:
	var up := hump(0.15, 0.6, 2.7, 3.2)
	quick = 18.0
	if up > 0.03:
		loose[0] = 1.0
		loose[1] = 1.0
	body.to_turn.x = -0.85 * up
	body.to_shift = Vector3(0, 0.135, -0.10) * up
	rear.to_turn.x = 0.28 * up
	head.to_turn = Vector3(0.50 * up, 0, 0.05 * sin(clock * 5.0) * up)
	for i in 2:
		paws[i].to_shift = Vector3(0, 0.10 + 0.05 * sin(clock * 11.0 + i * PI), 0.06 + 0.06 * cos(clock * 11.0 + i * PI)) * up
		paws[i].to_turn.x = 0.9 * up
		paws[i + 2].to_shift = Vector3(0.02 * (1.0 - 2.0 * i), 0, 0.02) * up
	tail.to_turn.x = -0.35 * up
	_mane.to_turn.z = 0.35 * up
	eyes = "happy" if up > 0.5 else "open"
	# the rainbow starts at the horn and goes over to the side of the player
	if passed(0.7):
		say("crystal", -9.0, 1.2)
		_bow.basis = Basis(Vector3.UP, -rotation.y + (PI if position.x > 1.0 else 0.0))
	if clock < 2.7:  # its foot is on the tip of the horn
		_bow.position = global_transform.affine_inverse() * (head.node.global_transform * Vector3(0, 0.43, 0.16)) - _bow.basis.x * 0.17
	_bow.show_part(smoothstep(0.7, 1.8, clock), 1.0 - smoothstep(3.6, 4.5, clock))
	if clock > 0.7 and clock < 2.6 and fposmod(clock - _delta, 0.14) > fposmod(clock, 0.14):
		glitter(Vector3(0, 1.05, 0.12), 4, PetRainbow.COLORS.pick_random(), 1.3, Vector3.UP, 70.0, 0.9, -2.0, 0.028)
	if passed(3.0):
		puff(14, basis * Vector3(0, 0, 0.2))
		say("egg_land", -18.0, 1.5)


func leave(what: String) -> void:
	if what == "rear" and _bow:
		_bow.hide()
