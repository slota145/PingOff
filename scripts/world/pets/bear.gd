extends Walker
## A baby polar bear: walks clumsily, sits down, scratches itself, rolls over on the snow. Tapped: stands up and waves, or a somersault.

var _waves := 0


func setup() -> void:
	radius = 0.5
	tall = 0.85
	gait = 0.55
	stride = 0.46
	super()


func whim() -> void:
	var roll := randf()
	if roll < 0.18:
		begin("roll", 4.2)
	elif roll < 0.34:
		begin("scratch", 3.4)
	elif roll < 0.46:
		begin("sit", randf_range(4.0, 7.0))
	elif roll < 0.62 and visit():
		pass
	elif roll < 0.82:
		rest_somewhere("sit", 6.0)
	else:
		rest_somewhere("rest", 11.0)


func trick() -> void:
	_waves += 1
	if _waves % 2 == 1:
		begin("wave", 3.4)
	else:
		begin("somersault", 2.1)


func pose(delta: float) -> void:
	var breath := sin(time * 2.2)
	body.to_size = Vector3(1.0 + breath * 0.006, 1.0 + breath * 0.010, 1.0)
	head.to_turn = Vector3(_gaze.y, _gaze.x * 0.8, sin(time * 0.9) * 0.04)
	tail.to_turn.y = sin(time * 9.0) * 0.35 * clampf(sin(time * 0.7) * 2.0, 0.0, 1.0)
	for i in 2:
		ears[i].to_turn.x = -0.25 * maxf(0.0, sin(time * 1.7 + i * 2.0) - 0.9) * 10.0
	stroll(0.10)
	match doing:
		"sit":
			_sit()
		"scratch":
			_sit()
			# the left hind paw behind the ear
			var on := hump(0.5, 0.9, 2.7, 3.1)
			paws[2].to_shift = paws[2].to_shift.lerp(Vector3(0.12, 0.34 + 0.05 * sin(time * 32.0), 0.30), on)
			paws[2].to_turn = Vector3(-1.2, 0.3, 0.3)
			body.to_turn.z = -0.16 * on
			head.to_turn = head.to_turn.lerp(Vector3(0.35, 0.35, -0.45 + 0.04 * sin(time * 32.0)), on)
			ears[0].to_turn.z = 0.3 * sin(time * 32.0) * on
			if on > 0.5:
				eyes = "happy"
				quick = 26.0
		"rest":
			_lie()
		"roll":
			_roll()
		"wave":
			face_player(delta)
			_stand_up()
		"somersault":
			face_player(delta, 0.9)
			_somersault()
		"leap":
			fly()


func _sit() -> void:
	body.to_turn.x = -0.62
	body.to_shift = Vector3(0, -0.075, -0.03)
	rear.to_turn.x = -0.22
	head.to_turn.x += 0.55
	for i in 2:
		var s := 1.0 - 2.0 * i
		paws[i].to_shift = Vector3(-0.02 * s, 0, -0.04)
		paws[i + 2].to_shift = Vector3(0.07 * s, 0.03, 0.19)
		paws[i + 2].to_turn = Vector3(-0.95, 0.35 * s, 0)


func _lie() -> void:
	body.to_shift = Vector3(0, -0.160, 0)
	head.to_shift = Vector3(0, -0.09, 0.03)
	head.to_turn = Vector3(0.12, _gaze.x * 0.2 + 0.25, 0.10)
	body.to_size.y += sin(time * 1.6) * 0.02
	for i in 2:
		var s := 1.0 - 2.0 * i
		paws[i].to_shift = Vector3(0.05 * s, -0.01, 0.17)
		paws[i + 2].to_shift = Vector3(0.07 * s, 0.0, -0.17)
		paws[i + 2].to_turn = Vector3(0.9, 0.3 * s, 0)
	if clock > 1.2:
		eyes = "shut"


