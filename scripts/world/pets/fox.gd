extends Walker
## An arctic fox: an elegant trot, sharp ears, sleeps curled up with the tail over its nose. Tapped: the famous dive, head first into
## the snow, and out again with a snowy nose.

var _brush: Limb
var _flake: MeshInstance3D
var _snowy := 0.0


func setup() -> void:
	radius = 0.45
	tall = 0.8
	gait = 0.95
	stride = 0.52
	lift = 0.07
	beat = [0.0, 0.5, 0.5, 0.0]
	super()


func parts() -> void:
	super()
	_brush = limb("TailTip")
	_flake = MeshInstance3D.new()
	_flake.mesh = Puff.ball(SNOW, 0.030)
	head.node.add_child(_flake)
	_flake.position = Vector3(0, 0.092, 0.262)
	_flake.scale = Vector3(1.1, 0.8, 0.8)
	_flake.hide()


func whim() -> void:
	var roll := randf()
	if roll < 0.15:
		begin("dive", 4.4)
	elif roll < 0.30:
		begin("listen", 3.0)
	elif roll < 0.42:
		begin("sit", randf_range(3.0, 6.0))
	elif roll < 0.62 and visit():
		pass
	elif roll < 0.78:
		rest_somewhere("sit", 5.0)
	else:
		rest_somewhere("rest", 12.0)


func trick() -> void:
	begin("dive", 4.4)


func pose(delta: float) -> void:
	var breath := sin(time * 2.8)
	body.to_size = Vector3(1.0 + breath * 0.008, 1.0 + breath * 0.012, 1.0)
	head.to_turn = Vector3(_gaze.y, _gaze.x, sin(time * 0.8) * 0.05)
	tail.to_turn = Vector3(0.10 * sin(time * 1.3), 0.28 * sin(time * 1.9), 0)
	_brush.to_turn = Vector3(0.10 * sin(time * 1.3 - 0.8), 0.30 * sin(time * 1.9 - 0.9), 0)
	for i in 2:
		ears[i].to_turn = Vector3(0, 0.5 * maxf(0.0, sin(time * 1.3 + i * 2.6) - 0.85) * 6.0, 0)
	stroll(0.045)
	tail.to_turn.x -= 0.45 * pace  # streams behind
	match doing:
		"sit":
			_sit()
		"rest":
			face_player(delta, 0.8)
			_curl()
		"listen":
			var tilt := sin(clock * 2.6)
			head.to_turn = Vector3(0.25, 0.3 * tilt, 0.38 * tilt)
			for i in 2:
				ears[i].to_turn = Vector3(0.30, 0, 0.12 * sin(clock * 14.0 + i))
		"dive":
			face_player(delta, 1.0)
			_dive()
		"leap":
			fly()
			tail.to_turn.x = -0.6
	_snowy = maxf(0.0, _snowy - delta)
	_flake.visible = _snowy > 0.0


func _sit() -> void:
	body.to_turn.x = -0.72
	body.to_shift = Vector3(0, -0.05, -0.02)
	rear.to_turn.x = -0.25
	head.to_turn.x += 0.62
	for i in 2:
		var s := 1.0 - 2.0 * i
		paws[i].to_shift = Vector3(-0.022 * s, 0, -0.055)
		paws[i + 2].to_shift = Vector3(0.035 * s, 0, 0.12)
	# the tail lies round the paws and its end taps
	tail.to_turn = Vector3(0.55, 0.9, 1.1)
	_brush.to_turn = Vector3(0, 0, 0.10 + 0.14 * sin(time * 2.4))


func _curl() -> void:
	body.to_shift = Vector3(0.06, -0.150, 0.02)
	body.to_turn = Vector3(0, 0.45, 0)
	rear.to_turn = Vector3(0, 0.85, 0)
	head.to_shift = Vector3(-0.02, -0.065, -0.05)
	head.to_turn = Vector3(0.10, -1.15, -0.05)
	body.to_size.y += 0.02 * sin(time * 1.7)
	tail.to_turn = Vector3(0, 0.45, 1.45)
	_brush.to_turn = Vector3(0.35, 0, 0)
	for i in 2:
		var s := 1.0 - 2.0 * i
		paws[i].to_shift = Vector3(-0.03 * s, -0.004, 0.04)
		paws[i + 2].to_shift = Vector3(-0.06, -0.004, 0.10)
		ears[i].to_turn = Vector3(-0.35 if fmod(time, 5.0) < 4.8 else 0.0, 0, 0)
	if clock > 0.8:
		eyes = "shut"
	if clock < 0.8:  # turns round once before it lies down
		body.to_shift.y = -0.05