## Over the side onto the back, wriggles there with the paws in the air, and over again.
func _roll() -> void:
	var over := span(0.35, 1.0) * 0.5 + span(3.1, 3.7) * 0.5
	var up := hump(0.4, 1.0, 3.1, 3.6)
	loose.fill(1.0 if clock > 0.15 and clock < 3.7 else 0.0)
	if clock < 0.35:
		_lie()
		eyes = "open"
	var wriggle := sin(time * 7.0) * up
	tumble(Vector3(0, wriggle * 0.10, over * TAU + wriggle * 0.20), 0.34, Vector3(0, -0.13 * hump(0.3, 0.7, 3.4, 4.0), 0))
	for i in 4:
		paws[i].to_shift = Vector3(0, 0.05 * up + 0.05 * sin(time * 9.0 + i * 1.8) * up, 0.05 * cos(time * 9.0 + i * 1.8) * up + (0.05 if i < 2 else -0.03) * up)
		paws[i].to_turn.x = 0.4 * sin(time * 9.0 + i) * up
	body.to_turn.y = wriggle * 0.15
	rear.to_turn.y = -wriggle * 0.45
	head.to_turn = Vector3(0.45 * up, 0.25 * wriggle, 0.15 * wriggle)
	head.to_shift = Vector3(0, -0.12, 0) * up  # not into the snow
	if up > 0.4:
		eyes = "happy"
	if passed(0.8) or passed(3.5):
		puff(14)
		say("snow_boom", -20.0, 1.7)
	if clock > 3.75:
		whole.put(Vector3.ZERO, whole.shift)


func _stand_up() -> void:
	var up := hump(0.05, 0.5, 2.8, 3.3)
	if up > 0.02:
		loose[0] = 1.0
		loose[1] = 1.0
	var sway := sin(clock * 9.0) * up
	body.to_turn = Vector3(-1.12 * up, 0, 0.06 * sway)
	body.to_shift = Vector3(-0.02 * sway, 0.135 * up, -0.17 * up)
	rear.to_turn.x = 0.12 * up
	head.to_turn = Vector3(0.95 * up, 0, 0.10 * sway)
	for i in 2:
		paws[i + 2].to_shift = Vector3(0.03 * (1.0 - 2.0 * i), 0, 0.0)
	# the right paw waves high, the left one hangs
	paws[0].to_shift = Vector3(0.03, 0.02, -0.09) * up
	paws[1].to_shift = Vector3(-0.13 + 0.09 * sway, 0.13, 0.27) * up
	paws[1].to_turn = Vector3(-1.5, 0.35 * sway, 0) * up
	eyes = "happy" if clock > 0.5 and clock < 2.7 else "open"
	quick = 18.0
	if passed(3.1):
		puff(14, Vector3(0, 0, 0.2))
		say("egg_land", -17.0, 1.5)


func _somersault() -> void:
	var over := span(0.35, 1.25)
	var tuck := hump(0.1, 0.35, 1.15, 1.4)
	loose.fill(1.0 if clock > 0.3 and clock < 1.25 else 0.0)
	tumble(Vector3(over * TAU, 0, 0), 0.30, Vector3(0, -0.05 * tuck + 0.10 * sin(over * PI), sin(over * PI) * 0.12))
	head.to_turn.x = 0.75 * tuck
	head.to_shift = Vector3(0, -0.06, -0.05) * tuck
	rear.to_turn.x = 0.5 * tuck
	for i in 4:
		paws[i].to_shift = Vector3(0, 0.08, -0.06 if i < 2 else 0.08) * tuck
	if clock > 1.25:
		whole.put(Vector3.ZERO, Vector3.ZERO)
		body.to_size = Vector3(1.0 + 0.1 * hump(1.2, 1.3, 1.35, 1.6), 1.0 - 0.14 * hump(1.2, 1.3, 1.35, 1.6), 1.0)
		eyes = "happy"
		head.to_turn = Vector3(0, 0, 0.18 * sin(clock * 11.0))
	quick = 20.0
	if passed(0.3):
		say("boing", -15.0, 0.9)
	if passed(0.8) or passed(1.25):
		puff(16)
		say("egg_land", -16.0, 1.3)


func leave(what: String) -> void:
	if what in ["roll", "somersault"]:  # the same as before, seen from outside
		whole.turn = Vector3(wrapf(whole.turn.x, -PI, PI), whole.turn.y, wrapf(whole.turn.z, -PI, PI))