## Crouches, listens, jumps high, and only the tail and the hind legs look out of the snow.
func _dive() -> void:
	var crouch := hump(0.0, 0.25, 0.55, 0.68)
	var fly_ := clampf((clock - 0.6) / 0.62, 0.0, 1.0)
	var out := clampf((clock - 2.75) / 0.5, 0.0, 1.0)
	quick = 22.0
	if clock < 0.62:
		body.to_shift = Vector3(0, -0.07, -0.04) * crouch
		body.to_turn = Vector3(0.16, 0, 0) * crouch
		rear.to_turn = Vector3(-0.25, 0.35 * sin(clock * 26.0), 0) * crouch
		head.to_turn = Vector3(0.1, 0, 0.12 * sin(clock * 12.0))
		for i in 2:
			ears[i].to_turn = Vector3(0.35, 0, 0)
	elif clock < 3.25:
		loose.fill(1.0)
		var turn := lerpf(-0.75, 1.72, smoothstep(0.0, 1.0, fly_)) if fly_ < 1.0 else lerpf(1.72, 0.0, smoothstep(0.0, 1.0, out))
		var high := sin(fly_ * PI) * 0.75 - 0.19 * smoothstep(0.7, 1.0, fly_)
		if out > 0.0:
			high = lerpf(-0.19, 0.0, out) + sin(out * PI) * 0.35
		var kick := hump(1.3, 1.5, 2.6, 2.75)
		tumble(Vector3(turn, 0.10 * sin(clock * 17.0) * kick, 0.06 * sin(clock * 13.0) * kick), 0.266, Vector3(0, high, 0.10 * fly_ * (1.0 - out)))
		for i in 4:
			paws[i].to_shift = Vector3(0, 0.03, 0.08 if i < 2 else -0.09)
			if i > 1:
				paws[i].to_shift += Vector3(0, 0.03 * sin(clock * 20.0 + i * PI), 0.07 * cos(clock * 20.0 + i * PI)) * kick
				paws[i].to_turn.x = 0.7 + 0.4 * sin(clock * 20.0 + i * PI) * kick
		tail.to_turn = Vector3(-0.35 if fly_ < 1.0 else 0.15, 0.6 * sin(clock * 9.0) * kick, 0)
		_brush.to_turn = Vector3(-0.2, 0.5 * sin(clock * 9.0 - 0.8) * kick, 0)
		head.to_turn = Vector3(0.35 * fly_, 0, 0)
		rear.to_turn = Vector3(0, 0.25 * sin(clock * 10.0) * kick, 0)
	else:
		whole.put(Vector3.ZERO, Vector3.ZERO)
		var shake := hump(3.25, 3.35, 3.8, 4.0)
		head.to_turn = Vector3(0.05, 0.35 * sin(clock * 34.0) * shake, 0.3 * sin(clock * 34.0) * shake)
		body.to_turn.z = 0.10 * sin(clock * 34.0 - 0.6) * shake
		eyes = "happy"
		quick = 30.0
	if fly_ >= 1.0 and clock < 2.75:
		mound(0.23, 0.13)
	elif _mound:
		_mound.hide()
	if passed(0.62):
		say("jump", -12.0, 1.3)
		puff(8)
	if passed(1.22):
		say("snow_boom", -11.0, 1.4)
		puff(34, Vector3.ZERO, 3.0)
	if passed(1.7) or passed(2.3):
		say("dig", -15.0, 1.4)
		puff(8)
	if passed(2.8):
		say("dig", -13.0, 1.2)
		puff(26, Vector3.ZERO, 2.8)
		_snowy = 6.0
	if passed(3.4):
		say("shake", -14.0, 1.5)
		puff(10, Vector3(0, 0.45, 0))


func leave(what: String) -> void:
	if what == "dive":
		whole.to_turn = Vector3.ZERO
